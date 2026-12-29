# Por qué v5 omitió diez cálculos

[English](omissions.en.md) · **Español** · [Documentación](README.md)

En la [prueba anterior de v5](../reports/validation/summary.md), 16 mensajes
permitían calcular la diferencia. Las seis cifras mostradas eran correctas.
En los otros diez casos se pidió una aclaración pese a que el mensaje contenía
los datos necesarios. La diferencia es el ancho indicado menos la suma de los
tramos. Si es positiva, falta esa longitud. Si es negativa, sobra. Cero indica
que coinciden. Una casilla sin cifra indica que no hubo cálculo.

| ID | Qué falló en v5 | Evidencia que usa v6 | Esperado en mm | v6 en vivo en mm |
|---|---|---|---:|---:|
| V02 | Los roles eran correctos, pero la lista parecía incompleta. | «Cubrimos todo el ancho» confirma la lista anterior. | 0 | 0 |
| V03 | La parte corrediza se tomó por otra dimensión y se perdió el reparto. | «Se reparte entre» une la parte fija y la corrediza. La altura queda aparte. | 0 | 0 |
| V06 | El primer tramo pasó a ser un segundo total y los otros perdieron su función. | «A lo ancho va así de borde a borde» introduce la suma. Los 11 m de largo corresponden a otro eje. | 0 | 0 |
| V08 | Se pasó por alto la frase que cerraba la lista. | «Juntos hacen el ancho completo» une 1 240 y 1 960 mm. La suma supera los 3 150 mm. | −50 | −50 |
| V09 | Se perdió el segundo paño y se ignoró el conteo al final. | «Los únicos dos» confirma los dos paños. La altura queda fuera. | +70 | +70 |
| V10 | El 4 de la hoja se tomó por una longitud sin unidad. | «Hoja 4» identifica el documento. Quedan cuatro tramos y el total de 6 m. | −80 | −80 |
| V12 | La función del alero quedó sin aclarar. | El cliente indica que el ancho incluye el alero y describe las dos partes. | −70 | −70 |
| V25 | «A lo ancho» hizo que el primer tramo se tomara por otro total. | El sustantivo «tramos» da sentido a las dos medidas de la frase. | 0 | 0 |
| V26 | El tramo del medio se interpretó como una coordenada. Solo se contaron dos tramos. | En el reparto en tres tramos, «centro» nombra el tramo del medio. | +50 | +50 |
| V27 | Se perdió el reparto y el segundo tramo se tomó por otra dimensión. | «Lo repartieron todo entre» une las partes. El cálculo decimal conserva los 3 mm de exceso. | −3 | −3 |

## Cómo repetir la prueba

- Las [filas originales de v5](../reports/validation/C.jsonl) muestran cinco listas
  incompletas, dos totales en conflicto, una unidad ausente, una relación ambigua
  y un desacuerdo en el número de tramos. Esos fueron los motivos de la respuesta.
  La tabla explica qué interpretación provocó cada uno.
- Ejecuta `make check` para [reprocesar](../tests/test_omissions.py) las respuestas
  guardadas de los 30 casos, incluidos los 16 que requerían una cifra. La prueba reconstruye las diez
  omisiones con v5 y comprueba los hechos y la decisión con v6. Las
  [respuestas de prueba](../tests/v5_validation.json) se conservan al medir de nuevo.
- Ejecuta `make up` y luego `make eval-v6` en otra copia. La
  [regresión en vivo](../reports/panel/regression.jsonl) volvió a consultar el
  modelo para los diez mensajes conocidos. En **10/10** coincidieron los hechos
  y la decisión. Ninguno se cuenta entre los [30 mensajes nuevos](../reports/panel/summary.md).

La [agrupación](../app/grouping.py) y la [evidencia de reparto](../app/layout.py)
usan las palabras que rodean cada medida. Nunca buscan una combinación que haga
cuadrar la suma. Los [contraejemplos](../tests/test_grouping.py) incluyen una lista
parcial cuya suma coincide, una longitud sin unidad, el centro de un poste y una
pregunta sobre el alero. En los cuatro casos hay que pedir una aclaración antes de calcular.

## Qué cambió en mensajes nuevos

Tanto v5 como v6 usaron Qwen2.5 0.5B y la misma instrucción. En el
[panel nuevo](../reports/panel/summary.md), v5 ya acertó 26/30 (86,7 %),
muy por encima de sus 15/30 anteriores. La redacción y la dificultad varían
entre muestras. Solo los dos aciertos adicionales en los mismos mensajes,
**de 26 a 28**, miden la mejora observada respecto de v5. Ninguna de las
dos versiones mostró una cifra errónea en esta prueba.

| ID | v5 y v6 ante el mismo mensaje |
|---|---|
| P06 | v5 encontró totales en conflicto. v6 reconoció los dos tramos de un toldo de 3 900 mm. El 18 identifica el local. Los 1 650 y 2 250 mm suman el ancho. |
| P09 | v5 contó dos tramos. v6 contó los tres tramos, incluido el del centro. Cada mención de 160 cm se cuenta una vez. |
| P23 | Ambas pidieron las tres medidas porque faltaba la última. La etiqueta marca como completo el reparto declarado en tres partes. El programa marca como parcial la lista recibida. El desacuerdo cuenta como fallo aunque la decisión fue correcta. |
| P28 | Ambas tomaron el primer módulo por un segundo total tras una frase que termina en «todo el ancho». Los tramos de 2 500 y 1 750 mm suman 4 250 mm. Se omitió la diferencia de cero. |

Ningún acierto de v5 en el panel se perdió con v6. Los dos fallos se cuentan
en el denominador. El extractor se fijó antes de la evaluación. Por separado,
al reprocesar las 30 respuestas anteriores conocidas, v6 acertó 30/30. Esto
solo comprueba la interpretación del texto guardado. No aporta una estimación
adicional del desempeño en mensajes nuevos.

[Cómo trata v7 los casos P23 y P28](splits.es.md).
