"""Pruebas de la inferencia contra resultados calculables a mano o conocidos."""

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from analysis.inference import (
    assumption_checks,
    chi_square_independence,
    mann_whitney_test,
    mean_confidence_interval,
    proportion_confidence_interval,
    risk_ratio,
    welch_t_test,
)


def test_mean_confidence_interval_matches_manual_t_interval():
    values = [2.0, 4.0, 6.0, 8.0, np.nan]
    result = mean_confidence_interval(values, confidence=0.95)
    margin = stats.t.ppf(0.975, df=3) * np.std([2, 4, 6, 8], ddof=1) / 2
    assert result["n"] == 4  # el faltante no cuenta
    assert result["estimate"] == pytest.approx(5.0)
    assert result["low"] == pytest.approx(5.0 - margin)
    assert result["high"] == pytest.approx(5.0 + margin)


def test_wilson_interval_matches_published_example_and_stays_in_range():
    # Ejemplo clásico: 10 éxitos en 20 ensayos al 95 % -> [0,299; 0,701].
    result = proportion_confidence_interval(10, 20, confidence=0.95)
    assert result["low"] == pytest.approx(0.2993, abs=1e-4)
    assert result["high"] == pytest.approx(0.7007, abs=1e-4)
    zero = proportion_confidence_interval(0, 15)
    assert zero["low"] == pytest.approx(0.0, abs=1e-12)
    assert 0 < zero["high"] < 1


def test_welch_t_test_agrees_with_scipy_and_reports_effect_size():
    a = [10.0, 12.0, 14.0, 16.0, 18.0]
    b = [8.0, 9.0, 10.0, 11.0, 12.0]
    result = welch_t_test(a, b)
    expected = stats.ttest_ind(a, b, equal_var=False)
    assert result["statistic"] == pytest.approx(expected.statistic)
    assert result["p_value"] == pytest.approx(expected.pvalue)
    assert result["difference"] == pytest.approx(4.0)
    # d de Cohen: 4 / sqrt((10 + 2,5) / 2)
    assert result["cohen_d"] == pytest.approx(4 / np.sqrt(6.25))
    assert result["difference_low"] < 4.0 < result["difference_high"]


def test_welch_t_test_does_not_reject_identical_groups():
    values = [1.0, 2.0, 3.0, 4.0]
    result = welch_t_test(values, values)
    assert result["reject_null"] is False
    assert result["cohen_d"] == pytest.approx(0.0)


def test_mann_whitney_superiority_is_one_when_groups_do_not_overlap():
    result = mann_whitney_test([10, 11, 12, 13], [1, 2, 3, 4])
    assert result["superiority"] == pytest.approx(1.0)
    assert result["reject_null"] is True


def test_chi_square_independence_on_known_table():
    # Tabla 2×2 con chi² = 100 * (30*30 - 20*20)² / (50*50*50*50) = 4.
    table = pd.DataFrame([[30, 20], [20, 30]])
    result = chi_square_independence(table)
    assert result["statistic"] == pytest.approx(4.0)
    assert result["degrees_of_freedom"] == 1
    assert result["min_expected"] == pytest.approx(25.0)
    assert result["cramers_v"] == pytest.approx(0.2)
    assert result["reject_null"] is True


def test_risk_ratio_on_known_table():
    # Referencia: 10 de 100; expuestos: 20 de 100 -> riesgo relativo 2.
    result = risk_ratio(pd.DataFrame([[90, 10], [80, 20]]))
    assert result["risk_ratio"] == pytest.approx(2.0)
    assert result["risk_difference"] == pytest.approx(0.10)
    assert result["low"] < 2.0 < result["high"]


def test_assumption_checks_detect_unequal_variances():
    rng = np.random.default_rng(42)
    narrow = rng.normal(0, 1, 300)
    wide = rng.normal(0, 5, 300)
    checks = assumption_checks(narrow, wide)
    assert checks["levene_p"] < 0.001
    assert checks["variance_ratio"] < 0.2
