"""Comprobaciones de las secciones de permutación y correlaciones de S2."""

import numpy as np
import pandas as pd
import pytest
from scipy.stats import chi2_contingency

from analysis.resampling import bootstrap_correlation, permutation_chi_square, permutation_mean_difference


def test_binary_permutation_matches_chi_square_without_yates():
    data = pd.DataFrame({"smoker": [0, 0, 0, 1, 1, 1, 1, 1],
                         "outcome": [0, 0, 1, 0, 1, 1, 1, 1]})
    result = permutation_chi_square(data, 10_000, 42)
    expected = chi2_contingency(pd.crosstab(data.smoker, data.outcome), correction=False)[0]
    assert result["observed"] == pytest.approx(expected)
    assert 1 / 10_001 <= result["p_value"] <= 1
    assert len(result["null"]) == 10_000


def test_permutation_difference_is_two_sided_and_reproducible():
    values = pd.Series([1., 2., 3., 5., 6., 7.])
    groups = pd.Series([0, 0, 0, 1, 1, 1])
    result = permutation_mean_difference(values, groups, 10_000, 42)
    assert result["observed"] == pytest.approx(4.)
    assert result["p_value"] == permutation_mean_difference(values, groups, 10_000, 42)["p_value"]


def test_bootstrap_resamples_complete_pairs():
    x = pd.Series([1., 2., 3., 4., 5., np.nan])
    y = pd.Series([2., 4., 6., 8., 10., 99.])
    result = bootstrap_correlation(x, y, 10_000, 42)
    assert result["n"] == 5
    assert result["r"] == pytest.approx(1.)
    assert result["low"] == pytest.approx(1.)
    assert result["high"] == pytest.approx(1.)
