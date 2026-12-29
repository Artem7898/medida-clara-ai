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

> **Prototipo · Prototype.** Revisa las medidas y confirma totales contradictorios
> antes de cotizar. Check all measurements and resolve conflicting totals before
> quoting. [Resultados · Results](reports/hundred/summary.md)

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

**38/100 aciertos completos tanto en v6 como en v7.** No se alcanzó el 80 %.
El formulario usa v7 con Qwen2.5 0.5B. En el empate se eligió v7 porque resolvió
los doce casos conocidos, incluidos [P23 y P28](docs/splits.es.md). En los 100
mensajes nuevos, ambas versiones acertaron las mismas 38 veces. El 93,3 % de
v6 correspondía a [otros 30 mensajes](reports/panel/summary.md).

**Both v6 and v7 scored 38/100 full matches.** Neither reached 80%.
The form uses v7 with Qwen2.5 0.5B. The tie went to v7 because it passed all
twelve known regressions, including [P23 and P28](docs/splits.en.md). Both
versions passed the same 38 new messages. The earlier 93.3% for v6 came from
a [different 30-message sample](reports/panel/summary.md).

> **Antes de cotizar, revisa cada medida.** Se omitieron 36 de 55 diferencias
> necesarias. En N023 se confundió otro ancho total con un tramo y se informó
> un exceso de 4,20 m. Había que confirmar cuál de los dos anchos era válido.
>
> **Check each measurement before quoting.** The app missed 36 of 55 required
> calculations. In N023 it counted a competing total as a section and reported
> a 4.20 m overrun. It should have asked which of the two widths was correct.

| Versión / Version | Hechos y decisión / Full match | Decisión / Decision | Cifras erróneas / Wrong numbers | Omitidas / Missed | p50 / p95 |
|---|---:|---:|---:|---:|---:|
| [v6](reports/hundred/v6.jsonl) | 38/100 | 53/100 | 1 | 36/55 | 3.43 / 6.99 s |
| [v7](reports/hundred/v7.jsonl) | 38/100 | 53/100 | 1 | 36/55 | 3.45 / 7.84 s |

Para acertar deben coincidir los valores normalizados, las unidades ausentes,
los roles y sus repeticiones, el estado de la lista, la cantidad declarada y
la decisión con su motivo y diferencia con signo. Los fallos técnicos cuentan.
Tres agentes prepararon por separado 100 mensajes sintéticos en cinco categorías.
No hubo revisión profesional. El resultado no estima la precisión en obras reales.

A full match requires normalized values, missing units, roles, repetitions, list
completeness, declared count, decision, reason and signed difference to agree.
Technical failures count as misses. Three agents independently prepared 100
synthetic messages across five categories. No construction professional reviewed
the labels. Performance on real messages remains unknown.

[Protocolo · Protocol](eval/HUNDRED.md) · [Comparación · Comparison](reports/hundred/summary.md) · [Entorno · Environment](reports/hundred/run.json) · [Regresión · Regression](reports/hundred/regression.jsonl) · [Protección · Safety](reports/hundred/safety.md)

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
| `make eval` | Compara v6 y v7 en 100 mensajes y repite las dos series de regresión. | Compare v6 and v7 on 100 messages and run both regression sets. |
| `make eval-v6` | Repite [v1, v5 y v6](reports/panel/summary.md). | Repeat the 30-message v6 panel. |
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
| 2 | Evaluación antes y después | `make eval`, [100 mensajes](eval/hundred.jsonl), [instrucción compartida](app/prompts/v3.txt), [v6](app/grouping.py), [v7](app/splits.py), [comparación por ID](reports/hundred/summary.md) y [v1 frente a v2](reports/summary.md). |
| 3 | Recuperación si hay RAG | No aplica. La aplicación extrae datos del mensaje del cliente y no consulta documentos externos. |
| 4 | Inyección de prompt | [Cinco casos directos y cinco indirectos](eval/safety.jsonl), [tabla](reports/hundred/safety.md) y [salidas](reports/hundred/safety.jsonl). |
| 5 | Salida estructurada | [Esquema](app/extraction.py), [hechos](app/domain.py), [citas y posiciones](tests/test_source.py) y [límite de correcciones](tests/test_service.py). |
| 6 | Costo y latencia | [Tokens, API por 1 000 mensajes, p50 y p95](reports/hundred/summary.md), [cálculo](eval/metrics.py) y [pruebas](tests/test_metrics.py). |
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
[por tratamiento de listas](eval/FINAL.md), [por contexto](eval/VALIDATION.md), [por agrupación](eval/PANEL.md) y [con 100 mensajes](eval/HUNDRED.md).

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
