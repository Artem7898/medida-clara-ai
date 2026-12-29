# Verificación local · 29 de diciembre de 2026

## Versión de entrega

La [última medición](../reports/validation/run.json) se ejecutó en `ba60d0d`,
con el árbol limpio y Ollama 0.11.10. Se guardaron los resultados en `19a150d`.
El formulario pasó a usar v5 con Qwen2.5 0.5B en `b3edc7b`. Los cambios de
configuración no modificaron el esquema, los mensajes, la instrucción, la
extracción ni las cuentas. La evaluación llama a cada versión por nombre.

| Serie | Comando actual | Revisión medida | Resultados completos | Pruebas de instrucciones |
|---|---|---|---|---|
| Primera | `make eval-original` | `56591ee` | [16 y 15 de 30](../reports/summary.md) | [8/10](../reports/safety.md) |
| Tamaño del modelo | `make eval-models` | `c24c925` | [9, 17 y 17 de 30](../reports/holdout/summary.md) | [10/10](../reports/holdout/safety.md) |
| Listas | `make eval-lists` | `c84200c` | [11, 13 y 15 de 30](../reports/final/summary.md) | [10/10](../reports/final/safety.md) |
| Validación | `make eval` | `ba60d0d` | [8, 11 y 15 de 30](../reports/validation/summary.md) | [10/10](../reports/validation/safety.md) |

Cada serie se midió con el comando llamado `make eval` en su revisión. Los
nombres actuales permiten repetir cualquiera sin sobrescribir las otras tres.
Las muestras de calidad son distintas. La serie de diez instrucciones se repitió
con cada opción elegida y se considera una prueba de regresión.

### Comprobación desde otra copia

Se clonó `b3edc7b` en un directorio nuevo, sin `.env`. Se usó un nombre
de proyecto de Compose separado y un volumen vacío. Había capas de Docker
en caché. `make up` descargó los pesos, preparó el modelo y dejó la página
disponible en el puerto 8000 con HTTP 200. Se confirmó la configuración
`qwen2.5:0.5b` y `v5`.

- Se repitieron los tres ejemplos del [manual](../MANUAL.md) y la corrección
  de 75 a 80 cm en Chromium con Playwright. Se comprobaron el foco, la navegación
  con teclado, la espera y anchos de 320, 375 y 768 píxeles. No se observaron
  errores de JavaScript ni desplazamiento horizontal de la página.
- `make check` completó 128 pruebas. Ruff, el formato y Pyright estricto
  pasaron sin errores.
- `make audit` reconstruyó las cuatro comparaciones. Verificó 330 predicciones
  de calidad y 40 filas de protección. Son 120 mensajes de calidad distintos
  y los mismos 10 mensajes de protección repetidos en cada serie.
- Con Ollama detenido, `make eval` terminó con error y los 29 archivos de
  informes conservaron sus huellas SHA-256. La página devolvió HTTP 503,
  conservó el mensaje y permitió reintentar. Las seis capturas del manual
  coincidieron byte por byte con las obtenidas en esta revisión.
- `make down` detuvo los servicios. La copia siguió limpia.

## Historial de la primera versión

### Arranque y formulario

Se usó una copia limpia de `9da3cb1`, sin archivo `.env` y con un volumen de
modelos nuevo. Ya había capas de Docker en caché. `make up` inició Ollama,
descargó Qwen2.5 0.5B sin intervención, cargó el modelo y dejó el formulario
en [127.0.0.1:8000](http://127.0.0.1:8000) con respuesta HTTP 200. La primera
prueba de arranque había detectado un problema de proxy. La comprobación
de disponibilidad consulta ahora la dirección local explícita de Ollama.

Con Chromium 156 y Playwright se recorrió el [manual](../MANUAL.md) con
el modelo real. Se revisaron las capturas de las respuestas y el texto
del formulario. Estas son las comprobaciones que se pueden repetir.

| Acción | Resultado observado |
|---|---|
| Pulsar Tab hasta el botón y Enter con el campo vacío | El navegador vuelve al campo obligatorio. |
| Enviar **Coinciden** | Se muestran dos tramos y una diferencia de 0 mm. |
| Enviar **Diferencia** | Faltan 5 cm. La pregunta incluye 6,35 y 6,40 m. |
| Cambiar 75 por 80 cm y repetir | La diferencia vuelve a 0 mm. |
| Enviar **Columna** | Aparece «Referencia», sin suma y con una pregunta sobre el alero. |
| Observar el envío | El botón se desactiva, indica «Revisando…» y el foco pasa al resultado. |
| Ver los resultados a 320, 375 y 768 píxeles de ancho | No hubo desplazamiento horizontal de página. |

Después de la medición se detuvo Ollama en el entorno principal. La [pantalla
de recuperación](fallo.png) mostró el texto original y permitió otro intento.
El formulario devolvió HTTP 503. Al ejecutar `make eval` sin el proveedor, la
orden falló y los ocho archivos de informes conservaron sus sumas de verificación.

### Pruebas y correspondencia con los informes

- `make check` en la copia limpia completó 87 pruebas, Ruff, la comprobación de
  formato y Pyright en modo estricto sin errores.
- `make eval` midió en `56591ee` con el árbol limpio. El [registro de la
  ejecución](../reports/run.json) identifica el modelo, los parámetros y los
  datos. El código de `app/` y `eval/` coincidía con el de la primera copia verificada.
- `make audit` comprobó 60 filas de calidad y 10 de protección. Se reconstruyeron
  las extracciones válidas a partir de las respuestas guardadas y se verificaron
  las decisiones, los indicadores, la selección y ambas tablas. Esto comprueba
  coherencia interna, no que una nueva inferencia dé exactamente el mismo texto.
- `make down` detuvo los servicios sin eliminar el volumen del modelo.

Los fallos de interpretación siguen en [la comparación](../reports/summary.md)
y en [la serie de protección](../reports/safety.md). El uso previsto es una
revisión asistida antes de cotizar, siempre con comprobación humana.
