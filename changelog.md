# Registro de cambios

Cambios del proyecto por fase, del más reciente al más antiguo, con el commit donde se pueden verificar.

## [S3] 2026-12-16 · Integración de la entrega

### Cambiado
- Unidas la imputación por regresión (secciones 1 y 3) y el *bootstrap* del modelo final (sección 2.3). El *bootstrap* se recalculó sobre el conjunto con imputación por regresión: ningún parámetro inestable.
- Notebook e informe en PDF iguales a los archivos entregados en Canvas; `informe.tex` con el resumen ejecutivo, las conclusiones y el enlace al video.

## [S3] 2026-12-16 · Estabilidad del modelo final mediante bootstrap (sección 2.3)

### Agregado
- `analysis.model_bootstrap`: *bootstrap* estratificado del modelo logístico con reajuste en cada remuestra, tabla de estabilidad frente a Wald, *odds ratios* en unidades originales y entradas para el archivo de resultados.
- `analysis.figures_logistic.plot_bootstrap_odds_ratios` y la figura `S3/informe/figuras/04_bootstrap_odds_ratios.png`.
- `tests/test_model_bootstrap.py` (5 pruebas).
- Sección 2.3 del notebook maestro, `S3/resultados_bootstrap.json`, `S3/informe/cifras_bootstrap.tex` y `S3/informe/tablas/bootstrap.tex`.

### Cambiado
- `S3/informe/informe.tex`: sección 2.3 redactada y referencia de Efron y Tibshirani (1993).

## [S3] 2026-12-14 · Modelos logísticos (secciones 2.1, 2.2, 2.4 y 2.5)

### Agregado
- `analysis.preparation`: estrategias de eliminación e imputación simple, logaritmo de la presión sistólica, partición 70/30 estratificada y estandarización con los parámetros del entrenamiento.
- `analysis.logistic`: ajuste logístico, selección hacia adelante por AIC o BIC, *odds ratios*, VIF, prueba de Box-Tidwell, observaciones influyentes, métricas de clasificación, validación cruzada y comparación con una regla de priorización.
- `analysis.figures_logistic` y `analysis.report`, que exporta las cifras y tablas del notebook al informe en LaTeX.
- Notebook maestro `S3/Sumativa3_Framingham.ipynb` con las secciones de modelos y los espacios de las secciones 1, 2.3 y 3.
- `S3/resultados_modelos.json` e informe `S3/informe/informe.tex` con la sección 2 redactada.
- Dependencias nuevas: `statsmodels` y `scikit-learn`.

### Cambiado
- El README principal refleja que las Sumativas 1 y 2 están entregadas y el plazo nuevo de la Sumativa 3.

## [S2] 2026-12-09 · Integración de la entrega

### Agregado
- Las seis secciones quedan en el notebook único `S2/Sumativa2_Framingham.ipynb`, que se ejecuta de principio a fin.
- `S2/resultados_validados.json` completo: intervalos *bootstrap*, sensibilidad a atípicos, pruebas con permutación y variantes robustas, correlaciones, observaciones influyentes, Monte Carlo y recomendaciones para la Sumativa 3.

### Cambiado
- Se retira `S2/partes/`: la entrega lleva un solo notebook, como pide el docente.
- El informe queda en siete páginas; se redujo el ancho de las figuras.
- Los valores que no aplican (por ejemplo, el efecto en la prueba de Yuen) se guardan como nulos para que el JSON sea válido.

## [S2] 2026-12-09 · Permutación y estabilidad de correlaciones (secciones 2 y 3)

### Agregado
- `analysis.resampling`: pruebas de permutación (diferencia de medias y ji-cuadrado con márgenes fijos) e intervalos *bootstrap* percentil de las correlaciones; pruebas en `tests/test_resampling.py`.
- Secciones 2 y 3 del notebook y del informe, con la asociación tabaquismo-EC por tramo de edad.
- Figuras `06_permutacion_presion.png`, `07_bootstrap_correlaciones.png` y `08_distribuciones_bootstrap_correlaciones.png`.

## [S2] 2026-12-09 · Bootstrap y robustez (secciones 1 y 5)

### Agregado
- `analysis.bootstrap`: intervalos percentil y BCa (10.000 remuestras) de los cuatro intervalos de S1, la diferencia de presión y su d de Cohen, comparados con el clásico leído de `S1/resultados_s1.json`.
- `analysis.robustness`: sensibilidad a atípicos (Tukey), cinco variantes de la prueba de presión (Welch, sin atípicos, Yuen, logaritmo y Mann-Whitney) y jackknife de las medias y de la d.
- `analysis.figures_bootstrap` y la figura `S2/informe/figuras/01_bootstrap_distribuciones.png`.
- Secciones 1 y 5 del notebook único (trabajadas primero en `S2/partes/`, que queda en el historial).
- Catorce pruebas nuevas (`tests/test_bootstrap.py` y `tests/test_robustness.py`).
- Secciones 1 y 5 del informe y sus filas en la tabla de resultados validados.

## [S2] 2026-12-09 · Simulación Monte Carlo y estructura de la entrega

### Agregado
- `analysis.montecarlo`: simulación de un programa de prevención que prioriza por presión sistólica, con valores teóricos, curva de convergencia y escenarios por umbral; once pruebas nuevas (38 en total).
- `analysis.figures_montecarlo`: distribución de la captación, convergencia y escenarios por umbral.
- Notebook único `S2/Sumativa2_Framingham.ipynb` con las seis secciones del informe; desarrollada la sección 4.
- `S2/resultados_validados.json`, insumo de la Sumativa 3, con el Monte Carlo y las recomendaciones.
- Informe en LaTeX en `S2/informe/`, sin las instrucciones de la plantilla ni la caja de información, como pidió el docente.
- `S1/resultados_s1.json` suma la media y la desviación de la presión sistólica por grupo y las correlaciones de Pearson, para que S2 lea todo de un solo archivo.

### Decidido
- Distribución lognormal para la presión sistólica en la simulación, umbral base de 140 mmHg y cohortes de 1.000 personas (ver `docs/decisiones.md`).

### Pendiente
- Secciones 1, 2, 3 y 5 (*bootstrap*, permutación, correlaciones y robustez) y sus filas en el reporte de resultados validados.

## [Estructura] 2026-12-02 · Una carpeta por sumativa

### Cambiado
- Las carpetas por fase pasan a ser `S1/`, `S2/` y `S3/`, como pide el docente para la Sumativa 2. `F2/` es ahora `S1/`; los notebooks y el archivo de resultados llevan el prefijo `S1_`.

## [S1] 2026-12-02 · Lista de verificación del docente

### Agregado
- Moda y curtosis de las variables numéricas, en el notebook y en la Tabla 3 del informe.
- Condición de tamaño del intervalo de la proporción y prueba complementaria de sexo, citadas en el informe.
- Semilla fija al inicio del notebook.

### Cambiado
- Lenguaje de asociación en lugar de verbos causales.
- El informe queda en ocho páginas en total, como el ejemplo del docente.

## [S1] 2026-12-02 · Un solo notebook para la Sumativa 1

### Cambiado
- Los tres notebooks de la entrega (`S1_01`, `S1_02` y `S1_03`) se unifican en `S1/Sumativa1_Framingham.ipynb`, con el orden del informe y sin la descriptiva repetida. Las versiones anteriores quedan en el historial.
- Las figuras se generan en `S1/informe/figuras/`; se retira `S1/figuras/`.

## [S1] 2026-12-02 · Análisis exploratorio (PR #2)

### Agregado
- Notebook `S1/S1_03_analisis_exploratorio.ipynb`, con `analysis.framingham` y cuatro pruebas: descriptivos, frecuencias, comparaciones por desenlace y las figuras 1 a 4 del informe.

## [S1] 2026-12-02 · Informe de la Sumativa 1

### Agregado
- Informe final del equipo (PR #1) y su migración a LaTeX sobre la plantilla del docente, en `S1/informe/`.

### Retirado
- El PDF del informe hecho en Word (`docs/S1_MCDI501_Grupo5_final.pdf`): el informe vigente es el de `S1/informe/`. La versión anterior queda en el historial.
- Decisiones del 2-dic en `docs/decisiones.md` y declaraciones de uso de IA.

## [S1] 2026-12-02 · Descriptiva e inferencia

### Agregado
- `analysis.descriptive`: medidas resumen, frecuencias y tasas por grupo con intervalo de Wilson.
- `analysis.inference`: intervalos de confianza (t y Wilson), t de Welch, Mann-Whitney, ji-cuadrado, riesgo relativo y verificación de supuestos.
- `analysis.figures`: las cinco figuras del informe con un estilo común.
- Notebook `S1/S1_02_descriptiva_e_inferencia.ipynb`, figuras en `S1/figuras/` y cifras clave en `S1/resultados_s1.json`.
- Once pruebas nuevas (22 en total).
- Prueba de tabaquismo y enfermedad coronaria, con la tasa por tramo de edad (confusión por edad), y correlaciones de Pearson con la variable objetivo.

### Decidido
- Casos disponibles sin imputar, Spearman para el análisis bivariado, t de Welch y ji-cuadrado con α = 0,05 y tamaño del efecto (ver `docs/decisiones.md`).

## [S1] 2026-11-24 · Dataset y carga

### Agregado
- Dataset Framingham Heart Study en `data/raw/`, con su huella SHA-256.
- `analysis.data`: carga con verificación de la huella y diccionario de variables.
- `analysis.quality`: faltantes, duplicados, valores fuera de rango y coherencia de variables binarias.
- Notebook `S1/S1_01_carga_y_calidad.ipynb` y siete pruebas nuevas.

## [Base] 2026-11-23 · Estructura y entorno

### Agregado
- Estructura por fases, paquete `src/analysis/` y prueba de la configuración.
- Entorno con versiones fijadas, verificación, ejecución completa con registro e integración continua.
