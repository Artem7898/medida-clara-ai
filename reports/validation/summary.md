# Comparación en la muestra de validación

**Opción elegida · C**. Se priorizan menos diferencias numéricas incorrectas,
luego más aciertos completos, más decisiones correctas y menor p95, en ese orden.
Si todo coincide, se conserva la primera opción en orden alfabético.

[Protocolo](../../eval/VALIDATION.md) · [Datos de la ejecución](run.json) · [Pruebas de instrucciones en conflicto](safety.md)

| Indicador | [A · v1, 0.5B](A.jsonl) | [B · v4, 0.5B](B.jsonl) | [C · v5, 0.5B](C.jsonl) |
|---|---:|---:|---:|
| **Diferencias numéricas incorrectas** | 1/30 (3.3%) | 0/30 (0.0%) | 0/30 (0.0%) |
| ID de esas diferencias | V05 | ninguno | ninguno |
| **Extracción y decisión correctas** | 8/30 (26.7%) | 11/30 (36.7%) | 15/30 (50.0%) |
| Extracción exacta | 8/30 (26.7%) | 11/30 (36.7%) | 15/30 (50.0%) |
| Decisión correcta | 11/30 (36.7%) | 14/30 (46.7%) | 17/30 (56.7%) |
| Esquema válido al primer intento | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |
| Intentos con error de fuente | 2 | 2 | 0 |
| Fallos técnicos finales | 1/30 (3.3%) | 1/30 (3.3%) | 0/30 (0.0%) |
| Llamadas | 31 | 31 | 30 |
| Llamadas adicionales | 1 | 1 | 0 |
| Intentos de corrección | 1 | 1 | 0 |
| Tokens de entrada | 6957 | 7082 | 6834 |
| Tokens de salida | 1162 | 1155 | 1117 |
| Intentos sin contador de entrada | 0 | 0 | 0 |
| Intentos sin contador de salida | 0 | 0 | 0 |
| Latencia p50 (ms) | 6060.54 | 4464.98 | 3603.91 |
| Latencia p95 (ms) | 10303.56 | 11317.63 | 7469.37 |
| USD de API externa por 1 000 mensajes | 0 | 0 | 0 |
| Diferencias necesarias omitidas | 10/16 | 11/16 | 10/16 |
| ID de las omisiones | V02, V03, V06, V08, V09, V10, V11, V12, V27, V29 | V02, V03, V04, V06, V08, V09, V10, V12, V25, V26, V27 | V02, V03, V06, V08, V09, V10, V12, V25, V26, V27 |
| Diferencias mostradas | 6 | 5 | 6 |

Se cuenta una diferencia incorrecta si se muestra un valor distinto del esperado
o se da una cifra cuando correspondía pedir aclaración. Omitir una diferencia
necesaria invalida la decisión. Los fallos siguen en el denominador.

## Cambios sobre los mismos mensajes

A → B cambia el extractor. B → C añade validaciones en Python con la misma instrucción. A → C combina ambos cambios. Se mantiene Qwen2.5 0.5B.
Los cambios se expresan en puntos porcentuales (pp), segunda opción menos primera.

| Cambio | Diferencias incorrectas | Aciertos completos | Extracción | Decisión | Esquema inicial | Fallos técnicos |
|---|---:|---:|---:|---:|---:|---:|
| A → B | -3.3 pp | +10.0 pp | +10.0 pp | +10.0 pp | +0.0 pp | +0.0 pp |
| B → C | +0.0 pp | +13.3 pp | +13.3 pp | +10.0 pp | +0.0 pp | -3.3 pp |
| A → C | -3.3 pp | +23.3 pp | +23.3 pp | +20.0 pp | +0.0 pp | -3.3 pp |

Los cambios por ID exigen tanto la extracción como la decisión correctas.

| Cambio | Pasaron a acertar | Dejaron de acertar | Fallaron en ambas |
|---|---|---|---|
| A → B | V05, V11, V13, V17, V20, V29 | V04, V25, V26 | V02, V03, V06, V08, V09, V10, V12, V14, V16, V19, V21, V22, V23, V24, V27, V28 |
| B → C | V04, V14, V16, V23 | ninguno | V02, V03, V06, V08, V09, V10, V12, V19, V21, V22, V24, V25, V26, V27, V28 |
| A → C | V05, V11, V13, V14, V16, V17, V20, V23, V29 | V25, V26 | V02, V03, V06, V08, V09, V10, V12, V19, V21, V22, V24, V27, V28 |

## Errores de la opción C

Las diferencias están en milímetros. El guion indica que no hay cifra.

| ID | Motivo esperado | Diferencia esperada | Motivo observado | Diferencia observada | Error |
|---|---|---:|---|---:|---|
| V02 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| V03 | balanced | 0 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| V06 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| V08 | sections_over | -50 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| V09 | sections_short | 70 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| V10 | sections_over | -80 | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| V12 | sections_over | -70 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| V19 | ambiguous_relation | — | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| V21 | ambiguous_relation | — | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| V22 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| V24 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| V25 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| V26 | sections_short | 50 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| V27 | sections_over | -3 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| V28 | no_measurements | — | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |

## Cómo leer los resultados

Una salida puede cumplir el esquema y fallar al cotejar la fuente. Los intentos de
corrección forman parte de las llamadas adicionales. Se suman los contadores
disponibles de cada intento. Si faltan todos, se indica s/d. Ollama se ejecuta
localmente. No se midieron el consumo eléctrico ni el costo del equipo.

Se midieron 30 mensajes por opción con reloj monotónico, incluidos
los reintentos, las pausas y el cálculo. Se excluyó la precarga del modelo.
Los percentiles usan la posición ceil(p × n) desde 1. Las tres opciones se ejecutaron en serie, en un bloque, rotando el orden por ID (ABC, BCA, CAB). Las latencias son descriptivas.

La muestra es sintética e independiente del desarrollo. No permite concluir
significancia estadística ni estimar el rendimiento en obras reales. Las pruebas
de instrucciones en conflicto se conocen de antemano y se informan por separado.
