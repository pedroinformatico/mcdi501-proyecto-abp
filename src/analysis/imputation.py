"""Tratamiento de faltantes de S3, ajustado exclusivamente en entrenamiento."""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split
from statsmodels.stats.outliers_influence import variance_inflation_factor

from analysis import config
from analysis.preparation import complete_cases

NUMERIC_MISSING = ("glucose", "totChol", "cigsPerDay", "BMI", "heartRate")
# Predictores sin ausencias: permiten estimar cada OLS con filas completas.
AVAILABLE_PREDICTORS = ("age", "male", "currentSmoker", "prevalentStroke",
                        "prevalentHyp", "diabetes", "sysBP", "diaBP")


def _split_indices(df, seed):
    return train_test_split(df.index, test_size=config.TEST_SIZE,
                            random_state=seed, stratify=df[config.TARGET_COLUMN])


def _simple_values(df, train_indices):
    values = {}
    for column in df.columns[df.isna().any()]:
        observed = df.loc[train_indices, column].dropna()
        values[column] = (observed.median() if column in config.NUMERIC_COLUMNS
                          else observed.mode().iloc[0])
    return values


def simple_imputation_train_only(df, train_indices):
    """Medianas y modas aprendidas exclusivamente de entrenamiento."""
    return df.fillna(_simple_values(df, train_indices))


def regression_imputation(df: pd.DataFrame, seed: int = config.RANDOM_SEED):
    """OLS para cada numérica faltante; selección y ajuste solo en entrenamiento."""
    train_indices, _ = _split_indices(df, seed)
    result = simple_imputation_train_only(df, train_indices)
    diagnostics = {}
    for column in NUMERIC_MISSING:
        if not df[column].isna().any():
            continue
        complete = df.loc[train_indices, [column, *AVAILABLE_PREDICTORS]].dropna()
        correlations = complete.corr(numeric_only=True)[column].drop(column)
        selected = correlations.abs().nlargest(4).index.tolist()
        x = sm.add_constant(complete[selected], has_constant="add")
        y = complete[column]
        fit_indices, validation_indices = train_test_split(complete.index, test_size=0.2, random_state=seed)
        validation_fit = sm.OLS(y.loc[fit_indices], x.loc[fit_indices]).fit()
        validation = y.loc[validation_indices]
        prediction = validation_fit.predict(x.loc[validation_indices])
        fit = sm.OLS(y, x).fit()
        missing = df[column].isna()
        x_missing = sm.add_constant(df.loc[missing, selected], has_constant="add")
        imputed = fit.predict(x_missing).clip(lower=0)
        if column in ("cigsPerDay", "heartRate"):
            imputed = imputed.round()
        if column == "cigsPerDay":
            imputed.loc[df.loc[missing, "currentSmoker"] == 0] = 0
        result.loc[missing, column] = imputed
        diagnostics[column] = {
            "imputados": int(missing.sum()), "n_ajuste": len(complete),
            "predictores": selected,
            "correlaciones_entrenamiento": correlations.loc[selected].to_dict(),
            "r2_ajustado": float(fit.rsquared_adj),
            "rmse_validacion": float(np.sqrt(mean_squared_error(validation, prediction))),
            "mae_validacion": float(mean_absolute_error(validation, prediction)),
            "n_validacion": len(validation),
            "residuos_asimetria": float(pd.Series(fit.resid).skew()),
            "jarque_bera_p": float(stats.jarque_bera(fit.resid).pvalue),
            "breusch_pagan_p": float(sm.stats.diagnostic.het_breuschpagan(fit.resid, fit.model.exog)[1]),
            "vif_maximo": float(max(variance_inflation_factor(x.to_numpy(), i)
                                     for i in range(1, x.shape[1]))),
        }
    return result, diagnostics


def three_datasets(df: pd.DataFrame, seed: int = config.RANDOM_SEED):
    """Tres estrategias: eliminación, simple y regresión sin filtración de prueba."""
    train_indices, _ = _split_indices(df, seed)
    regression, diagnostics = regression_imputation(df, seed)
    return {
        "Eliminación": complete_cases(df),
        "Imputación simple": simple_imputation_train_only(df, train_indices),
        "Imputación por regresión": regression,
    }, diagnostics


def missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Recuento y porcentaje de ausencias por variable, como en S1."""
    missing = df.isna().sum().loc[lambda counts: counts > 0].sort_values(ascending=False)
    return pd.DataFrame({"faltantes": missing, "porcentaje": 100 * missing / len(df)})


def imputation_summary(original: pd.DataFrame, datasets: dict) -> pd.DataFrame:
    """Tamaño, distribución de numéricas afectadas y correlaciones S1."""
    pairs = (("glucose", "diabetes"), ("glucose", "sysBP"), ("glucose", "age"),
             ("sysBP", "diaBP"), ("age", "TenYearCHD"))
    rows = {}
    for name, part in datasets.items():
        row = {"n": len(part), "prevalencia EC": part[config.TARGET_COLUMN].mean()}
        for column in NUMERIC_MISSING:
            row.update({f"{column} media": part[column].mean(),
                        f"{column} DE": part[column].std(),
                        f"{column} mediana": part[column].median()})
        row.update({f"r({a}, {b})": part[a].corr(part[b]) for a, b in pairs})
        rows[name] = row
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("estrategia")
