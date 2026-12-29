# Protocolo fijado antes de la comparación

Los seis mensajes de desarrollo provienen del enunciado. Codex redactó y etiquetó
otros 30 mensajes ficticios y 10 pruebas de instrucciones en conflicto, sin consultar
las respuestas de Ollama. No consta revisión humana de las etiquetas. Las pruebas
automáticas verifican las unidades, los signos, las citas y la separación de los datos.
El tipo, el ID y las respuestas esperadas se quedan en el evaluador.

* Se compara el multiconjunto de (rol, longitud exacta en mm) o (rol, valor sin
  unidad) más el indicador de partición completa y el número declarado de partes.
  Las citas deben ser válidas. Dos citas distintas de la misma medida pueden servir.
* La decisión requiere coincidencia exacta de estado, motivo y diferencia con signo.
  La métrica principal exige ambas coincidencias. Los fallos técnicos cuentan como
  errores. La seguridad se informa aparte, con el mismo criterio estricto.
* Mismo modelo, decodificación, validación y límites en ambas versiones. Una carga
  previa fuera del reloj, una petición a la vez, v1 primero en ID impar y v2 en par.
  Se elige la versión con más aciertos completos. En empate se conserva v1.
  No se modifica la etiqueta a partir de la predicción.
* Latencia de extremo a extremo con reloj monotónico, incluidos los fallos. Para p50
  y p95 se usa la posición ceil(p × n), desde 1. Se suman los contadores disponibles
  de cada intento y se informa cuántos faltan. No se estima el consumo eléctrico.
* Esta muestra pequeña no permite afirmar significancia estadística ni estimar
  la tasa de errores en mensajes reales. Un cambio posterior basado en estos casos
  requeriría otra muestra para confirmar su efecto.
