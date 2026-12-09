"""Figura del bootstrap (sección 1 del informe de la Sumativa 2).

Mismo criterio que `analysis.figures`: la función recibe los resultados y devuelve
la figura; el notebook decide dónde guardarla.
"""

import matplotlib.pyplot as plt
import numpy as np

from analysis.figures import ACCENT, MUTED, PRIMARY, REFERENCE

PANELS = [
    ("Proporción con EC a diez años", "a) Proporción con EC", lambda v: f"{100 * v:.1f} %".replace(".", ",")),
    ("Diferencia de presión sistólica (mmHg)", "b) Diferencia de presión (mmHg)", lambda v: f"{v:.1f}".replace(".", ",")),
    ("d de Cohen de la presión sistólica", "c) d de Cohen", lambda v: f"{v:.2f}".replace(".", ",")),
]


def plot_bootstrap_distributions(table, distributions):
    """Distribución bootstrap de tres parámetros con el intervalo clásico, percentil y BCa."""
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 2.9))
    for ax, (label, title, fmt) in zip(axes, PANELS):
        row = table.loc[label]
        data = np.asarray(distributions[label], dtype=float)
        ax.hist(data, bins=45, color=PRIMARY, alpha=0.75)
        ax.axvline(row["estimación S1"], color="black", linewidth=1.2, label="Estimación S1")
        for low, high, color, style, name in (
            (row["clásico inf."], row["clásico sup."], MUTED, "-", "Clásico (S1)"),
            (row["percentil inf."], row["percentil sup."], REFERENCE, "--", "Percentil"),
            (row["BCa inf."], row["BCa sup."], ACCENT, ":", "BCa"),
        ):
            ax.axvline(low, color=color, linestyle=style, linewidth=1.6, label=name)
            ax.axvline(high, color=color, linestyle=style, linewidth=1.6)
        ax.set_title(title)
        ax.set_yticks([])
        ticks = ax.get_xticks()
        ax.set_xticks(ticks)
        ax.set_xticklabels([fmt(t) for t in ticks], fontsize=8.5)
        ax.set_xlim(data.min(), data.max())
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    return fig
