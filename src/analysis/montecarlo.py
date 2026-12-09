"""Simulación Monte Carlo de un programa de prevención que prioriza por presión sistólica.

Pregunta: si un programa de prevención cardiovascular prioriza a quienes tienen
la presión sistólica sobre un umbral, ¿qué fracción de los futuros casos de
enfermedad coronaria (EC) alcanza, a cuánta gente debe atender y con qué
incertidumbre?

La simulación usa solo parámetros estimados en la Sumativa 1: la proporción con
EC a diez años y la media y la desviación estándar de la presión sistólica de
cada grupo. Cada iteración genera una cohorte nueva, de modo que la dispersión
de los resultados mide cuánto puede variar el programa de una cohorte a otra.
"""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from analysis import config

DISTRIBUTIONS = ("lognormal", "normal")
_CHUNK_ITERATIONS = 1_000  # iteraciones por bloque: acota la memoria sin cambiar el resultado


@dataclass(frozen=True)
class ScreeningParameters:
    """Parámetros de la simulación, todos estimados en la Sumativa 1."""

    prevalence: float  # proporción con EC a diez años
    mean_cases: float  # presión sistólica media de quienes desarrollan EC
    sd_cases: float
    mean_non_cases: float  # presión sistólica media de quienes no la desarrollan
    sd_non_cases: float


def load_s1_parameters(path: Path | None = None) -> ScreeningParameters:
    """Lee los parámetros desde `S1/resultados_s1.json`: ninguno se escribe a mano."""
    path = Path(path) if path is not None else config.S1_RESULTS_PATH
    results = json.loads(path.read_text(encoding="utf-8"))
    pressure = results["presion_sistolica_por_grupo"]
    return ScreeningParameters(
        prevalence=results["intervalos"]["Proporción con EC a diez años"]["estimación"],
        mean_cases=pressure["con EC"]["media"],
        sd_cases=pressure["con EC"]["desviación estándar"],
        mean_non_cases=pressure["sin EC"]["media"],
        sd_non_cases=pressure["sin EC"]["desviación estándar"],
    )


def _check_distribution(distribution: str) -> None:
    if distribution not in DISTRIBUTIONS:
        raise ValueError(f"Distribución desconocida: {distribution!r}. Opciones: {DISTRIBUTIONS}")


def lognormal_parameters(mean, sd):
    """Parámetros (mu, sigma) de la lognormal que tiene la media y la desviación dadas.

    Igualación de momentos: sigma² = ln(1 + (sd/media)²) y mu = ln(media) − sigma²/2.
    """
    sigma_squared = np.log1p((np.asarray(sd) / np.asarray(mean)) ** 2)
    return np.log(mean) - sigma_squared / 2, np.sqrt(sigma_squared)


def exceedance_probability(threshold: float, mean: float, sd: float, distribution: str = "lognormal") -> float:
    """Probabilidad de que la presión sea igual o mayor que el umbral, según la distribución."""
    _check_distribution(distribution)
    if distribution == "normal":
        return float(stats.norm.sf(threshold, loc=mean, scale=sd))
    mu, sigma = lognormal_parameters(mean, sd)
    return float(stats.norm.sf((np.log(threshold) - mu) / sigma))


def expected_screening(params: ScreeningParameters, threshold: float, distribution: str = "lognormal") -> dict:
    """Valores teóricos que implican los parámetros: referencia para la convergencia.

    - `capture_rate`: fracción de los futuros casos sobre el umbral (sensibilidad).
    - `workload`: fracción de la cohorte que el programa debe atender.
    - `ppv`: fracción de los priorizados que desarrolla EC (valor predictivo positivo).
    """
    capture = exceedance_probability(threshold, params.mean_cases, params.sd_cases, distribution)
    false_alarm = exceedance_probability(threshold, params.mean_non_cases, params.sd_non_cases, distribution)
    workload = params.prevalence * capture + (1 - params.prevalence) * false_alarm
    return {
        "capture_rate": capture,
        "workload": workload,
        "ppv": params.prevalence * capture / workload,
    }


def simulate_screening(
    params: ScreeningParameters,
    threshold: float,
    cohort_size: int = 1_000,
    iterations: int = config.RESAMPLING_ITERATIONS,
    distribution: str = "lognormal",
    seed: int = config.RANDOM_SEED,
) -> pd.DataFrame:
    """Simula `iterations` cohortes y devuelve una fila por cohorte.

    En cada cohorte, cada persona desarrolla EC con probabilidad `prevalence` y
    su presión sistólica se sortea de la distribución de su grupo. El programa
    prioriza a quienes igualan o superan el umbral.
    """
    _check_distribution(distribution)
    rng = np.random.default_rng(seed)
    cases, prioritised, captured = [], [], []
    for start in range(0, iterations, _CHUNK_ITERATIONS):
        shape = (min(_CHUNK_ITERATIONS, iterations - start), cohort_size)
        is_case = rng.random(shape) < params.prevalence
        mean = np.where(is_case, params.mean_cases, params.mean_non_cases)
        sd = np.where(is_case, params.sd_cases, params.sd_non_cases)
        noise = rng.standard_normal(shape)
        if distribution == "normal":
            pressure = mean + sd * noise
        else:
            mu, sigma = lognormal_parameters(mean, sd)
            pressure = np.exp(mu + sigma * noise)
        above = pressure >= threshold
        cases.append(is_case.sum(axis=1))
        prioritised.append(above.sum(axis=1))
        captured.append((above & is_case).sum(axis=1))
    simulation = pd.DataFrame(
        {
            "cases": np.concatenate(cases),
            "prioritised": np.concatenate(prioritised),
            "captured": np.concatenate(captured),
        }
    )
    # Una cohorte sin casos o sin priorizados deja la razón indefinida (NaN), no en cero.
    simulation["capture_rate"] = simulation["captured"] / simulation["cases"].where(simulation["cases"] > 0)
    simulation["workload"] = simulation["prioritised"] / cohort_size
    simulation["ppv"] = simulation["captured"] / simulation["prioritised"].where(simulation["prioritised"] > 0)
    return simulation


def summarize(values, confidence: float = config.CONFIDENCE_LEVEL) -> dict:
    """Estadísticos de un resultado simulado.

    `mc_standard_error` es el error estándar de Monte Carlo de la media: mide la
    precisión de la simulación, no la variabilidad entre cohortes (`sd`).
    """
    data = pd.Series(values).dropna().astype(float)
    tail = (1 - confidence) / 2
    return {
        "iterations": len(data),
        "mean": data.mean(),
        "sd": data.std(ddof=1),
        "mc_standard_error": data.std(ddof=1) / np.sqrt(len(data)),
        "low": data.quantile(tail),
        "median": data.median(),
        "high": data.quantile(1 - tail),
    }


def running_mean(values) -> np.ndarray:
    """Media acumulada tras cada iteración: la curva de convergencia."""
    data = pd.Series(values).dropna().to_numpy(dtype=float)
    return np.cumsum(data) / np.arange(1, len(data) + 1)


def convergence_table(values, checkpoints=(100, 500, 1_000, 2_500, 5_000, 10_000), reference=None) -> pd.DataFrame:
    """Media acumulada y su error estándar de Monte Carlo en cada punto de control."""
    data = pd.Series(values).dropna().to_numpy(dtype=float)
    rows = {}
    for n in checkpoints:
        if n > len(data):
            continue
        partial = data[:n]
        rows[n] = {"media acumulada": partial.mean(), "error estándar MC": partial.std(ddof=1) / np.sqrt(n)}
        if reference is not None:
            rows[n]["diferencia con el valor teórico"] = partial.mean() - reference
    return pd.DataFrame(rows).T.rename_axis("iteraciones")


def threshold_scenarios(
    params: ScreeningParameters,
    thresholds,
    target_capture: float = 0.5,
    **simulation_options,
) -> pd.DataFrame:
    """Un escenario por umbral: cobertura de casos, carga del programa y rendimiento.

    `P(captación ≥ meta)` es la proporción de cohortes simuladas en que el
    programa alcanza al menos la fracción `target_capture` de los futuros casos.
    """
    rows = {}
    for threshold in thresholds:
        simulation = simulate_screening(params, threshold, **simulation_options)
        capture = summarize(simulation["capture_rate"])
        rows[threshold] = {
            "captación media": capture["mean"],
            "captación inf.": capture["low"],
            "captación sup.": capture["high"],
            "P(captación ≥ meta)": float((simulation["capture_rate"] >= target_capture).mean()),
            "carga media": simulation["workload"].mean(),
            "VPP medio": simulation["ppv"].mean(),
            "priorizados por caso": simulation["prioritised"].sum() / simulation["captured"].sum(),
        }
    return pd.DataFrame(rows).T.rename_axis("umbral (mmHg)")


def observed_screening(df: pd.DataFrame, threshold: float, column: str = "sysBP") -> dict:
    """Los mismos indicadores medidos en los datos: contraste de coherencia del modelo."""
    data = df[[column, config.TARGET_COLUMN]].dropna()
    above = data[column] >= threshold
    is_case = data[config.TARGET_COLUMN] == 1
    return {
        "capture_rate": float((above & is_case).sum() / is_case.sum()),
        "workload": float(above.mean()),
        "ppv": float(is_case[above].mean()),
    }
