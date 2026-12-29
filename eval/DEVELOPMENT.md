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
El registro de [v1](../reports/dev-v1.jsonl) permite revisar D03. La decisión
de pedir aclaración es adecuada, pero el segundo rol es incorrecto. Una respuesta
puede acertar por falta de evidencia de partición y aun así fallar la extracción.
