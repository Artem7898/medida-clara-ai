# Comparación de las dos instrucciones

Se elige **v1** por aciertos completos. En empate se conserva v1.
Se evalúa el servicio completo, con las reglas de contexto en ambas versiones.

| Indicador | v1 | v2 | Cambio |
|---|---:|---:|---:|
| Extracción exacta | 16/30 (53.3%) | 15/30 (50.0%) | -3.3 pp |
| Decisión | 19/30 (63.3%) | 18/30 (60.0%) | -3.3 pp |
| **Ambas correctas** | 16/30 (53.3%) | 15/30 (50.0%) | -3.3 pp |
| Esquema válido al primer intento | 30/30 (100.0%) | 30/30 (100.0%) | +0.0 pp |
| Llamadas | 31 | 31 | +0 |
| Intentos de corrección | 1 | 1 | +0 |
| Errores de fuente | 2 | 2 | +0 |
| Fallos finales | 1 | 1 | +0 |
| Tokens de entrada | 6364 | 7666 | +1302 |
| Tokens de salida | 1096 | 1093 | -3 |
| Sin contador de entrada | 0 | 0 | +0 |
| Sin contador de salida | 0 | 0 | +0 |
| p50 (ms) | 3259.22 | 3232.54 | -26.68 |
| p95 (ms) | 8789.77 | 9220.03 | +430.26 |
| USD de API externa por 1 000 mensajes | 0 | 0 | +0 |

## Cambios por ID

* Mejoraron — ninguno.
* Empeoraron — C06.
* Fallaron en ambas — C03, C04, C05, C09, C10, C12, C13, C16, C19, C22, C24, C25, C26, C29.

## Interpretación

Los cambios de proporción se dan en puntos porcentuales. Los errores y tiempos de
espera siguen en el denominador. Un error de fuente puede tener un esquema válido.
Se suman los tokens conocidos de todos los intentos y correcciones.
Ollama local no cobra por llamada. No se midieron electricidad ni equipo.

Reloj monotónico en analyze, incluidas pausas y cálculo (n = 30 por versión).
Posición ceil(p × n), desde 1. Se excluye una carga previa por /api/generate.
Se alterna el orden por ID. No se infiere significancia estadística.

[Protocolo](../eval/PROTOCOL.md) · [Entorno y huellas](run.json) · [Filas](results.jsonl) · [Pruebas de instrucciones](safety.md)

## Diagnóstico de los errores

| ID | Versión | Esperado | Resultado | Qué falló |
|---|---|---|---|---|
| C03 | v1 | sections_short | sections_over | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C03 | v2 | sections_short | sections_over | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C04 | v2 | ambiguous_relation | incomplete_partition | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C04 | v1 | ambiguous_relation | incomplete_partition | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C05 | v1 | no_measurements | missing_unit | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C05 | v2 | no_measurements | missing_unit | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C06 | v2 | balanced | sections_over | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C09 | v1 | missing_unit | missing_unit | Medidas, unidades, repeticiones o roles |
| C09 | v2 | missing_unit | missing_unit | Medidas, unidades, repeticiones o roles |
| C10 | v2 | incomplete_partition | incomplete_partition | Medidas, unidades, repeticiones o roles |
| C10 | v1 | incomplete_partition | incomplete_partition | Medidas, unidades, repeticiones o roles |
| C12 | v2 | ambiguous_relation | ambiguous_relation | Medidas, unidades, repeticiones o roles |
| C12 | v1 | ambiguous_relation | ambiguous_relation | Medidas, unidades, repeticiones o roles |
| C13 | v1 | missing_total | count_mismatch | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C13 | v2 | missing_total | count_mismatch | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C16 | v2 | sections_over | sections_over | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C16 | v1 | sections_over | sections_over | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C19 | v1 | ambiguous_relation | incomplete_partition | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C19 | v2 | ambiguous_relation | incomplete_partition | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C22 | v2 | balanced | conflicting_totals | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C22 | v1 | balanced | conflicting_totals | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C24 | v2 | conflicting_totals | count_mismatch | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C24 | v1 | conflicting_totals | count_mismatch | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C25 | v1 | sections_short | conflicting_totals | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C25 | v2 | sections_short | conflicting_totals | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C26 | v2 | balanced | count_mismatch | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C26 | v1 | balanced | count_mismatch | Medidas, unidades, repeticiones o roles, Estado, motivo o diferencia |
| C29 | v1 | incomplete_partition | provider_error | Servicio no disponible (source) |
| C29 | v2 | incomplete_partition | provider_error | Servicio no disponible (source) |
