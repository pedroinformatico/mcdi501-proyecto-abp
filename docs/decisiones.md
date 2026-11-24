# Registro de decisiones

Cada decisión del análisis, con su motivo y su evidencia. La más reciente va arriba.

| Fecha | Decisión | Alternativas descartadas | Motivo | Evidencia |
|---|---|---|---|---|
| 2026-11-24 | Dataset del proyecto: Framingham Heart Study | Las otras nueve bases del curso; segunda opción, Default of Credit Card Clients | Ocho variables numéricas con sentido clínico para los intervalos, faltantes reales para la imputación de la Sumativa 3 (13,7 % de las filas) y tamaño manejable para el remuestreo. Contra: la clase positiva es el 15,2 % | `F2/F2_01_carga_y_calidad.ipynb`, `data/README.md` |
| 2026-11-24 | La carga verifica la huella SHA-256 del archivo original | Leer el archivo sin comprobarlo | Todo el equipo analiza exactamente los mismos datos | `tests/test_data.py` |
| 2026-11-23 | Lógica en el paquete `src/analysis/`; los notebooks solo la llaman | Todo el código dentro de los notebooks | Una función se puede probar y reutilizar; una celda no | `tests/` |
| 2026-11-23 | Semilla única en `config.RANDOM_SEED` | Una semilla por notebook | El remuestreo y las simulaciones de las fases siguientes deben repetirse igual en cualquier equipo | `src/analysis/config.py` |
