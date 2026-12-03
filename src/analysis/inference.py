"""Estimación por intervalos y pruebas de hipótesis.

Cada función devuelve un diccionario con el estadístico, el valor p, el tamaño
del efecto y lo necesario para verificar los supuestos, de modo que el notebook
y el informe citen exactamente los mismos números.
"""

import numpy as np
import pandas as pd
from scipy import stats

from analysis import config


def mean_confidence_interval(values, confidence: float = config.CONFIDENCE_LEVEL) -> dict:
    """Intervalo de confianza de la media con la distribución t de Student.

    Con muestras grandes coincide con el intervalo normal; se usa t porque la
    desviación estándar poblacional es desconocida.
    """
    data = pd.Series(values).dropna().astype(float)
    n = len(data)
    mean = data.mean()
    standard_error = data.std(ddof=1) / np.sqrt(n)
    margin = stats.t.ppf(1 - (1 - confidence) / 2, df=n - 1) * standard_error
    return {
        "n": n,
        "estimate": mean,
        "standard_error": standard_error,
        "low": mean - margin,
        "high": mean + margin,
    }


def proportion_confidence_interval(
    successes: int, n: int, confidence: float = config.CONFIDENCE_LEVEL
) -> dict:
    """Intervalo de Wilson para una proporción.

    A diferencia del intervalo de Wald, no sale del rango [0, 1] y mantiene su
    cobertura cuando la proporción es baja o el grupo es pequeño.
    """
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    p = successes / n
    denominator = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denominator
    margin = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominator
    return {"n": n, "estimate": p, "low": center - margin, "high": center + margin}


def assumption_checks(group_a, group_b) -> dict:
    """Supuestos de la comparación de dos medias: normalidad y varianzas iguales.

    Shapiro-Wilk contrasta la normalidad de cada grupo y Levene (centrada en la
    mediana) la igualdad de varianzas.
    """
    a = pd.Series(group_a).dropna().astype(float)
    b = pd.Series(group_b).dropna().astype(float)
    shapiro_a, shapiro_b = stats.shapiro(a), stats.shapiro(b)
    levene = stats.levene(a, b, center="median")
    return {
        "shapiro_w_a": shapiro_a.statistic,
        "shapiro_p_a": shapiro_a.pvalue,
        "shapiro_w_b": shapiro_b.statistic,
        "shapiro_p_b": shapiro_b.pvalue,
        "skew_a": a.skew(),
        "skew_b": b.skew(),
        "levene_statistic": levene.statistic,
        "levene_p": levene.pvalue,
        "variance_ratio": a.var(ddof=1) / b.var(ddof=1),
    }


def welch_t_test(
    group_a,
    group_b,
    alpha: float = config.SIGNIFICANCE_LEVEL,
) -> dict:
    """Prueba t de Welch bilateral para la diferencia de dos medias (a − b).

    No supone varianzas iguales. Incluye el intervalo de confianza de la
    diferencia y la d de Cohen con desviación estándar agrupada.
    """
    a = pd.Series(group_a).dropna().astype(float)
    b = pd.Series(group_b).dropna().astype(float)
    result = stats.ttest_ind(a, b, equal_var=False)
    interval = result.confidence_interval(confidence_level=1 - alpha)
    pooled_sd = np.sqrt(
        ((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2)
    )
    return {
        "n_a": len(a),
        "n_b": len(b),
        "mean_a": a.mean(),
        "mean_b": b.mean(),
        "difference": a.mean() - b.mean(),
        "statistic": result.statistic,
        "degrees_of_freedom": result.df,
        "p_value": result.pvalue,
        "difference_low": interval.low,
        "difference_high": interval.high,
        "cohen_d": (a.mean() - b.mean()) / pooled_sd,
        "reject_null": bool(result.pvalue < alpha),
    }


def mann_whitney_test(group_a, group_b, alpha: float = config.SIGNIFICANCE_LEVEL) -> dict:
    """Prueba U de Mann-Whitney bilateral: alternativa que no supone normalidad.

    `superiority` es la probabilidad de que un valor tomado al azar del grupo a
    supere a uno del grupo b (0,5 indica que no hay diferencia).
    """
    a = pd.Series(group_a).dropna().astype(float)
    b = pd.Series(group_b).dropna().astype(float)
    result = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "statistic": result.statistic,
        "p_value": result.pvalue,
        "superiority": result.statistic / (len(a) * len(b)),
        "reject_null": bool(result.pvalue < alpha),
    }


def chi_square_independence(
    table: pd.DataFrame, alpha: float = config.SIGNIFICANCE_LEVEL
) -> dict:
    """Prueba ji-cuadrado de independencia sobre una tabla de contingencia.

    Se informa sin corrección de continuidad y con la V de Cramér como tamaño
    del efecto. `min_expected` permite verificar el supuesto de frecuencias
    esperadas de al menos 5.
    """
    observed = np.asarray(table, dtype=float)
    statistic, p_value, dof, expected = stats.chi2_contingency(observed, correction=False)
    cramers_v = np.sqrt(statistic / (observed.sum() * (min(observed.shape) - 1)))
    return {
        "n": int(observed.sum()),
        "statistic": statistic,
        "degrees_of_freedom": int(dof),
        "p_value": p_value,
        "min_expected": expected.min(),
        "cramers_v": cramers_v,
        "reject_null": bool(p_value < alpha),
    }


def risk_ratio(table: pd.DataFrame, confidence: float = config.CONFIDENCE_LEVEL) -> dict:
    """Riesgo relativo de una tabla 2×2 (filas: grupo de referencia y expuesto; columnas: 0 y 1).

    El intervalo se calcula en escala logarítmica (método de Katz).
    """
    observed = np.asarray(table, dtype=float)
    (ref_no, ref_yes), (exp_no, exp_yes) = observed
    risk_reference = ref_yes / (ref_yes + ref_no)
    risk_exposed = exp_yes / (exp_yes + exp_no)
    ratio = risk_exposed / risk_reference
    log_se = np.sqrt(
        1 / exp_yes - 1 / (exp_yes + exp_no) + 1 / ref_yes - 1 / (ref_yes + ref_no)
    )
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    return {
        "risk_reference": risk_reference,
        "risk_exposed": risk_exposed,
        "risk_difference": risk_exposed - risk_reference,
        "risk_ratio": ratio,
        "low": float(np.exp(np.log(ratio) - z * log_se)),
        "high": float(np.exp(np.log(ratio) + z * log_se)),
    }
