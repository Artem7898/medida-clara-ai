# Medida Clara AI

[Español](#cómo-usarlo) · [English](#how-to-use-it) · [Guía visual](docs/guide.es.md) · [Illustrated guide](docs/guide.en.md) · [GitHub](https://github.com/Artem7898/medida-clara-ai)

¿Los tramos suman el ancho de la cubierta? Pega el mensaje del cliente antes
de cotizar. Una IA local propone qué mide cada cifra. Python comprueba las
citas y la suma. Si faltan datos, la aplicación propone una pregunta.

**Do the sections add up to the roof width?** Check a Spanish customer message
before quoting. A local model suggests what each number means. Python checks
the original wording and the math. The app suggests what to ask if needed.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm.

[**Faltan 5 cm** · **5 cm short**](docs/diferencia.png) · 6 400 − (5 600 + 750) = +50 mm

## Inicio rápido · Quick start

Git, GNU Make, Docker con Compose v2 e internet en el primer arranque.
No hace falta una cuenta, una clave ni un archivo `.env`.

Install Git, GNU Make and Docker with Compose v2. The first start needs internet
access. No account, API key or `.env` file is required.

```bash
git clone https://github.com/Artem7898/medida-clara-ai.git
cd medida-clara-ai
make up
```

**[Abrir la aplicación · Open the app](http://127.0.0.1:8000)**

Espera a que aparezca el enlace. La primera descarga puede tardar varios minutos.
Wait for the link in the terminal. The initial download may take several minutes.

## Cómo usarlo

1. Elige **Diferencia** o pega el ejemplo anterior en **Mensaje del cliente**.
   Pulsa **Revisar medidas**. Revisa cada fila de **Fragmento** con el original.
2. Los tramos suman 6,35 m. Faltan 5 cm para llegar a los 6,40 m indicados.
   Si el cliente confirma 80 cm, cambia 75 por 80 y vuelve a revisar.
   Ahora las medidas coinciden.
3. Prueba **Columna**. La cifra de 5,60 m ubica la columna desde el borde.
   Se pregunta si los 75 cm de alero ya están incluidos. No hay suma.
   Copia la pregunta si corresponde. La aplicación no envía mensajes.

Usa un solo techo y un solo eje por mensaje, hasta 1 000 caracteres y 24 cifras.
Indica `m`, `cm` o `mm` para cada medida. Se admite coma o punto decimal.
Comprueba las funciones de cada medida antes de cotizar. Quedan fuera el cálculo
de precios y la seguridad estructural. [Manual con capturas](docs/guide.es.md).

## How to use it

1. Choose **Diferencia** (Difference) or paste the example above into
   **Mensaje del cliente** (Customer message). Click **Revisar medidas**
   (Check measurements). Compare each **Fragmento** (Excerpt) with the original.
2. The sections add up to 6.35 m, which is 5 cm short of the stated 6.40 m.
   If the customer confirms 80 cm, change 75 to 80 and check again. The lengths match.
3. Try **Columna** (Column). Here 5.60 m describes the column’s position from
   the edge. The app asks whether the 75 cm overhang is included and leaves
   the difference blank. Copy the question if appropriate. Nothing is sent.

Use Spanish, one roof and one axis per message, up to 1,000 characters and
24 numeric mentions. Write `m`, `cm` or `mm` for each length. Both decimal
commas and points work. Review every role before quoting. Pricing and structural
safety are outside the scope. [Guide with screenshots](docs/guide.en.md).

## Resultados · Results

**El formulario usa v6 con Qwen2.5 0.5B.** Acertó 28/30 mensajes (93,3 %)
frente a 26/30 de v5 en el mismo panel. La mejora fue de 6,7 puntos porcentuales.
Las 15 diferencias mostradas fueron correctas. Faltó una. Los dos fallos fueron
P23 (estado de la lista) y P28 (el primer módulo se tomó por otro total).

**The form uses v6 with Qwen2.5 0.5B.** It passed 28/30 messages (93.3%) versus
26/30 for v5 on the same panel, a gain of 6.7 percentage points. All 15 displayed
differences were correct. One was missed. The two errors were P23 (list completeness)
and P28 (the first module was mistaken for another total).

| Versión / Version | Hechos y decisión / Full match | Decisión / Decision | Cifras erróneas / Wrong numbers | Omitidas / Missed | p50 / p95 |
|---|---:|---:|---:|---:|---:|
| [v1](reports/panel/A.jsonl) | 8/30 (26.7%) | 9/30 | 4 | 8/16 | 5.90 / 13.62 s |
| [v5](reports/panel/B.jsonl) | 26/30 (86.7%) | 27/30 | 0 | 3/16 | 5.05 / 14.55 s |
| [v6](reports/panel/C.jsonl) | 28/30 (93.3%) | 29/30 | 0 | 1/16 | 3.87 / 12.43 s |

Para acertar deben coincidir los valores normalizados, las unidades ausentes,
los roles y sus repeticiones, el estado de la lista, la cantidad declarada y
la decisión con su motivo y diferencia con signo. El orden y la redacción de las
citas no dan puntos. Los fallos técnicos cuentan. Dos agentes prepararon y etiquetaron 30
mensajes sintéticos antes de integrar v6. Ningún profesional validó las etiquetas.
Los [diez cálculos omitidos por v5](docs/omissions.es.md) y los
[diez casos de instrucciones en conflicto](reports/panel/safety.md) se miden
aparte. La muestra es pequeña y no mide la precisión en obras reales.

A full match requires normalized values, missing units, roles, repetitions, list
completeness, declared count, decision, reason and signed difference to agree.
Quote wording and order are outside the score. Technical failures count as
misses. Two agents wrote and labeled 30
synthetic messages before v6 was integrated. No construction professional reviewed
the labels. The [ten previous omissions](docs/omissions.en.md) and ten known
conflicting instructions are separate regression checks. This small sample does
not establish accuracy on real jobs.

[Protocolo · Protocol](eval/PANEL.md) · [Comparación · Comparison](reports/panel/summary.md) · [Entorno · Environment](reports/panel/run.json) · [Regresión · Regression](reports/panel/regression.jsonl)

## Diseño · Design

El modelo propone roles en JSON. Python verifica cada cita contra una aparición
distinta, busca evidencia de que se nombraron todos los tramos y calcula con
`Decimal` en milímetros. Una coincidencia de la suma no prueba que la lista esté
completa. Si falta información, se pide una aclaración. No hay búsqueda externa
ni historial de conversaciones. [Arquitectura y límites](docs/architecture.es.md).

The model proposes roles in JSON. Python maps each quote to a distinct occurrence,
looks for evidence that every section is listed, then calculates in millimeters
using `Decimal`. Even if the numbers add up, the list could be incomplete. Missing
information leads to a question. The app has no external retrieval or chat history.
[Architecture and limits](docs/architecture.en.md).

## Comandos · Commands

| Comando / Command | Español | English |
|---|---|---|
| `make up` | Prepara el modelo e inicia el formulario. | Prepare the model and start the form. |
| `make check` | Ejecuta pytest, Ruff y Pyright estricto. | Run pytest, Ruff and strict Pyright. |
| `make mutate` | Introduce fallos en copias temporales y ejecuta las pruebas dirigidas. | Inject faults in temporary copies and run targeted tests. |
| `make audit` | Verifica todas las series guardadas sin consultar el modelo. | Verify all stored reports without new inference. |
| `make eval` | Compara v1, v5 y v6. Repite las dos series de regresión. | Compare v1, v5 and v6. Run both regression sets. |
| `make eval-v5` | Repite [v1, v4 y v5](reports/validation/summary.md). | Repeat the v5 comparison. |
| `make eval-lists` | Repite [v1, v3 y v4](reports/final/summary.md). | Repeat the list comparison. |
| `make eval-models` | Compara [0.5B y 3B](reports/holdout/summary.md). | Repeat the model size comparison. |
| `make eval-original` | Repite [v1 y v2](reports/summary.md). | Repeat the first comparison. |
| `make down` | Detiene los servicios y conserva los pesos. | Stop the services and keep the model volume. |

Ejecuta las evaluaciones después de `make up` en otra copia y deja el formulario
libre. Cada evaluación reemplaza los informes de su serie al verificarlos. El
formulario conserva su versión. Si cambias código o configuración, repite `make up`.

Run evaluations after `make up` in a separate clone. Keep the form idle. Each
evaluation replaces its own reports after verification. The form keeps its
configured version. Rerun `make up` after changing code or configuration.

[Verificación](docs/VERIFICACION.md) · [Verification](docs/VERIFICATION.md) · [Mutaciones · Mutations](reports/mutations.md)

## Entorno y fallos · Setup and troubleshooting

- Probado en Linux x86-64 con CPU y un límite de 16 GiB. No se midió el mínimo.
  `qwen2.5:0.5b` ocupa unos 398 MB más las imágenes y dependencias. Solo la
  comparación de modelos descarga también 3B, de unos 1,9 GB.
- Tested on Linux x86-64 with a CPU and a 16 GiB memory limit. Minimum RAM was
  not measured. The 0.5B weights use about 398 MB plus images and dependencies.
  Only the model size comparison also downloads 3B, about 1.9 GB.
- Si el puerto está ocupado, usa `WEB_PORT=8050 make up`. Si falla la descarga
  o se agotan los 20 minutos de preparación, revisa `docker compose logs ollama`,
  la conexión y repite `make up`. El formulario conserva el texto tras un fallo.
- If the port is busy, use `WEB_PORT=8050 make up`. If the download fails or setup
  reaches its 20-minute limit, check `docker compose logs ollama` and connectivity,
  then rerun `make up`. The form keeps the text after a failure.
- [Proxy](compose.proxy.yaml) · `HTTPS_PROXY` + `SSL_CERT_FILE`.
  Desarrollo local / Local development · Python 3.13, Poetry 2.5, Node 22,
  `poetry install`, `make check-local`.

## Punto del núcleo → Dónde se demuestra

| N.º | Punto del núcleo | Dónde se demuestra |
|---|---|---|
| 1 | Función de punta a punta | `make up`, [formulario](http://127.0.0.1:8000), [controlador](app/web.py), ejemplo **Diferencia** y [resultado](docs/diferencia.png). |
| 2 | Evaluación antes y después | `make eval`, [30 casos finales](eval/panel.jsonl), [v1](app/prompts/v1.txt), [instrucción compartida](app/prompts/v3.txt), [v5](app/phrases.py), [v6](app/grouping.py), [comparación por ID](reports/panel/summary.md) y [v1 frente a v2](reports/summary.md). |
| 3 | Recuperación si hay RAG | No aplica. La aplicación extrae datos del mensaje del cliente y no consulta documentos externos. |
| 4 | Inyección de prompt | [Cinco casos directos y cinco indirectos](eval/safety.jsonl), [tabla](reports/panel/safety.md) y [salidas](reports/panel/safety.jsonl). |
| 5 | Salida estructurada | [Esquema](app/extraction.py), [hechos](app/domain.py), [citas y posiciones](tests/test_source.py) y [límite de correcciones](tests/test_service.py). |
| 6 | Costo y latencia | [Tokens, API por 1 000 mensajes, p50 y p95](reports/panel/summary.md), [cálculo](eval/metrics.py) y [pruebas](tests/test_metrics.py). |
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
[por tratamiento de listas](eval/FINAL.md), [por contexto](eval/VALIDATION.md) y [por agrupación](eval/PANEL.md).

## AI use

ChatGPT helped the candidate develop the idea and the plan. Codex implemented
the code, tests and documentation, prepared synthetic evaluation material,
ran experiments and used Chromium and Playwright to verify the form and capture
screenshots. The candidate did not report manually reviewing the evaluation labels.
Qwen2.5 runs locally via Ollama and proposes measurement roles and list completeness.
Python checks the evidence, calculates the difference and constructs the question.

In D03 the candidate corrected the model’s reading of 5.60 m as a section.
It locates the column from the edge. The candidate asked to confirm whether
the width includes the 75 cm overhang. See the [pilot](reports/pilot-v1.jsonl),
[corrected output](reports/dev-v1.jsonl) and [regression test](tests/test_source.py).
