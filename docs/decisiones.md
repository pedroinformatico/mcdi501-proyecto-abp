# Registro de decisiones

Cada decisión del análisis, con su motivo y su evidencia. La más reciente va arriba.

| Fecha | Decisión | Alternativas descartadas | Motivo | Evidencia |
|---|---|---|---|---|
| 2026-12-02 | Faltantes: casos completos por variable en la Sumativa 1; imputación en la Sumativa 3 | Eliminar toda fila con algún faltante (se pierde el 13,7 %); imputar ya | Cada análisis conserva el máximo de datos de sus variables; el curso pide imputar en la Sumativa 3 | `F2/F2_01_carga_y_calidad.ipynb` (faltantes por variable) |
| 2026-12-02 | Valores extremos de colesterol, presión, IMC y glucosa se conservan | Eliminarlos o recortarlos | Son altos pero clínicamente posibles y ninguno sale de los rangos admisibles; se reporta la mediana junto a la media | `F2/F2_01_carga_y_calidad.ipynb` (sección 3.4) |
| 2026-12-02 | El desbalance de la variable objetivo (15,2 %) se declara y se considera al evaluar modelos | Rebalancear desde ya | En la Sumativa 1 solo describe la tasa base; en la Sumativa 3 obliga a usar métricas sensibles a la clase minoritaria | `F2/F2_03_estimacion_y_pruebas.ipynb` (IC de la proporción) |
| 2026-12-02 | Intervalos para totChol, sysBP y BMI, más la proporción de TenYearCHD; glucosa fuera | Incluir glucosa | Glucosa tiene 9,2 % de faltantes y asimetría muy fuerte | `F2/F2_03_estimacion_y_pruebas.ipynb` |
| 2026-12-02 | Prueba 1 con t de Welch y Prueba 2 con χ² sin corrección de Yates | t clásica; χ² con Yates | Varianzas distintas (razón 1,7) y grupos muy dispares; sin Yates el χ² coincide con la V de Cramér | `F2/F2_03_estimacion_y_pruebas.ipynb` |
| 2026-11-24 | Dataset del proyecto: Framingham Heart Study | Las otras nueve bases del curso; segunda opción, Default of Credit Card Clients | Ocho variables numéricas con sentido clínico para los intervalos, faltantes reales para la imputación de la Sumativa 3 (13,7 % de las filas) y tamaño manejable para el remuestreo. Contra: la clase positiva es el 15,2 % | `F2/F2_01_carga_y_calidad.ipynb`, `data/README.md` |
| 2026-11-24 | La carga verifica la huella SHA-256 del archivo original | Leer el archivo sin comprobarlo | Todo el equipo analiza exactamente los mismos datos | `tests/test_data.py` |
| 2026-11-23 | Lógica en el paquete `src/analysis/`; los notebooks solo la llaman | Todo el código dentro de los notebooks | Una función se puede probar y reutilizar; una celda no | `tests/` |
| 2026-11-23 | Semilla única en `config.RANDOM_SEED` | Una semilla por notebook | El remuestreo y las simulaciones de las fases siguientes deben repetirse igual en cualquier equipo | `src/analysis/config.py` |
