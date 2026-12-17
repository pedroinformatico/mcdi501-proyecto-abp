# Sumativa 3 · Modelamiento predictivo integrado

Corresponde a la Fase 4 del proyecto. Imputa los faltantes, ajusta y compara tres modelos de regresión logística, evalúa la estabilidad del modelo final con *bootstrap* y cierra el proyecto con el informe final y el video.

Todo se apoya en las sumativas anteriores, que se leen de `S1/resultados_s1.json` y `S2/resultados_validados.json`. La semilla es 42 (`analysis.config`).

Un solo notebook, `Sumativa3_Framingham.ipynb`, con el orden del informe:

| Sección | Contenido | Responsable | Estado |
|---|---|---|---|
| 1 | Datos faltantes: imputación por regresión y comparación de tres estrategias | Felipe Contreras | Lista |
| 2.1 | Preparación de los datos (`src/analysis/preparation.py`) | Pedro Hernández | Lista |
| 2.2 | Tres modelos logísticos y elección del modelo final (`src/analysis/logistic.py`) | Pedro Hernández | Lista |
| 2.3 | *Bootstrap* del modelo final (`src/analysis/model_bootstrap.py`) | Cristián Cordero | Lista |
| 2.4 | Diagnóstico de supuestos | Pedro Hernández | Lista |
| 2.5 | Desempeño predictivo y comparación con el programa de S2 | Pedro Hernández | Lista |
| 3 | Impacto de la imputación en el modelo final | Felipe Contreras | Lista |
| 4 | Síntesis, informe final y video | Equipo | Por desarrollar |

Las secciones 2.1 a 2.5 usan imputación por regresión de las cinco variables numéricas con faltantes; las categóricas se completan por moda. Todos los parámetros de imputación se aprenden solo en entrenamiento. La estrategia principal se elige en un solo lugar del notebook (`MODEL_DATASET`).

## Cómo se actualiza el informe

El notebook guarda las cifras de los modelos en `resultados_modelos.json` y exporta al informe:

- `informe/cifras_modelos.tex`: una macro por cada cifra que cita el texto.
- `informe/tablas/`: las tablas de los modelos, ya formateadas.
- `informe/figuras/`: las figuras.

El texto de la sección 2 de `informe/informe.tex` no lleva números escritos a mano. Para actualizarlo:

```bash
python scripts/run_all.py
cd S3/informe && tectonic informe.tex
```
