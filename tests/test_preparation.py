"""Pruebas de la preparación de datos de la Sumativa 3."""

import numpy as np
import pandas as pd
import pytest

from analysis import config
from analysis.data import load_raw_dataset
from analysis.preparation import (
    CANDIDATE_PREDICTORS,
    LOG_PRESSURE,
    add_model_features,
    complete_cases,
    partition_summary,
    prepare_model_data,
    simple_imputation,
)


@pytest.fixture(scope="module")
def raw():
    return load_raw_dataset()


def test_complete_cases_matches_the_count_reported_in_s1(raw):
    assert len(complete_cases(raw)) == 3656
    assert not complete_cases(raw).isna().any().any()


def test_simple_imputation_uses_median_and_mode_and_keeps_all_rows(raw):
    imputed = simple_imputation(raw)
    assert len(imputed) == len(raw)
    assert not imputed.isna().any().any()
    was_missing = raw["glucose"].isna()
    assert (imputed.loc[was_missing, "glucose"] == raw["glucose"].median()).all()
    assert (imputed.loc[raw["BPMeds"].isna(), "BPMeds"] == raw["BPMeds"].mode().iloc[0]).all()
    # Los valores observados no se tocan.
    pd.testing.assert_series_equal(imputed.loc[~was_missing, "glucose"], raw.loc[~was_missing, "glucose"])


def test_candidates_exclude_the_diastolic_pressure_and_the_target():
    assert "diaBP" not in CANDIDATE_PREDICTORS
    assert "sysBP" not in CANDIDATE_PREDICTORS and LOG_PRESSURE in CANDIDATE_PREDICTORS
    assert config.TARGET_COLUMN not in CANDIDATE_PREDICTORS


def test_log_pressure_is_the_natural_logarithm(raw):
    featured = add_model_features(raw)
    assert np.allclose(np.exp(featured[LOG_PRESSURE]), raw["sysBP"])


def test_partition_is_70_30_stratified_and_disjoint(raw):
    data = prepare_model_data(simple_imputation(raw))
    assert len(data.train) + len(data.test) == len(raw)
    assert len(data.test) == pytest.approx(0.30 * len(raw), abs=1)
    assert set(data.train.index).isdisjoint(data.test.index)
    summary = partition_summary(data)
    assert abs(summary.loc["Entrenamiento", "proporción de casos"] - summary.loc["Prueba", "proporción de casos"]) < 0.002


def test_partition_is_reproducible_with_the_seed(raw):
    first = prepare_model_data(simple_imputation(raw))
    second = prepare_model_data(simple_imputation(raw))
    assert first.train.index.equals(second.train.index)


def test_standardization_uses_only_the_training_part(raw):
    data = prepare_model_data(simple_imputation(raw))
    scaled = data.train_scaled[CANDIDATE_PREDICTORS]
    assert np.allclose(scaled.mean(), 0, atol=1e-9)
    assert np.allclose(scaled.std(ddof=1), 1)
    # La prueba se escala con la media del entrenamiento: su media no es exactamente cero.
    assert not np.allclose(data.test_scaled[CANDIDATE_PREDICTORS].mean(), 0, atol=1e-9)
    assert (data.test_scaled[config.TARGET_COLUMN] == data.test[config.TARGET_COLUMN]).all()


def test_untreated_missing_values_are_rejected(raw):
    with pytest.raises(ValueError, match="glucose"):
        prepare_model_data(raw)
