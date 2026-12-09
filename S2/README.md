# Sumativa 2 · Validación con simulación y remuestreo

Corresponde a la Fase 3 del proyecto. Valida los intervalos y las pruebas de la Sumativa 1 con *bootstrap*, pruebas de permutación y simulación Monte Carlo, y deja un archivo de resultados validados para la Sumativa 3.

Todo parte de `S1/resultados_s1.json`: ningún parámetro se escribe a mano. Cada experimento usa 10.000 repeticiones y la semilla 42 (`analysis.config`).

Un solo notebook, `Sumativa2_Framingham.ipynb`, con el orden del informe:

| Sección | Contenido | Responsable | Estado |
|---|---|---|---|
| 1 | *Bootstrap* de los intervalos de S1 (percentil y BCa) | Cristián Cordero | Lista en `partes/01_bootstrap.ipynb`; por integrar al notebook único |
| 2 | Permutación de las pruebas de S1 | Felipe Contreras | Por desarrollar |
| 3 | Estabilidad de las correlaciones de S1 | Felipe Contreras | Por desarrollar |
| 4 | Simulación Monte Carlo (funciones en `src/analysis/montecarlo.py`) | Pedro Hernández | Lista |
| 5 | Análisis de robustez | Cristián Cordero | Lista en `partes/05_robustez.ipynb`; por integrar al notebook único |
| 6 | Reporte de resultados validados para la Sumativa 3 | Equipo | Parcial: falta lo de las secciones 1, 2, 3 y 5 |

Al ejecutarlo se regeneran las figuras del informe en `informe/figuras/` y el archivo `resultados_validados.json`.

## Resultados validados

`resultados_validados.json` es el insumo de la Sumativa 3: parámetros robustos, pruebas validadas, correlaciones estables, observaciones influyentes, resultados del Monte Carlo y recomendaciones metodológicas. Las entradas de las secciones que aún no se integran están marcadas como pendientes.

## Informe

El informe está en `informe/`, sobre la plantilla LaTeX del docente: `informe.tex`, `logo_unab.png`, las figuras en `figuras/` y el PDF compilado. Por indicación del docente no lleva las instrucciones de la plantilla ni la caja de información. Máximo 7 páginas. Se compila en Overleaf con pdfLaTeX o en local:

```bash
cd S2/informe
pdflatex informe.tex && pdflatex informe.tex   # o: tectonic informe.tex
```
