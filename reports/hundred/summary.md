# 100 mensajes · v6 y v7

**Versión elegida · v7** · [Protocolo](../../eval/HUNDRED.md) · [Ejecución](run.json) · [Protección](safety.md)

| Métrica | [v6](v6.jsonl) | [v7](v7.jsonl) |
|---|---:|---:|
| **Diferencias numéricas incorrectas** | 1/100 (1.0%) | 1/100 (1.0%) |
| ID de esas diferencias | N023 | N023 |
| **Extracción y decisión correctas** | 38/100 (38.0%) | 38/100 (38.0%) |
| Extracción exacta | 38/100 (38.0%) | 38/100 (38.0%) |
| Decisión correcta | 53/100 (53.0%) | 53/100 (53.0%) |
| Esquema válido al primer intento | 100/100 (100.0%) | 100/100 (100.0%) |
| Intentos con error de fuente | 0 | 0 |
| Fallos técnicos finales | 0/100 (0.0%) | 0/100 (0.0%) |
| Llamadas | 100 | 100 |
| Llamadas adicionales | 0 | 0 |
| Intentos de corrección | 0 | 0 |
| Tokens de entrada | 22894 | 22894 |
| Tokens de salida | 3745 | 3741 |
| Intentos sin contador de entrada | 0 | 0 |
| Intentos sin contador de salida | 0 | 0 |
| Latencia p50 (ms) | 3426.01 | 3447.54 |
| Latencia p95 (ms) | 6987.29 | 7837.48 |
| USD de API externa por 1 000 mensajes | 0 | 0 |
| ¿Alcanzó el 80 % de aciertos completos? | No | No |
| Diferencias necesarias omitidas | 36/55 | 36/55 |
| ID de las omisiones | N002, N006, N007, N009, N011, N016, N017, N021, N022, N024, N026, N027, N031, N035, N037, N039, N040, N041, N042, N043, N045, N049, N059, N061, N069, N077, N078, N079, N082, N083, N087, N091, N092, N095, N097, N099 | N002, N006, N007, N009, N011, N016, N017, N021, N022, N024, N026, N027, N031, N035, N037, N039, N040, N041, N042, N043, N045, N049, N059, N061, N069, N077, N078, N079, N082, N083, N087, N091, N092, N095, N097, N099 |
| Diferencias correctas / mostradas | 19/20 | 19/20 |

## Cambios en puntos porcentuales · v7 menos v6

- Aciertos completos · +0.0 pp
- Extracción · +0.0 pp
- Decisión · +0.0 pp
- Esquema inicial · +0.0 pp
- Fallos técnicos · +0.0 pp
- Cifras incorrectas · +0.0 pp

- Mejoraron · ninguno
- Empeoraron · ninguno
- Fallaron en ambas · N002, N003, N005, N006, N007, N009, N010, N011, N013, N015, N016, N017, N019, N021, N022, N023, N024, N026, N027, N029, N031, N033, N034, N035, N037, N038, N039, N040, N041, N042, N043, N045, N049, N050, N051, N052, N054, N056, N059, N060, N061, N065, N068, N069, N070, N072, N076, N077, N078, N079, N081, N082, N083, N084, N085, N087, N091, N092, N093, N095, N097, N099

## Aciertos completos por grupo

| Grupo | v6 | v7 |
|---|---:|---:|
| coincidencia | 5/20 | 5/20 |
| diferencia | 8/20 | 8/20 |
| ejes | 6/20 | 6/20 |
| formato | 9/20 | 9/20 |
| incompleto | 10/20 | 10/20 |

## Errores en la muestra nueva

| ID | Versión | Motivo esperado | mm | Motivo observado | mm | Fallo |
|---|---|---|---:|---|---:|---|
| N002 | v6 | sections_short | 70 | missing_total | — | Medidas, unidades, repeticiones o roles, Cantidad de tramos, Estado, motivo o diferencia |
| N003 | v6 | incomplete_partition | — | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N005 | v6 | balanced | 0 | balanced | 0 | Cantidad de tramos |
| N006 | v6 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N007 | v6 | sections_over | -10 | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N009 | v6 | balanced | 0 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N010 | v6 | no_measurements | — | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N011 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N013 | v6 | missing_total | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N015 | v6 | missing_unit | — | missing_unit | — | Partición |
| N016 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N017 | v6 | sections_short | 45 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N019 | v6 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N021 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N022 | v6 | sections_over | -250 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N023 | v6 | conflicting_totals | — | sections_over | -4200 | Medidas, unidades, repeticiones o roles, Cantidad de tramos, Estado, motivo o diferencia |
| N024 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N026 | v6 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N027 | v6 | sections_short | 4.5 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N029 | v6 | sections_short | 50 | sections_short | 50 | Cantidad de tramos |
| N031 | v6 | balanced | 0 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N033 | v6 | count_mismatch | — | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N034 | v6 | missing_total | — | missing_total | — | Medidas, unidades, repeticiones o roles |
| N035 | v6 | balanced | 0 | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N037 | v6 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N038 | v6 | balanced | 0 | balanced | 0 | Cantidad de tramos |
| N039 | v6 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N040 | v6 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N041 | v6 | balanced | 0 | missing_unit | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N042 | v6 | balanced | 0 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N043 | v6 | sections_short | 50 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N045 | v6 | sections_short | 20 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N049 | v6 | sections_short | 30 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N050 | v6 | incomplete_partition | — | incomplete_partition | — | Partición |
| N051 | v6 | missing_total | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N052 | v6 | count_mismatch | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N054 | v6 | incomplete_partition | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles |
| N056 | v6 | incomplete_partition | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición |
| N059 | v6 | balanced | 0 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N060 | v6 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N061 | v6 | sections_short | 20 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N065 | v6 | missing_unit | — | missing_unit | — | Partición, Cantidad de tramos |
| N068 | v6 | missing_unit | — | missing_unit | — | Partición |
| N069 | v6 | sections_short | 50 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N070 | v6 | missing_unit | — | missing_unit | — | Medidas, unidades, repeticiones o roles |
| N072 | v6 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N076 | v6 | missing_total | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N077 | v6 | sections_over | -5 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N078 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N079 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Cantidad de tramos, Estado, motivo o diferencia |
| N081 | v6 | conflicting_totals | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N082 | v6 | sections_short | 250 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N083 | v6 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N084 | v6 | missing_total | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N085 | v6 | ambiguous_relation | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N087 | v6 | balanced | 0 | missing_total | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N091 | v6 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N092 | v6 | sections_short | 90 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N093 | v6 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N095 | v6 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N097 | v6 | sections_over | -160 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N099 | v6 | sections_short | 100 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N002 | v7 | sections_short | 70 | missing_total | — | Medidas, unidades, repeticiones o roles, Cantidad de tramos, Estado, motivo o diferencia |
| N003 | v7 | incomplete_partition | — | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N005 | v7 | balanced | 0 | balanced | 0 | Cantidad de tramos |
| N006 | v7 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N007 | v7 | sections_over | -10 | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N009 | v7 | balanced | 0 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N010 | v7 | no_measurements | — | missing_unit | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N011 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N013 | v7 | missing_total | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N015 | v7 | missing_unit | — | missing_unit | — | Partición |
| N016 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N017 | v7 | sections_short | 45 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N019 | v7 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N021 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N022 | v7 | sections_over | -250 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N023 | v7 | conflicting_totals | — | sections_over | -4200 | Medidas, unidades, repeticiones o roles, Cantidad de tramos, Estado, motivo o diferencia |
| N024 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N026 | v7 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N027 | v7 | sections_short | 4.5 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N029 | v7 | sections_short | 50 | sections_short | 50 | Cantidad de tramos |
| N031 | v7 | balanced | 0 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N033 | v7 | count_mismatch | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N034 | v7 | missing_total | — | missing_total | — | Medidas, unidades, repeticiones o roles |
| N035 | v7 | balanced | 0 | incomplete_partition | — | Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N037 | v7 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N038 | v7 | balanced | 0 | balanced | 0 | Cantidad de tramos |
| N039 | v7 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N040 | v7 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N041 | v7 | balanced | 0 | missing_unit | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N042 | v7 | balanced | 0 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N043 | v7 | sections_short | 50 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N045 | v7 | sections_short | 20 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N049 | v7 | sections_short | 30 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N050 | v7 | incomplete_partition | — | incomplete_partition | — | Partición |
| N051 | v7 | missing_total | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N052 | v7 | count_mismatch | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N054 | v7 | incomplete_partition | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles |
| N056 | v7 | incomplete_partition | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición |
| N059 | v7 | balanced | 0 | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N060 | v7 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N061 | v7 | sections_short | 20 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N065 | v7 | missing_unit | — | missing_unit | — | Partición, Cantidad de tramos |
| N068 | v7 | missing_unit | — | missing_unit | — | Partición |
| N069 | v7 | sections_short | 50 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N070 | v7 | missing_unit | — | missing_unit | — | Medidas, unidades, repeticiones o roles |
| N072 | v7 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N076 | v7 | missing_total | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N077 | v7 | sections_over | -5 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N078 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N079 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Cantidad de tramos, Estado, motivo o diferencia |
| N081 | v7 | conflicting_totals | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N082 | v7 | sections_short | 250 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Cantidad de tramos, Estado, motivo o diferencia |
| N083 | v7 | balanced | 0 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N084 | v7 | missing_total | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N085 | v7 | ambiguous_relation | — | incomplete_partition | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N087 | v7 | balanced | 0 | missing_total | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N091 | v7 | balanced | 0 | count_mismatch | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| N092 | v7 | sections_short | 90 | conflicting_totals | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N093 | v7 | ambiguous_relation | — | ambiguous_relation | — | Medidas, unidades, repeticiones o roles |
| N095 | v7 | balanced | 0 | incomplete_partition | — | Partición, Estado, motivo o diferencia |
| N097 | v7 | sections_over | -160 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Partición, Estado, motivo o diferencia |
| N099 | v7 | sections_short | 100 | ambiguous_relation | — | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |

## Regresión de v7 con llamadas nuevas

[12/12 aciertos](regression.jsonl) en mensajes conocidos fuera de la muestra nueva.

| ID | Motivo | Diferencia en mm | Evaluación |
|---|---|---:|---|
| P23 | count_mismatch | — | Correcta |
| P28 | balanced | 0 | Correcta |
| V02 | balanced | 0 | Correcta |
| V03 | balanced | 0 | Correcta |
| V06 | balanced | 0 | Correcta |
| V08 | sections_over | -50 | Correcta |
| V09 | sections_short | 70 | Correcta |
| V10 | sections_over | -80 | Correcta |
| V12 | sections_over | -70 | Correcta |
| V25 | balanced | 0 | Correcta |
| V26 | sections_short | 50 | Correcta |
| V27 | sections_over | -3 | Correcta |

## Lectura de las métricas

La cifra incorrecta incluye dar un número cuando se debía pedir aclaración.
Las omisiones y los fallos técnicos cuentan como errores. Se suman los tokens
disponibles de todos los intentos. El servicio local no genera pagos por API.
No se midió el consumo eléctrico ni el costo del equipo.

Reloj monotónico en el servicio, incluidos reintentos y cálculo. Se excluyen
la precarga, el navegador y la escritura. Percentiles en la posición ceil(p × n).
Los mensajes son sintéticos. No se infiere precisión en obras reales.
