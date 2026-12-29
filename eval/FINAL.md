# Confirmación del análisis de listas

La [segunda evaluación](../reports/holdout/summary.md) dejó 13 errores con B.
La versión original obtuvo 9 aciertos completos y cada tamaño de Qwen con v3
obtuvo 17. La opción de 0.5B ganó por latencia. De las 17 diferencias que
debían mostrarse, v1 dio 5 correctas, 3 incorrectas y omitió 9. Las versiones
v3 de 0.5B y 3B dieron 9 y 7 correctas, respectivamente, sin cifras incorrectas.
La serie ya sirvió para diagnosticar errores y no será otra prueba independiente.

En H05 y H16 se perdieron expresiones que indican el número de partes. En H04
y H08 «en total» describía el número de secciones. En H12 el frente calificaba
un tramo. En H23 la palabra «quedan» introducía una lista parcial. El cambio
que se quiere probar es identificar el alcance de una enumeración y exigir
evidencia textual de que está completa o incompleta. Se mantendrán el mismo
modelo pequeño y la misma instrucción de v3 para aislar este cambio en Python.

## Nueva muestra y criterio previo

Un agente independiente, sin acceso a las predicciones ni al extractor, preparó
[30 mensajes nuevos](final.jsonl) y verificó sus etiquetas por separado. Se fijan
antes de integrar el nuevo código. Durante el desarrollo solo se comprueban
automáticamente la unicidad, la huella y la aritmética de los nuevos casos.
La muestra es sintética, sin validación profesional. No permite extrapolar el
resultado a conversaciones reales ni afirmar significancia estadística.

SHA-256 `8cca1e2522ad453edbfbea785ceb4afb201c0179255ee3b4f80d7568f5ff5da1`

- A usa v1, B usa v3 y C usa v4. En las tres opciones se usa Qwen2.5 0.5B.
  Este informe es independiente de la comparación de tamaños anterior.
- Se precarga el modelo y se rota el orden de las tres opciones por mensaje,
  una solicitud a la vez. Se aplican las [métricas originales](PROTOCOL.md).
- Se conserva el [orden de selección](HOLDOUT.md). Primero se minimizan las
  diferencias erróneas mostradas. Luego se maximizan los aciertos completos
  y las decisiones correctas. En empate se minimiza p95. Se informa también
  cuántas diferencias necesarias se omitieron para detectar el exceso de rechazos.
- La opción elegida se comprueba con las diez instrucciones en conflicto ya
  conocidas, separadas de la evaluación. Se publican todos los resultados.
  No se harán ajustes en función de los nuevos casos antes de publicar esta prueba.
