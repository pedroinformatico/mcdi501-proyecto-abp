# Fase 2 · Descripción e inferencia (Sumativa 1)

Carga y calidad del dataset, análisis exploratorio, tres intervalos de confianza al 95 % y dos pruebas de hipótesis con sus supuestos verificados.

**Estado:**

| Notebook | Contenido |
|---|---|
| `F2_01_carga_y_calidad.ipynb` | Carga verificada, tipos de variables y reporte de calidad |
| `F2_02_descriptiva_e_inferencia.ipynb` | Decisiones de limpieza, estadística descriptiva, análisis bivariado, cuatro intervalos de confianza al 95 % y tres pruebas de hipótesis (presión sistólica, sexo y tabaquismo) con supuestos y tamaño del efecto |

Las figuras del informe se generan en `figuras/` y las cifras clave en `resultados_f2.json`; ambos se regeneran al ejecutar el segundo notebook.

## Informe

El informe de la Sumativa 1 está en `informe/`, sobre la plantilla LaTeX del docente: `informe.tex`, `logo_unab.png`, las figuras en `fig/` y el PDF compilado. Es la migración a LaTeX del informe final del equipo, que se conserva en `docs/S1_MCDI501_Grupo5_final.pdf`. Se compila en Overleaf con pdfLaTeX o en local:

```bash
cd F2/informe
pdflatex informe.tex && pdflatex informe.tex   # o: tectonic informe.tex
```
