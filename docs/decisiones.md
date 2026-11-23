# Registro de decisiones

Cada decisión del análisis, con su motivo y su evidencia. La más reciente va arriba.

| Fecha | Decisión | Alternativas descartadas | Motivo | Evidencia |
|---|---|---|---|---|
| 2026-11-23 | Lógica en el paquete `src/analysis/`; los notebooks solo la llaman | Todo el código dentro de los notebooks | Una función se puede probar y reutilizar; una celda no | `tests/` |
| 2026-11-23 | Semilla única en `config.RANDOM_SEED` | Una semilla por notebook | El remuestreo y las simulaciones de las fases siguientes deben repetirse igual en cualquier equipo | `src/analysis/config.py` |
