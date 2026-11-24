"""Reporte inicial de calidad: faltantes, duplicados y valores fuera de rango.

Estas funciones solo describen el estado de los datos. No corrigen nada: cada
decisión de limpieza se toma después y se anota en `docs/decisiones.md`.
"""

import pandas as pd


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Faltantes por columna, de mayor a menor; solo las columnas que tienen."""
    missing = df.isna().sum()
    report = pd.DataFrame(
        {"faltantes": missing, "porcentaje": (missing / len(df) * 100).round(2)}
    )
    return report[report["faltantes"] > 0].sort_values("faltantes", ascending=False)


def quality_summary(df: pd.DataFrame) -> pd.Series:
    """Resumen de una línea por indicador de calidad del conjunto completo."""
    rows_with_missing = int(df.isna().any(axis=1).sum())
    return pd.Series(
        {
            "filas": len(df),
            "columnas": df.shape[1],
            "filas duplicadas": int(df.duplicated().sum()),
            "columnas con faltantes": int(df.isna().any().sum()),
            "filas con algún faltante": rows_with_missing,
            "filas con algún faltante (%)": round(rows_with_missing / len(df) * 100, 2),
            "filas completas": len(df) - rows_with_missing,
        }
    )


def out_of_range_report(df: pd.DataFrame, valid_ranges: dict[str, tuple[float, float]]) -> pd.DataFrame:
    """Cuenta los valores fuera del rango admisible de cada variable.

    `valid_ranges` asocia cada columna con su mínimo y su máximo admisibles.
    Los faltantes no se cuentan como fuera de rango.
    """
    rows = []
    for column, (low, high) in valid_ranges.items():
        values = df[column].dropna()
        rows.append(
            {
                "variable": column,
                "mínimo admisible": low,
                "máximo admisible": high,
                "mínimo observado": values.min(),
                "máximo observado": values.max(),
                "fuera de rango": int(((values < low) | (values > high)).sum()),
            }
        )
    return pd.DataFrame(rows).set_index("variable")


def binary_consistency_report(df: pd.DataFrame, binary_columns: list[str]) -> pd.DataFrame:
    """Verifica que las variables binarias solo tomen los valores 0 y 1."""
    rows = []
    for column in binary_columns:
        values = set(df[column].dropna().unique())
        rows.append(
            {
                "variable": column,
                "valores observados": sorted(values),
                "solo 0 y 1": values <= {0, 1},
            }
        )
    return pd.DataFrame(rows).set_index("variable")
