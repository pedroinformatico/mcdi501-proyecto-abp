# Sumativa 1 · Análisis exploratorio e inferencial

Corresponde a la Fase 2 del proyecto.

Carga y calidad del dataset, análisis exploratorio, tres intervalos de confianza al 95 % y dos pruebas de hipótesis con sus supuestos verificados.

Un solo notebook, `Sumativa1_Framingham.ipynb`, con el orden del informe:

| Sección | Contenido |
|---|---|
| 1 | Carga verificada, tipos de variables, reporte de calidad y decisiones de limpieza |
| 2 | Análisis exploratorio: descriptiva, frecuencias, comparaciones por desenlace y figuras 1 a 4 (funciones en `src/analysis/framingham.py`) |
| 3 | Cuatro intervalos de confianza al 95 % |
| 4 | Pruebas de hipótesis (presión sistólica, sexo y tabaquismo) con supuestos y tamaño del efecto |
| 5 | Síntesis y `resultados_s1.json`, con las cifras clave para la Sumativa 2 |

Al ejecutarlo se regeneran las figuras del informe en `informe/figuras/` y el archivo `resultados_s1.json`.

## Informe

El informe de la Sumativa 1 está en `informe/`, sobre la plantilla LaTeX del docente: `informe.tex`, `logo_unab.png`, las figuras en `figuras/` y el PDF compilado. Se compila en Overleaf con pdfLaTeX o en local:

```bash
cd S1/informe
pdflatex informe.tex && pdflatex informe.tex   # o: tectonic informe.tex
```
