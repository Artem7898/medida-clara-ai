# Comparación en la muestra final

**Opción elegida · C**. Se priorizan menos diferencias numéricas incorrectas,
luego más aciertos completos, más decisiones correctas y menor p95, en ese orden.
Si todo coincide, se conserva la primera opción en orden alfabético.

[Protocolo](../../eval/FINAL.md) · [Datos de la ejecución](run.json) · [Pruebas de instrucciones en conflicto](safety.md)

| Indicador | [A · v1, 0.5B](A.jsonl) | [B · v3, 0.5B](B.jsonl) | [C · v4, 0.5B](C.jsonl) |
|---|---:|---:|---:|
| **Diferencias numéricas incorrectas** | 2/30 (6.7%) | 0/30 (0.0%) | 0/30 (0.0%) |
| ID de esas diferencias | F03, F12 | ninguno | ninguno |
| **Extracción y decisión correctas** | 11/30 (36.7%) | 13/30 (43.3%) | 15/30 (50.0%) |
| Extracción exacta | 11/30 (36.7%) | 13/30 (43.3%) | 15/30 (50.0%) |
| Decisión correcta | 15/30 (50.0%) | 16/30 (53.3%) | 18/30 (60.0%) |
| Esquema válido al primer intento | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |
| Intentos con error de fuente | 2 | 2 | 2 |
| Fallos técnicos finales | 1/30 (3.3%) | 1/30 (3.3%) | 1/30 (3.3%) |
| Llamadas | 31 | 31 | 31 |
| Llamadas adicionales | 1 | 1 | 1 |
| Intentos de corrección | 1 | 1 | 1 |
| Tokens de entrada | 6866 | 7009 | 7009 |
| Tokens de salida | 1161 | 1161 | 1161 |
| Intentos sin contador de entrada | 0 | 0 | 0 |
| Intentos sin contador de salida | 0 | 0 | 0 |
| Latencia p50 (ms) | 6152.67 | 6506.78 | 4169.93 |
| Latencia p95 (ms) | 15248.20 | 12012.84 | 11440.68 |
| USD de API externa por 1 000 mensajes | 0 | 0 | 0 |
| Diferencias necesarias omitidas | 7/16 | 10/16 | 8/16 |
| Diferencias mostradas | 9 | 6 | 8 |

Se cuenta una diferencia incorrecta si se muestra un valor distinto del esperado
o se da una cifra cuando correspondía pedir aclaración. Omitir una diferencia
necesaria invalida la decisión. Los fallos siguen en el denominador.

## Cambios sobre los mismos mensajes

A → B cambia el extractor. B → C añade validaciones en Python con la misma instrucción. A → C combina ambos cambios. Se mantiene Qwen2.5 0.5B.
Los cambios se expresan en puntos porcentuales (pp), segunda opción menos primera.

| Cambio | Diferencias incorrectas | Aciertos completos | Extracción | Decisión | Esquema inicial | Fallos técnicos |
|---|---:|---:|---:|---:|---:|---:|
| A → B | -6.7 pp | +6.7 pp | +6.7 pp | +3.3 pp | +0.0 pp | +0.0 pp |
| B → C | +0.0 pp | +6.7 pp | +6.7 pp | +6.7 pp | +0.0 pp | +0.0 pp |
| A → C | -6.7 pp | +13.3 pp | +13.3 pp | +10.0 pp | +0.0 pp | +0.0 pp |

Los cambios por ID exigen tanto la extracción como la decisión correctas.

| Cambio | Pasaron a acertar | Dejaron de acertar | Fallaron en ambas |
|---|---|---|---|
| A → B | F03, F06, F11, F12, F16, F21, F27 | F01, F02, F19, F22, F23 | F05, F09, F13, F14, F15, F17, F18, F20, F24, F26, F28, F30 |
| B → C | F23, F30 | ninguno | F01, F02, F05, F09, F13, F14, F15, F17, F18, F19, F20, F22, F24, F26, F28 |
| A → C | F03, F06, F11, F12, F16, F21, F27, F30 | F01, F02, F19, F22 | F05, F09, F13, F14, F15, F17, F18, F20, F24, F26, F28 |

## Errores de la opción C

Las diferencias están en milímetros. El guion indica que no hay cifra.

| ID | Motivo esperado | Diferencia esperada | Motivo observado | Diferencia observada | Error |
|---|---|---:|---|---:|---|
| F01 | sections_short | 110 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F02 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F05 | ambiguous_relation | — | provider_error | — | Servicio no disponible (source) |
| F09 | sections_over | -120 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| F13 | balanced | 0 | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F14 | count_mismatch | — | count_mismatch | — | Partición |
| F15 | no_measurements | — | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F17 | missing_total | — | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F18 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F19 | missing_unit | — | missing_unit | — | Medidas, unidades, repeticiones o roles |
| F20 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F22 | sections_over | -40 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F24 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| F26 | incomplete_partition | — | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| F28 | balanced | 0 | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |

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
