# Verificación local

[English](VERIFICATION.md) · **Español**

## v7 · 29 de diciembre de 2026

Los [100 mensajes y el protocolo](../eval/HUNDRED.md) se fijaron en `4701975`.
Tres agentes redactaron y etiquetaron los mensajes por separado. Un cuarto
agente los revisó. Al normalizar espacios, mayúsculas y cifras, no se encontraron
mensajes repetidos ni plantillas numéricas de muestras anteriores. Los datos
son sintéticos y no cuentan con validación profesional.

La [medición en vivo](../reports/hundred/run.json) comenzó con el árbol limpio
en `ffec969`. Se usaron CPU, Ollama 0.11.10 y Qwen2.5 0.5B. Los ID impares
empezaron por v6 y los pares por v7. Se mantuvieron el esquema, la instrucción,
los parámetros y los plazos. Los [resultados](../reports/hundred/summary.md)
se guardaron en `b1a2f84`. En `2411cef` se activó v7, se añadió una fila sobre
la meta y se reforzaron las comprobaciones de los datos, plazos y regresiones.
Se conservaron las predicciones y la lógica de extracción medidas.

| Indicador | v6 | v7 |
|---|---:|---:|
| Aciertos completos | 38/100 | 38/100 |
| Decisiones correctas con motivo y diferencia con signo | 53/100 | 53/100 |
| Diferencias necesarias omitidas | 36/55 | 36/55 |
| Cifras correctas entre las mostradas | 19/20 | 19/20 |
| Mediana / p95 del servicio | 3,43 / 6,99 s | 3,45 / 7,84 s |

**Sin mejora en la muestra nueva.** Ninguna versión alcanzó el 80 %.
Acertaron los mismos 38 mensajes. El esquema fue válido en todos los primeros
intentos, pero 62 mensajes fallaron la prueba completa. El 93,3 % anterior
de v6 se obtuvo con otros mensajes. La diferencia entre muestras no mide
el efecto de un cambio de código.

v7 acertó los [doce casos conocidos](../reports/hundred/regression.jsonl)
con llamadas nuevas y ganó el desempate. Consulta [P23 y P28](splits.es.md).
También superó las [diez instrucciones en conflicto](../reports/hundred/safety.md).
Ninguno de estos grupos se cuenta entre los cien mensajes nuevos.

### Qué falló

- En v7 hubo 48 mensajes con errores de medida, unidad, repetición o función.
  En 35 falló el indicador de reparto completo y en 18 el recuento. Los grupos
  se superponen. En 15 mensajes se acertó la decisión pese a fallar algún dato.
- De los 36 cálculos omitidos, el programa señaló totales en conflicto en 14,
  listas incompletas en nueve, relaciones ambiguas en cinco, recuentos distintos
  en cinco, ausencia del total en dos y falta de unidad en uno. En N006 acertó
  las longitudes y pasó por alto el cierre «Ahí está todo el ancho».
- **N023 tiene riesgo para una cotización.** Los 4,25 m de obra contradicen
  los 4 300 mm del plano. Ambas versiones sumaron el ancho de obra como si fuera
  otro tramo y dieron 4 300 − (4 250 + 2 000 + 2 250) = −4 200 mm. Confirma el
  total correcto antes de usar la suma. El fallo sigue en los resultados publicados.
- Cinco respuestas originales variaron entre [v6](../reports/hundred/v6.jsonl)
  y [v7](../reports/hundred/v7.jsonl). Solo N033 tuvo datos finales distintos.
  Ambas versiones pasaron por alto el recuento declarado de dos bastidores.
  Las 100 decisiones coincidieron. Al reprocesar cada una de las 200 respuestas
  guardadas con el otro intérprete, los datos extraídos no cambiaron. Es un
  diagnóstico sin inferencia nueva sobre datos conocidos.

### Cómo repetir las comprobaciones

Ejecuta `make up` en otra copia y deja el formulario libre. `make eval`
reemplaza solo [reports/hundred/](../reports/hundred/) después de verificarlo.
`make eval-v6` repite el panel anterior. `make audit` comprueba las respuestas
guardadas sin consultar el modelo. El tiempo de servicio se mide con reloj
monotónico e incluye los reintentos. Se excluyen la carga inicial y el navegador.

### Arranque limpio y pruebas de mutación

Se clonó `530a842` sin archivo `.env` y se usaron un proyecto nuevo de Compose
y un volumen de modelos vacío. Algunas capas de Docker estaban en caché.
`make up` descargó los pesos y el formulario devolvió HTTP 200. Se confirmaron
`qwen2.5:0.5b` y `v7` en el servicio activo.

- Con Chromium y Playwright se verificaron los tres ejemplos, el cambio de 75
  a 80 cm, la navegación con teclado, el foco, la espera y los anchos de 320,
  375 y 768 px. Los [dos casos adicionales](splits.es.md) dieron una pregunta
  sin suma en P23 y cero en P28. Las capturas se obtuvieron en esta prueba.
- `make check` superó 198 pruebas, Ruff, formato y Pyright en modo estricto.
  `make audit` verificó seis estudios con 620 filas de calidad, 60 comprobaciones
  repetidas de instrucciones en conflicto y 22 respuestas de regresión aparte.
- `make mutate` ejecutó 79 pruebas sintéticas con el código original y con cada
  uno de los [34 cambios elegidos](../reports/mutations.md) en una copia aislada.
  Detectó los 34 sin mutaciones inválidas ni tiempos agotados. Los informes
  de Docker y Poetry local coincidieron byte por byte. La puntuación solo
  describe estos fallos.
- Con Ollama detenido, el formulario devolvió HTTP 503 y conservó el texto.
  `make eval` falló y los 45 archivos de informes mantuvieron sus huellas SHA-256.
  Las seis capturas originales coincidieron byte por byte. `make down` detuvo
  los servicios de prueba. El árbol de trabajo quedó limpio.

## v6 · 29 de diciembre de 2026

El [panel de 30 mensajes](../eval/PANEL.md) y la meta de 24 aciertos completos
se fijaron en `78a83ef`. El [experimento en vivo](../reports/panel/run.json)
se ejecutó en una copia limpia de `91c9ee3` con Ollama 0.11.10 y Qwen2.5 0.5B.
El [informe](../reports/panel/summary.md) se guardó en `0572d52`.
En `933d439` se activó la opción elegida en el formulario y se conservó la
lógica de extracción que se había medido.

- `make eval` dio 8/30 aciertos completos con v1, 26/30 con v5 y 28/30 con
  v6. Tanto v5 como v6 superaron la meta del 80 %. La mejora con los mismos
  datos fue de 2/30, equivalente a 6,7 puntos porcentuales. El
  [análisis de errores](omissions.es.md) explica los dos aciertos adicionales,
  los dos fallos pendientes y las diez omisiones anteriores.
- v6 acertó las [diez instrucciones en conflicto](../reports/panel/safety.md)
  y los [diez cálculos omitidos](../reports/panel/regression.jsonl) en series
  separadas con el modelo real. Ninguna entra en el resultado del panel.
- Se clonó `0ce2ac2` sin archivo `.env`. Compose usó un proyecto nuevo y un
  volumen de modelos vacío. Algunas capas de la imagen estaban en caché.
  `make up` construyó la imagen, descargó los pesos e inició la aplicación.
  El formulario devolvió HTTP 200 y se confirmaron `qwen2.5:0.5b` y `v6`.
- Se recorrió la [guía](guide.es.md) con Playwright, Chromium y el modelo real.
  Los ejemplos dieron cero, una falta de 5 cm y una pregunta sobre el alero.
  Al cambiar 75 por 80 cm, la suma volvió a coincidir. Se verificaron el teclado,
  el foco y el botón desactivado durante la espera. No hubo errores de JavaScript
  ni desplazamiento horizontal a 320, 375 y 768 píxeles.
- `make check` superó 173 pruebas, Ruff, la comprobación de formato y Pyright
  en modo estricto. `make audit` verificó cinco estudios con 420 predicciones
  de calidad, 50 filas de las diez instrucciones en conflicto repetidas en cada
  estudio y diez respuestas de regresión adicionales.
- `make mutate` detectó 26/26 fallos dirigidos con 64 pruebas. No hubo mutaciones
  supervivientes, inválidas ni tiempos agotados. Los informes de Docker y de
  Poetry local coincidieron byte por byte.
- Con Ollama detenido, `make eval` terminó con error. Las huellas SHA-256 de los
  38 archivos de informes se mantuvieron intactas. El formulario devolvió HTTP
  503, conservó el mensaje y permitió reintentar. Las seis imágenes de la guía
  coincidieron byte por byte con las nuevas capturas. `make down` detuvo los
  servicios de prueba. El árbol de trabajo quedó limpio.

### Mutaciones en la versión v6

En `0ce2ac2` se ejecutó `make mutate` en la raíz del proyecto. El
[programa](https://github.com/Artem7898/medida-clara-ai/blob/0ce2ac2/scripts/mutations.py) empieza con el código intacto. Para cada
cambio individual copia la aplicación y cinco módulos de pruebas sintéticas
en un directorio nuevo. El XML de pytest permite comprobar que se ejecutaron
las mismas pruebas. Si alguna falla, detectó el cambio. Si todas pasan, la
mutación sobrevivió. Se informa por separado si el cambio no se puede aplicar
en un único sitio, si hay un error de sintaxis o de recopilación de pruebas
o si se agota el tiempo. No se requieren modelo ni etiquetas.

El [informe de v6](https://github.com/Artem7898/medida-clara-ai/blob/0ce2ac2/reports/mutations.md) identifica la línea modificada y la
primera prueba que falló. Entre los cambios están invertir el signo de la
diferencia, aceptar una cita parcial y tomar una pregunta sobre el alero como
una afirmación. La puntuación divide las mutaciones detectadas entre las válidas.
Solo describe estos fallos elegidos. No mide la precisión ni la cobertura total.

## Historial de v5 · 29 de diciembre de 2026

La [validación de v5](../reports/validation/run.json) se ejecutó en `ba60d0d`,
con el árbol de trabajo limpio y Ollama 0.11.10. Los resultados se guardaron
en `19a150d`. En `b3edc7b`, el formulario pasó a usar v5 con Qwen2.5 0.5B.
El cambio de configuración dejó intactos el esquema, los mensajes, la instrucción,
la extracción y los cálculos. La evaluación llama a cada versión por nombre.

| Serie | Comando actual | Revisión evaluada | Aciertos completos | Pruebas de instrucciones en conflicto |
|---|---|---|---|---|
| Primera | `make eval-original` | `56591ee` | [16 y 15 de 30](../reports/summary.md) | [8/10](../reports/safety.md) |
| Tamaño del modelo | `make eval-models` | `c24c925` | [9, 17 y 17 de 30](../reports/holdout/summary.md) | [10/10](../reports/holdout/safety.md) |
| Listas | `make eval-lists` | `c84200c` | [11, 13 y 15 de 30](../reports/final/summary.md) | [10/10](../reports/final/safety.md) |
| Validación de v5 | `make eval-v5` | `ba60d0d` | [8, 11 y 15 de 30](../reports/validation/summary.md) | [10/10](../reports/validation/safety.md) |

En cada revisión, el comando de la serie se llamaba `make eval`. Los comandos
actuales permiten repetir cada serie sin sobrescribir las demás. Hoy,
`make eval-v5` escribe en [reports/validation/](../reports/validation/).
Cada serie usó una muestra de calidad distinta. Los mismos diez mensajes con
instrucciones en conflicto se repitieron con la opción elegida en cada serie
como prueba de regresión.

### Comprobación de v5 desde otra copia

Se clonó `b3edc7b` en un directorio nuevo, sin archivo `.env`. Se usaron un
nombre de proyecto de Compose distinto y un volumen vacío. Había capas de Docker
en caché. `make up` descargó los pesos, preparó el modelo y dejó la página
disponible en el puerto 8000 con respuesta HTTP 200. Se confirmó la configuración
`qwen2.5:0.5b` y `v5`.

- Se repitieron los tres ejemplos de la [guía](guide.es.md) y la corrección de
  75 a 80 cm en Chromium con Playwright. Se comprobaron el foco, la navegación
  con teclado, el estado de espera y los anchos de 320, 375 y 768 píxeles.
  No se observaron errores de JavaScript ni desplazamiento horizontal de la página.
- `make check` completó 128 pruebas. Ruff, la comprobación de formato y Pyright
  en modo estricto pasaron sin errores.
- `make audit` reconstruyó las cuatro comparaciones. Verificó 330 predicciones
  de calidad y 40 filas de protección. Las series abarcaban 120 mensajes de
  calidad distintos y los mismos 10 mensajes de protección en cada una.
- Con Ollama detenido, `make eval` en `b3edc7b` terminó con error y los 29
  archivos de informes conservaron sus huellas SHA-256. La página devolvió
  HTTP 503, conservó el mensaje y permitió reintentar. Las seis capturas de la
  guía coincidieron byte por byte con las obtenidas en esa revisión.
- `make down` detuvo los servicios. El árbol de trabajo siguió limpio.

## Historial de la primera versión

### Arranque y formulario

Se usó una copia limpia de `9da3cb1`, sin archivo `.env` y con un volumen de
modelos nuevo. Ya había capas de Docker en caché. `make up` inició Ollama,
descargó Qwen2.5 0.5B sin intervención, cargó el modelo y dejó el formulario
en [127.0.0.1:8000](http://127.0.0.1:8000) con respuesta HTTP 200. La primera
prueba de arranque había detectado un problema de proxy. Para resolverlo, se
cambió la comprobación de disponibilidad para que consultara directamente la
dirección local de Ollama.

Con Chromium 156 y Playwright se recorrió la [guía](guide.es.md) con el modelo
real. Se revisaron las capturas de las respuestas y el texto del formulario.

| Acción | Resultado observado |
|---|---|
| Pulsar Tab hasta el botón y luego Enter con el campo vacío | El navegador devolvió el foco al campo obligatorio. |
| Enviar «Coinciden» | Se mostraron dos tramos y una diferencia de 0 mm. |
| Enviar «Diferencia» | Faltaban 5 cm. La pregunta incluía 6,35 m y 6,40 m. |
| Cambiar 75 cm por 80 cm y repetir | La diferencia volvió a 0 mm. |
| Enviar «Columna» | Apareció «Referencia», sin suma y con una pregunta sobre el alero. |
| Observar el envío | El botón se desactivó, indicó «Revisando…» y el foco pasó al resultado. |
| Ver los resultados a 320, 375 y 768 píxeles de ancho | No hubo desplazamiento horizontal de la página. |

Después de la medición se detuvo Ollama en el entorno principal. La [pantalla
de recuperación](fallo.png) mostró el texto original y permitió otro intento.
El formulario devolvió HTTP 503. El comando de esa revisión, `make eval`,
falló sin el proveedor y los ocho archivos de informes conservaron sus sumas
de verificación.

### Pruebas y correspondencia con los informes

- En la copia limpia, `make check` completó 87 pruebas, Ruff, la comprobación de
  formato y Pyright en modo estricto sin errores.
- La primera evaluación se ejecutó con `make eval` en `56591ee`, con el árbol
  de trabajo limpio. Hoy se repite con `make eval-original`. El [registro de la
  ejecución](../reports/run.json) identifica el modelo, los parámetros y los
  datos. El código de `app/` y `eval/` coincidía con el de la primera copia verificada.
- `make audit` comprobó 60 filas de calidad y 10 de protección. Se reconstruyeron
  las extracciones válidas a partir de las respuestas guardadas y se verificaron
  las decisiones, los indicadores, la selección y ambas tablas. Esto comprueba
  la coherencia interna. Una nueva ejecución puede producir un texto distinto.
- `make down` detuvo los servicios sin eliminar el volumen del modelo.

Los fallos de interpretación están documentados en [la comparación](../reports/summary.md)
y en [la serie de protección](../reports/safety.md). La herramienta ayuda a revisar
las medidas antes de cotizar. Una persona debe comprobar siempre el resultado.
