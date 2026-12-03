# Registro de decisiones

Cada decisión del análisis, con su motivo y su evidencia. La más reciente va arriba.

| Fecha | Decisión | Alternativas descartadas | Motivo | Evidencia |
|---|---|---|---|---|
| 2026-11-27 | Pruebas de hipótesis: t de Welch para la presión sistólica según EC y ji-cuadrado para sexo y EC, con α = 0,05 y tamaño del efecto | t de Student con varianzas iguales; solo valor p | Levene rechaza varianzas iguales; con n = 4.238 casi todo resulta significativo, así que se informa d de Cohen y V de Cramér. Mann-Whitney como respaldo por la falta de normalidad | `F2/F2_02_descriptiva_e_inferencia.ipynb`, `tests/test_inference.py` |
| 2026-11-27 | Intervalos: t de Student para las medias y Wilson para la proporción | Intervalo normal (z) y de Wald | La desviación poblacional es desconocida; Wilson mantiene la cobertura con proporciones bajas | `src/analysis/inference.py` |
| 2026-11-27 | Correlación de Spearman en el análisis bivariado | Pearson | Distribuciones asimétricas (glucosa, asimetría 6,2) | `F2/figuras/fig3_correlaciones.png` |
| 2026-11-27 | Faltantes: se analizan los casos disponibles de cada variable, sin imputar ni eliminar filas. Valores extremos: se conservan | Eliminar las 582 filas incompletas; imputar ahora | La tasa de EC no difiere entre filas completas e incompletas (ji-cuadrado, p = 0,86); eliminar perdería el 13,7 % de la muestra; la imputación corresponde a la Sumativa 3. Los extremos son clínicamente posibles. **Propuesta por revisar en equipo** | `F2/F2_02_descriptiva_e_inferencia.ipynb`, sección 1 |
| 2026-11-24 | Dataset del proyecto: Framingham Heart Study | Las otras nueve bases del curso; segunda opción, Default of Credit Card Clients | Ocho variables numéricas con sentido clínico para los intervalos, faltantes reales para la imputación de la Sumativa 3 (13,7 % de las filas) y tamaño manejable para el remuestreo. Contra: la clase positiva es el 15,2 % | `F2/F2_01_carga_y_calidad.ipynb`, `data/README.md` |
| 2026-11-24 | La carga verifica la huella SHA-256 del archivo original | Leer el archivo sin comprobarlo | Todo el equipo analiza exactamente los mismos datos | `tests/test_data.py` |
| 2026-11-23 | Lógica en el paquete `src/analysis/`; los notebooks solo la llaman | Todo el código dentro de los notebooks | Una función se puede probar y reutilizar; una celda no | `tests/` |
| 2026-11-23 | Semilla única en `config.RANDOM_SEED` | Una semilla por notebook | El remuestreo y las simulaciones de las fases siguientes deben repetirse igual en cualquier equipo | `src/analysis/config.py` |
