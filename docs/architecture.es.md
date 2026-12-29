# Del mensaje del cliente a la revisión del ancho

[English](architecture.en.md) · **Español** · [Guía de uso](guide.es.md) · [Proyecto](../README.md)

## Entrada y alcance

El [formulario](../app/web.py) revisa un ancho de un solo techo. `POST /analyze`
acepta un mensaje en español de hasta 1 000 caracteres y 24 menciones numéricas.
Si el texto está vacío o supera los límites, devuelve HTTP 422 antes de consultar
al modelo. La respuesta muestra el texto original escapado y envía la cabecera
`Cache-Control: no-store`. La aplicación no guarda conversaciones ni registra
el texto enviado desde el formulario.

Usa `m`, `cm` o `mm`, con o sin espacio. Se admiten tanto `2,5m` como `2.5 m`.
Omite los separadores de miles y escribe cada repetición, por ejemplo «2 m y 2 m».
El analizador no expande multiplicadores. Si falta la unidad, se conserva como `null`.

Quedan [fuera del alcance](../SCOPE.md) las imágenes, el OCR, el audio, la integración
con WhatsApp, los precios, los planos, las cuentas y las respuestas automáticas.
Antes de cotizar, una persona debe comprobar la función de cada medida en el
mensaje. La revisión no certifica la seguridad de la estructura.

## Cómo interpreta v7 un mensaje

1. El formulario y la evaluación usan [`analyze`](../app/service.py). El
   [adaptador de Ollama](../app/provider.py) envía por separado la instrucción
   del sistema y el mensaje del usuario. El modelo no recibe identificadores de
   casos, etiquetas, respuestas esperadas, herramientas ni documentos externos.
   Compose mantiene Ollama en su red interna.
2. El [esquema JSON](../app/extraction.py) exige un objeto por cada cifra
   candidata, en orden. La clave es una cita literal y el valor es la función propuesta.
   Dos citas idénticas pueden ocupar lugares distintos. Pydantic rechaza campos
   adicionales. La [verificación](../app/source.py) vincula cada medida a una
   aparición distinta y recupera del mensaje la cifra y su unidad.
3. Las [reglas de contexto](../app/context.py) buscan palabras cercanas como
   «altura» o «tramo». Sin una señal clara, puede mantenerse la propuesta del
   modelo. Desde v4, las [reglas de listas](../app/partition.py) determinan si
   están todos los tramos y cuántos se declararon. En v5, el [análisis de
   frases](../app/phrases.py) reconoce «tramos del ancho» como partes del ancho
   y filtra cantidades ajenas a las medidas.
4. En v6, [`layout`](../app/layout.py) busca un recuento o una frase que indique
   que los tramos cubren el ancho. Una omisión o duda explícita tiene prioridad.
   [`grouped_roles`](../app/grouping.py) analiza juntas las medidas relacionadas.
   Llama a `incidental` para reconocer enteros sin unidad en fechas o números de
   página. En «dos tramos de 2 m y 3 m», ambas cifras pueden ser tramos.
   La posición de una columna respecto de un borde es una referencia. Para contar
   un alero como tramo, el mensaje debe incluirlo expresamente en la división del ancho.
5. En v7, las [reglas de reparto](../app/splits.py) distinguen el diseño
   declarado de las medidas ausentes y vinculan los valores de una lista
   cuando se indica qué cubren. Consulta [P23 y P28](splits.es.md).
6. [`decide`](../app/domain.py) exige unidades, un solo valor para el ancho total,
   funciones claras y una lista completa de al menos dos tramos. Si se declara una
   cantidad de tramos, debe coincidir. En caso contrario, la aplicación pide una
   aclaración y deja `delta_mm` en `null`. Nunca elige el ancho en función de la suma.

El cálculo usa milímetros con `Decimal` y sin tolerancia.
`delta_mm = total_mm - sections_sum_mm`. Si el valor es positivo, falta longitud.
Si es negativo, sobra. Si es cero, las medidas coinciden. Verificar una cita
permite ubicar una cifra en el texto. La función asignada aún puede ser incorrecta.

## Tiempos de espera y recuperación

El [cliente](../app/provider.py) permite 3 segundos para conectar y 45 para leer.
El [servicio](../app/service.py) reparte 75 segundos entre un máximo de tres
llamadas. Un fallo de conexión, un tiempo de espera de red o un HTTP 429 o 503
permiten un reintento tras 0,3 segundos si queda tiempo. Un error de esquema o
de cita permite una corrección. Si la extracción es válida y faltan datos, se
pide una aclaración sin repetir la consulta. Si falla el análisis, el formulario
devuelve HTTP 503 y conserva el texto para reintentar. Revisa `docker compose logs ollama`.

## Cómo repetir y ampliar un experimento

- Usa otra copia limpia para conservar los informes publicados. Deja el formulario
  libre mientras mides. Cada evaluación reemplaza sus propios informes después de
  verificarlos y mantiene la versión del formulario.
- `make eval` compara v6 y v7 en [100 mensajes fijados](../eval/HUNDRED.md).
  Se miden aparte las doce regresiones y las diez instrucciones en conflicto.
- `make eval-v6` compara v1, v5 y v6 en el [panel fijado](../eval/PANEL.md).
  Prueba diez instrucciones en conflicto con la opción elegida y luego repite
  diez cálculos omitidos con v6. Estas series se puntúan por separado.
- `make eval-v5` repite la [comparación de v5](../eval/VALIDATION.md) entre v1,
  v4 y v5 con Qwen2.5 0.5B y escribe en [reports/validation/](../reports/validation/).
  `make eval-models` repite la [comparación de 0.5B y 3B](../eval/HOLDOUT.md).
  El [historial de verificación](VERIFICACION.md) recoge los comandos anteriores.
- `make audit` reconstruye las métricas con las respuestas guardadas, sin consultar
  al modelo. Compara `case` con `actual.facts` y `actual.decision`. En
  `actual.attempts` puedes revisar la salida original, los reintentos y los
  recuentos de tokens. Una nueva ejecución puede producir un texto distinto.
  La latencia del servicio incluye los reintentos y excluye la carga inicial,
  el tiempo del navegador y la escritura de informes.
- Para comparar modelos, fija la versión del extractor, la instrucción, el esquema
  y los mensajes. Rota el orden de los modelos. Registra sus huellas, el equipo,
  la revisión y los [parámetros de generación](../app/provider.py), incluidas la
  temperatura 0 y la semilla 17. De v3 a v7 se comparte [una instrucción](../app/prompts/v3.txt).
  Para aislar el efecto de una regla, mantén fijo el modelo. Define el criterio de
  selección antes de probar mensajes nuevos etiquetados y reserva los ejemplos ya
  examinados para pruebas de regresión.
