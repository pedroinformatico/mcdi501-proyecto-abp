"""Carga del dataset original y diccionario de variables.

El archivo de `data/raw/` no se modifica nunca: antes de leerlo se compara su
huella SHA-256 con la registrada en `config`, para que todo el equipo analice
exactamente los mismos datos.
"""

import hashlib
from pathlib import Path

import pandas as pd

from analysis import config

# Tipo estadístico de cada variable. Define qué medidas, gráficos y pruebas
# corresponden: no es lo mismo que el tipo con que pandas lee la columna.
VARIABLE_DICTIONARY = {
    "male": ("Sexo (1 = hombre, 0 = mujer)", "binaria"),
    "age": ("Edad en años cumplidos", "numérica discreta"),
    "education": ("Nivel educacional, de 1 (menor) a 4 (mayor)", "ordinal"),
    "currentSmoker": ("Fuma actualmente (1 = sí)", "binaria"),
    "cigsPerDay": ("Cigarrillos por día", "numérica discreta"),
    "BPMeds": ("Usa medicamentos para la presión (1 = sí)", "binaria"),
    "prevalentStroke": ("Antecedente de accidente cerebrovascular (1 = sí)", "binaria"),
    "prevalentHyp": ("Hipertensión (1 = sí)", "binaria"),
    "diabetes": ("Diabetes (1 = sí)", "binaria"),
    "totChol": ("Colesterol total, mg/dL", "numérica continua"),
    "sysBP": ("Presión arterial sistólica, mmHg", "numérica continua"),
    "diaBP": ("Presión arterial diastólica, mmHg", "numérica continua"),
    "BMI": ("Índice de masa corporal, kg/m²", "numérica continua"),
    "heartRate": ("Frecuencia cardíaca, latidos por minuto", "numérica discreta"),
    "glucose": ("Glucosa, mg/dL", "numérica continua"),
    "TenYearCHD": ("Enfermedad coronaria a diez años (1 = sí). Variable objetivo", "binaria"),
}


def file_sha256(path: Path) -> str:
    """Devuelve la huella SHA-256 de un archivo."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_raw_dataset(path: Path | None = None, expected_sha256: str | None = None) -> pd.DataFrame:
    """Lee el dataset original, verificando antes que no fue alterado.

    Lanza `ValueError` si la huella del archivo no coincide con la esperada.
    """
    path = Path(path) if path is not None else config.RAW_DATASET_PATH
    expected = expected_sha256 if expected_sha256 is not None else config.RAW_DATASET_SHA256
    actual = file_sha256(path)
    if actual != expected:
        raise ValueError(
            f"El archivo {path.name} no coincide con el original: "
            f"huella {actual[:12]}…, se esperaba {expected[:12]}…"
        )
    return pd.read_csv(path)


def variable_table(df: pd.DataFrame) -> pd.DataFrame:
    """Tabla de variables: descripción, tipo estadístico y tipo con que se leyó."""
    rows = [
        {
            "variable": column,
            "descripción": VARIABLE_DICTIONARY[column][0],
            "tipo estadístico": VARIABLE_DICTIONARY[column][1],
            "tipo en pandas": str(df[column].dtype),
        }
        for column in df.columns
    ]
    return pd.DataFrame(rows).set_index("variable")
