"""Pruebas de la exportación de cifras y tablas al informe."""

import pytest

from analysis.report import latex_number, latex_p_value, latex_percent, write_macros, write_table


def test_numbers_use_decimal_comma_and_thousands_point():
    assert latex_number(0.7041, 3) == "0{,}704"
    assert latex_number(2966, 0) == "2.966"
    assert latex_number(1234.5, 1) == "1.234{,}5"
    assert latex_number(-1.998, 2) == "-2{,}00"
    assert latex_number(float("nan")) == "--"
    assert latex_percent(0.1519) == r"15{,}2\,\%"


def test_p_values_are_bounded_below():
    assert latex_p_value(0.0364) == "0{,}036"
    assert latex_p_value(1e-12) == r"$<$\,0{,}001"


def test_macros_file(tmp_path):
    path = write_macros(tmp_path / "sub" / "cifras.tex", {"aucPrueba": "0{,}704"})
    assert "\\newcommand{\\aucPrueba}{0{,}704}" in path.read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        write_macros(tmp_path / "malo.tex", {"auc_m3": "1"})


def test_table_file(tmp_path):
    path = write_table(tmp_path / "tabla.tex", ["Modelo", "AUC"], [["M1", "0{,}685"]], "lr")
    text = path.read_text(encoding="utf-8")
    assert "\\begin{tabular}{@{}lr@{}}" in text and "M1 & 0{,}685 \\\\" in text
    with pytest.raises(ValueError):
        write_table(tmp_path / "mala.tex", ["a", "b"], [["solo una"]], "lr")
