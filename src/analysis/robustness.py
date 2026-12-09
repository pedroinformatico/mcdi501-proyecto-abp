"""Análisis de robustez de los resultados de la Sumativa 1 (sección 5 de S2).

Tres preguntas:

1. **Valores atípicos.** ¿Cambian las medias y la prueba de la presión sistólica si
   se excluyen los valores extremos (regla de Tukey: fuera de Q1 − 1,5·RIC y
   Q3 + 1,5·RIC) o si se usan estimadores resistentes (mediana, media recortada)?
2. **Supuestos.** ¿Se sostiene la diferencia de presión sistólica con pruebas que
   no exigen normalidad (Mann-Whitney, ya en S1), con la prueba de Yuen sobre
   medias recortadas al 20 % y con la presión en escala logarítmica?
3. **Observaciones influyentes.** Jackknife (dejar una observación fuera cada vez):
   cuánto mueve cada persona la estimación y cuáles son las más influyentes.
"""

import numpy as np
import pandas as pd
from scipy import stats

from analysis import config

TRIM = 0.20  # proporción recortada en cada cola para la prueba de Yuen
TRIM_MEAN = 0.05  # recorte de la media recortada descriptiva (5 % por cola)


def tukey_fences(values: pd.Series, k: float = 1.5) -> tuple[float, float]:
    """Límites de Tukey: Q1 − k·RIC y Q3 + k·RIC."""
    x = pd.Series(values).dropna()
    q1, q3 = x.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - k * iqr, q3 + k * iqr


def outlier_mask(values: pd.Series, k: float = 1.5) -> pd.Series:
    """Verdadero donde el valor queda fuera de los límites de Tukey."""
    low, high = tukey_fences(values, k)
    x = pd.Series(values)
    return (x < low) | (x > high)


def mean_ci(values: pd.Series, confidence: float = config.CONFIDENCE_LEVEL) -> tuple[float, float, float]:
    """Media e intervalo t de Student."""
    x = pd.Series(values).dropna().to_numpy(dtype=float)
    mean = x.mean()
    half = stats.t.ppf((1 + confidence) / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return mean, mean - half, mean + half


def mean_sensitivity(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Media con y sin atípicos, media recortada y mediana de cada variable.

    `cambio sin atípicos (% de la semiamplitud)` compara el desplazamiento de la media
    con la mitad del intervalo de S1: bajo 100 % la media sin atípicos queda dentro del
    margen de error original.
    """
    rows = {}
    for column in columns:
        x = df[column].dropna()
        mask = outlier_mask(x)
        mean, low, high = mean_ci(x)
        clean_mean, clean_low, clean_high = mean_ci(x[~mask])
        half_width = (high - low) / 2
        rows[column] = {
            "n": len(x),
            "atípicos": int(mask.sum()),
            "% atípicos": 100 * mask.mean(),
            "media": mean,
            "media sin atípicos": clean_mean,
            "IC sin atípicos inf.": clean_low,
            "IC sin atípicos sup.": clean_high,
            "media recortada 5 %": stats.trim_mean(x, TRIM_MEAN),
            "mediana": x.median(),
            "cambio sin atípicos (% de la media)": 100 * (clean_mean - mean) / mean,
            "cambio sin atípicos (% de la semiamplitud)": 100 * abs(clean_mean - mean) / half_width,
        }
    return pd.DataFrame(rows).T


def _cohen_d(a: np.ndarray, b: np.ndarray) -> float:
    pooled = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return (a.mean() - b.mean()) / pooled


def pressure_test_variants(df: pd.DataFrame, value: str = "sysBP", group: str = config.TARGET_COLUMN) -> pd.DataFrame:
    """La prueba de la presión sistólica de S1 repetida con cinco variantes.

    Si todas rechazan H₀ con un efecto parecido, la conclusión de S1 es robusta a los
    atípicos y al supuesto de normalidad.
    """
    data = df[[value, group]].dropna()
    a_all = data.loc[data[group] == 1, value].to_numpy(dtype=float)
    b_all = data.loc[data[group] == 0, value].to_numpy(dtype=float)
    keep = ~outlier_mask(data[value]).to_numpy()
    a_clean = data.loc[keep & (data[group] == 1).to_numpy(), value].to_numpy(dtype=float)
    b_clean = data.loc[keep & (data[group] == 0).to_numpy(), value].to_numpy(dtype=float)

    def row(name, a, b, result, difference, effect, effect_name):
        return {
            "variante": name,
            "n con EC": len(a),
            "n sin EC": len(b),
            "diferencia": difference,
            "estadístico": float(result.statistic),
            "p": float(result.pvalue),
            "efecto": effect,
            "medida del efecto": effect_name,
            "rechaza H0": bool(result.pvalue < config.SIGNIFICANCE_LEVEL),
        }

    rows = [
        row("Welch, datos completos (S1)", a_all, b_all, stats.ttest_ind(a_all, b_all, equal_var=False),
            a_all.mean() - b_all.mean(), _cohen_d(a_all, b_all), "d de Cohen"),
        row("Welch, sin atípicos (Tukey)", a_clean, b_clean, stats.ttest_ind(a_clean, b_clean, equal_var=False),
            a_clean.mean() - b_clean.mean(), _cohen_d(a_clean, b_clean), "d de Cohen"),
        row("Yuen, medias recortadas al 20 %", a_all, b_all,
            stats.ttest_ind(a_all, b_all, equal_var=False, trim=TRIM),
            stats.trim_mean(a_all, TRIM) - stats.trim_mean(b_all, TRIM), None, "—"),
        row("Welch, logaritmo de la presión", np.log(a_all), np.log(b_all),
            stats.ttest_ind(np.log(a_all), np.log(b_all), equal_var=False),
            100 * (np.exp(np.log(a_all).mean() - np.log(b_all).mean()) - 1),
            _cohen_d(np.log(a_all), np.log(b_all)), "d de Cohen"),
    ]
    mw = stats.mannwhitneyu(a_all, b_all, alternative="two-sided")
    rows.append(row("Mann-Whitney (S1)", a_all, b_all, mw, float(np.median(a_all) - np.median(b_all)),
                    float(mw.statistic / (len(a_all) * len(b_all))), "probabilidad de superioridad"))
    table = pd.DataFrame(rows).set_index("variante")
    table.attrs["unidades de la diferencia"] = (
        "mmHg, salvo Yuen (diferencia de medias recortadas, mmHg), logaritmo (% de diferencia "
        "entre medias geométricas) y Mann-Whitney (diferencia de medianas, mmHg)"
    )
    return table


def jackknife_mean(values: pd.Series) -> pd.DataFrame:
    """Media dejando fuera una observación cada vez (fórmula cerrada).

    Sin la observación i, la media es (n·x̄ − xᵢ)/(n − 1); su cambio respecto de x̄ es
    (x̄ − xᵢ)/(n − 1).
    """
    x = pd.Series(values).dropna().astype(float)
    n, mean = len(x), x.mean()
    leave_one_out = (n * mean - x) / (n - 1)
    return pd.DataFrame({"valor": x, "media sin la observación": leave_one_out, "cambio": leave_one_out - mean})


def jackknife_cohen_d(df: pd.DataFrame, value: str = "sysBP", group: str = config.TARGET_COLUMN) -> pd.DataFrame:
    """d de Cohen dejando fuera una observación cada vez (vectorizado, sin bucles).

    Se actualizan la suma y la suma de cuadrados del grupo de la observación retirada.
    """
    data = df[[value, group]].dropna()
    groups = {}
    for g in (1, 0):
        x = data.loc[data[group] == g, value].to_numpy(dtype=float)
        groups[g] = {"n": len(x), "sum": x.sum(), "sumsq": (x**2).sum()}

    def moments(n, total, sumsq):
        mean = total / n
        var = (sumsq - total**2 / n) / (n - 1)
        return mean, var

    def d_from(stats_a, stats_b):
        mean_a, var_a = moments(*stats_a)
        mean_b, var_b = moments(*stats_b)
        n_a, n_b = stats_a[0], stats_b[0]
        pooled = np.sqrt(((n_a - 1) * var_a + (n_b - 1) * var_b) / (n_a + n_b - 2))
        return (mean_a - mean_b) / pooled

    full = {g: (v["n"], v["sum"], v["sumsq"]) for g, v in groups.items()}
    d_full = d_from(full[1], full[0])
    x = data[value].to_numpy(dtype=float)
    in_cases = (data[group] == 1).to_numpy()
    reduced = {g: (full[g][0] - 1, full[g][1] - x, full[g][2] - x**2) for g in (1, 0)}
    d_loo = np.where(
        in_cases,
        d_from(reduced[1], full[0]),
        d_from(full[1], reduced[0]),
    )
    result = pd.DataFrame(
        {"valor": x, "grupo": np.where(in_cases, "con EC", "sin EC"), "d sin la observación": d_loo},
        index=data.index,
    )
    result["cambio"] = result["d sin la observación"] - d_full
    result.attrs["d"] = d_full
    return result


def jackknife_standard_error(leave_one_out: pd.Series) -> float:
    """Error estándar jackknife: √((n − 1)/n · Σ(θ₍ᵢ₎ − θ̄₍.₎)²)."""
    theta = pd.Series(leave_one_out).to_numpy(dtype=float)
    n = len(theta)
    return float(np.sqrt((n - 1) / n * np.sum((theta - theta.mean()) ** 2)))


def influence_summary(df: pd.DataFrame, columns: list[str], top: int = 5) -> pd.DataFrame:
    """Resumen jackknife por parámetro: error estándar y la observación más influyente.

    `máx. cambio (% de la semiamplitud)` compara el mayor cambio que provoca una sola
    persona con la mitad del intervalo de S1.
    """
    rows = {}
    for column in columns:
        jk = jackknife_mean(df[column])
        x = df[column].dropna()
        _, low, high = mean_ci(x)
        largest = jk["cambio"].abs().idxmax()
        rows[f"media de {column}"] = {
            "error estándar jackknife": jackknife_standard_error(jk["media sin la observación"]),
            "error estándar clásico": x.std(ddof=1) / np.sqrt(len(x)),
            "valor más influyente": jk.loc[largest, "valor"],
            "máx. cambio": jk.loc[largest, "cambio"],
            "máx. cambio (% de la semiamplitud)": 100 * abs(jk.loc[largest, "cambio"]) / ((high - low) / 2),
        }
    jk_d = jackknife_cohen_d(df)
    largest = jk_d["cambio"].abs().idxmax()
    rows["d de Cohen de sysBP"] = {
        "error estándar jackknife": jackknife_standard_error(jk_d["d sin la observación"]),
        "error estándar clásico": np.nan,
        "valor más influyente": jk_d.loc[largest, "valor"],
        "máx. cambio": jk_d.loc[largest, "cambio"],
        "máx. cambio (% de la semiamplitud)": np.nan,
    }
    return pd.DataFrame(rows).T


def most_influential(df: pd.DataFrame, top: int = 5) -> pd.DataFrame:
    """Las `top` personas que más mueven la d de Cohen de la presión sistólica."""
    jk = jackknife_cohen_d(df)
    order = jk["cambio"].abs().sort_values(ascending=False).index[:top]
    return jk.loc[order]


def validated_entries(sensitivity: pd.DataFrame, variants: pd.DataFrame, influence: pd.DataFrame,
                      influential: pd.DataFrame) -> dict:
    """Entradas de la sección 5 para `S2/resultados_validados.json`."""
    return {
        "sensibilidad_a_atipicos": {
            column: {
                "atípicos (Tukey)": int(row["atípicos"]),
                "media": row["media"],
                "media sin atípicos": row["media sin atípicos"],
                "mediana": row["mediana"],
                "cambio (% de la semiamplitud del IC de S1)": row["cambio sin atípicos (% de la semiamplitud)"],
            }
            for column, row in sensitivity.iterrows()
        },
        "prueba_presion_sistolica": {
            name: {"diferencia": row["diferencia"], "p": row["p"], "efecto": row["efecto"],
                   "rechaza H0": bool(row["rechaza H0"])}
            for name, row in variants.iterrows()
        },
        "jackknife": influence.to_dict(orient="index"),
        "observaciones_mas_influyentes_d": [
            {"índice": int(i), "presión sistólica": row["valor"], "grupo": row["grupo"], "cambio en d": row["cambio"]}
            for i, row in influential.iterrows()
        ],
    }
