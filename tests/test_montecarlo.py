"""Pruebas de la simulación Monte Carlo contra valores teóricos y casos límite."""

import json

import numpy as np
import pandas as pd
import pytest

from analysis import config
from analysis.montecarlo import (
    ScreeningParameters,
    convergence_table,
    exceedance_probability,
    expected_screening,
    load_s1_parameters,
    lognormal_parameters,
    observed_screening,
    running_mean,
    simulate_screening,
    summarize,
    threshold_scenarios,
)

PARAMS = ScreeningParameters(prevalence=0.15, mean_cases=144.0, sd_cases=27.0, mean_non_cases=130.0, sd_non_cases=20.0)


def test_parameters_come_from_s1_results_file():
    results = json.loads(config.S1_RESULTS_PATH.read_text(encoding="utf-8"))
    params = load_s1_parameters()
    assert params.prevalence == results["intervalos"]["Proporción con EC a diez años"]["estimación"]
    assert params.mean_cases == results["welch_presion_sistolica"]["mean_a"]
    assert params.mean_non_cases == results["welch_presion_sistolica"]["mean_b"]
    # Las desviaciones deben reproducir la razón de varianzas que informó la Sumativa 1.
    ratio = (params.sd_cases / params.sd_non_cases) ** 2
    assert ratio == pytest.approx(results["supuestos_presion_sistolica"]["variance_ratio"])


def test_lognormal_parameters_recover_mean_and_sd():
    mu, sigma = lognormal_parameters(130.0, 20.0)
    draws = np.random.default_rng(42).lognormal(mu, sigma, 400_000)
    assert draws.mean() == pytest.approx(130.0, rel=1e-3)
    assert draws.std() == pytest.approx(20.0, rel=1e-2)


def test_exceedance_probability_at_the_center_of_each_distribution():
    # En la normal, la media deja la mitad a cada lado; en la lognormal lo hace la mediana, exp(mu).
    assert exceedance_probability(130.0, 130.0, 20.0, "normal") == pytest.approx(0.5)
    mu, _ = lognormal_parameters(130.0, 20.0)
    assert exceedance_probability(float(np.exp(mu)), 130.0, 20.0, "lognormal") == pytest.approx(0.5)
    with pytest.raises(ValueError):
        exceedance_probability(130.0, 130.0, 20.0, "uniforme")


def test_simulation_is_reproducible_with_the_same_seed():
    first = simulate_screening(PARAMS, 140, iterations=500)
    second = simulate_screening(PARAMS, 140, iterations=500)
    other_seed = simulate_screening(PARAMS, 140, iterations=500, seed=7)
    pd.testing.assert_frame_equal(first, second)
    assert not first["captured"].equals(other_seed["captured"])


def test_simulation_counts_are_consistent():
    simulation = simulate_screening(PARAMS, 140, cohort_size=800, iterations=2_500)
    assert len(simulation) == 2_500  # también cuando no es múltiplo del bloque interno
    assert (simulation["captured"] <= simulation["cases"]).all()
    assert (simulation["captured"] <= simulation["prioritised"]).all()
    assert (simulation["prioritised"] <= 800).all()
    assert simulation["capture_rate"].between(0, 1).all()


@pytest.mark.parametrize("distribution", ["lognormal", "normal"])
def test_simulation_converges_to_theoretical_values(distribution):
    simulation = simulate_screening(PARAMS, 140, distribution=distribution)
    expected = expected_screening(PARAMS, 140, distribution)
    capture = summarize(simulation["capture_rate"])
    # La media simulada debe quedar a menos de cuatro errores estándar del valor teórico.
    assert abs(capture["mean"] - expected["capture_rate"]) < 4 * capture["mc_standard_error"]
    assert simulation["workload"].mean() == pytest.approx(expected["workload"], abs=0.002)
    assert simulation["cases"].mean() / 1_000 == pytest.approx(PARAMS.prevalence, abs=0.002)


def test_extreme_thresholds_capture_everyone_or_no_one():
    everyone = simulate_screening(PARAMS, 0, iterations=200)
    no_one = simulate_screening(PARAMS, 10_000, iterations=200)
    assert (everyone["capture_rate"] == 1).all()
    assert (everyone["workload"] == 1).all()
    assert (no_one["captured"] == 0).all()
    assert no_one["ppv"].isna().all()  # sin priorizados, el valor predictivo queda indefinido


def test_summarize_and_running_mean_on_known_values():
    values = [0.2, 0.4, 0.6, 0.8, np.nan]
    summary = summarize(values)
    assert summary["iterations"] == 4  # el indefinido no cuenta
    assert summary["mean"] == pytest.approx(0.5)
    assert summary["mc_standard_error"] == pytest.approx(np.std([0.2, 0.4, 0.6, 0.8], ddof=1) / 2)
    assert summary["low"] < summary["median"] < summary["high"]
    assert running_mean(values) == pytest.approx([0.2, 0.3, 0.4, 0.5])


def test_convergence_table_error_shrinks_with_more_iterations():
    simulation = simulate_screening(PARAMS, 140, iterations=5_000)
    table = convergence_table(simulation["capture_rate"], checkpoints=(100, 1_000, 5_000, 10_000), reference=0.5)
    assert list(table.index) == [100, 1_000, 5_000]  # el punto que excede las iteraciones se omite
    assert table["error estándar MC"].is_monotonic_decreasing
    assert table.loc[5_000, "media acumulada"] == pytest.approx(simulation["capture_rate"].mean())


def test_higher_threshold_captures_fewer_cases_with_less_workload():
    scenarios = threshold_scenarios(PARAMS, (120, 140, 160), iterations=2_000)
    assert scenarios["captación media"].is_monotonic_decreasing
    assert scenarios["carga media"].is_monotonic_decreasing
    assert scenarios["VPP medio"].is_monotonic_increasing
    assert scenarios["P(captación ≥ meta)"].between(0, 1).all()


def test_observed_screening_on_small_table():
    df = pd.DataFrame({"sysBP": [150, 150, 120, 150, 120, np.nan], config.TARGET_COLUMN: [1, 1, 1, 0, 0, 1]})
    observed = observed_screening(df, 140)
    assert observed["capture_rate"] == pytest.approx(2 / 3)  # la fila sin presión no cuenta
    assert observed["workload"] == pytest.approx(3 / 5)
    assert observed["ppv"] == pytest.approx(2 / 3)
