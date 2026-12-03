"""Pruebas de la carga del dataset original.

Verifican que el archivo de `data/raw/` es el original y que el diccionario de
variables lo describe completo.
"""

import pytest

from analysis import config
from analysis.data import VARIABLE_DICTIONARY, load_raw_dataset, variable_table


def test_raw_dataset_has_expected_shape_and_target():
    df = load_raw_dataset()
    assert df.shape == (4238, 16)
    assert config.TARGET_COLUMN in df.columns


def test_load_fails_when_file_does_not_match_original(tmp_path):
    altered = tmp_path / "framingham.csv"
    altered.write_text(config.RAW_DATASET_PATH.read_text() + "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0\n")
    with pytest.raises(ValueError):
        load_raw_dataset(altered)


def test_dictionary_describes_every_column():
    df = load_raw_dataset()
    assert set(VARIABLE_DICTIONARY) == set(df.columns)
    assert list(variable_table(df).index) == list(df.columns)
