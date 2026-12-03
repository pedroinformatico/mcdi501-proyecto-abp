# Proyecto ABP · MCDI501 Estadística Computacional para la Toma de Decisiones

Proyecto del ramo MCDI501 del Magíster en Ciencia de Datos e Inteligencia Artificial (UNAB, 2026). Aplica estadística descriptiva, inferencia, simulación y modelamiento a uno de los conjuntos de datos que entrega el curso, para apoyar una decisión bajo incertidumbre.

**Estado:** dataset de Framingham seleccionado e integrado en F2; equipo por confirmar. El análisis inferencial de la Sumativa 1 sigue pendiente.

## Entregas

| Entrega | Fase | Qué contiene | Fecha |
|---|---|---|---|
| Formativa 1 | F1 | Ficha descriptiva del problema | 13-dic |
| Sumativa 1 | F2 | Análisis exploratorio, intervalos de confianza y pruebas de hipótesis | 29-nov |
| Sumativa 2 | F3 | *Bootstrap*, pruebas de permutación, simulación Monte Carlo y robustez | 6-dic |
| Sumativa 3 | F3 y F4 | Imputación de faltantes, regresión logística, informe final y video | 13-dic |

## Estructura

```
F1/ a F4/            notebooks por fase: texto, llamadas a funciones, tablas y figuras
src/analysis/        funciones del análisis, probadas con pytest
tests/               pruebas automatizadas
scripts/             verificación del entorno y ejecución completa
data/raw/            copia del dataset original (no se modifica)
data/processed/      salidas del análisis (se regeneran)
docs/                decisiones, entorno y evidencias de ejecución
changelog.md         cambios por fase, con sus commits
```

Los notebooks no contienen lógica propia: importan todo de `analysis`. Así la misma función la usan el notebook, la prueba y la integración continua.

En F2 está integrado el notebook de análisis exploratorio de Framingham, las funciones reutilizables y sus pruebas automatizadas. La procedencia y licencia del dataset aún deben confirmarse.

## Instalación

Requiere Python 3.14 (ver `.python-version`).

```bash
python3.14 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -e .
python scripts/check_environment.py
```

`check_environment.py` confirma que cada dependencia quedó con la versión exacta; con `--write` deja el registro en `docs/entorno.md`.

## Ejecución

```bash
python scripts/run_all.py
```

Verifica el entorno, corre las pruebas y ejecuta los notebooks de F1 a F4 en orden, guardando sus salidas. Cada corrida deja un registro con fecha y hora en `docs/evidencias/`. Opciones: `--skip-notebooks` y `--no-log`.

La integración continua (`.github/workflows/ejecucion.yml`) repite esta ejecución en un equipo limpio en cada `push` y en cada *pull request*.

## Reproducibilidad

- Versiones fijadas en `requirements.txt`; solo se declara lo que el código importa.
- Semilla única en `analysis.config.RANDOM_SEED` para el remuestreo y las simulaciones.
- El dataset original se guarda en `data/raw/` con su huella SHA-256 y no se modifica.

## Flujo de trabajo

1. Actualizar `main` (`git pull`) y crear una rama por tarea: `git checkout -b feature/f2-exploracion`.
2. Commits pequeños con la convención `tipo(alcance): descripción` (`feat`, `fix`, `docs`, `test`, `build`, `chore`).
3. Subir la rama y abrir un *pull request*; lo revisa otro integrante y se une con *merge commit*.
4. Nada se sube directo a `main`.

## Equipo

Por confirmar.

## Uso de inteligencia artificial

Cada integrante declara su uso de herramientas de IA en el informe de cada entrega, según los lineamientos de la universidad.
