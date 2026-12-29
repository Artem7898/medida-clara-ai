# Qué se puede verificar

Un mensaje en español, un solo techo y el ancho en un solo eje. Solo se suman longitudes
de tramos cuando consta que forman todo el ancho. Un punto de apoyo es una posición.
Una altura, el vuelo de un alero o la distancia al borde pueden corresponder a otra cosa.
Cada medida requiere su propia unidad (m, cm o mm). Conservamos cada mención, incluso
si dos tramos tienen la misma longitud. No suponemos tolerancia.

Ejemplos ficticios de desarrollo, fuera de la evaluación final.

| Mensaje | Resultado esperado |
|---|---|
| El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 80 cm. | Coinciden, 6400 mm |
| El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm. | Faltan 50 mm |
| El techo mide 6,40 m de ancho. La columna está a 5,60 m del borde izquierdo. Hay un alero de 75 cm. | Preguntar qué tramos forman el ancho |
| Ancho total 4 m. Los dos tramos son de 2 m y 2 m. | Contar los dos tramos |
| Ancho total 6,40 m. Los dos tramos miden 5,60 y 75 cm. | Pedir la unidad de 5,60 |
| Necesito un presupuesto para un techo. | Pedir el ancho y los tramos |

La IA interpreta el contexto y devuelve hechos con citas. Python verifica la procedencia
y calcula ancho menos suma con decimales exactos. El contratista contrasta las frases
antes de cotizar. No se evalúan la seguridad estructural ni los precios. No hay búsqueda
externa, imágenes, audio, planos, cuentas, historial ni envío de mensajes.
