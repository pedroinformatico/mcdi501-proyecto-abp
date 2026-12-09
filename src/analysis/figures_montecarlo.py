"""Figuras de la simulación Monte Carlo (sección 4 del informe de la Sumativa 2).

Mismo criterio que `analysis.figures`: cada función recibe los resultados y
devuelve la figura; el notebook decide dónde guardarla.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

from analysis.figures import ACCENT, MUTED, PRIMARY, REFERENCE
from analysis.montecarlo import running_mean, summarize


def _percent(value: float, decimals: int = 0) -> str:
    """Porcentaje con coma decimal, como en el informe."""
    return f"{100 * value:.{decimals}f} %".replace(".", ",")


PERCENT_AXIS = FuncFormatter(lambda value, _: _percent(value))


def plot_capture_distribution_and_convergence(capture_rate, expected: float, threshold: float):
    """(a) Distribución de la captación entre cohortes y (b) convergencia de su media.

    La banda de (b) es el valor teórico ± 2 errores estándar de Monte Carlo: se
    estrecha con la raíz del número de iteraciones.
    """
    data = pd.Series(capture_rate).dropna().to_numpy(dtype=float)
    summary = summarize(data)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.7))

    axes[0].hist(data, bins=40, color=PRIMARY, alpha=0.85)
    axes[0].axvline(summary["mean"], color=ACCENT, linewidth=1.8, label=f"Media: {_percent(summary['mean'], 1)}")
    for position, edge in enumerate((summary["low"], summary["high"])):
        label = f"Intervalo 95 %: {_percent(summary['low'], 1)} a {_percent(summary['high'], 1)}" if position == 0 else None
        axes[0].axvline(edge, color=REFERENCE, linewidth=1.4, linestyle="--", label=label)
    axes[0].xaxis.set_major_formatter(PERCENT_AXIS)
    axes[0].set(
        title=f"a) Captación con umbral de {threshold:g} mmHg",
        xlabel="Futuros casos que alcanza el programa",
        ylabel="Cohortes simuladas",
    )
    axes[0].margins(y=0.3)
    axes[0].legend(fontsize=8.5, loc="upper left", framealpha=1, edgecolor="none")

    iterations = np.arange(1, len(data) + 1)
    band = 2 * summary["sd"] / np.sqrt(iterations)
    axes[1].fill_between(iterations, expected - band, expected + band, color=MUTED, alpha=0.25,
                         label="Valor teórico ± 2 errores estándar")
    axes[1].axhline(expected, color=REFERENCE, linewidth=1.4, linestyle="--",
                    label=f"Valor teórico: {_percent(expected, 1)}")
    axes[1].plot(iterations, running_mean(data), color=PRIMARY, linewidth=1.5, label="Media acumulada")
    axes[1].set_xscale("log")
    axes[1].set_xlim(10, len(data))
    axes[1].set_ylim(expected - 0.03, expected + 0.03)
    axes[1].yaxis.set_major_formatter(FuncFormatter(lambda value, _: _percent(value, 1)))
    axes[1].set(title="b) Convergencia de la captación media", xlabel="Iteraciones (escala logarítmica)")
    axes[1].legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    return fig


def plot_threshold_scenarios(scenarios: pd.DataFrame, observed: pd.DataFrame | None = None):
    """Captación y carga del programa según el umbral, con el intervalo entre cohortes.

    Si se entrega `observed` (mismos umbrales, columnas `capture_rate` y
    `workload`), se marca lo medido en los datos como contraste del modelo.
    """
    thresholds = scenarios.index.to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    capture = scenarios["captación media"]
    errors = [capture - scenarios["captación inf."], scenarios["captación sup."] - capture]
    ax.errorbar(thresholds, capture, yerr=errors, color=ACCENT, marker="o", capsize=4, linewidth=1.6,
                label="Futuros casos que alcanza (media e intervalo 95 %)")
    ax.plot(thresholds, scenarios["carga media"], color=PRIMARY, marker="s", linewidth=1.6,
            label="Personas que debe atender")
    if observed is not None:
        ax.scatter(thresholds, observed["capture_rate"], color=ACCENT, marker="x", s=55, zorder=3,
                   label="Observado en los datos (×)")
        ax.scatter(thresholds, observed["workload"], color=PRIMARY, marker="x", s=55, zorder=3)
    for threshold, value in zip(thresholds, capture):
        ax.annotate(_percent(value), (threshold, value), textcoords="offset points", xytext=(8, 6), fontsize=8.5)
    ax.yaxis.set_major_formatter(PERCENT_AXIS)
    ax.set_xticks(thresholds)
    ax.set_xlim(thresholds.min() - 4, thresholds.max() + 6)
    ax.set_ylim(0, 1)
    ax.set(xlabel="Umbral de presión sistólica (mmHg)", ylabel="Proporción")
    ax.set_title("Captación y carga del programa según el umbral")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    return fig
