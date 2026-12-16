"""Todas las regresiones imputan solo faltantes, sin aprender de prueba."""

import numpy as np
import pandas as pd

from analysis.data import load_raw_dataset
from analysis.imputation import NUMERIC_MISSING, three_datasets, imputation_summary, missing_summary


def test_three_strategies_and_regression():
    raw = load_raw_dataset()
    datasets, diagnostics = three_datasets(raw)
    assert list(datasets) == ["Eliminación", "Imputación simple", "Imputación por regresión"]
    assert diagnostics["glucose"]["imputados"] == 388
    assert set(diagnostics) == set(NUMERIC_MISSING)
    assert all(len(item["predictores"]) == 4 for item in diagnostics.values())
    assert len(datasets["Eliminación"]) == 3656
    assert all(not part.isna().any().any() for part in datasets.values())
    regression = datasets["Imputación por regresión"]
    observed = raw.glucose.notna()
    pd.testing.assert_series_equal(regression.loc[observed, "glucose"], raw.loc[observed, "glucose"])
    assert np.isfinite(imputation_summary(raw, datasets).select_dtypes("number").to_numpy()).all()
    repeated, _ = three_datasets(raw)
    pd.testing.assert_frame_equal(regression, repeated["Imputación por regresión"])
    assert missing_summary(raw).loc["glucose", "porcentaje"] > 9


def test_test_set_values_do_not_change_training_imputation():
    from analysis.imputation import _split_indices
    raw = load_raw_dataset()
    train, test = _split_indices(raw, 42)
    modified = raw.copy()
    modified.loc[test, "glucose"] = 9999
    first, _ = three_datasets(raw)
    second, _ = three_datasets(modified)
    pd.testing.assert_frame_equal(first["Imputación por regresión"].loc[train],
                                  second["Imputación por regresión"].loc[train])
