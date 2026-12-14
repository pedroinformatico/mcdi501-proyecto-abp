# Proyecto ABP · MCDI501 Estadística Computacional para la Toma de Decisiones

Proyecto del ramo MCDI501 del Magíster en Ciencia de Datos e Inteligencia Artificial (UNAB, 2026). Aplica estadística descriptiva, inferencia, simulación y modelamiento a uno de los conjuntos de datos que entrega el curso, para apoyar una decisión bajo incertidumbre.

**Estado:** Grupo 5. Dataset: Framingham Heart Study (riesgo de enfermedad coronaria a diez años). Sumativa 1 y Sumativa 2 entregadas: análisis exploratorio, intervalos y pruebas de hipótesis en `S1/`; validación con *bootstrap*, permutación, Monte Carlo y robustez en `S2/`. Sumativa 3 en desarrollo en `S3/`: listos la preparación de los datos, los tres modelos logísticos, su diagnóstico y su desempeño; faltan la imputación por regresión, el *bootstrap* del modelo final y el informe integrado.

## Entregas

| Entrega | Carpeta | Qué contiene | Fecha |
|---|---|---|---|
| Sumativa 1 | `S1/` | Análisis exploratorio, intervalos de confianza y pruebas de hipótesis, con su informe | 2-dic |
| Sumativa 2 | `S2/` | *Bootstrap*, pruebas de permutación, simulación Monte Carlo y robustez | 9-dic |
| Sumativa 3 | `S3/` | Imputación de faltantes, regresión logística, informe final y video | 16-dic |

## Estructura

```
S1/, S2/ y S3/       una carpeta por sumativa: notebooks, figuras, resultados e informe
src/analysis/        funciones del análisis, probadas con pytest
tests/               pruebas automatizadas
scripts/             verificación del entorno y ejecución completa
data/raw/            copia del dataset original (no se modifica)
data/processed/      salidas del análisis (se regeneran)
docs/                decisiones, entorno y evidencias de ejecución
changelog.md         cambios por fase, con sus commits
```

Los notebooks no contienen lógica propia: importan todo de `analysis`. Así la misma función la usan el notebook, la prueba y la integración continua.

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

Verifica el entorno, corre las pruebas y ejecuta los notebooks de S1 a S3 en orden, guardando sus salidas. Cada corrida deja un registro con fecha y hora en `docs/evidencias/`. Opciones: `--skip-notebooks` y `--no-log`.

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

Grupo 5 del ramo.

| Integrante | GitHub |
|---|---|
| Felipe Contreras Saavedra | [felipec1985](https://github.com/felipec1985) |
| Cristián Cordero Placencia | [Isonauta](https://github.com/Isonauta) |
| Pedro Hernández Letelier | [pedroinformatico](https://github.com/pedroinformatico) |

Las identidades de Git de cada integrante están unificadas en `.mailmap`: `git shortlog -sn` muestra una línea por persona.

## Uso de IA generativa

La declaración del equipo, con el formato que completa cada integrante, está en [`DECLARACION-USO-IA.md`](DECLARACION-USO-IA.md). El informe de cada entrega incluye un resumen de ella.

## Licencia

El código y la documentación de este repositorio se publican bajo la [licencia MIT](LICENSE): cualquiera puede usarlos, copiarlos y modificarlos citando a los autores.

Los datos de `data/raw/` provienen del Framingham Heart Study, en la copia publicada en [Kaggle](https://www.kaggle.com/datasets/dileep070/heart-disease-prediction-using-logistic-regression), y se rigen por los términos de su fuente, no por esta licencia.
