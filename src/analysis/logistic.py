"""Regresión logística de la Sumativa 3: selección, diagnóstico y desempeño.

Se usan dos ajustes del mismo modelo, cada uno para lo que sirve:

- `statsmodels` (máxima verosimilitud, sin ponderar) para los coeficientes, sus
  intervalos de Wald, los *odds ratios* y los criterios AIC y BIC.
- `scikit-learn` con las clases ponderadas para clasificar: solo el 15 % de la
  muestra desarrolla la enfermedad y, sin ponderar, el modelo casi nunca
  predice un caso con el umbral de 0,5.

Todas las funciones reciben los datos ya estandarizados (`analysis.preparation`).
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score
from statsmodels.stats.outliers_influence import variance_inflation_factor

from analysis import config

CRITERIA = ("aic", "bic")


def _design(frame: pd.DataFrame, predictors) -> pd.DataFrame:
    """Matriz de diseño con constante."""
    return sm.add_constant(frame[list(predictors)], has_constant="add")


def fit_logit(scaled: pd.DataFrame, predictors, target: str = config.TARGET_COLUMN):
    """Ajusta la regresión logística por máxima verosimilitud y devuelve el resultado de statsmodels."""
    return sm.Logit(scaled[target], _design(scaled, predictors)).fit(disp=0, maxiter=200)


def forward_selection(scaled: pd.DataFrame, candidates, target: str = config.TARGET_COLUMN, criterion: str = "aic"):
    """Selección *stepwise* hacia adelante según AIC o BIC.

    Parte del modelo sin predictores y en cada paso agrega la variable que más
    baja el criterio; se detiene cuando ninguna lo mejora. Devuelve las
    variables elegidas, en orden de entrada, y la trayectoria del criterio.
    """
    if criterion not in CRITERIA:
        raise ValueError(f"Criterio no admitido: {criterion!r}. Use 'aic' o 'bic'.")
    remaining, selected = list(candidates), []
    null_model = sm.Logit(scaled[target], np.ones(len(scaled))).fit(disp=0)
    current = getattr(null_model, criterion)
    path = [{"paso": 0, "variable": "(solo constante)", "AIC": null_model.aic, "BIC": null_model.bic}]
    while remaining:
        trials = {column: fit_logit(scaled, selected + [column], target) for column in remaining}
        best = min(trials, key=lambda column: getattr(trials[column], criterion))
        if getattr(trials[best], criterion) >= current:
            break
        current = getattr(trials[best], criterion)
        selected.append(best)
        remaining.remove(best)
        path.append({"paso": len(selected), "variable": best, "AIC": trials[best].aic, "BIC": trials[best].bic})
    return selected, pd.DataFrame(path).set_index("paso")


def coefficient_table(result, level: float = config.CONFIDENCE_LEVEL) -> pd.DataFrame:
    """Coeficientes con su intervalo de Wald y los *odds ratios* correspondientes.

    Con predictores estandarizados, el *odds ratio* es el factor por el que se
    multiplica la chance de enfermar al subir la variable una desviación estándar.
    """
    interval = result.conf_int(alpha=1 - level)
    table = pd.DataFrame(
        {
            "coeficiente": result.params,
            "error estándar": result.bse,
            "z": result.tvalues,
            "p": result.pvalues,
            "IC inf.": interval[0],
            "IC sup.": interval[1],
        }
    )
    table["OR"] = np.exp(table["coeficiente"])
    table["OR inf."] = np.exp(table["IC inf."])
    table["OR sup."] = np.exp(table["IC sup."])
    return table.rename_axis("variable")


def natural_odds_ratios(result, sds: pd.Series, units: dict, level: float = config.CONFIDENCE_LEVEL) -> pd.DataFrame:
    """*Odds ratios* en unidades que se pueden leer, a partir del modelo estandarizado.

    `units` indica el cambio que interesa en cada variable, en su escala
    original (por ejemplo, 10 años de edad). Como el modelo se ajustó con
    variables estandarizadas, el coeficiente se divide por la desviación estándar
    del entrenamiento antes de multiplicarlo por ese cambio.
    """
    interval = result.conf_int(alpha=1 - level)
    rows = {}
    for variable, unit in units.items():
        if variable not in result.params.index:
            continue
        factor = unit / sds[variable]
        rows[variable] = {
            "cambio": unit,
            "OR": np.exp(result.params[variable] * factor),
            "OR inf.": np.exp(interval.loc[variable, 0] * factor),
            "OR sup.": np.exp(interval.loc[variable, 1] * factor),
        }
    return pd.DataFrame(rows).T.rename_axis("variable")


def model_comparison(results: dict) -> pd.DataFrame:
    """Ajuste de cada modelo: número de predictores, verosimilitud, AIC, BIC y pseudo R² de McFadden."""
    rows = {
        name: {
            "predictores": int(result.df_model),
            "log-verosimilitud": result.llf,
            "AIC": result.aic,
            "BIC": result.bic,
            "pseudo R²": result.prsquared,
        }
        for name, result in results.items()
    }
    table = pd.DataFrame(rows).T.rename_axis("modelo")
    table["predictores"] = table["predictores"].astype(int)
    return table


def likelihood_ratio_test(reduced, full) -> dict:
    """Prueba de razón de verosimilitud entre dos modelos anidados (H0: el reducido basta)."""
    statistic = 2 * (full.llf - reduced.llf)
    degrees = int(full.df_model - reduced.df_model)
    if degrees <= 0:
        raise ValueError("El modelo completo debe tener más predictores que el reducido.")
    return {"statistic": statistic, "degrees_of_freedom": degrees, "p_value": float(stats.chi2.sf(statistic, degrees))}


def vif_table(frame: pd.DataFrame, predictors) -> pd.Series:
    """Factor de inflación de la varianza de cada predictor (con constante en el modelo auxiliar)."""
    design = _design(frame, predictors).to_numpy(dtype=float)
    values = {column: variance_inflation_factor(design, position + 1) for position, column in enumerate(predictors)}
    return pd.Series(values, name="VIF").rename_axis("variable")


def box_tidwell(frame: pd.DataFrame, column: str, covariates=(), target: str = config.TARGET_COLUMN) -> dict:
    """Prueba de Box-Tidwell de linealidad en el logit para una variable positiva.

    Agrega el término x·ln(x) al modelo: si su coeficiente es significativo, la
    relación entre x y el logit no es lineal en esa escala.
    """
    if (frame[column] <= 0).any():
        raise ValueError(f"Box-Tidwell requiere valores positivos en {column}.")
    design = sm.add_constant(frame[[column, *covariates]].astype(float))
    design["x·ln(x)"] = frame[column] * np.log(frame[column])
    result = sm.Logit(frame[target], design).fit(disp=0, maxiter=200)
    return {"coefficient": float(result.params["x·ln(x)"]), "p_value": float(result.pvalues["x·ln(x)"])}


def logit_by_quantile(frame: pd.DataFrame, column: str, target: str = config.TARGET_COLUMN, groups: int = 10) -> pd.DataFrame:
    """Logit empírico por decil de una variable, para ver la linealidad en un gráfico."""
    bins = pd.qcut(frame[column], groups, duplicates="drop")
    grouped = frame.groupby(bins, observed=True).agg(media=(column, "mean"), n=(target, "size"), casos=(target, "sum"))
    # Corrección de 0,5 para que un grupo sin casos no dé logit infinito.
    grouped["logit"] = np.log((grouped["casos"] + 0.5) / (grouped["n"] - grouped["casos"] + 0.5))
    return grouped.reset_index(drop=True)


def influence_summary(scaled: pd.DataFrame, predictors, target: str = config.TARGET_COLUMN, top: int = 10) -> dict:
    """Residuos y observaciones influyentes del modelo.

    Además de la distancia de Cook, vuelve a ajustar el modelo sin las `top`
    observaciones más influyentes y mide cuánto se mueve cada coeficiente, en
    errores estándar: es la misma lógica del jackknife de S2.
    """
    design = _design(scaled, predictors)
    glm = sm.GLM(scaled[target], design, family=sm.families.Binomial()).fit()
    influence = glm.get_influence()
    cooks = pd.Series(influence.cooks_distance[0], index=scaled.index, name="distancia de Cook")
    pearson = pd.Series(glm.resid_pearson, index=scaled.index, name="residuo de Pearson")
    deviance = pd.Series(glm.resid_deviance, index=scaled.index, name="residuo de devianza")
    most_influential = cooks.nlargest(top).index
    refit = fit_logit(scaled.drop(index=most_influential), predictors, target)
    shift = ((refit.params - glm.params) / glm.bse).rename("cambio (errores estándar)")
    return {
        "n": len(scaled),
        "cooks": cooks,
        "pearson": pearson,
        "deviance": deviance,
        "max_cook": float(cooks.max()),
        "cook_above_4_over_n": int((cooks > 4 / len(scaled)).sum()),
        "pearson_above_3": int((pearson.abs() > 3).sum()),
        "max_leverage": float(influence.hat_matrix_diag.max()),
        "removed": top,
        "coefficient_shift": shift,
        "max_coefficient_shift": float(shift.abs().max()),
    }


def fit_classifier(scaled: pd.DataFrame, predictors, target: str = config.TARGET_COLUMN, class_weight="balanced"):
    """Regresión logística sin regularización para clasificar.

    Con `class_weight="balanced"` cada caso pesa n / (2 · casos), cerca de 3,3
    en estos datos, y el umbral de 0,5 queda centrado en la prevalencia.
    """
    classifier = LogisticRegression(alpha=0, max_iter=2000, class_weight=class_weight)
    return classifier.fit(scaled[list(predictors)], scaled[target])


def predicted_probability(classifier, scaled: pd.DataFrame, predictors) -> np.ndarray:
    """Probabilidad estimada de la clase positiva."""
    return classifier.predict_proba(scaled[list(predictors)])[:, 1]


def classification_metrics(y_true, probability, threshold: float = 0.5) -> dict:
    """Matriz de confusión y métricas de un clasificador para un umbral dado."""
    y_true = np.asarray(y_true).astype(int)
    probability = np.asarray(probability, dtype=float)
    predicted = (probability >= threshold).astype(int)
    tp = int(((predicted == 1) & (y_true == 1)).sum())
    fp = int(((predicted == 1) & (y_true == 0)).sum())
    fn = int(((predicted == 0) & (y_true == 1)).sum())
    tn = int(((predicted == 0) & (y_true == 0)).sum())
    precision = tp / (tp + fp) if tp + fp else float("nan")
    recall = tp / (tp + fn) if tp + fn else float("nan")
    f1 = 2 * precision * recall / (precision + recall) if tp else 0.0
    return {
        "VN": tn,
        "FP": fp,
        "FN": fn,
        "VP": tp,
        "exactitud": (tp + tn) / len(y_true),
        "precisión": precision,
        "sensibilidad": recall,
        "especificidad": tn / (tn + fp) if tn + fp else float("nan"),
        "F1": f1,
        "AUC": float(roc_auc_score(y_true, probability)),
    }


def performance_table(data, models: dict, threshold: float = 0.5, class_weight="balanced") -> pd.DataFrame:
    """Métricas de cada modelo en entrenamiento y en prueba.

    `models` asocia el nombre de cada modelo con su lista de predictores.
    """
    rows = {}
    for name, predictors in models.items():
        classifier = fit_classifier(data.train_scaled, predictors, data.target, class_weight)
        for label, scaled in (("Entrenamiento", data.train_scaled), ("Prueba", data.test_scaled)):
            probability = predicted_probability(classifier, scaled, predictors)
            rows[(name, label)] = classification_metrics(scaled[data.target], probability, threshold)
    table = pd.DataFrame(rows).T.rename_axis(["modelo", "muestra"])
    counts = ["VN", "FP", "FN", "VP"]
    table[counts] = table[counts].astype(int)
    return table


def cross_validated_auc(scaled: pd.DataFrame, predictors, target: str = config.TARGET_COLUMN, folds: int = 5,
                        seed: int = config.RANDOM_SEED, class_weight="balanced") -> dict:
    """AUC por validación cruzada estratificada dentro del entrenamiento."""
    splitter = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)
    classifier = LogisticRegression(alpha=0, max_iter=2000, class_weight=class_weight)
    scores = cross_val_score(classifier, scaled[list(predictors)], scaled[target], cv=splitter, scoring="roc_auc")
    return {"mean": float(scores.mean()), "sd": float(scores.std(ddof=1)), "folds": folds}


def rule_screening(y_true, flagged) -> dict:
    """Captación, carga y valor predictivo de una regla que prioriza a las personas marcadas.

    Son los mismos indicadores de la simulación Monte Carlo de S2.
    """
    y_true = np.asarray(y_true).astype(int)
    flagged = np.asarray(flagged).astype(bool)
    return {
        "capture_rate": float(y_true[flagged].sum() / y_true.sum()),
        "workload": float(flagged.mean()),
        "ppv": float(y_true[flagged].mean()) if flagged.any() else float("nan"),
    }


def screening_at_workload(y_true, probability, workload: float) -> dict:
    """Indicadores del modelo si se prioriza a la misma fracción de personas que otra regla.

    Ordena por probabilidad estimada y prioriza a la fracción `workload` de
    mayor riesgo: permite comparar el modelo con el umbral de presión de S2 a
    igual carga de atención.
    """
    probability = np.asarray(probability, dtype=float)
    selected = int(round(workload * len(probability)))
    order = np.argsort(-probability, kind="stable")
    flagged = np.zeros(len(probability), dtype=bool)
    flagged[order[:selected]] = True
    return rule_screening(y_true, flagged) | {"probability_threshold": float(probability[order[selected - 1]])}
