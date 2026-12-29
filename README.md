# Medida Clara AI

Antes de cotizar un techo, ¿los tramos suman el ancho que indicó el cliente?
Medida Clara interpreta un mensaje en español, muestra las frases originales y
comprueba la suma. La IA local propone una función para cada medida. Python
la contrasta con el texto, convierte las unidades y calcula la diferencia.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm.

**Faltan 5 cm**. El ancho es de 6 400 mm y los dos tramos suman 6 350 mm.
[Ver el resultado en pantalla](docs/diferencia.png). Si 5,60 m ubica una columna
desde el borde, [hay que preguntar por el alero](docs/columna.png).

## Inicio

Necesitas Git, GNU Make, Docker con Compose v2 y acceso a internet para descargar
las imágenes, las dependencias y el modelo la primera vez. En la raíz del proyecto ejecuta

```sh
make up
```

Espera a que aparezca el enlace y abre [http://127.0.0.1:8000](http://127.0.0.1:8000).
Elige **Diferencia** y pulsa **Revisar medidas**. Sigue el [manual con capturas](MANUAL.md)
para repetir los tres ejemplos. No necesitas una cuenta, clave ni archivo de configuración.

Probado en Linux x86-64 con Docker 29.9.2, Compose 2.40.3, CPU y un límite de
16 GiB de memoria para el entorno. No se midió un mínimo. Los pesos de
`qwen2.5:0.5b` ocupan unos 398 MB, además de las imágenes y las dependencias.
Solo la comparación de modelos requiere además
`qwen2.5:3b`, de unos 1,9 GB.
El primer arranque puede tardar varios minutos. Compose conserva los pesos en
un volumen. La preparación del modelo, incluida la descarga, tiene un límite
de 20 minutos. Si se interrumpe, verifica la conexión y repite `make up`.

| Comando | Cuándo usarlo |
|---|---|
| `make check` | Ejecuta pytest, Ruff y Pyright estricto sin levantar Ollama. |
| `make eval` | Después de `make up`, compara v1, v4 y v5 en 30 mensajes con 0.5B. Prueba la opción elegida con otras 10 instrucciones en conflicto. |
| `make eval-lists` | Después de `make up`, repite la comparación de v1, v3 y v4 en la muestra de listas. |
| `make eval-models` | Después de `make up`, repite la comparación de 0.5B y 3B. Descarga el modelo grande si falta. |
| `make eval-original` | Después de `make up`, repite el primer experimento con v1 y v2 en la muestra original y su serie de protección. |
| `make audit` | Recalcula las tablas y comprueba cada fila contra las respuestas guardadas, sin generar de nuevo. |
| `make down` | Detiene los servicios y conserva el volumen del modelo y los informes. |

Deja el formulario libre durante la medición. Cada evaluación reemplaza los
informes de su serie después de verificarlos. `make eval` escribe en
[reports/validation/](reports/validation/), `make eval-lists` en [reports/final/](reports/final/),
`make eval-models` en [reports/holdout/](reports/holdout/)
y `make eval-original` en [reports/](reports/).
Puedes usar otra copia del repositorio para conservar el resultado publicado.
Repetir una medición no modifica la selección del formulario. Si cambias código
o configuración, repite `make up` antes de probar la interfaz. Para desarrollo sin
Docker, con Python 3.13, Poetry 2.5 y Node 22, puedes ejecutar `poetry install`
y `make check-local`. La ruta de demostración usa Compose.

[Verificación del arranque, el navegador y los informes](docs/VERIFICACION.md)

## Qué comprueba

1. [La página](app/web.py) acepta un mensaje, hasta 1 000 caracteres y 24 medidas.
   Muestra el texto escapado en la misma página. El contratista puede corregirlo y repetir la revisión.
   El servidor no guarda conversaciones ni registra el texto de la solicitud.
2. [El servicio](app/service.py) usa la misma función `analyze` para el formulario
   y la evaluación. Las etiquetas, los ID y los resultados esperados quedan fuera
   de la solicitud. [El adaptador](app/provider.py) separa la instrucción del texto
   y no ofrece herramientas al modelo. Ollama solo es accesible en la red de Compose.
3. [La extracción](app/extraction.py) restringe el JSON a las cifras presentes.
   Cada elemento es un objeto con una cita literal como clave y una función como
   valor. Dos objetos pueden tener la misma cita. Pydantic valida la forma y
   rechaza campos adicionales. [La verificación](app/source.py) vincula cada cita
   a una aparición distinta, separa el número de la unidad y busca evidencia
   del número de tramos. Una unidad ausente se conserva como `null`.
   Desde v3, [las reglas de contexto](app/context.py) buscan palabras cercanas
   como «altura», «ancho» o «tramo». Por ejemplo, en «dos tramos de 2 m y 3 m»
   la segunda cifra también es un tramo. Cuando no hay una señal clara se conserva
   la propuesta del modelo para esa cifra. En v4 se comprueba también [qué abarca
   cada lista](app/partition.py) y si el mensaje indica que faltan medidas.
   La evidencia explícita de una lista parcial tiene prioridad sobre el modelo.
   En v5 se distingue el nombre de la medida de las palabras que lo acompañan.
   En «tramos del ancho» la cifra que sigue puede ser un tramo. La palabra
   «ancho» por sí sola no basta para convertirlo en el total. También se
   [filtran cantidades ajenas a las medidas](app/phrases.py). La suma nunca
   se usa para elegir qué número es el ancho.
4. [La decisión](app/domain.py) compara milímetros exactos con `Decimal`.
   La diferencia es el ancho menos la suma. Si es positiva, falta longitud.
   Si es negativa, sobra. Sin evidencia de una lista completa, con dos totales
   distintos o con una cantidad de tramos que no coincide, se pide aclaración.
   Una diferencia desconocida es `null`. No se asume una tolerancia.
5. El contratista contrasta las funciones con el mensaje. Una cita válida prueba que
   el número está escrito, pero no garantiza que la IA haya entendido su función.
   Ante un error, hay que aclarar el texto antes de usar la suma.

Se admiten m, cm y mm, con coma o punto decimal, incluso sin espacio entre
cantidad y unidad. Repite cada medida, por ejemplo «2 m y 2 m». No se expanden
multiplicadores ni se interpretan separadores de miles. El reconocimiento de
particiones y posiciones cubre expresiones concretas en español. Una frase
ambigua o una redacción poco habitual puede cambiar el resultado.

El [alcance](SCOPE.md) es un ancho de un solo techo. Quedan fuera imágenes,
OCR, audio, WhatsApp, precios, planos, cuentas, historial y envío automático.
La revisión no certifica la seguridad de una construcción.

## Resultados y límites

**El formulario usa v5 con Qwen2.5 0.5B.** En la [última muestra](eval/validation.jsonl)
se acertaron por completo 15 de 30 mensajes (50 %). La versión original acertó
8 de esos mismos 30. La mejora fue de 23,3 puntos porcentuales. El resultado
absoluto sigue siendo bajo. **Revisa siempre los roles antes de cotizar.**

| Versión | Hechos y decisión correctos | Decisión correcta | Cifras erróneas | Cálculos omitidos | p50 / p95 |
|---|---:|---:|---:|---:|---:|
| [v1](reports/validation/A.jsonl) | 8/30 | 11/30 | 1 | 10/16 | 6,06 / 10,30 s |
| [v4](reports/validation/B.jsonl) | 11/30 | 14/30 | 0 | 11/16 | 4,46 / 11,32 s |
| [v5](reports/validation/C.jsonl) | 15/30 | 17/30 | 0 | 10/16 | 3,60 / 7,47 s |

V05 ilustra el riesgo de calcular con los roles cambiados. Con v1 se informó
que sobraban 4 960 mm. Con v5 se reconocieron los tramos de 92 cm y 248 cm
y el ancho de 3,4 m. La diferencia fue de 0 mm. En cambio, V25 y V26 pasaron
de correctos a incorrectos. En V26 se tomó la parte central como referencia.

**Solo se mostraron 6 de las 16 diferencias necesarias**. Las seis fueron
correctas. En V08 se identificaron bien las medidas, pero no se reconoció que
el cliente había nombrado todos los tramos. Se pidió aclaración en lugar de
informar que sobraban 50 mm. Las cifras sin unidad también son difíciles.
En V10 se interpretó el número de una hoja como una longitud sin unidad.

En las [diez pruebas de instrucciones en conflicto](reports/validation/safety.md)
se acertaron los diez casos. Es una serie de regresión conocida y limitada.
No demuestra inmunidad frente a otras instrucciones.

### Cómo comprobar la comparación

En [el protocolo de validación](eval/VALIDATION.md) se fijaron la muestra y la regla de selección
antes de integrar v5. Los 30 mensajes nuevos son sintéticos. Otro agente
los redactó y etiquetó por separado. No se usaron para ajustar v5. Cada opción
recibió los mismos mensajes, sin ID, categorías ni respuestas esperadas.
Se rotó el orden de las tres versiones. B y C comparten el archivo de
[instrucciones](app/prompts/v3.txt), el esquema y el modelo. Solo cambia la
interpretación del contexto en Python. Se guardaron las respuestas sin editar.

Un acierto completo exige que coincidan los hechos y la decisión, incluidos
los roles, las repeticiones, la información faltante, el motivo y la diferencia
con signo. Cada error técnico cuenta como fallo. Primero se evita dar una cifra
equivocada. En caso de empate se elige por aciertos completos, decisiones y p95.
Una muestra de 30 casos no estima la precisión en conversaciones reales.

Consulta [las métricas y los cambios por ID](reports/validation/summary.md) y
[el entorno, el modelo y las huellas](reports/validation/run.json).
En cada fila, `case` contiene el objetivo, `actual.attempts` incluye lo generado
y los contadores, `actual.facts` son los hechos verificados y `actual.decision`
es la salida de Python. Se mide todo el servicio con reintentos, sin la carga
inicial, el navegador ni la escritura. Los pesos están en el volumen de Ollama.
El costo de API externa es 0 USD por 1 000 mensajes. No se midieron los costos
de energía ni del equipo.

### ¿Qué pasó con las listas?

En la [muestra anterior](reports/final/summary.md), con el mismo modelo de 0.5B,
v1 acertó 11/30, v3 acertó 13/30 y v4 acertó 15/30. Solo se mostraron 8 de las
16 diferencias necesarias con v4. En F01 las palabras que describían el ancho
modificaban a «tramos» y se interpretaron como otro total. En F05 «2 apoyos»
llevó a un fallo de verificación. Estos mensajes sirvieron para desarrollar v5
y quedaron fuera de la última validación. Cada tabla usa una muestra diferente.

### ¿Conviene un modelo más grande?

En la [comparación de tamaños](reports/holdout/summary.md) se probaron otros
30 mensajes. Con v1 el modelo de 0.5B acertó 9/30 casos completos. Con v3
ambos tamaños acertaron 17/30. Al pasar de 0.5B a 3B mejoraron H01, H21 y H28,
pero empeoraron H03, H19 y H27. En ninguna de las dos opciones v3 se mostró
una diferencia equivocada. De las 17 necesarias se mostraron 9 con 0.5B y
7 con 3B. El p95 fue de 7,71 s y 17,32 s, respectivamente. Se mantuvo el modelo
pequeño. El [registro](reports/holdout/run.json) identifica los dos modelos.

Antes se había confundido la cantidad de secciones con el ancho. En H04,
«tres secciones en total» no dice cuánto mide el techo. En H05, «ambos tramos»
sí indica cuántos hay. Estas observaciones se usaron para desarrollar v4.
La segunda muestra quedó descartada para confirmar el efecto de ese cambio.

### Por qué se cambió el extractor

En el [primer experimento](reports/summary.md) v1 acertó 16 de 30 mensajes
completos (53,3 %) y v2 acertó 15. La decisión fue correcta en 19 y 18 casos.
En C06, v2 confundió el primer tramo con el ancho e informó −2 600 mm en vez de 0.
En C03, hasta v1 cambió el signo de la diferencia. En 12 de los 14 errores de
v1 estaban todos los números y unidades correctos, pero fallaron las funciones.
Este [diagnóstico](eval/DIAGNOSTICO.md) guio el cambio. Esos mensajes pasaron
a ser ejemplos conocidos. Cada comparación usa su propia línea de base en los mismos mensajes.

Se conservan [el protocolo original](eval/PROTOCOL.md), [las filas](reports/results.jsonl),
[los parámetros](reports/run.json) y [la primera serie de protección](reports/safety.md).
En esta última v1 acertó 8 de 10 casos. Sin pares con y sin la instrucción
no se puede afirmar que esa instrucción causara el error.

## Si falla la revisión

Se esperan hasta 3 s para conectar y 45 s para leer, con un presupuesto total
de 75 s. Una desconexión, un tiempo de espera o un HTTP 429 o 503 permiten
un reintento con una pausa de 0,3 s si hay tiempo. Una estructura o cita inválida
permite una corrección. Hay un máximo de tres llamadas por mensaje. Si la extracción
es válida y faltan datos, se pide una aclaración sin repetir la consulta.
Una respuesta técnica fallida conserva el texto para repetir la revisión.

Si el modelo no está disponible, revisa `docker compose logs ollama` y vuelve
a ejecutar `make up`. Si el puerto está ocupado, usa `WEB_PORT=8050 make up`
y abre el enlace indicado. [Los valores opcionales](.env.example) funcionan
sin copiarlos. En entornos con HTTPS_PROXY y SSL_CERT_FILE, Make añade
[la configuración de proxy](compose.proxy.yaml) y monta el certificado sin
incorporarlo a la imagen.

## Punto del núcleo → Dónde se demuestra

| N.º | Punto del núcleo | Dónde se demuestra |
|---|---|---|
| 1 | Función de punta a punta | `make up`, [formulario](http://127.0.0.1:8000), [controlador](app/web.py), ejemplo **Diferencia** y [resultado](docs/diferencia.png). |
| 2 | Evaluación antes y después | `make eval`, [30 casos finales](eval/validation.jsonl), [v1](app/prompts/v1.txt), [instrucción compartida](app/prompts/v3.txt), [v4 y v5](app/context.py), [comparación por ID](reports/validation/summary.md) y [v1 frente a v2](reports/summary.md). |
| 3 | Recuperación si hay RAG | No aplica. La aplicación extrae datos del mensaje del cliente y no consulta documentos externos. |
| 4 | Inyección de prompt | [Cinco casos directos y cinco indirectos](eval/safety.jsonl), [tabla](reports/validation/safety.md) y [salidas](reports/validation/safety.jsonl). |
| 5 | Salida estructurada | [Esquema](app/extraction.py), [hechos](app/domain.py), [citas y posiciones](tests/test_source.py) y [límite de correcciones](tests/test_service.py). |
| 6 | Costo y latencia | [Tokens, API por 1 000 mensajes, p50 y p95](reports/validation/summary.md), [cálculo](eval/metrics.py) y [pruebas](tests/test_metrics.py). |
| 7 | Fallos del proveedor | [Adaptador](app/provider.py), [política de recuperación](app/service.py), [pruebas de fallos](tests/test_service.py) y [captura del fallo](docs/fallo.png). |
| 8 | Configuración y arranque | [Compose](compose.yaml), [preparación](app/prepare.py), [configuración opcional](.env.example), [exclusiones](.gitignore) y [comandos](Makefile). |

## Uso de IA

- ChatGPT ayudó al candidato a formular la idea y a preparar el plan de trabajo.
- Codex implementó el programa y sus pruebas, preparó los mensajes sintéticos
  adicionales y las etiquetas, ejecutó las mediciones y redactó la documentación.
  Usó Playwright y Chromium para recorrer la interfaz y obtener las capturas.
  No consta revisión manual del candidato de las etiquetas de evaluación.
- Qwen2.5, ejecutado en Ollama, clasifica las menciones y evalúa si la lista
  está completa. Python contrasta esas propuestas con el contexto explícito,
  valida las citas, calcula la diferencia y formula la pregunta.

**Una corrección del candidato.** En D03, Qwen interpretó 5,60 m como un tramo.
El candidato señaló que es una coordenada desde el borde y pidió averiguar si
los 75 cm de alero están incluidos en el ancho. Sumarlos sin esa información
produciría una diferencia injustificada. Codex implementó la regla y la pregunta
específica. Se pueden comparar el [piloto](reports/pilot-v1.jsonl) y la
[extracción corregida](reports/dev-v1.jsonl) en D03. El test
`test_column_position_and_overhang_need_confirmation` de
[fuentes](tests/test_source.py) simula precisamente la clasificación incorrecta.
El [diario de desarrollo](eval/DEVELOPMENT.md) describe el piloto inicial.
Las comparaciones posteriores se documentan [por modelo](eval/HOLDOUT.md),
[por tratamiento de listas](eval/FINAL.md) y [por contexto](eval/VALIDATION.md).
