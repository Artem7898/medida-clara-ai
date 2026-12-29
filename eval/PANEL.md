# Prueba de generalización · Generalization study

**ES** · La meta es acertar los hechos y la decisión en al menos 24 de 30 mensajes
(80 %). Los errores técnicos, los casos difíciles y las respuestas sin diferencia
siguen en el denominador. Se aplica el [criterio original](PROTOCOL.md). También
se registran por separado las cifras erróneas y las diferencias omitidas.

**EN** · The target is an exact extraction **and** correct decision on at least
24 of 30 messages (80%). No failures or abstentions are removed. The [original
scoring rule](PROTOCOL.md) applies. Both wrong and omitted differences are tracked.

## Datos · Data

[panel.jsonl](panel.jsonl) · SHA-256 `f9838e844fc1e4418c6424c9a8ada1abf43a29cd83c918ca0a1a28bf5de42468`

**ES** · Dos agentes distintos redactaron y etiquetaron 15 mensajes cada uno
sin ver los extractores, sus predicciones ni las demás muestras de evaluación.
Cada grupo tiene tres casos de cada tipo definido para la prueba. Se mezclan
unidades y orden. Las etiquetas tienen comprobaciones automáticas, sin revisión
de un profesional. Se congelan antes de integrar v6. Los ejemplos anteriores,
incluidos los diez cálculos omitidos por v5, solo sirven para desarrollo y regresión.

**EN** · Two separate agents independently wrote and labeled 15 Spanish messages
each, without access to extraction code, predictions or previous evaluation samples.
Each group has three examples per category, with varying units and word order.
Labels were automatically checked and have no professional review. The file is
frozen before integrating v6. Earlier messages, including the ten v5 omissions,
are development and regression material only.

## Comparación · Comparison

**ES** · A es v1, B es v5 y C es v6. Todos usan Qwen2.5 0.5B. B y C reciben la misma
instrucción y esquema. Se comparan en una ejecución con el modelo precargado, una
llamada a la vez, en orden ABC, BCA, CAB rotativo. Para elegir el extractor se
minimizan primero las cifras incorrectas, luego se maximizan los aciertos completos
y las decisiones correctas y se minimiza p95. Las diez pruebas de instrucciones en
conflicto son conocidas y se informan aparte. Se conserva el resultado independientemente
de que alcance la meta. No se ajustará v6 viendo las respuestas de esta muestra.

**EN** · A is v1, B is v5 and C is v6. All run on Qwen2.5 0.5B. B and C share
the same prompt and schema. The preloaded model handles one call at a time with
rotating order ABC, BCA, CAB. Selection minimizes wrong numbers first, then
maximizes fully correct cases and correct decisions and finally minimizes p95.
The ten known conflicting-instruction checks are separate. We retain the measured
result regardless of target attainment, without tuning v6 on these messages.
This synthetic sample does not estimate performance on real jobs.
