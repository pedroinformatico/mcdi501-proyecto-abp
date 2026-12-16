"""Pruebas del *bootstrap* del modelo logístico final (sección 2.3 de S3)."""

import numpy as np
import pandas as pd
import pytest

from analysis import config
from analysis.model_bootstrap import (
    bootstrap_logit,
    fit_logit,
    odds_ratio_table,
    stability_table,
    validated_entries,
)

TARGET = config.TARGET_COLUMN


def toy_data(n: int = 800, seed: int = 0) -> pd.DataFrame:
    """Datos con un efecto conocido: x1 aumenta el riesgo y x2 no influye."""
    rng = np.random.default_rng(seed)
    x1, x2 = rng.normal(size=n), rng.normal(size=n)
    probability = 1 / (1 + np.exp(-(-1.5 + 1.0 * x1)))
    return pd.DataFrame({"x1": x1, "x2": x2, TARGET: rng.binomial(1, probability)})


def test_bootstrap_keeps_case_and_control_counts_and_is_reproducible():
    df = toy_data()
    first = bootstrap_logit(df, ["x1", "x2"], iterations=50, seed=42)
    second = bootstrap_logit(df, ["x1", "x2"], iterations=50, seed=42)
    assert list(first.columns) == ["const", "x1", "x2"]
    assert len(first) + first.attrs["fallidas"] == 50
    pd.testing.assert_frame_equal(first, second)


def test_bootstrap_interval_agrees_with_wald_for_a_well_specified_model():
    df = toy_data(n=2_000)
    fit = fit_logit(df, ["x1", "x2"])
    table = stability_table(fit, bootstrap_logit(df, ["x1", "x2"], iterations=400, seed=1))
    assert table.loc["x1", "bootstrap inf."] > 0
    assert table.loc["x1", "amplitud bootstrap / Wald"] == pytest.approx(1.0, abs=0.2)
    assert not table.loc["x1", "inestable"]


def test_null_predictor_is_flagged_by_sign_instability():
    df = toy_data(n=2_000)
    fit = fit_logit(df, ["x1", "x2"])
    table = stability_table(fit, bootstrap_logit(df, ["x1", "x2"], iterations=400, seed=2))
    assert table.loc["x2", "mismo signo (%)"] < 97.5
    assert table.loc["x2", "inestable"]
    assert not table.loc["const", "inestable"]


def test_odds_ratios_use_the_unit_and_training_sd():
    table = pd.DataFrame({"coeficiente": [0.5], "Wald inf.": [0.3], "Wald sup.": [0.7],
                          "bootstrap inf.": [0.25], "bootstrap sup.": [0.75], "inestable": [False]}, index=["age"])
    odds = odds_ratio_table(table, pd.Series({"age": 5.0}), {"age": 10})
    assert odds.loc["age", "OR"] == pytest.approx(np.exp(1.0))
    assert odds.loc["age", "bootstrap sup."] == pytest.approx(np.exp(1.5))


def test_validated_entries_lists_unstable_parameters():
    df = toy_data(n=1_500)
    fit = fit_logit(df, ["x1", "x2"])
    draws = bootstrap_logit(df, ["x1", "x2"], iterations=200, seed=3)
    table = stability_table(fit, draws)
    entries = validated_entries(table, odds_ratio_table(table, pd.Series({"x1": 1.0, "x2": 1.0}), {"x1": 1, "x2": 1}), draws)
    assert entries["remuestras"] == 200
    assert "x2" in entries["inestables"]
