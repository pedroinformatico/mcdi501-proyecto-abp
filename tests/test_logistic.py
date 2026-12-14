"""Pruebas de la regresión logística contra datos simulados con coeficientes conocidos."""

import numpy as np
import pandas as pd
import pytest

from analysis.logistic import (
    box_tidwell,
    classification_metrics,
    coefficient_table,
    cross_validated_auc,
    fit_classifier,
    fit_logit,
    forward_selection,
    influence_summary,
    likelihood_ratio_test,
    logit_by_quantile,
    model_comparison,
    natural_odds_ratios,
    predicted_probability,
    rule_screening,
    screening_at_workload,
    vif_table,
)

TARGET = "y"


@pytest.fixture(scope="module")
def simulated():
    """Dos predictores con efecto (0,9 y -0,6), uno casi duplicado y uno de ruido."""
    rng = np.random.default_rng(42)
    n = 6000
    frame = pd.DataFrame({"x1": rng.normal(size=n), "x2": rng.normal(size=n), "noise": rng.normal(size=n)})
    frame["x1_copy"] = frame["x1"] + rng.normal(scale=0.1, size=n)
    logit = -1.5 + 0.9 * frame["x1"] - 0.6 * frame["x2"]
    frame[TARGET] = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    return frame


def test_fit_recovers_the_true_coefficients(simulated):
    table = coefficient_table(fit_logit(simulated, ["x1", "x2"], TARGET))
    for variable, truth in (("const", -1.5), ("x1", 0.9), ("x2", -0.6)):
        assert table.loc[variable, "IC inf."] < truth < table.loc[variable, "IC sup."]
    assert table.loc["x1", "OR"] == pytest.approx(np.exp(table.loc["x1", "coeficiente"]))
    assert table.loc["x2", "OR sup."] < 1 < table.loc["x1", "OR inf."]


def test_forward_selection_keeps_the_real_predictors_and_drops_the_noise(simulated):
    for criterion in ("aic", "bic"):
        selected, path = forward_selection(simulated, ["noise", "x2", "x1"], TARGET, criterion)
        assert selected == ["x1", "x2"]
        # El criterio baja en cada paso.
        assert path[criterion.upper()].is_monotonic_decreasing
    with pytest.raises(ValueError):
        forward_selection(simulated, ["x1"], TARGET, "r2")


def test_model_comparison_and_likelihood_ratio(simulated):
    reduced = fit_logit(simulated, ["x1", "x2"], TARGET)
    full = fit_logit(simulated, ["x1", "x2", "noise"], TARGET)
    table = model_comparison({"reducido": reduced, "completo": full})
    assert table.loc["completo", "predictores"] == 3
    assert table.loc["reducido", "BIC"] < table.loc["completo", "BIC"]
    test = likelihood_ratio_test(reduced, full)
    assert test["degrees_of_freedom"] == 1 and test["p_value"] > 0.01
    assert likelihood_ratio_test(fit_logit(simulated, ["x2"], TARGET), reduced)["p_value"] < 1e-10
    with pytest.raises(ValueError):
        likelihood_ratio_test(full, reduced)


def test_vif_detects_the_duplicated_predictor(simulated):
    assert vif_table(simulated, ["x1", "x2", "noise"]).max() < 1.1
    with_copy = vif_table(simulated, ["x1", "x1_copy", "x2"])
    assert with_copy["x1"] > 10 and with_copy["x2"] < 1.1


def test_box_tidwell_flags_only_the_nonlinear_scale():
    rng = np.random.default_rng(42)
    x = rng.uniform(1, 20, 8000)
    frame = pd.DataFrame({"x": x, "log_x": np.log(x) + 2})
    frame[TARGET] = (rng.random(len(x)) < 1 / (1 + np.exp(-(-3 + 1.5 * np.log(x))))).astype(int)
    assert box_tidwell(frame, "x", target=TARGET)["p_value"] < 0.01
    assert box_tidwell(frame, "log_x", target=TARGET)["p_value"] > 0.01
    with pytest.raises(ValueError):
        box_tidwell(frame.assign(x=frame["x"] - 5), "x", target=TARGET)


def test_logit_by_quantile_grows_with_a_positive_effect(simulated):
    table = logit_by_quantile(simulated, "x1", TARGET, groups=5)
    assert len(table) == 5 and table["n"].sum() == len(simulated)
    assert table["logit"].is_monotonic_increasing


def test_influence_summary_is_consistent(simulated):
    summary = influence_summary(simulated, ["x1", "x2"], TARGET, top=5)
    assert len(summary["cooks"]) == summary["n"] == len(simulated)
    assert summary["max_cook"] == pytest.approx(summary["cooks"].max())
    # En un modelo bien especificado, quitar cinco observaciones de 6.000 casi no mueve los coeficientes.
    assert summary["max_coefficient_shift"] < 0.5


def test_classification_metrics_against_a_hand_computed_case():
    y = [1, 1, 1, 0, 0, 0, 0, 0]
    probability = [0.9, 0.8, 0.3, 0.7, 0.2, 0.2, 0.1, 0.1]
    metrics = classification_metrics(y, probability, threshold=0.5)
    assert (metrics["VP"], metrics["FP"], metrics["FN"], metrics["VN"]) == (2, 1, 1, 4)
    assert metrics["exactitud"] == pytest.approx(6 / 8)
    assert metrics["precisión"] == pytest.approx(2 / 3)
    assert metrics["sensibilidad"] == pytest.approx(2 / 3)
    assert metrics["especificidad"] == pytest.approx(4 / 5)
    assert metrics["F1"] == pytest.approx(2 / 3)
    assert metrics["AUC"] == pytest.approx(14 / 15)
    # Un umbral que no marca a nadie no debe fallar.
    assert classification_metrics(y, probability, threshold=0.99)["F1"] == 0.0


def test_balanced_weights_raise_sensitivity_without_changing_the_ranking(simulated):
    plain = fit_classifier(simulated, ["x1", "x2"], TARGET, class_weight=None)
    balanced = fit_classifier(simulated, ["x1", "x2"], TARGET)
    p_plain = predicted_probability(plain, simulated, ["x1", "x2"])
    p_balanced = predicted_probability(balanced, simulated, ["x1", "x2"])
    y = simulated[TARGET]
    assert classification_metrics(y, p_balanced)["sensibilidad"] > classification_metrics(y, p_plain)["sensibilidad"] + 0.2
    assert classification_metrics(y, p_balanced)["AUC"] == pytest.approx(classification_metrics(y, p_plain)["AUC"], abs=0.005)
    # El ajuste sin ponderar coincide con el de statsmodels.
    assert plain.coef_[0] == pytest.approx(fit_logit(simulated, ["x1", "x2"], TARGET).params[["x1", "x2"]].to_numpy(), abs=1e-3)


def test_cross_validated_auc_is_close_to_the_in_sample_value(simulated):
    result = cross_validated_auc(simulated, ["x1", "x2"], TARGET)
    assert result["folds"] == 5 and 0.70 < result["mean"] < 0.80 and result["sd"] < 0.03


def test_screening_indicators():
    y = np.array([1, 1, 0, 0, 0, 0, 0, 0, 0, 0])
    rule = rule_screening(y, [True, False, True, True, False, False, False, False, False, False])
    assert rule == {"capture_rate": 0.5, "workload": 0.3, "ppv": pytest.approx(1 / 3)}
    probability = np.array([0.9, 0.8, 0.7, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])
    model = screening_at_workload(y, probability, workload=0.3)
    assert model["capture_rate"] == 1.0 and model["workload"] == pytest.approx(0.3)
    assert model["ppv"] == pytest.approx(2 / 3) and model["probability_threshold"] == pytest.approx(0.7)


def test_natural_odds_ratios_undo_the_standardization():
    rng = np.random.default_rng(42)
    age = rng.normal(50, 8, 8000)
    raw = pd.DataFrame({"age": age})
    raw[TARGET] = (rng.random(len(age)) < 1 / (1 + np.exp(-(-6 + 0.08 * age)))).astype(int)
    sds = raw[["age"]].std(ddof=1)
    scaled = ((raw[["age"]] - raw[["age"]].mean()) / sds).assign(**{TARGET: raw[TARGET]})
    table = natural_odds_ratios(fit_logit(scaled, ["age"], TARGET), sds, {"age": 10, "ausente": 1})
    # El efecto real es 0,08 por año: en diez años, exp(0,8).
    assert list(table.index) == ["age"]
    assert table.loc["age", "OR inf."] < np.exp(0.8) < table.loc["age", "OR sup."]
