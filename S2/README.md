# Sumativa 2 · Validación con simulación y remuestreo

Corresponde a la Fase 3 del proyecto. Valida los intervalos y las pruebas de la Sumativa 1 con *bootstrap*, pruebas de permutación y simulación Monte Carlo, y deja un archivo de resultados validados para la Sumativa 3.

Todo parte de `S1/resultados_s1.json`: ningún parámetro se escribe a mano. Cada experimento usa 10.000 repeticiones y la semilla 42 (`analysis.config`).

Un solo notebook, `Sumativa2_Framingham.ipynb`, con el orden del informe:

| Sección | Contenido | Responsable | Estado |
|---|---|---|---|
| 1 | *Bootstrap* de los intervalos de S1 (percentil y BCa) | Cristián Cordero | Por desarrollar |
| 2 | Permutación de las pruebas de S1 | Felipe Contreras | Lista |
| 3 | Estabilidad de las correlaciones de S1 | Felipe Contreras | Lista |
| 4 | Simulación Monte Carlo (funciones en `src/analysis/montecarlo.py`) | Pedro Hernández | Lista |
| 5 | Análisis de robustez | Cristián Cordero | Por desarrollar |
| 6 | Reporte de resultados validados para la Sumativa 3 | Equipo | Parcial: faltan las secciones 1 y 5 |

Al ejecutarlo se regeneran las figuras del informe en `informe/figuras/` y el archivo `resultados_validados.json`. En esta rama las secciones 1 y 5 siguen pendientes de integración; no se deben presentar como terminadas.

## Reproducir y comprobar las secciones de Felipe

Desde la raíz del repositorio, con Python 3.14 y un entorno virtual activo:

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
python scripts/check_environment.py
python -m pytest tests/test_resampling.py -q
python -m pytest -q
```

Las pruebas de `test_resampling.py` verifican la estadística de ji-cuadrado sin corrección de Yates, el contraste bilateral reproducible y el remuestreo de pares completos para Pearson. Las cifras de las secciones 2 y 3 se contrastan con `S1/resultados_s1.json` y `data/raw/framingham.csv`. Ejecutar `python scripts/run_all.py` también vuelve a ejecutar y guardar los notebooks de otras secciones; hacerlo solo cuando se vaya a integrar la entrega grupal.

## Resultados validados

`resultados_validados.json` es el insumo de la Sumativa 3: parámetros robustos, pruebas validadas, correlaciones estables, observaciones influyentes, resultados del Monte Carlo y recomendaciones metodológicas. Las entradas de las secciones que aún no se integran están marcadas como pendientes.

## Informe

El informe fuente está en `informe/informe.tex`, sobre la plantilla LaTeX del docente. Por indicación del docente no lleva las instrucciones de la plantilla ni la caja de información. El PDF debe tener como máximo 7 páginas. **El `informe/informe.pdf` versionado en esta rama no se ha recompilado con las secciones 2 y 3 actuales**: no usarlo como versión final hasta regenerarlo desde el `.tex` y verificar la extensión. Se compila en Overleaf con pdfLaTeX o en local:

```bash
cd S2/informe
pdflatex informe.tex && pdflatex informe.tex   # o: tectonic informe.tex
```
