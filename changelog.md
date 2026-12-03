# Registro de cambios

Cambios del proyecto por fase, del más reciente al más antiguo, con el commit donde se pueden verificar.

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
