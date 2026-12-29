# Verificación local · 29 de diciembre de 2026

## Arranque y formulario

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

## Pruebas y correspondencia con los informes

- `make check` en la copia limpia completó 87 pruebas, Ruff, la comprobación de
  formato y Pyright en modo estricto sin errores.
- `make eval` midió en `56591ee` con el árbol limpio. El [registro de la
  ejecución](../reports/run.json) identifica el modelo, los parámetros y los
  datos. El código de `app/` y `eval/` es el mismo que en la copia verificada.
- `make audit` comprobó 60 filas de calidad y 10 de protección. Se reconstruyeron
  las extracciones válidas a partir de las respuestas guardadas y se verificaron
  las decisiones, los indicadores, la selección y ambas tablas. Esto comprueba
  coherencia interna, no que una nueva inferencia dé exactamente el mismo texto.
- `make down` detuvo los servicios sin eliminar el volumen del modelo.

Los fallos de interpretación siguen en [la comparación](../reports/summary.md)
y en [la serie de protección](../reports/safety.md). El uso previsto es una
revisión asistida antes de cotizar, siempre con comprobación humana.
