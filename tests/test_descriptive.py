"""Pruebas de la estadística descriptiva sobre un conjunto pequeño de resultado conocido."""

import numpy as np
import pandas as pd
import pytest

from analysis.descriptive import frequency_table, numeric_summary, rate_by_group

SAMPLE = pd.DataFrame(
    {
        "pressure": [100.0, 110.0, 120.0, 130.0, np.nan],
        "group": ["a", "a", "b", "b", "b"],
        "level": [1.0, 1.0, 2.0, np.nan, 2.0],
        "event": [0, 1, 1, 1, 0],
    }
)


def test_numeric_summary_uses_available_cases():
    summary = numeric_summary(SAMPLE, ["pressure"]).loc["pressure"]
    assert summary["n"] == 4
    assert summary["media"] == pytest.approx(115.0)
    assert summary["mediana"] == pytest.approx(115.0)
    assert summary["RIC"] == pytest.approx(15.0)
    assert summary["desv. est."] == pytest.approx(np.std([100, 110, 120, 130], ddof=1))
    assert summary["asimetría"] == pytest.approx(0.0)


def test_frequency_table_reports_missing_values_apart():
    table = frequency_table(SAMPLE["level"])
    assert table.loc[1.0, "frecuencia"] == 2
    assert table.loc[1.0, "porcentaje"] == 50.0  # sobre los casos con dato
    assert table.loc["sin dato", "frecuencia"] == 1


def test_rate_by_group_returns_rate_inside_its_interval():
    rates = rate_by_group(SAMPLE, "group", target="event")
    assert rates.loc["a", "n"] == 2
    assert rates.loc["a", "tasa (%)"] == pytest.approx(50.0)
    assert rates.loc["b", "tasa (%)"] == pytest.approx(200 / 3)
    assert (rates["IC inf. (%)"] <= rates["tasa (%)"]).all()
    assert (rates["tasa (%)"] <= rates["IC sup. (%)"]).all()
