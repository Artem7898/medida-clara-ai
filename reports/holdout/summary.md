# Comparación en la muestra reservada

**Opción elegida · B**. Se priorizan menos diferencias numéricas incorrectas,
luego más aciertos completos, más decisiones correctas y menor p95, en ese orden.
Si todo coincide, se conserva la primera opción en orden alfabético.

[Protocolo](../../eval/HOLDOUT.md) · [Datos de la ejecución](run.json) · [Pruebas de instrucciones en conflicto](safety.md)

| Indicador | [A · v1, 0.5B](A.jsonl) | [B · v3, 0.5B](B.jsonl) | [C · v3, 3B](C.jsonl) |
|---|---:|---:|---:|
| **Diferencias numéricas incorrectas** | 3/30 (10.0%) | 0/30 (0.0%) | 0/30 (0.0%) |
| ID de esas diferencias | H12, H22, H27 | ninguno | ninguno |
| **Extracción y decisión correctas** | 9/30 (30.0%) | 17/30 (56.7%) | 17/30 (56.7%) |
| Extracción exacta | 9/30 (30.0%) | 17/30 (56.7%) | 17/30 (56.7%) |
| Decisión correcta | 12/30 (40.0%) | 19/30 (63.3%) | 19/30 (63.3%) |
| Esquema válido al primer intento | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |
| Intentos con error de fuente | 0 | 0 | 0 |
| Fallos técnicos finales | 0/30 (0.0%) | 0/30 (0.0%) | 0/30 (0.0%) |
| Llamadas | 30 | 30 | 30 |
| Llamadas adicionales | 0 | 0 | 0 |
| Intentos de corrección | 0 | 0 | 0 |
| Tokens de entrada | 6413 | 6533 | 6533 |
| Tokens de salida | 1038 | 1032 | 1174 |
| Intentos sin contador de entrada | 0 | 0 | 0 |
| Intentos sin contador de salida | 0 | 0 | 0 |
| Latencia p50 (ms) | 4288.96 | 3764.72 | 10126.93 |
| Latencia p95 (ms) | 6926.07 | 7713.73 | 17322.30 |
| USD de API externa por 1 000 mensajes | 0 | 0 | 0 |

Se cuenta una diferencia incorrecta si se muestra un valor distinto del esperado
o se da una cifra cuando correspondía pedir aclaración. Omitir una diferencia
necesaria invalida la decisión. Los fallos siguen en el denominador.

## Cambios sobre los mismos mensajes

A → B cambia el extractor. B → C cambia el tamaño de Qwen2.5. A → C cambia ambos.
Los cambios se expresan en puntos porcentuales (pp), segunda opción menos primera.

| Cambio | Diferencias incorrectas | Aciertos completos | Extracción | Decisión | Esquema inicial | Fallos técnicos |
|---|---:|---:|---:|---:|---:|---:|
| A → B | -10.0 pp | +26.7 pp | +26.7 pp | +23.3 pp | +0.0 pp | +0.0 pp |
| B → C | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp | +0.0 pp |
| A → C | -10.0 pp | +26.7 pp | +26.7 pp | +23.3 pp | +0.0 pp | +0.0 pp |

Los cambios por ID exigen tanto la extracción como la decisión correctas.

| Cambio | Pasaron a acertar | Dejaron de acertar | Fallaron en ambas |
|---|---|---|---|
| A → B | H07, H09, H10, H11, H14, H19, H22, H27, H29 | H08 | H01, H04, H05, H06, H12, H13, H16, H21, H23, H25, H28, H30 |
| B → C | H01, H21, H28 | H03, H19, H27 | H04, H05, H06, H08, H12, H13, H16, H23, H25, H30 |
| A → C | H01, H07, H09, H10, H11, H14, H21, H22, H28, H29 | H03, H08 | H04, H05, H06, H12, H13, H16, H19, H23, H25, H27, H30 |

## Errores de la opción B

Las diferencias están en milímetros. El guion indica que no hay cifra.

| ID | Motivo esperado | Diferencia esperada | Motivo observado | Diferencia observada | Error |
|---|---|---:|---|---:|---|
| H01 | ambiguous_relation | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| H04 | missing_total | — | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| H05 | balanced | 0 | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| H06 | sections_short | 60 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| H08 | missing_unit | — | missing_unit | — | Medidas, unidades, repeticiones o roles |
| H12 | sections_short | 2 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| H13 | balanced | 0 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| H16 | balanced | 0 | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| H21 | ambiguous_relation | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| H23 | incomplete_partition | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición |
| H25 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| H28 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| H30 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |

## Cómo leer los resultados

Una salida puede cumplir el esquema y fallar al cotejar la fuente. Los intentos de
corrección forman parte de las llamadas adicionales. Se suman los contadores
disponibles de cada intento. Si faltan todos, se indica s/d. Ollama se ejecuta
localmente. No se midieron el consumo eléctrico ni el costo del equipo.

Se midieron 30 mensajes por opción con reloj monotónico, incluidos
los reintentos, las pausas y el cálculo. Se excluyó la precarga del modelo.
Los percentiles usan la posición ceil(p × n) desde 1. A y B alternaron el orden
por ID. C se ejecutó en un bloque aparte. Las latencias son descriptivas.

La muestra es sintética e independiente del desarrollo. No permite concluir
significancia estadística ni estimar el rendimiento en obras reales. Las pruebas
de instrucciones en conflicto se conocen de antemano y se informan por separado.
