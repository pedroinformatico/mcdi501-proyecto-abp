"""Rutas y parámetros compartidos del proyecto.

Centraliza las ubicaciones de datos y evidencias para que notebooks, scripts y
pruebas usen las mismas rutas, sin depender del directorio desde donde se ejecuten.
"""

from pathlib import Path

# Raíz del repositorio: src/analysis/config.py -> subir tres niveles.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"  # copia del dataset original: nunca se modifica
PROCESSED_DATA_DIR = DATA_DIR / "processed"  # salidas del análisis: se regeneran
EVIDENCE_DIR = PROJECT_ROOT / "docs" / "evidencias"  # logs de ejecución
FIGURES_DIR = PROJECT_ROOT / "S1" / "informe" / "figuras"  # figuras que cita el informe de la Sumativa 1
S1_RESULTS_PATH = PROJECT_ROOT / "S1" / "resultados_s1.json"  # cifras de la Sumativa 1: de aquí parte la Sumativa 2
S2_FIGURES_DIR = PROJECT_ROOT / "S2" / "informe" / "figuras"  # figuras del informe de la Sumativa 2
S2_VALIDATED_RESULTS_PATH = PROJECT_ROOT / "S2" / "resultados_validados.json"  # insumo de la Sumativa 3
S3_FIGURES_DIR = PROJECT_ROOT / "S3" / "informe" / "figuras"  # figuras del informe de la Sumativa 3
S3_MODEL_RESULTS_PATH = PROJECT_ROOT / "S3" / "resultados_modelos.json"  # cifras de los modelos que cita el informe

# Semilla única para que el remuestreo y las simulaciones sean reproducibles.
RANDOM_SEED = 42

# Niveles por defecto de la inferencia; cada prueba justifica el suyo en el notebook.
CONFIDENCE_LEVEL = 0.95
SIGNIFICANCE_LEVEL = 0.05

# Partición de la Sumativa 3: 70 % para ajustar y 30 % para evaluar, estratificada por el desenlace.
TEST_SIZE = 0.30

# Mínimo de remuestras, permutaciones e iteraciones que exige la Sumativa 2.
RESAMPLING_ITERATIONS = 10_000

# Dataset del proyecto: Framingham Heart Study (base 3 de las diez del curso).
RAW_DATASET_PATH = RAW_DATA_DIR / "framingham.csv"
# Huella del archivo original: si cambia, la carga se detiene.
RAW_DATASET_SHA256 = "40921748dbdf6587045b9822414199a1ae3349358b63b975ab2208aa3cccc45b"
TARGET_COLUMN = "TenYearCHD"  # enfermedad coronaria a diez años (1 = sí)

# Variables numéricas del análisis descriptivo, en el orden de las tablas.
NUMERIC_COLUMNS = ["age", "cigsPerDay", "totChol", "sysBP", "diaBP", "BMI", "heartRate", "glucose"]
# Variables categóricas (binarias y la ordinal de educación).
CATEGORICAL_COLUMNS = [
    "male",
    "education",
    "currentSmoker",
    "BPMeds",
    "prevalentStroke",
    "prevalentHyp",
    "diabetes",
]
