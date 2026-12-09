"""Pruebas del análisis de robustez de la sección 5."""

import numpy as np
import pandas as pd
import pytest

from analysis import config
from analysis.bootstrap import cohen_d
from analysis.robustness import (
    jackknife_cohen_d,
    jackknife_mean,
    jackknife_standard_error,
    mean_sensitivity,
    outlier_mask,
    pressure_test_variants,
    tukey_fences,
)

TARGET = config.TARGET_COLUMN


def toy_data(seed: int = 0, n: int = 300) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    group = rng.integers(0, 2, n)
    pressure = rng.normal(130, 20, n) + 12 * group
    pressure[:3] = [260.0, 280.0, 90.0]
    return pd.DataFrame({"sysBP": pressure, TARGET: group, "totChol": rng.normal(235, 40, n)})


def test_tukey_fences_on_known_values():
    low, high = tukey_fences(pd.Series([1, 2, 3, 4, 5, 6, 7, 8]))
    assert low == pytest.approx(2.75 - 1.5 * 3.5)
    assert high == pytest.approx(6.25 + 1.5 * 3.5)
    assert outlier_mask(pd.Series([1, 2, 3, 4, 100])).tolist() == [False, False, False, False, True]


def test_jackknife_mean_matches_brute_force():
    x = pd.Series([3.0, 7.0, 1.0, 9.0, 4.0])
    jk = jackknife_mean(x)
    for i in x.index:
        assert jk.loc[i, "media sin la observación"] == pytest.approx(x.drop(i).mean())


def test_jackknife_standard_error_of_mean_equals_classic():
    x = pd.Series(np.random.default_rng(1).normal(size=200))
    se = jackknife_standard_error(jackknife_mean(x)["media sin la observación"])
    assert se == pytest.approx(x.std(ddof=1) / np.sqrt(len(x)))


def test_jackknife_cohen_d_matches_brute_force():
    df = toy_data(n=60)
    jk = jackknife_cohen_d(df)
    for i in df.index[:8]:
        rest = df.drop(index=i)
        expected = cohen_d(rest.loc[rest[TARGET] == 1, "sysBP"].to_numpy(), rest.loc[rest[TARGET] == 0, "sysBP"].to_numpy())
        assert jk.loc[i, "d sin la observación"] == pytest.approx(expected)


def test_mean_sensitivity_flags_outliers():
    table = mean_sensitivity(toy_data(), ["sysBP"])
    assert table.loc["sysBP", "atípicos"] >= 2
    assert table.loc["sysBP", "media sin atípicos"] != table.loc["sysBP", "media"]


def test_pressure_variants_all_detect_a_clear_difference():
    table = pressure_test_variants(toy_data(n=400))
    assert len(table) == 5
    assert table["rechaza H0"].all()
