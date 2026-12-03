"""Figuras del análisis descriptivo e inferencial.

Cada función recibe los datos y devuelve la figura; el notebook decide dónde
guardarla. Un único estilo para que todas las figuras del informe se lean igual.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from analysis import config
from analysis.data import VARIABLE_DICTIONARY
from analysis.descriptive import rate_by_group

PRIMARY = "#1f5a7a"  # serie principal
ACCENT = "#b5483a"  # clase positiva (con enfermedad coronaria)
REFERENCE = "#c98a1b"  # líneas de referencia
MUTED = "#8a8f98"

SHORT_LABELS = {
    "age": "Edad (años)",
    "cigsPerDay": "Cigarrillos por día",
    "totChol": "Colesterol total (mg/dL)",
    "sysBP": "Presión sistólica (mmHg)",
    "diaBP": "Presión diastólica (mmHg)",
    "BMI": "IMC (kg/m²)",
    "heartRate": "Frecuencia cardíaca (lpm)",
    "glucose": "Glucosa (mg/dL)",
}


def apply_style() -> None:
    """Estilo común de las figuras."""
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "savefig.dpi": 200,
            "savefig.bbox": "tight",
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": "#e3e6ea",
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
        }
    )


def plot_target_and_missing(df: pd.DataFrame):
    """(a) Distribución de la variable objetivo y (b) porcentaje de faltantes por variable."""
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6))
    counts = df[config.TARGET_COLUMN].value_counts().sort_index()
    labels = ["Sin enfermedad coronaria (0)", "Con enfermedad coronaria (1)"]
    axes[0].barh(labels, counts.values, color=[PRIMARY, ACCENT], height=0.5)
    axes[0].invert_yaxis()
    for position, value in enumerate(counts.values):
        axes[0].text(value + 40, position, f"{value} ({value / len(df) * 100:.1f} %)", va="center")
    axes[0].set_xlim(0, counts.max() * 1.28)
    axes[0].set_xlabel("Participantes")
    axes[0].set_title("(a) Variable objetivo")
    axes[0].grid(axis="y", visible=False)

    missing = (df.isna().mean() * 100).sort_values()
    missing = missing[missing > 0]
    axes[1].hlines(missing.index, 0, missing.values, color=MUTED, lw=2)
    axes[1].scatter(missing.values, missing.index, color=REFERENCE, s=60, zorder=3)
    for name, value in missing.items():
        axes[1].text(value + 0.25, name, f"{value:.1f} %", va="center")
    axes[1].set_xlim(0, missing.max() * 1.2)
    axes[1].set_xlabel("Faltantes (%)")
    axes[1].set_title("(b) Datos faltantes por variable")
    axes[1].grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def plot_distributions(df: pd.DataFrame, columns: list[str]):
    """Histograma de cada variable con su media y su mediana."""
    fig, axes = plt.subplots(1, len(columns), figsize=(3.3 * len(columns), 3.3))
    for ax, column in zip(np.atleast_1d(axes), columns):
        values = df[column].dropna()
        ax.hist(values, bins=35, color=PRIMARY, alpha=0.35, edgecolor=PRIMARY, linewidth=0.6)
        ax.axvline(values.mean(), color=ACCENT, lw=1.6, label=f"media {values.mean():.1f}")
        ax.axvline(
            values.median(), color=REFERENCE, lw=1.6, ls="--", label=f"mediana {values.median():.1f}"
        )
        ax.set_title(SHORT_LABELS.get(column, column))
        ax.legend(frameon=False, fontsize=8)
    np.atleast_1d(axes)[0].set_ylabel("Participantes")
    fig.tight_layout()
    return fig


def plot_correlation_matrix(df: pd.DataFrame, columns: list[str], method: str = "spearman"):
    """Matriz de correlaciones (triángulo inferior) entre variables numéricas."""
    correlation = df[columns].corr(method=method)
    size = len(correlation)
    mask = np.triu(np.ones((size, size), dtype=bool), k=1)
    colormap = LinearSegmentedColormap.from_list("divergent", [ACCENT, "#f4f1ec", PRIMARY])
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    ax.grid(False)
    mesh = ax.pcolormesh(
        np.ma.masked_array(correlation.values, mask),
        cmap=colormap,
        vmin=-1,
        vmax=1,
        edgecolors="white",
        linewidth=1.5,
    )
    ax.invert_yaxis()
    for row in range(size):
        for column in range(row + 1):
            value = correlation.values[row, column]
            ax.text(
                column + 0.5,
                row + 0.5,
                f"{value:.2f}",
                ha="center",
                va="center",
                fontsize=8,
                color="white" if abs(value) > 0.5 else "#333333",
            )
    ax.set_xticks(np.arange(size) + 0.5, correlation.columns, rotation=45, ha="right")
    ax.set_yticks(np.arange(size) + 0.5, correlation.index)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    name = "Spearman" if method == "spearman" else "Pearson"
    fig.colorbar(mesh, ax=ax, shrink=0.8, label=f"Correlación de {name}")
    fig.tight_layout()
    return fig


def plot_groups_comparison(df: pd.DataFrame, column: str):
    """Distribución de una variable numérica según la variable objetivo (cajas)."""
    groups = [
        df.loc[df[config.TARGET_COLUMN] == level, column].dropna() for level in (0, 1)
    ]
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    boxes = ax.boxplot(
        groups,
        vert=False,
        widths=0.55,
        patch_artist=True,
        showmeans=True,
        meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "#222222"},
        flierprops={"marker": "o", "markersize": 3, "alpha": 0.35},
        medianprops={"color": "#222222"},
    )
    for patch, color in zip(boxes["boxes"], (PRIMARY, ACCENT)):
        patch.set_facecolor(color)
        patch.set_alpha(0.55)
    ax.set_yticks([1, 2], [f"Sin EC (n = {len(groups[0])})", f"Con EC (n = {len(groups[1])})"])
    ax.set_xlabel(SHORT_LABELS.get(column, column))
    ax.set_title(f"{VARIABLE_DICTIONARY[column][0].split(',')[0]} según enfermedad coronaria")
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def plot_rate_by_group(df: pd.DataFrame, group: pd.Series | str, xlabel: str):
    """Tasa de enfermedad coronaria por grupo, con intervalo de Wilson y la tasa global."""
    rates = rate_by_group(df, group)
    overall = df[config.TARGET_COLUMN].mean() * 100
    positions = np.arange(len(rates))
    lower = rates["tasa (%)"] - rates["IC inf. (%)"]
    upper = rates["IC sup. (%)"] - rates["tasa (%)"]
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    ax.errorbar(
        positions,
        rates["tasa (%)"],
        yerr=[lower, upper],
        fmt="o",
        color=PRIMARY,
        ecolor=MUTED,
        elinewidth=2,
        capsize=4,
        markersize=8,
    )
    for position, value in zip(positions, rates["tasa (%)"]):
        ax.text(position + 0.08, value, f"{value:.1f} %", va="center")
    ax.axhline(overall, color=REFERENCE, ls="--", lw=1.6, label=f"tasa global {overall:.1f} %")
    ax.set_xticks(positions, [str(label) for label in rates.index])
    ax.set_xlim(-0.5, len(rates) - 0.3)
    ax.set_ylim(0, rates["IC sup. (%)"].max() * 1.15)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Enfermedad coronaria a diez años (%)")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    return fig
