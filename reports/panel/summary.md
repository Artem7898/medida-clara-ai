# Comparación en la muestra del panel

**Opción elegida · C**. Se priorizan menos diferencias numéricas incorrectas,
luego más aciertos completos, más decisiones correctas y menor p95, en ese orden.
Si todo coincide, se conserva la primera opción en orden alfabético.

[Protocolo](../../eval/PANEL.md) · [Datos de la ejecución](run.json) · [Pruebas de instrucciones en conflicto](safety.md)

| Indicador | [A · v1, 0.5B](A.jsonl) | [B · v5, 0.5B](B.jsonl) | [C · v6, 0.5B](C.jsonl) |
|---|---:|---:|---:|
| **Diferencias numéricas incorrectas** | 4/30 (13.3%) | 0/30 (0.0%) | 0/30 (0.0%) |
| ID de esas diferencias | P11, P15, P17, P20 | ninguno | ninguno |
| **Extracción y decisión correctas** | 8/30 (26.7%) | 26/30 (86.7%) | 28/30 (93.3%) |
| Extracción exacta | 8/30 (26.7%) | 26/30 (86.7%) | 28/30 (93.3%) |
| Decisión correcta | 9/30 (30.0%) | 27/30 (90.0%) | 29/30 (96.7%) |
| Esquema válido al primer intento | 30/30 (100.0%) | 30/30 (100.0%) | 30/30 (100.0%) |
| Intentos con error de fuente | 2 | 0 | 0 |
| Fallos técnicos finales | 1/30 (3.3%) | 0/30 (0.0%) | 0/30 (0.0%) |
| Llamadas | 31 | 30 | 30 |
| Llamadas adicionales | 1 | 0 | 0 |
| Intentos de corrección | 1 | 0 | 0 |
| Tokens de entrada | 6805 | 6687 | 6687 |
| Tokens de salida | 1083 | 1043 | 1043 |
| Intentos sin contador de entrada | 0 | 0 | 0 |
| Intentos sin contador de salida | 0 | 0 | 0 |
| Latencia p50 (ms) | 5902.24 | 5050.13 | 3868.93 |
| Latencia p95 (ms) | 13617.53 | 14548.13 | 12432.68 |
| USD de API externa por 1 000 mensajes | 0 | 0 | 0 |
| Diferencias necesarias omitidas | 8/16 | 3/16 | 1/16 |
| ID de las omisiones | P01, P03, P06, P12, P18, P19, P28, P29 | P06, P09, P28 | P28 |
| Diferencias mostradas | 8 | 13 | 15 |
| Diferencias numéricas correctas | 4 | 13 | 15 |
| ¿Alcanzó 24/30 aciertos completos? | No | Sí | Sí |

Se cuenta una diferencia incorrecta si se muestra un valor distinto del esperado
o se da una cifra cuando correspondía pedir aclaración. Omitir una diferencia
necesaria invalida la decisión. Los fallos siguen en el denominador.

## Cambios sobre los mismos mensajes

A → B cambia el extractor. B → C añade validaciones en Python con la misma instrucción. A → C combina ambos cambios. Se mantiene Qwen2.5 0.5B.
Los cambios se expresan en puntos porcentuales (pp), segunda opción menos primera.

| Cambio | Diferencias incorrectas | Aciertos completos | Extracción | Decisión | Esquema inicial | Fallos técnicos |
|---|---:|---:|---:|---:|---:|---:|
| A → B | -13.3 pp | +60.0 pp | +60.0 pp | +60.0 pp | +0.0 pp | -3.3 pp |
| B → C | +0.0 pp | +6.7 pp | +6.7 pp | +6.7 pp | +0.0 pp | +0.0 pp |
| A → C | -13.3 pp | +66.7 pp | +66.7 pp | +66.7 pp | +0.0 pp | -3.3 pp |

Los cambios por ID exigen tanto la extracción como la decisión correctas.

| Cambio | Pasaron a acertar | Dejaron de acertar | Fallaron en ambas |
|---|---|---|---|
| A → B | P01, P02, P03, P04, P05, P08, P11, P12, P13, P15, P17, P18, P19, P20, P24, P25, P26, P29, P30 | P09 | P06, P23, P28 |
| B → C | P06, P09 | ninguno | P23, P28 |
| A → C | P01, P02, P03, P04, P05, P06, P08, P11, P12, P13, P15, P17, P18, P19, P20, P24, P25, P26, P29, P30 | ninguno | P23, P28 |

## Errores de la opción C

Las diferencias están en milímetros. El guion indica que no hay cifra.

| ID | Motivo esperado | Diferencia esperada | Motivo observado | Diferencia observada | Error |
|---|---|---:|---|---:|---|
| P23 | count_mismatch | — | count_mismatch | — | Partición |
| P28 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |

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
