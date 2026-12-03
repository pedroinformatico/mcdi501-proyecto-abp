"""Análisis exploratorio y figuras de la sección 2 del informe grupal."""

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

from analysis.config import PROJECT_ROOT, RAW_DATA_DIR

DATOS = RAW_DATA_DIR / "framingham.csv"
CARPETA = PROJECT_ROOT / "S1" / "informe"  # las figuras quedan en S1/informe/figuras, donde las lee el informe
OBJETIVO = "TenYearCHD"
NUM = ["age", "cigsPerDay", "totChol", "sysBP", "diaBP", "BMI", "heartRate", "glucose"]
CAT = ["male", "education", "currentSmoker", "BPMeds", "prevalentStroke", "prevalentHyp", "diabetes", OBJETIVO]
GRUPOS = ["Sin evento", "Con evento"]


def analizar(ruta_csv=DATOS):
    """Calcula tablas y figuras a partir del CSV."""
    df = pd.read_csv(ruta_csv)
    num = df[NUM].describe().T
    num["faltantes"] = df[NUM].isna().sum()
    num["IQR"] = num["75%"] - num["25%"]
    num["asimetría"] = df[NUM].skew()
    categorias = df[CAT].astype(object).fillna("Faltante")
    frecuencias, cruces = [], []
    for col in CAT:
        conteos = categorias[col].value_counts().rename("n").rename_axis("categoría").reset_index()
        frecuencias.append(conteos.assign(variable=col, porcentaje=100 * conteos["n"] / len(df)))
        if col != OBJETIVO:
            cruce = pd.crosstab(categorias[col], df[OBJETIVO]).reindex(columns=[0, 1], fill_value=0)
            cruce.columns = GRUPOS
            cruce["n"] = cruce[GRUPOS].sum(axis=1)
            cruce["% con evento"] = 100 * cruce["Con evento"] / cruce["n"]
            cruces.append(cruce.rename_axis("categoría").reset_index().assign(variable=col))
    tasas = pd.concat(cruces, ignore_index=True)
    resumen = df.groupby(OBJETIVO)[NUM].agg(["count", "median", "mean", "std"]).T
    pares = df[NUM + [OBJETIVO]]
    matriz = pares.corr()
    correlacion = matriz[OBJETIVO].drop(OBJETIVO).rename("r").to_frame()
    correlacion["n"] = pares.loc[pares[OBJETIVO].notna(), NUM].count()
    tablas = {
        "Descriptiva numérica": num,
        "Frecuencias categóricas": pd.concat(frecuencias, ignore_index=True),
        "Medidas numéricas por evento (0 = sin evento, 1 = con evento)": resumen,
        "Frecuencias y porcentaje de evento por categoría": tasas,
        "Correlación punto-biserial con TenYearCHD": correlacion,
    }

    plt.style.use("seaborn-v0_8-whitegrid")
    figuras = []
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.5), layout="constrained")
    fig.suptitle("Desenlace coronario y datos faltantes")
    counts = df[OBJETIVO].value_counts().reindex([0, 1])
    b = axes[0].bar(["Sin evento", "Con evento"], counts, color=["#2878A0", "#AA452B"])
    axes[0].bar_label(b)
    axes[0].set(title="a) Desenlace a diez años", ylabel="Personas")
    axes[0].margins(y=.18)
    missing = df.isna().mean().mul(100)
    missing = missing[missing.gt(0)].sort_values()
    axes[1].barh(missing.index, missing, color="#2878A0")
    axes[1].set(title="b) Datos faltantes", xlabel="% de registros")
    tasa_evento = f"{100 * counts[1] / counts.sum():.1f}".replace(".", ",")
    faltantes_glucosa = f"{missing['glucose']:.2f}".replace(".", ",")
    figuras.append(("01_desenlace_y_faltantes", fig,
                    f"La clase con evento representa el {tasa_evento} % de la muestra y la glucosa concentra la mayor proporción de faltantes ({faltantes_glucosa} %)."))

    fig, axes = plt.subplots(1, 3, figsize=(10, 3.3), layout="constrained")
    fig.suptitle("Distribución del colesterol, la presión sistólica y el IMC")
    for ax, col, label in zip(axes, ["totChol", "sysBP", "BMI"], ["Colesterol (mg/dL)", "Presión sistólica (mmHg)", "IMC (kg/m²)"]):
        ax.hist(df[col].dropna(), bins="fd", color="#2878A0")
        ax.axvline(df[col].median(), linestyle="--", color="#AA452B")
        ax.set(xlabel=label, ylabel="Personas")
    figuras.append(("02_distribuciones", fig,
                    "Colesterol total, presión sistólica e IMC presentan asimetría positiva y sus medias superan las medianas."))

    fig, ax = plt.subplots(figsize=(8.1, 6.8), layout="constrained")
    valores = matriz.to_numpy()
    mascara = np.triu(np.ones(valores.shape, dtype=bool), k=1)
    colores = LinearSegmentedColormap.from_list("correlacion", ["#A65240", "#F1EADD", "#236575"])
    imagen = ax.imshow(np.ma.masked_where(mascara, valores), cmap=colores, vmin=-1, vmax=1)
    etiquetas = ["Edad", "Cigarrillos/día", "Colesterol", "Presión sistólica", "Presión diastólica",
                 "IMC", "Frecuencia cardíaca", "Glucosa", OBJETIVO]
    posiciones = range(len(etiquetas))
    ax.set_xticks(posiciones, etiquetas, rotation=45, ha="right")
    ax.set_yticks(posiciones, etiquetas)
    for i in posiciones:
        for j in range(i + 1):
            valor = valores[i, j]
            ax.text(j, i, f"{valor:.2f}".replace(".", ","), ha="center", va="center",
                    fontsize=9, color="white" if abs(valor) >= 0.65 else "#242424")
    ax.set_title("Correlaciones entre variables numéricas y TenYearCHD", pad=12)
    ax.grid(False)
    for borde in ax.spines.values():
        borde.set_visible(False)
    fig.colorbar(imagen, ax=ax, shrink=0.84, label="Correlación de Pearson")
    figuras.append(("03_correlaciones", fig,
                    "Las dos presiones se correlacionan entre sí y la edad muestra la mayor correlación con el desenlace entre las variables numéricas."))

    tramos = pd.cut(df.age, [0, 40, 50, 60, float("inf")], right=False, labels=["<40", "40–49", "50–59", "60+"])
    edad = df.groupby(tramos, observed=True)[OBJETIVO].agg(["mean", "count"])
    tabaco = df.groupby("currentSmoker")[OBJETIVO].agg(["mean", "count"])
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5), sharey=True, layout="constrained")
    fig.suptitle("Proporción de eventos coronarios por edad y tabaquismo")
    for ax, title, data, labels in zip(axes, ["Tramo de edad", "Tabaquismo actual"],
                                       [edad, tabaco], [edad.index, ["No", "Sí"]]):
        bars = ax.bar([f"{label}\n(n={n})" for label, n in zip(labels, data["count"])],
                      100 * data["mean"], color="#2878A0")
        ax.bar_label(bars, labels=[f"{100 * x:.1f} %".replace(".", ",") for x in data["mean"]])
        ax.set(title=title)
    axes[0].set_ylabel("Personas con evento (%)")
    axes[0].margins(y=.2)
    figuras.append(("04_eventos_por_edad_y_tabaquismo", fig,
                    "La proporción de eventos aumenta por tramo de edad y es similar entre las categorías de tabaquismo actual."))
    tablas["Proporción de eventos por tramo de edad"] = edad.assign(porcentaje=100 * edad["mean"])[["count", "porcentaje"]]
    tablas["Proporción de eventos según tabaquismo"] = tabaco.assign(porcentaje=100 * tabaco["mean"])[["count", "porcentaje"]]
    return tablas, figuras


def guardar_figuras(figuras, carpeta=CARPETA):
    """Guarda los PNG y sus frases de lectura."""
    destino = carpeta / "figuras"
    destino.mkdir(parents=True, exist_ok=True)
    pies = ["# Figuras para el informe", ""]
    for numero, (nombre, figura, lectura) in enumerate(figuras, 1):
        figura.savefig(destino / f"{nombre}.png", dpi=200)
        pies.extend([f"![Figura {numero}](figuras/{nombre}.png)", "", f"**Figura {numero}.** {lectura}", ""])
    (carpeta / "lectura_figuras.md").write_text("\n".join(pies), encoding="utf-8")
