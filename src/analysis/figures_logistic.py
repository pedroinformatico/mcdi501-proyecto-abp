"""Figuras de los modelos logísticos (sección 2 del informe de la Sumativa 3).

Mismo criterio que `analysis.figures`: cada función recibe los resultados y
devuelve la figura; el notebook decide dónde guardarla.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
from sklearn.metrics import roc_curve

from analysis.figures import ACCENT, MUTED, PRIMARY, REFERENCE
from analysis.preparation import PREDICTOR_LABELS

CONFUSION_MAP = LinearSegmentedColormap.from_list("confusion", ["#f4f6f8", PRIMARY])
CLASS_LABELS = ["Sin EC", "Con EC"]


def _decimal(value: float, decimals: int = 3) -> str:
    """Número con coma decimal, como en el informe."""
    return f"{value:.{decimals}f}".replace(".", ",")


def _percent(value: float, decimals: int = 0) -> str:
    return f"{100 * value:.{decimals}f} %".replace(".", ",")


PERCENT_AXIS = FuncFormatter(lambda value, _: _percent(value))


def _plot_confusion(ax, metrics: dict, title: str) -> None:
    matrix = np.array([[metrics["VN"], metrics["FP"]], [metrics["FN"], metrics["VP"]]]).astype(int)
    ax.imshow(matrix, cmap=CONFUSION_MAP, vmin=0, vmax=matrix.max(), aspect="auto")
    for (row, column), value in np.ndenumerate(matrix):
        color = "white" if value / matrix.max() > 0.55 else "#242424"
        ax.text(column, row, f"{value:,}".replace(",", "."), ha="center", va="center", color=color, fontsize=11, fontweight="bold")
    ax.set_xticks([0, 1], CLASS_LABELS)
    ax.set_yticks([0, 1], CLASS_LABELS)
    ax.set(xlabel="Clase predicha", ylabel="Clase real", title=title)
    ax.grid(False)


def plot_roc_and_confusion(y_test, probabilities: dict, final_model: str, train_metrics: dict, test_metrics: dict):
    """(a) Curvas ROC de los modelos en prueba y matrices de confusión del modelo final, (b) entrenamiento y (c) prueba."""
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), gridspec_kw={"width_ratios": [1.25, 1, 1]})
    others = iter((MUTED, REFERENCE))
    for name, probability in probabilities.items():
        color = PRIMARY if name == final_model else next(others)
        false_positive, true_positive, _ = roc_curve(y_test, probability)
        auc = np.trapezoid(true_positive, false_positive)
        width = 2.2 if name == final_model else 1.5
        axes[0].plot(false_positive, true_positive, color=color, linewidth=width, label=f"{name} (AUC = {_decimal(auc)})")
    axes[0].plot([0, 1], [0, 1], color="#242424", linewidth=1, linestyle=":", label="Sin discriminación")
    axes[0].set(title="a) Curvas ROC en la muestra de prueba", xlabel="1 − especificidad", ylabel="Sensibilidad")
    axes[0].legend(frameon=False, fontsize=8.5, loc="lower right")
    _plot_confusion(axes[1], train_metrics, f"b) {final_model}: entrenamiento")
    _plot_confusion(axes[2], test_metrics, f"c) {final_model}: prueba")
    fig.tight_layout()
    return fig


def plot_diagnostics(vif: pd.Series, logit_table: pd.DataFrame, cooks: pd.Series, pressure_label: str = "Presión sistólica (mmHg)"):
    """(a) VIF de los predictores, (b) logit empírico por decil de presión y (c) distancias de Cook."""
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.7))

    ordered = vif.sort_values()
    axes[0].barh([PREDICTOR_LABELS.get(name, name) for name in ordered.index], ordered.values, color=PRIMARY, height=0.55)
    axes[0].axvline(5, color=ACCENT, linewidth=1.4, linestyle="--")
    for position, value in enumerate(ordered.values):
        axes[0].text(value + 0.08, position, _decimal(value, 2), va="center", fontsize=9)
    axes[0].set(title="a) Multicolinealidad", xlabel="VIF (línea: umbral de alerta, 5)", xlim=(0, 5.6))
    axes[0].grid(axis="y", visible=False)

    slope, intercept = np.polyfit(np.log(logit_table["media"]), logit_table["logit"], 1)
    grid = np.linspace(logit_table["media"].min(), logit_table["media"].max(), 100)
    axes[1].plot(grid, intercept + slope * np.log(grid), color=REFERENCE, linewidth=1.6, label="Recta en el logaritmo")
    axes[1].scatter(logit_table["media"], logit_table["logit"], color=PRIMARY, s=38, zorder=3, label="Decil de presión")
    axes[1].set_xscale("log")
    ticks = [100, 120, 140, 160, 180]
    axes[1].set_xticks(ticks, [str(tick) for tick in ticks])
    axes[1].minorticks_off()
    axes[1].set(title="b) Linealidad en el logit", xlabel=f"{pressure_label}, escala logarítmica", ylabel="Logit observado de EC")
    axes[1].legend(frameon=False, fontsize=8.5, loc="upper left")

    limit = 4 / len(cooks)
    axes[2].vlines(np.arange(len(cooks)), 0, cooks.to_numpy(), color=PRIMARY, linewidth=0.6)
    axes[2].axhline(limit, color=ACCENT, linewidth=1.3, linestyle="--", label=f"4/n = {_decimal(limit, 4)}")
    axes[2].set(title="c) Observaciones influyentes", xlabel="Observación (entrenamiento)", ylabel="Distancia de Cook")
    axes[2].legend(frameon=False, fontsize=8.5, loc="upper left")
    fig.tight_layout()
    return fig


def plot_screening_curve(y_test, model_probability, pressure, thresholds=(120, 130, 140, 160), highlight: float = 140, s2_capture: float | None = None):
    """Captación de futuros casos según la fracción de personas priorizada.

    Compara ordenar por el riesgo que estima el modelo con ordenar solo por
    presión sistólica, que es el programa simulado en S2. Los puntos son los
    umbrales de presión de esa simulación, medidos en la muestra de prueba.
    """
    y_true = np.asarray(y_test).astype(int)
    pressure = np.asarray(pressure, dtype=float)
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    share = np.arange(1, len(y_true) + 1) / len(y_true)
    for score, color, label in ((np.asarray(model_probability), PRIMARY, "Modelo final"), (pressure, MUTED, "Solo presión sistólica")):
        order = np.argsort(-score, kind="stable")
        ax.plot(share, np.cumsum(y_true[order]) / y_true.sum(), color=color, linewidth=2, label=label)
    ax.plot([0, 1], [0, 1], color="#242424", linewidth=1, linestyle=":", label="Al azar")
    for threshold in thresholds:
        flagged = pressure >= threshold
        workload, capture = flagged.mean(), y_true[flagged].sum() / y_true.sum()
        ax.scatter(workload, capture, color=ACCENT if threshold == highlight else MUTED, s=42, zorder=4)
        ax.annotate(f"{threshold:g} mmHg", (workload, capture), textcoords="offset points", xytext=(7, -11), fontsize=8.5)
    if s2_capture is not None:
        ax.axhline(s2_capture, color=REFERENCE, linewidth=1.2, linestyle="--", label=f"Captación simulada en S2 ({_percent(s2_capture, 1)})")
    ax.xaxis.set_major_formatter(PERCENT_AXIS)
    ax.yaxis.set_major_formatter(PERCENT_AXIS)
    ax.set(
        title="Captación de futuros casos según la carga de atención (prueba)",
        xlabel="Personas priorizadas",
        ylabel="Futuros casos alcanzados",
        xlim=(0, 1),
        ylim=(0, 1.01),
    )
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    fig.tight_layout()
    return fig


def plot_bootstrap_odds_ratios(odds: pd.DataFrame, labels: dict):
    """*Odds ratios* del modelo final con su intervalo de Wald y su intervalo *bootstrap* (sección 2.3).

    Escala logarítmica en el eje x, para que aumentos y disminuciones del riesgo
    se lean con la misma distancia al 1.
    """
    ordered = odds.sort_values("OR")
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    positions = np.arange(len(ordered))
    for offset, (low, high, color, name) in zip(
        (0.13, -0.13),
        (("Wald inf.", "Wald sup.", MUTED, "Wald (tradicional)"),
         ("bootstrap inf.", "bootstrap sup.", PRIMARY, "Bootstrap percentil")),
    ):
        ax.hlines(positions + offset, ordered[low], ordered[high], color=color, linewidth=2.6, label=name)
        ax.plot(ordered["OR"], positions + offset, "o", color=color, markersize=4.5)
    ax.axvline(1, color=REFERENCE, linestyle="--", linewidth=1)
    ax.set_xscale("log")
    ticks = [1, 1.25, 1.5, 2, 2.5]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g}".replace(".", ",") for t in ticks])
    ax.minorticks_off()
    ax.set_yticks(positions)
    ax.set_yticklabels([labels.get(name, name) for name in ordered.index])
    ax.set_xlabel("Odds ratio (escala logarítmica)")
    ax.legend(loc="lower right", fontsize=8.5, frameon=False)
    fig.tight_layout()
    return fig
