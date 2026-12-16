"""Estabilidad del modelo logístico final mediante *bootstrap* (sección 2.3 de S3).

Se remuestrean las filas del entrenamiento con reposición, por separado en casos y
no casos (para conservar la proporción de EC), se reajusta el modelo en cada
remuestra y se guardan sus coeficientes. Con esas distribuciones se construyen
intervalos percentil al 95 % de los coeficientes y de los *odds ratios*, que se
comparan con los intervalos tradicionales de Wald del ajuste original.

La función recibe los datos y la lista de predictores, no un modelo ya ajustado,
para poder usarla con cualquier modelo final y con cualquier conjunto imputado.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from analysis import config

WIDTH_TOLERANCE = 0.20  # diferencia de amplitud aceptada frente a Wald (20 %)
SIGN_STABILITY = 0.975  # proporción mínima de remuestras con el mismo signo


def _design(frame: pd.DataFrame, predictors) -> pd.DataFrame:
    return sm.add_constant(frame[list(predictors)], has_constant="add")


def fit_logit(frame: pd.DataFrame, predictors, target: str = config.TARGET_COLUMN, start=None):
    """Regresión logística por máxima verosimilitud (statsmodels)."""
    return sm.Logit(frame[target], _design(frame, predictors)).fit(disp=0, maxiter=100, start_params=start)


def bootstrap_logit(frame: pd.DataFrame, predictors, target: str = config.TARGET_COLUMN,
                    iterations: int = config.RESAMPLING_ITERATIONS, seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """Coeficientes del modelo reajustado en `iterations` remuestras estratificadas.

    Devuelve una fila por remuestra. Las remuestras en que el ajuste no converge
    se descartan y se informan en `attrs["fallidas"]`.
    """
    rng = np.random.default_rng(seed)
    design = _design(frame, predictors).to_numpy(dtype=float)
    y = frame[target].to_numpy(dtype=float)
    cases, controls = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    start = fit_logit(frame, predictors, target).params.to_numpy()
    names = ["const", *predictors]
    draws, failed = [], 0
    for _ in range(iterations):
        rows = np.concatenate([rng.choice(cases, len(cases)), rng.choice(controls, len(controls))])
        try:
            result = sm.Logit(y[rows], design[rows]).fit(disp=0, maxiter=100, start_params=start)
            if not result.mle_retvals.get("converged", True):
                failed += 1
                continue
            draws.append(result.params)
        except (np.linalg.LinAlgError, ValueError):
            failed += 1
    table = pd.DataFrame(draws, columns=names)
    table.attrs["fallidas"] = failed
    table.attrs["remuestras"] = iterations
    return table


def stability_table(fit, draws: pd.DataFrame, level: float = config.CONFIDENCE_LEVEL) -> pd.DataFrame:
    """Coeficientes con su intervalo de Wald y su intervalo *bootstrap* percentil.

    Un coeficiente se marca como inestable si el intervalo *bootstrap* cruza el
    cero (o el 1 en *odds ratio*) cuando el de Wald no lo hace, si su amplitud
    difiere de la de Wald en más de 20 %, o si menos del 97,5 % de las
    remuestras conserva su signo. El intercepto no se evalúa: el remuestreo
    estratificado fija la proporción de casos y, con ella, achica su variación.
    """
    alpha = 1 - level
    wald = fit.conf_int(alpha=alpha)
    rows = {}
    for name in draws.columns:
        coefficient = fit.params[name]
        sample = draws[name].to_numpy()
        low, high = np.quantile(sample, [alpha / 2, 1 - alpha / 2])
        wald_low, wald_high = wald.loc[name, 0], wald.loc[name, 1]
        width_ratio = (high - low) / (wald_high - wald_low)
        same_sign = float(np.mean(np.sign(sample) == np.sign(coefficient)))
        crosses_zero = low <= 0 <= high
        wald_crosses_zero = wald_low <= 0 <= wald_high
        rows[name] = {
            "coeficiente": coefficient,
            "Wald inf.": wald_low,
            "Wald sup.": wald_high,
            "bootstrap inf.": low,
            "bootstrap sup.": high,
            "error estándar Wald": fit.bse[name],
            "error estándar bootstrap": float(np.std(sample, ddof=1)),
            "sesgo bootstrap": float(np.mean(sample) - coefficient),
            "amplitud bootstrap / Wald": width_ratio,
            "mismo signo (%)": 100 * same_sign,
            "inestable": name != "const" and bool((crosses_zero and not wald_crosses_zero)
                                                  or abs(width_ratio - 1) > WIDTH_TOLERANCE
                                                  or same_sign < SIGN_STABILITY),
        }
    return pd.DataFrame(rows).T


def odds_ratio_table(table: pd.DataFrame, sds: pd.Series, units: dict) -> pd.DataFrame:
    """*Odds ratios* en unidades legibles con los intervalos de Wald y *bootstrap*.

    El modelo usa variables estandarizadas: el coeficiente se divide por la
    desviación estándar del entrenamiento y se multiplica por el cambio de interés.
    """
    rows = {}
    for variable, unit in units.items():
        if variable not in table.index:
            continue
        factor = unit / sds[variable]
        row = table.loc[variable]
        rows[variable] = {
            "OR": np.exp(row["coeficiente"] * factor),
            "Wald inf.": np.exp(row["Wald inf."] * factor),
            "Wald sup.": np.exp(row["Wald sup."] * factor),
            "bootstrap inf.": np.exp(row["bootstrap inf."] * factor),
            "bootstrap sup.": np.exp(row["bootstrap sup."] * factor),
            "inestable": bool(row["inestable"]),
        }
    return pd.DataFrame(rows).T


def validated_entries(table: pd.DataFrame, odds: pd.DataFrame, draws: pd.DataFrame) -> dict:
    """Resultados de la sección 2.3 para el archivo de resultados de S3."""
    return {
        "remuestras": int(draws.attrs.get("remuestras", len(draws))),
        "fallidas": int(draws.attrs.get("fallidas", 0)),
        "coeficientes": table.to_dict(orient="index"),
        "odds_ratios": odds.to_dict(orient="index"),
        "inestables": [name for name, row in table.iterrows() if row["inestable"]],
    }
