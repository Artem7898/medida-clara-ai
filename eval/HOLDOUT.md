# Segunda evaluación · protocolo previo

El conjunto original ya se usó para [diagnosticar errores](DIAGNOSTICO.md).
Sus resultados no serán la línea de base de la nueva comparación.

Se reservan 30 mensajes sintéticos nuevos. Un agente distinto escribió textos
y etiquetas, sin ver el extractor nuevo ni sus predicciones. Verificó las medidas
y la aritmética por separado. No hubo revisión de un profesional de obra.
Se congela el archivo antes de programar los cambios. La implementación y la
selección de ejemplos de desarrollo se hacen sin leer esos mensajes. Las pruebas
automáticas solo comprueban identificadores, separación y aritmética.

Huella SHA-256 de [holdout.jsonl](holdout.jsonl)

`0e2976f3404ebbcbcfb2db03e293daeaa1c636e552d6ce4c23b661ea5cab6388`

## Comparación

- A reproduce v1 con Qwen2.5 0.5B. B usa el nuevo extractor con 0.5B.
  C usa ese mismo extractor con Qwen2.5 3B. A → B mide el cambio de extracción
  a modelo fijo. B → C mide el cambio de modelo. A → C mide el cambio conjunto.
- Una llamada a la vez. Se alternan A y B por ID, y C se mide en un bloque
  separado para evitar recargar modelos en cada mensaje. Se precarga cada modelo
  antes de cronometrar. Las latencias entre bloques son descriptivas.
- Se conservan las [definiciones originales](PROTOCOL.md), incluida la exigencia
  de acertar hechos y decisión. También se cuentan diferencias numéricas erróneas
  y fallos técnicos. No se usan IDs, etiquetas ni objetivos en la inferencia.
- Se prefiere la opción con menos diferencias numéricas incorrectas. En empate,
  más casos íntegramente correctos, luego más decisiones correctas y después
  menor p95. La serie de diez instrucciones en conflicto se vuelve a ejecutar
  aparte con la opción elegida. Esa serie ya se conoce y es de regresión.
- Se publican las tres opciones sin rehacer la extracción tras ver los resultados.
  Se trata de una muestra independiente del desarrollo, no de una prueba ciega
  externa ni de una estimación de precisión en obras reales.
