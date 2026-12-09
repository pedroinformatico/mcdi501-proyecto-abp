"""Pruebas del bootstrap de la sección 1 contra resultados conocidos."""

import json

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from analysis import config
from analysis.bootstrap import (
    bootstrap_interval,
    cohen_d,
    cohen_d_classic_ci,
    mean_difference,
    mean_statistic,
    s1_targets,
    validate_target,
)

RNG = np.random.default_rng(0)
NORMAL = pd.Series(RNG.normal(100, 15, 2_000))


def test_percentile_interval_matches_classic_for_normal_data():
    result = bootstrap_interval((NORMAL,), mean_statistic, "percentile", iterations=2_000, seed=1)
    half = stats.t.ppf(0.975, len(NORMAL) - 1) * NORMAL.std(ddof=1) / np.sqrt(len(NORMAL))
    assert result.confidence_interval.low == pytest.approx(NORMAL.mean() - half, abs=0.15)
    assert result.confidence_interval.high == pytest.approx(NORMAL.mean() + half, abs=0.15)


def test_same_seed_gives_same_interval():
    first = bootstrap_interval((NORMAL,), mean_statistic, "BCa", iterations=1_000, seed=42)
    second = bootstrap_interval((NORMAL,), mean_statistic, "BCa", iterations=1_000, seed=42)
    assert first.confidence_interval == second.confidence_interval


def test_unknown_method_is_rejected():
    with pytest.raises(ValueError):
        bootstrap_interval((NORMAL,), mean_statistic, "basico", iterations=100)


def test_missing_values_are_dropped():
    with_nan = pd.concat([NORMAL, pd.Series([np.nan] * 5)])
    a = bootstrap_interval((with_nan,), mean_statistic, "percentile", iterations=500, seed=3)
    b = bootstrap_interval((NORMAL,), mean_statistic, "percentile", iterations=500, seed=3)
    assert a.confidence_interval == b.confidence_interval


def test_cohen_d_and_difference_are_vectorized():
    a = np.array([[2.0, 3.0, 4.0], [5.0, 6.0, 7.0]])
    b = np.array([[1.0, 2.0, 3.0], [1.0, 2.0, 3.0]])
    assert np.allclose(mean_difference(a, b), [1.0, 4.0])
    assert np.allclose(cohen_d(a, b), [1.0, 4.0])


def test_classic_d_interval_is_centered_and_widens_with_small_samples():
    low, high = cohen_d_classic_ci(0.5, 50, 50)
    low_big, high_big = cohen_d_classic_ci(0.5, 5_000, 5_000)
    assert (low + high) / 2 == pytest.approx(0.5)
    assert high - low > high_big - low_big


def test_targets_read_classic_intervals_from_s1_file():
    df = pd.DataFrame({"totChol": [200.0, 220.0], "sysBP": [120.0, 150.0], "BMI": [25.0, 27.0],
                       config.TARGET_COLUMN: [0, 1]})
    s1 = json.loads(config.S1_RESULTS_PATH.read_text(encoding="utf-8"))
    targets = {t.label: t for t in s1_targets(df)}
    assert len(targets) == 6
    pressure = targets["Presión sistólica media (mmHg)"]
    assert pressure.classic_low == s1["intervalos"]["Presión sistólica media (mmHg)"]["IC 95 % inf."]
    assert targets["Diferencia de presión sistólica (mmHg)"].estimate == s1["welch_presion_sistolica"]["difference"]


def test_validate_target_reports_agreement_for_normal_data():
    x = NORMAL
    half = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    from analysis.bootstrap import BootstrapTarget

    target = BootstrapTarget("media", (x,), mean_statistic, x.mean(), x.mean() - half, x.mean() + half, "u")
    row, distribution = validate_target(target, iterations=2_000, seed=5)
    assert len(distribution) == 2_000
    assert row["coinciden"]
    assert row["amplitud BCa / clásica"] == pytest.approx(1.0, abs=0.1)
