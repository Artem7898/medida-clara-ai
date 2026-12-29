# Estudio de 100 mensajes · 100-message study

[Datos · Data](hundred.jsonl) · SHA-256 `8243d915ba94dddf66db663d502315644aa67754705315657c2788d9dae9626c`

## Español

Tres agentes distintos prepararon y etiquetaron 35, 35 y 30 mensajes sintéticos
sin acceso al código, las instrucciones de extracción, otras muestras ni las
respuestas del modelo. Se pidieron variantes andinas, caribeñas y del Cono Sur.
No son conversaciones reales ni etiquetas validadas por un especialista.
Se congelan antes de la prueba y no se ajusta v7 a sus resultados.

Cada grupo tiene 20 mensajes. Se incluyen sumas exactas, diferencias de ambos
signos, datos incompletos, otros ejes o posiciones y formatos variados. Para una
división declarada del ancho puede conocerse el número total de tramos aunque
falte la medida de uno. Una medición explícitamente parcial se marca como tal.
Nunca se calcula si faltan tramos.

- `make eval` usa Qwen2.5 0.5B precargado con la misma instrucción, esquema,
  configuración y límites. Se hacen llamadas nuevas en serie. Para ID impares
  se ejecuta v6 y luego v7. Para ID pares se invierte el orden.
- Se aplica el [criterio original](PROTOCOL.md) de hechos y decisión correctos.
  Se mantienen los 100 mensajes y se informa el resultado respecto del 80 %.
  Se minimizan primero las cifras incorrectas y después se maximizan los aciertos
  completos y las decisiones correctas. Si hay empate, se elige v7 solo si supera
  las doce regresiones, por su capacidad de corregir los errores conocidos.
  La latencia se mide por separado.
- P23 y P28 y las diez omisiones anteriores se vuelven a consultar con v7. Las
  diez instrucciones en conflicto se ejecutan con la opción elegida. Ninguna de
  esas 22 respuestas entra en el porcentaje de los 100 mensajes nuevos.
- `make audit` reconstruye las métricas sin inferencia. El panel anterior de
  30 mensajes se reproduce con `make eval-v6`.

## English

Three separate agents wrote and labeled 35, 35 and 30 synthetic messages without
access to the code, extraction prompts, other samples or model responses. They
were asked to vary Spanish usage across the Andes, the Caribbean and the
Southern Cone. These examples have no professional review or field validation.
The data is frozen before testing. v7 will not be tuned on these results.

Each category has 20 messages. They cover exact sums, discrepancies in both
directions, missing information, other axes or positions and varied formats.
An explicit width split can establish the full number of sections even when a
length is missing. An explicitly partial survey is marked partial. No sum is
allowed when sections are missing.

- `make eval` uses a warmed Qwen2.5 0.5B with identical prompt, schema, settings
  and limits. Each run makes fresh serial calls. Odd IDs run v6 first. Even IDs
  run v7 first.
- The [original scoring rule](PROTOCOL.md) requires both facts and decision
  to match. All 100 messages count toward the 80% benchmark. First minimize
  incorrect numbers, then maximize full matches, then correct decisions. In a
  tie prefer v7 only if it passes all twelve regressions, demonstrating recovery
  of the known failures. Latency is measured separately.
- v7 gets new calls on P23, P28 and the ten earlier omissions. The selected
  version then runs the ten conflicting instructions. These 22 answers are
  excluded from the new 100-message score.
- `make audit` reconstructs the results without inference. `make eval-v6`
  reproduces the previous 30-message panel.
