"""Estadística descriptiva: medidas resumen, frecuencias y tasas por grupo.

Las funciones usan los casos disponibles de cada variable: un faltante en una
columna no descarta la fila para las demás. No se imputa nada en esta fase.
"""

import pandas as pd

from analysis import config
from analysis.inference import proportion_confidence_interval


def numeric_summary(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Tendencia central, dispersión y forma de cada variable numérica."""
    data = df[columns]
    q1, q3 = data.quantile(0.25), data.quantile(0.75)
    summary = pd.DataFrame(
        {
            "n": data.count(),
            "media": data.mean(),
            "mediana": data.median(),
            "desv. est.": data.std(ddof=1),
            "RIC": q3 - q1,
            "CV (%)": data.std(ddof=1) / data.mean() * 100,
            "asimetría": data.skew(),
            "mínimo": data.min(),
            "máximo": data.max(),
        }
    )
    summary.index.name = "variable"
    return summary


def frequency_table(values: pd.Series) -> pd.DataFrame:
    """Frecuencias absolutas y relativas de una variable categórica.

    El porcentaje se calcula sobre los casos con dato; los faltantes se
    informan en una fila aparte para que no pasen inadvertidos.
    """
    counts = values.value_counts().sort_index()
    table = pd.DataFrame(
        {"frecuencia": counts, "porcentaje": (counts / counts.sum() * 100).round(2)}
    )
    missing = int(values.isna().sum())
    if missing:
        table.loc["sin dato"] = [missing, float("nan")]
    table["frecuencia"] = table["frecuencia"].astype(int)
    table.index.name = values.name
    return table


def rate_by_group(
    df: pd.DataFrame,
    group: pd.Series | str,
    target: str | None = None,
    confidence: float = config.CONFIDENCE_LEVEL,
) -> pd.DataFrame:
    """Proporción de casos positivos del objetivo en cada grupo, con su intervalo de Wilson."""
    target = target or config.TARGET_COLUMN
    keys = df[group] if isinstance(group, str) else group
    rows = []
    for level, values in df[target].groupby(keys, observed=True):
        interval = proportion_confidence_interval(int(values.sum()), len(values), confidence)
        rows.append(
            {
                "grupo": level,
                "n": len(values),
                "casos": int(values.sum()),
                "tasa (%)": interval["estimate"] * 100,
                "IC inf. (%)": interval["low"] * 100,
                "IC sup. (%)": interval["high"] * 100,
            }
        )
    return pd.DataFrame(rows).set_index("grupo")
