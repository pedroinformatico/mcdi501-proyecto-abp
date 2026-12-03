# Registro de cambios

Cambios del proyecto por fase, del más reciente al más antiguo, con el commit donde se pueden verificar.

## [F2] 2026-12-02 · Informe de la Sumativa 1

### Agregado
- Informe final del equipo (PR #1) y su migración a LaTeX sobre la plantilla del docente, en `F2/informe/`.
- Decisiones del 2-dic en `docs/decisiones.md` y declaraciones de uso de IA.

## [F2] 2026-12-02 · Descriptiva e inferencia

### Agregado
- `analysis.descriptive`: medidas resumen, frecuencias y tasas por grupo con intervalo de Wilson.
- `analysis.inference`: intervalos de confianza (t y Wilson), t de Welch, Mann-Whitney, ji-cuadrado, riesgo relativo y verificación de supuestos.
- `analysis.figures`: las cinco figuras del informe con un estilo común.
- Notebook `F2/F2_02_descriptiva_e_inferencia.ipynb`, figuras en `F2/figuras/` y cifras clave en `F2/resultados_f2.json`.
- Once pruebas nuevas (22 en total).
- Prueba de tabaquismo y enfermedad coronaria, con la tasa por tramo de edad (confusión por edad), y correlaciones de Pearson con la variable objetivo.

### Decidido
- Casos disponibles sin imputar, Spearman para el análisis bivariado, t de Welch y ji-cuadrado con α = 0,05 y tamaño del efecto (ver `docs/decisiones.md`).

## [F2] 2026-11-24 · Dataset y carga

### Agregado
- Dataset Framingham Heart Study en `data/raw/`, con su huella SHA-256.
- `analysis.data`: carga con verificación de la huella y diccionario de variables.
- `analysis.quality`: faltantes, duplicados, valores fuera de rango y coherencia de variables binarias.
- Notebook `F2/F2_01_carga_y_calidad.ipynb` y siete pruebas nuevas.

## [F1] 2026-11-23 · Estructura y entorno

### Agregado
- Estructura por fases, paquete `src/analysis/` y prueba de la configuración.
- Entorno con versiones fijadas, verificación, ejecución completa con registro e integración continua.
