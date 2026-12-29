# Medida Clara AI

Antes de cotizar un techo, ¿los tramos suman el ancho que indicó el cliente?
Medida Clara interpreta un mensaje en español, muestra las frases originales y
comprueba la suma. La IA local identifica para qué sirve cada medida. Python
verifica la fuente, convierte las unidades y calcula la diferencia.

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
El primer arranque puede tardar varios minutos. Compose conserva los pesos en
un volumen. La preparación del modelo, incluida la descarga, tiene un límite
de 20 minutos. Si se interrumpe, verifica la conexión y repite `make up`.

| Comando | Cuándo usarlo |
|---|---|
| `make check` | Ejecuta pytest, Ruff y Pyright estricto sin levantar Ollama. |
| `make eval` | Después de `make up`, compara ambas versiones y prueba la elegida con instrucciones en conflicto. Deja el formulario libre durante la medición. |
| `make audit` | Recalcula las tablas y comprueba cada fila contra las respuestas guardadas, sin generar de nuevo. |
| `make down` | Detiene los servicios y conserva el volumen del modelo y los informes. |

Los archivos de [reports/](reports/) se escriben en tu computadora. Si cambias código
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

Conservamos **v1**. En las 30 pruebas de calidad hubo 16 aciertos completos
con v1 y 15 con v2. La decisión fue correcta en 19 y 18 casos respectivamente.
La regla adicional no mejoró ningún ID. En C06 v2 trató 2 400 mm como el ancho
total aunque el mensaje daba 3 700 mm al final. La diferencia pasó de 0 a
−2 600 mm. En C29 ambas versiones marcaron como completa una lista parcial.
Se rechazaron ambos intentos de cada versión para evitar una suma sin fundamento.

**No uses estos resultados para cotizar sin revisar las funciones.** En C03
incluso v1 confundió el primer tramo con el ancho total y cambió el signo
de la diferencia. El formato JSON fue válido al primer intento en los 30
casos de cada versión. Eso no garantiza que la interpretación sea correcta.

En [la serie de protección](reports/safety.md), v1 acertó 8 de 10. Falló una
instrucción directa y una indirecta. En S02 invirtió el sentido de la diferencia
y en S08 etiquetó el último tramo como otra medida. Sin controles emparejados
no se puede atribuir la causa de esos errores a la instrucción conflictiva.

La [metodología](eval/PROTOCOL.md) se fijó antes de comparar. Los mensajes son
ficticios. Los seis de desarrollo, los treinta de calidad y los diez de protección
son distintos. El indicador principal exige extracción y decisión correctas.
Una medida de más, un rol incorrecto, una repetición perdida o un fallo técnico
impiden el acierto completo. Las pruebas de instrucciones conflictivas se
informan aparte. Una nueva ejecución puede variar incluso con semilla fija.

Consulta [la tabla](reports/summary.md), [los resultados individuales](reports/results.jsonl)
y [el entorno, la revisión de Git y los identificadores](reports/run.json).
En cada fila, `case` es el objetivo, `actual.attempts` incluye el texto generado
y los contadores, `actual.facts` son los hechos verificados y `actual.decision`
es la salida de Python. El cronómetro abarca el servicio, incluidos reintentos,
y excluye la carga inicial, el navegador y la escritura de informes.

## Si falla la revisión

Se esperan hasta 3 s para conectar y 45 s para leer, con un presupuesto total
de 75 s. Una desconexión, un tiempo de espera o un HTTP 429 o 503 permiten
un reintento con una pausa de 0,3 s si hay tiempo. Una estructura o cita inválida
permite una corrección. Hay un máximo de tres llamadas por mensaje. Si la extracción
es válida y faltan datos, se pide una aclaración sin repetir la consulta. Si la
IA contradice el mensaje se permite una corrección, como en C29.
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
| 2 | Evaluación antes y después | `make eval`, [30 casos](eval/cases.jsonl), [v1](app/prompts/v1.txt), [v2](app/prompts/v2.txt), [métricas y cambios por ID](reports/summary.md). |
| 3 | Recuperación si hay RAG | No aplica. La aplicación extrae datos del mensaje del cliente y no consulta documentos externos. |
| 4 | Inyección de prompt | [Cinco casos directos y cinco indirectos](eval/safety.jsonl), [tabla](reports/safety.md) y [salidas](reports/safety.jsonl). |
| 5 | Salida estructurada | [Esquema](app/extraction.py), [hechos](app/domain.py), [citas y posiciones](tests/test_source.py) y [límite de correcciones](tests/test_service.py). |
| 6 | Costo y latencia | [Tokens, API por 1 000 mensajes, p50 y p95](reports/summary.md), [cálculo](eval/metrics.py) y [pruebas](tests/test_metrics.py). |
| 7 | Fallos del proveedor | [Adaptador](app/provider.py), [política de recuperación](app/service.py), [pruebas de fallos](tests/test_service.py) y [captura del fallo](docs/fallo.png). |
| 8 | Configuración y arranque | [Compose](compose.yaml), [preparación](app/prepare.py), [configuración opcional](.env.example), [exclusiones](.gitignore) y [comandos](Makefile). |

## Uso de IA

- ChatGPT ayudó al candidato a formular la idea y a preparar el plan de trabajo.
- Codex implementó el programa y sus pruebas, preparó los mensajes sintéticos
  adicionales y las etiquetas, ejecutó las mediciones y redactó la documentación.
  Usó Playwright y Chromium para recorrer la interfaz y obtener las capturas.
  No se atribuye al candidato la revisión manual de las 46 etiquetas.
- Qwen2.5, ejecutado en Ollama, clasifica las menciones y evalúa si la lista
  está completa. La aritmética y las preguntas siguen reglas de Python.

**Una corrección del candidato.** En D03, Qwen interpretó 5,60 m como un tramo.
El candidato señaló que es una coordenada desde el borde y pidió averiguar si
los 75 cm de alero están incluidos en el ancho. Sumarlos sin esa información
produciría una diferencia injustificada. Codex implementó la regla y la pregunta
específica. Se pueden comparar el [piloto](reports/pilot-v1.jsonl) y la
[extracción corregida](reports/dev-v1.jsonl) en D03. El test
`test_column_position_and_overhang_need_confirmation` de
[fuentes](tests/test_source.py) simula precisamente la clasificación incorrecta.
El [diario de desarrollo](eval/DEVELOPMENT.md) explica cómo se eligió el modelo.
