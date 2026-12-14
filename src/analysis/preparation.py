"""Preparación de los datos para los modelos de la Sumativa 3.

Reúne lo que hay que decidir antes de ajustar un modelo: qué variables entran,
cómo se transforman, cómo se parte la muestra y cómo se estandariza. Cada
decisión viene de las sumativas anteriores:

- La presión sistólica entra en logaritmo: S2 mostró que la lognormal describe
  mejor su distribución y que la diferencia entre grupos se sostiene en esa escala.
- La presión diastólica queda fuera: correlaciona 0,78 con la sistólica (S1,
  validado en S2) y duplicaría la misma información.
- No se excluyen atípicos: en S2 ninguna observación movió las conclusiones.

Las dos estrategias de este módulo (casos completos e imputación simple) son el
punto de partida; la imputación por regresión se desarrolla en la sección 1.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from analysis import config

LOG_PRESSURE = "log_sysBP"
EXCLUDED_BY_COLLINEARITY = ("diaBP",)

# Predictores que pueden entrar a un modelo, en el orden de las tablas.
CANDIDATE_PREDICTORS = [
    "age",
    "male",
    "education",
    "currentSmoker",
    "cigsPerDay",
    "BPMeds",
    "prevalentStroke",
    "prevalentHyp",
    "diabetes",
    "totChol",
    LOG_PRESSURE,
    "BMI",
    "heartRate",
    "glucose",
]

# Nombres para tablas y figuras.
PREDICTOR_LABELS = {
    "const": "Constante",
    "age": "Edad",
    "male": "Sexo masculino",
    "education": "Educación",
    "currentSmoker": "Fuma actualmente",
    "cigsPerDay": "Cigarrillos por día",
    "BPMeds": "Antihipertensivos",
    "prevalentStroke": "ACV previo",
    "prevalentHyp": "Hipertensión",
    "diabetes": "Diabetes",
    "totChol": "Colesterol total",
    LOG_PRESSURE: "Presión sistólica (log)",
    "sysBP": "Presión sistólica",
    "diaBP": "Presión diastólica",
    "BMI": "IMC",
    "heartRate": "Frecuencia cardíaca",
    "glucose": "Glucosa",
}


def complete_cases(df: pd.DataFrame) -> pd.DataFrame:
    """Estrategia de eliminación: conserva solo las filas sin ningún faltante."""
    return df.dropna().reset_index(drop=True)


def simple_imputation(df: pd.DataFrame) -> pd.DataFrame:
    """Imputación simple: mediana en las variables numéricas y moda en las categóricas."""
    imputed = df.copy()
    for column in imputed.columns[imputed.isna().any()]:
        if column in config.NUMERIC_COLUMNS:
            fill_value = imputed[column].median()
        else:
            fill_value = imputed[column].mode().iloc[0]
        imputed[column] = imputed[column].fillna(fill_value)
    return imputed


def add_model_features(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega las variables derivadas que usan los modelos (logaritmo de la presión sistólica)."""
    featured = df.copy()
    featured[LOG_PRESSURE] = np.log(featured["sysBP"])
    return featured


@dataclass(frozen=True)
class ModelData:
    """Muestra de entrenamiento y de prueba, en escala original y estandarizada.

    La media y la desviación con que se estandariza se calculan solo con el
    entrenamiento, para que la prueba no intervenga en el ajuste.
    """

    train: pd.DataFrame
    test: pd.DataFrame
    train_scaled: pd.DataFrame
    test_scaled: pd.DataFrame
    means: pd.Series
    sds: pd.Series
    target: str

    @property
    def y_train(self) -> pd.Series:
        return self.train[self.target]

    @property
    def y_test(self) -> pd.Series:
        return self.test[self.target]


def prepare_model_data(
    df: pd.DataFrame,
    predictors=None,
    target: str = config.TARGET_COLUMN,
    test_size: float = config.TEST_SIZE,
    seed: int = config.RANDOM_SEED,
) -> ModelData:
    """Parte la muestra 70/30 de forma estratificada y estandariza los predictores.

    `df` no puede traer faltantes en los predictores: la imputación va antes.
    Al estandarizar, cada coeficiente se lee como el cambio por una desviación
    estándar y los *odds ratios* quedan comparables entre variables.
    """
    predictors = list(predictors) if predictors is not None else list(CANDIDATE_PREDICTORS)
    featured = add_model_features(df)
    missing = featured[predictors + [target]].isna().sum()
    if missing.any():
        raise ValueError(f"Hay faltantes sin tratar en: {', '.join(missing[missing > 0].index)}")

    train, test = train_test_split(featured, test_size=test_size, random_state=seed, stratify=featured[target])
    train, test = train.sort_index(), test.sort_index()
    means, sds = train[predictors].mean(), train[predictors].std(ddof=1)

    def scale(part: pd.DataFrame) -> pd.DataFrame:
        scaled = (part[predictors] - means) / sds
        scaled[target] = part[target]
        return scaled

    return ModelData(train=train, test=test, train_scaled=scale(train), test_scaled=scale(test), means=means, sds=sds, target=target)


def partition_summary(data: ModelData) -> pd.DataFrame:
    """Tamaño y proporción de casos de cada parte, para comprobar la estratificación."""
    rows = {
        name: {"n": len(part), "casos": int(part[data.target].sum()), "proporción de casos": part[data.target].mean()}
        for name, part in (("Entrenamiento", data.train), ("Prueba", data.test))
    }
    summary = pd.DataFrame(rows).T
    summary[["n", "casos"]] = summary[["n", "casos"]].astype(int)
    return summary
