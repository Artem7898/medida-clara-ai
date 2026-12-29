# Selección y diagnóstico

En CPU probamos Qwen2.5 Instruct con Ollama 0.11.10. En una prueba abierta con
1.5b, la segunda respuesta reemplazó las medidas por «ancho total», «tramo 1»
y «tramo 2». Pasamos a una lista de objetos con una sola clave por mención.
La clave es la cita literal de la cifra y su unidad, el valor es la etiqueta
elegida por el modelo. Así se puede repetir una clave en objetos diferentes sin
perder el segundo tramo. La declaración de partes también se cita. Python lee
el número de la frase y separa el valor y la unidad sin completar huecos.

Con el formato restringido, tanto 1.5b como 0.5b identificaron los tramos en D01
y D02, pero marcaron como tramo la posición de la columna en D03. Elegimos
0.5b (Q4_K_M, descarga de unos 398 MB) por su menor tamaño y los menores
tiempos observados en esos ejemplos. Estas pruebas exploratorias no son una
comparación controlada ni forman parte de las métricas finales.

Usamos 3 s para conectar localmente, 45 s para leer y 75 s como presupuesto
compartido. En las pruebas iniciales con el modelo pequeño hubo respuestas en
unos segundos y una primera de unos 9 s. Se deja margen para entradas más largas
y equipos diferentes. El arranque carga los pesos fuera de este presupuesto.

Para repetir el diagnóstico con el servicio levantado, ejecuta
`docker compose exec -T app python -m eval.dev v1`.
El registro de [v1](../reports/pilot-v1.jsonl) permite revisar D03. La decisión
de pedir aclaración es adecuada, pero el segundo rol es incorrecto. Una respuesta
puede acertar por falta de evidencia de partición y aun así fallar la extracción.

## Cambio antes de medir

Al revisar D03, el candidato precisó que la distancia desde el borde es una
coordenada y pidió confirmar si el ancho incluye el alero. Para ambas versiones
se protege en Python el caso explícito de un apoyo a una distancia del borde.
Se pregunta por el alero cuando falta la composición del ancho. Se conserva
la respuesta original en `attempts[].model_output` para distinguir lo que
generó el modelo de los hechos validados. También se exige algo más que
«todo el ancho» para justificar una partición y se limita la omisión de cifras.
En las pruebas de etiquetas, «falta» sin contexto confundía la falta de unidad
con una lista parcial. Se acotó antes del experimento. No se cambiaron etiquetas.

La única diferencia experimental es una indicación contextual sobre la distinción
entre posición y longitud en v2. Hipótesis: identificar una medida por las palabras cercanas
puede evitar tomar un apoyo por un tramo cuando cambia el orden del mensaje.
Se repitió el desarrollo con las mismas reglas finales para [v1](../reports/dev-v1.jsonl)
y [v2](../reports/dev-v2.jsonl). El piloto anterior no entra en las métricas.

Un primer borrador de la indicación para v2 colocaba el ancho al final del
ejemplo de posición. En desarrollo D04 quedó sin total porque se etiquetaron
las tres longitudes como tramos. Se ajustó el ejemplo de la indicación antes
de evaluar, sin tocar los mensajes de prueba.
Al mover el total al principio de ese segundo ejemplo, D01 interpretó la última
medida como referencia. La versión definitiva agrega solo una regla al texto
de v1. En desarrollo acertó las seis decisiones, aunque en D03 ambas salidas
crudas todavía dicen «section». La corrección procede de la regla de Python.
