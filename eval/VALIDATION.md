# Última validación · alcance de los nombres de medida

En [la comparación anterior](../reports/final/summary.md), v4 acertó 15 de
30 mensajes frente a 11 con v1. Aunque las ocho diferencias mostradas fueron
correctas, se omitieron otras ocho. En F01, F02, F19 y F22 hubo regresiones.
«Tramos del ancho» hizo que la palabra «ancho» cambiara la función del primer
tramo. En F05 la cantidad de apoyos sin unidad produjo un rechazo de la fuente.
Para v5 se trabajará en el alcance de esas frases, la distinción entre cantidades
y longitudes y la evidencia de una lista completa. Los mensajes F ya son
conocidos. No se usarán para medir la mejora.

## Condiciones fijadas antes de integrar v5

Se reserva una última [muestra de 30 mensajes](validation.jsonl), escrita por
otro agente sin consultar los resultados, el código de extracción ni las otras
muestras de evaluación. Los mensajes y las etiquetas son sintéticos, con
comprobaciones automáticas y sin validación profesional. Se guarda el resultado
aunque empeore. Tras esta tercera muestra nueva se cierra el desarrollo del
extractor para esta entrega.

SHA-256 `e145d697d76265efb6bf9e5c9ef2bacf609a3076ce8edd2b80a7824cab1be079`

- Se compara A (v1), B (v4) y C (v5) con Qwen2.5 0.5B en los mismos mensajes.
  B y C comparten el esquema y [el texto de instrucciones](../app/prompts/v3.txt).
  Se alterna el orden ABC, BCA y CAB por ID. Hay una precarga fuera del reloj.
- Se mantienen las [métricas](PROTOCOL.md) y [el criterio de selección](HOLDOUT.md).
  Primero cuentan las cifras erróneas, luego los aciertos completos, las decisiones
  y por último p95. Se muestran también las omisiones. Los fallos técnicos siguen
  en el denominador. Las diez pruebas conocidas de instrucciones en conflicto se
  repiten por separado con la opción elegida.
- Esta muestra se usa una vez para comparar y seleccionar la versión de la entrega.
  No es una auditoría externa del ganador ni una estimación de precisión en obras.
  Las diferencias entre muestras no son mejoras atribuibles al extractor.
