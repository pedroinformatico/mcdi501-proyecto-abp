"""Validación de los intervalos de la Sumativa 1 mediante bootstrap (sección 1 de S2).

Para cada parámetro se remuestrean los datos con reposición (10.000 veces, semilla
42) y se construyen dos intervalos bootstrap:

- **percentil**: los cuantiles 2,5 % y 97,5 % de la distribución bootstrap;
- **BCa** (corregido por sesgo y acelerado): ajusta esos cuantiles por el sesgo de
  la distribución bootstrap y por la asimetría del estimador (Efron y Tibshirani, 1993).

Cada intervalo se compara con el clásico de S1, que se lee de
`S1/resultados_s1.json`; ninguno se escribe a mano.
"""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from analysis import config

METHODS = ("percentile", "BCa")
_BATCH = 500  # remuestras por bloque: acota la memoria sin cambiar el resultado


def mean_statistic(x, axis=-1):
    """Media vectorizada, para `scipy.stats.bootstrap`."""
    return np.mean(x, axis=axis)


def mean_difference(a, b, axis=-1):
    """Diferencia de medias a − b (con EC menos sin EC)."""
    return np.mean(a, axis=axis) - np.mean(b, axis=axis)


def cohen_d(a, b, axis=-1):
    """d de Cohen con desviación estándar combinada, vectorizada."""
    n_a, n_b = np.shape(a)[axis], np.shape(b)[axis]
    var_a = np.var(a, axis=axis, ddof=1)
    var_b = np.var(b, axis=axis, ddof=1)
    pooled = np.sqrt(((n_a - 1) * var_a + (n_b - 1) * var_b) / (n_a + n_b - 2))
    return (np.mean(a, axis=axis) - np.mean(b, axis=axis)) / pooled


def cohen_d_classic_ci(d: float, n_a: int, n_b: int, confidence: float = config.CONFIDENCE_LEVEL) -> tuple:
    """Intervalo clásico (aproximación normal) para la d de Cohen.

    Error estándar de Hedges y Olkin (1985): √((n₁ + n₂)/(n₁·n₂) + d²/(2(n₁ + n₂))).
    """
    se = np.sqrt((n_a + n_b) / (n_a * n_b) + d**2 / (2 * (n_a + n_b)))
    z = stats.norm.ppf((1 + confidence) / 2)
    return d - z * se, d + z * se


def bootstrap_interval(samples: tuple, statistic, method: str, iterations: int = config.RESAMPLING_ITERATIONS,
                       confidence: float = config.CONFIDENCE_LEVEL, seed: int = config.RANDOM_SEED):
    """Intervalo bootstrap de `statistic` con `scipy.stats.bootstrap`.

    Con dos muestras, cada grupo se remuestrea por separado (bootstrap estratificado),
    para conservar sus tamaños. Con la misma semilla, el método percentil y el BCa
    usan exactamente las mismas remuestras.
    """
    if method not in METHODS:
        raise ValueError(f"Método desconocido: {method!r}. Opciones: {METHODS}")
    samples = tuple(np.asarray(pd.Series(s).dropna(), dtype=float) for s in samples)
    return stats.bootstrap(
        samples,
        statistic,
        n_resamples=iterations,
        confidence_level=confidence,
        method=method,
        vectorized=True,
        batch=_BATCH,
        rng=np.random.default_rng(seed),
    )


@dataclass(frozen=True)
class BootstrapTarget:
    """Un parámetro de S1 que se valida con bootstrap."""

    label: str
    samples: tuple
    statistic: object
    estimate: float
    classic_low: float
    classic_high: float
    unit: str


def s1_targets(df: pd.DataFrame, s1_path: Path | None = None) -> list[BootstrapTarget]:
    """Los seis parámetros de S1 que se validan, con su intervalo clásico leído de S1.

    Cuatro intervalos de S1 (tres medias y una proporción) y, como pidió el docente al
    corregir S1, la diferencia de presión sistólica entre grupos y su d de Cohen.
    """
    path = Path(s1_path) if s1_path is not None else config.S1_RESULTS_PATH
    s1 = json.loads(path.read_text(encoding="utf-8"))
    intervals = s1["intervalos"]
    welch = s1["welch_presion_sistolica"]
    target = config.TARGET_COLUMN

    def classic(name):
        row = intervals[name]
        return row["estimación"], row["IC 95 % inf."], row["IC 95 % sup."]

    data = df[["sysBP", target]].dropna()
    cases = data.loc[data[target] == 1, "sysBP"]
    non_cases = data.loc[data[target] == 0, "sysBP"]
    d_low, d_high = cohen_d_classic_ci(welch["cohen_d"], welch["n_a"], welch["n_b"])

    targets = []
    for column, name, unit in [
        ("totChol", "Colesterol total medio (mg/dL)", "mg/dL"),
        ("sysBP", "Presión sistólica media (mmHg)", "mmHg"),
        ("BMI", "IMC medio (kg/m²)", "kg/m²"),
        (target, "Proporción con EC a diez años", "proporción"),
    ]:
        estimate, low, high = classic(name)
        targets.append(BootstrapTarget(name, (df[column],), mean_statistic, estimate, low, high, unit))
    targets.append(BootstrapTarget("Diferencia de presión sistólica (mmHg)", (cases, non_cases), mean_difference,
                                   welch["difference"], welch["difference_low"], welch["difference_high"], "mmHg"))
    targets.append(BootstrapTarget("d de Cohen de la presión sistólica", (cases, non_cases), cohen_d,
                                   welch["cohen_d"], d_low, d_high, "d"))
    return targets


def validate_target(target: BootstrapTarget, iterations: int = config.RESAMPLING_ITERATIONS,
                    seed: int = config.RANDOM_SEED) -> tuple[dict, np.ndarray]:
    """Intervalos percentil y BCa de un parámetro y su comparación con el clásico de S1.

    Devuelve la fila de la tabla y la distribución bootstrap (para la figura).
    """
    results = {method: bootstrap_interval(target.samples, target.statistic, method, iterations, seed=seed)
               for method in METHODS}
    distribution = results["percentile"].bootstrap_distribution
    classic_width = target.classic_high - target.classic_low
    row = {
        "parámetro": target.label,
        "estimación S1": target.estimate,
        "clásico inf.": target.classic_low,
        "clásico sup.": target.classic_high,
        "percentil inf.": results["percentile"].confidence_interval.low,
        "percentil sup.": results["percentile"].confidence_interval.high,
        "BCa inf.": results["BCa"].confidence_interval.low,
        "BCa sup.": results["BCa"].confidence_interval.high,
        "error estándar bootstrap": float(np.std(distribution, ddof=1)),
        "sesgo bootstrap": float(np.mean(distribution) - target.estimate),
    }
    for method, key in (("percentil", "percentile"), ("BCa", "BCa")):
        low, high = row[f"{method} inf."], row[f"{method} sup."]
        row[f"amplitud {method} / clásica"] = (high - low) / classic_width
        row[f"máx. desplazamiento {method} (% de la amplitud clásica)"] = (
            100 * max(abs(low - target.classic_low), abs(high - target.classic_high)) / classic_width
        )
    shift = max(row["máx. desplazamiento percentil (% de la amplitud clásica)"],
                row["máx. desplazamiento BCa (% de la amplitud clásica)"])
    widths = (row["amplitud percentil / clásica"], row["amplitud BCa / clásica"])
    row["coinciden"] = bool(shift <= 10 and all(abs(w - 1) <= 0.10 for w in widths))
    return row, distribution


def validate_s1_intervals(df: pd.DataFrame, iterations: int = config.RESAMPLING_ITERATIONS,
                          seed: int = config.RANDOM_SEED) -> tuple[pd.DataFrame, dict]:
    """Tabla de la sección 1 y distribuciones bootstrap de cada parámetro.

    `coinciden` es verdadero cuando ningún límite bootstrap se aleja del clásico más
    del 10 % de la amplitud del intervalo clásico y las amplitudes difieren menos de 10 %.
    """
    rows, distributions = [], {}
    for target in s1_targets(df):
        row, distribution = validate_target(target, iterations, seed)
        rows.append(row)
        distributions[target.label] = distribution
    return pd.DataFrame(rows).set_index("parámetro"), distributions


def validated_entries(table: pd.DataFrame) -> dict:
    """Entradas de la sección 1 para `S2/resultados_validados.json` (parámetros robustos)."""
    entries = {}
    for label, row in table.iterrows():
        entries[label] = {
            "estimación": row["estimación S1"],
            "IC clásico": [row["clásico inf."], row["clásico sup."]],
            "IC percentil": [row["percentil inf."], row["percentil sup."]],
            "IC BCa": [row["BCa inf."], row["BCa sup."]],
            "error estándar bootstrap": row["error estándar bootstrap"],
            "coincide con el clásico": bool(row["coinciden"]),
        }
    return entries
