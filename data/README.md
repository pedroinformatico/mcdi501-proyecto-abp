# Datos

| Carpeta | Qué contiene | ¿Se versiona? |
|---|---|---|
| `raw/` | Copia del dataset original, tal como se descargó | Sí. No se modifica nunca |
| `processed/` | Salidas del análisis | No: se regeneran ejecutando los notebooks |
| `external/` | Descargas de trabajo | No |

## Dataset: Framingham Heart Study

Base 3 de las diez que entrega el curso. Elegida por el Grupo 5 el 2026-11-24.

| Campo | Valor |
|---|---|
| Archivo | `raw/framingham.csv` · 4.238 filas × 16 columnas |
| Fuente | https://www.kaggle.com/datasets/dileep070/heart-disease-prediction-using-logistic-regression |
| Origen | Estudio cardiovascular de cohorte de la ciudad de Framingham, Massachusetts |
| Descargado | 2026-11-23 |
| Variable objetivo | `TenYearCHD`: enfermedad coronaria a diez años (1 = sí) |
| SHA-256 | `40921748dbdf6587045b9822414199a1ae3349358b63b975ab2208aa3cccc45b` |
| Licencia y cita | **Por revisar** en la ficha de la fuente antes de entregar |

El diccionario de variables está en `src/analysis/data.py` y se muestra en `S1/S1_01_carga_y_calidad.ipynb`. La carga verifica la huella del archivo antes de leerlo.

No se versionan datos personales identificables.
