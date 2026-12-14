"""Exporta cifras y tablas al informe en LaTeX.

El notebook escribe las cifras como macros y las tablas como archivos `.tex`
que el informe incluye. Así el texto nunca queda con un número distinto del
que produjo el análisis: si cambian los datos, basta volver a ejecutar y compilar.
"""

from pathlib import Path

import pandas as pd


def latex_number(value, decimals: int = 2) -> str:
    """Número con coma decimal y punto de miles, como se escribe en el informe."""
    if value is None or pd.isna(value):
        return "--"
    text = f"{value:,.{decimals}f}"
    return text.replace(",", " ").replace(".", "{,}").replace(" ", ".")


def latex_percent(value, decimals: int = 1) -> str:
    """Proporción escrita como porcentaje."""
    return latex_number(100 * value, decimals) + r"\,\%"


def latex_p_value(value) -> str:
    """Valor p: tres decimales, o una cota cuando es menor que 0,001."""
    return r"$<$\,0{,}001" if value < 0.001 else latex_number(value, 3)


def write_macros(path, macros: dict) -> Path:
    """Escribe un archivo con una macro por cifra: `\\newcommand{\\nombre}{valor}`.

    Los nombres solo pueden llevar letras, que es lo que admite LaTeX.
    """
    lines = ["% Archivo generado por el notebook de la sumativa: no editar a mano."]
    for name, value in macros.items():
        if not name.isalpha():
            raise ValueError(f"Nombre de macro no válido en LaTeX: {name!r}")
        lines.append(f"\\newcommand{{\\{name}}}{{{value}}}")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_table(path, header: list[str], rows: list[list[str]], alignment: str) -> Path:
    """Escribe un `tabular` con formato `booktabs`; las celdas llegan ya formateadas."""
    if any(len(row) != len(header) for row in rows):
        raise ValueError("Todas las filas deben tener tantas celdas como el encabezado.")
    lines = [
        "% Tabla generada por el notebook de la sumativa: no editar a mano.",
        f"\\begin{{tabular}}{{@{{}}{alignment}@{{}}}}",
        "\\toprule",
        " & ".join(header) + " \\\\",
        "\\midrule",
        *(" & ".join(row) + " \\\\" for row in rows),
        "\\bottomrule",
        "\\end{tabular}",
    ]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
