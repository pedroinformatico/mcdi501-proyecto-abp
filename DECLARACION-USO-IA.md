# Declaración de uso de IA generativa

Conforme a los Lineamientos de la Universidad Andrés Bello para el uso de IA generativa, el equipo declara que utilizó herramientas de inteligencia artificial como apoyo auxiliar, y no como autora ni como fuente bibliográfica.

El equipo revisó y validó todo el contenido y las referencias, y asume la responsabilidad por el trabajo entregado. Las decisiones de análisis, la interpretación y la redacción son del equipo.

## Formato

Cada integrante escribe su propia declaración, en su propia rama, con este formato:

```markdown
### Nombre Apellido

- **Para qué la usé:** tareas concretas, una por línea.
- **Qué hice yo:** qué escribí, decidí o verifiqué por mi cuenta.
- **Cómo lo validé:** cómo comprobé que el resultado era correcto.
```

Reglas:

- Se declara el **uso**, no la marca: se escribe «un asistente de IA generativa», sin nombres de herramientas ni de modelos.
- Se declara todo uso en productos evaluados: informe, notebooks, código y referencias.
- La declaración debe ser verdadera y específica. «La usé como apoyo» no basta.
- Esta declaración cubre el repositorio; el informe de cada entrega incluye un resumen de ella.
- Se actualiza en cada entrega: Sumativa 1, Sumativa 2 y Sumativa 3.

## Declaraciones

### Cristián Cordero

**Sumativa 1**

- **Para qué la usé:**
  - Estudiar los conceptos del ramo (tipos de variables, intervalos de confianza y pruebas de hipótesis) a partir del material del docente.
  - Revisar el enunciado, la rúbrica y el informe de ejemplo del docente para proponer la pregunta, las variables y las hipótesis del proyecto.
  - Escribir un borrador de las funciones de estimación y pruebas, que Pedro integró y reescribió en el notebook de la Sumativa 1.
  - Redactar el borrador del informe sobre la plantilla del docente.
- **Qué hice yo:** propuse al equipo el reparto de tareas, la pregunta del proyecto, las variables para los intervalos y las dos hipótesis; decidí mantener la prueba del tabaco aunque no resultara significativa e interpretarla con la edad como variable de confusión; revisé y ajusté la redacción del informe.
- **Cómo lo validé:** revisé que las cifras del informe coincidieran con las salidas de los notebooks y leí cada sección antes de enviarla al grupo.

**Sumativa 2 (secciones 1 y 5: bootstrap y robustez)**

- **Para qué la usé:**
  - Estudiar el *bootstrap* (percentil y BCa), el *jackknife* y las pruebas robustas antes de aplicarlas.
  - Escribir las funciones `analysis.bootstrap` y `analysis.robustness`, sus pruebas automatizadas, la figura y los notebooks de `S2/partes/`.
  - Redactar el borrador de las secciones 1 y 5 del informe en LaTeX.
- **Qué hice yo:** acordé con el equipo qué parámetros validar (incluidos los dos que pidió el docente), revisé la interpretación de cada resultado y decidí qué conclusiones pasan a la Sumativa 3.
- **Cómo lo validé:** revisé los resultados de bootstrap y robustez con su interpretación, y que las cifras del informe coincidieran con las salidas de los notebooks.

**Sumativa 3 (sección 2.3: estabilidad del modelo final mediante bootstrap)**

- **Para qué la usé:**
  - Llevar al modelo logístico el *bootstrap* que apliqué en S2: remuestreo estratificado, reajuste del modelo y comparación con los intervalos de Wald.
  - Escribir el módulo `analysis.model_bootstrap`, sus pruebas automatizadas, la figura de *odds ratios* y las celdas de la sección 2.3 del notebook maestro.
  - Redactar el borrador de la sección 2.3 del informe en LaTeX.
- **Qué hice yo:** definí el criterio para declarar inestable un parámetro, decidí usar las 10.000 remuestras completas y no evaluar el intercepto, y revisé la lectura de los resultados y su relación con S2.
- **Cómo lo validé:** revisé que las cifras de la tabla y de la figura del informe coincidieran con las salidas del notebook y con `S3/resultados_bootstrap.json`, y que la sección quedara dentro del límite de páginas.

### Felipe Contreras

**Sumativa 1**

- **Para qué la usé**: 
  - Revisar el enunciado, la rúbrica y el ejemplo docente para orientar mi parte del análisis exploratorio.
  - Generar tablas descriptivas y gráficos a partir de framingham.csv.
  - Entender e interpretar los histogramas, los boxplots, la matriz de correlaciones y las comparaciones por edad y tabaquismo.
  - Redactar y revisar mi aporte a la sección 2 del informe grupal, incluidas las frases de lectura de las figuras.
  - Ejecutar pruebas automatizadas y comprobar que las tablas y figuras del notebook coincidieran con las del Word.
- **Qué hice yo**:
  - Delimité mi aporte a la sección de análisis exploratorio de Framingham.
  - Proporcioné el archivo framingham.csv, la rúbrica, el ejemplo docente y el borrador grupal.
  - Indiqué las comparaciones que debía incluir mi sección, en especial la correlación entre ambas presiones y los eventos por tramo de edad y tabaquismo.
  - Revisé la interpretación de los gráficos y pedí aclaraciones sobre los boxplots, los porcentajes por grupo y la matriz de correlaciones.
  - Decidí qué contenido integrar en el informe y solicité comprobar que las tablas y figuras coincidieran con las del notebook.
- **Cómo lo validé**: 
  - Pedí que se ejecutara el notebook completo con framingham.csv y revisé el resultado de la ejecución, que terminó sin errores.
  - Verifiqué en el registro de ejecución que las cuatro pruebas automatizadas pasaron.
  - Solicité cotejar los valores de las tablas 3 y 4 del notebook con los del informe grupal. La comparación confirmó que coincidían.
  - Pedí comprobar que las cuatro figuras del notebook siguieran el mismo orden y tuvieran las mismas frases de lectura que las del Word.

**Sumativa 2 (secciones 2 y 3: permutación y correlaciones)**

- **Para qué la usé:**
  - Estudiar y aplicar pruebas de permutación y remuestreo bootstrap a resultados de la Sumativa 1.
  - Preparar el código, las figuras y la redacción de mis secciones en el notebook y el informe grupal.
  - Revisar la concordancia de los resultados con `framingham.csv`, la Sumativa 1, el material docente y la rúbrica.
  - Mantener mis secciones separadas de los aportes de mis compañeros para su posterior integración por el equipo.
- **Qué hice yo:** definí que se contrastaran la diferencia de presión sistólica con Welch y la asociación entre tabaquismo y enfermedad coronaria, tanto global como en los tramos de edad 32–44, 45–54 y 55–70 años. Indiqué las correlaciones de S1 que debía incluir mi sección, pedí comprobar que las cifras y figuras procedieran de los datos y solicité una rama dedicada únicamente a mi aporte.
- **Cómo lo validé:** solicité ejecutar el notebook y las pruebas automatizadas, contrastar los valores del informe y las figuras con `framingham.csv` y `S1/resultados_s1.json`, y revisar el cumplimiento de mis tareas frente a la rúbrica. También pedí comprobar en Git que esta rama no modificara los archivos de análisis de mis compañeros.


### Pedro Hernández

**Sumativa 1**

- **Para qué la usé:**
  - Armar la estructura del repositorio, el entorno reproducible y la ejecución automática.
  - Comparar las diez bases de datos del curso: tamaño, tipos de variables, faltantes y balance de la variable objetivo.
  - Escribir el código de carga, del reporte de calidad, de la estadística descriptiva y de la inferencia, con sus pruebas, y las secciones 1, 3 y 4 del notebook de la Sumativa 1.
  - Migrar el informe final del equipo a la plantilla LaTeX del docente y comprobar sus cifras contra los datos.
  - Ordenar la documentación técnica (README, registro de decisiones y registro de cambios).
- **Qué hice yo:** elegí el conjunto de datos con el equipo; definí la estructura del proyecto y el flujo de trabajo en ramas; revisé y uní los aportes del equipo; y decidí qué se aceptaba en cada cambio.
- **Cómo lo validé:** ejecuté el proyecto completo en mi equipo (`scripts/run_all.py`, 22 pruebas), comparé las cifras del informe con las salidas de los notebooks y con `S1/resultados_s1.json`, y revisé cada cambio antes de subirlo.

**Sumativa 2 (sección 4, reporte e integración)**

- **Para qué la usé:**
  - Escribir el módulo de la simulación Monte Carlo, sus pruebas y las figuras.
  - Redactar el borrador de la sección 4 del informe y del reporte de resultados validados.
  - Unir los aportes del equipo en el notebook único y en el informe en LaTeX.
- **Qué hice yo:** definí la pregunta de decisión de la simulación y sus escenarios, revisé la interpretación y decidí qué se integraba de cada aporte.
- **Cómo lo validé:** ejecuté el proyecto completo (`scripts/run_all.py`, 55 pruebas) y comparé las cifras del informe con las salidas del notebook y con `S2/resultados_validados.json`.
