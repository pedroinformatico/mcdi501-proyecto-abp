"""Pruebas del reporte de calidad sobre un conjunto pequeño de resultado conocido."""

import numpy as np
import pandas as pd

from analysis.quality import (
    binary_consistency_report,
    missing_report,
    out_of_range_report,
    quality_summary,
)

SAMPLE = pd.DataFrame(
    {
        "age": [40, 50, 50, 200],
        "glucose": [80.0, np.nan, np.nan, 90.0],
        "smoker": [0, 1, 1, 2],
    }
)


def test_missing_report_lists_only_columns_with_missing_values():
    report = missing_report(SAMPLE)
    assert list(report.index) == ["glucose"]
    assert report.loc["glucose", "faltantes"] == 2
    assert report.loc["glucose", "porcentaje"] == 50.0


def test_quality_summary_counts_duplicates_and_incomplete_rows():
    summary = quality_summary(SAMPLE)
    assert summary["filas duplicadas"] == 1
    assert summary["filas con algún faltante"] == 2
    assert summary["filas completas"] == 2


def test_out_of_range_ignores_missing_values():
    report = out_of_range_report(SAMPLE, {"age": (0, 120), "glucose": (0, 1000)})
    assert report.loc["age", "fuera de rango"] == 1
    assert report.loc["glucose", "fuera de rango"] == 0


def test_binary_consistency_detects_unexpected_value():
    report = binary_consistency_report(SAMPLE, ["smoker"])
    assert not report.loc["smoker", "solo 0 y 1"]
