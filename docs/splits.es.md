# P23 y P28 · Qué representa el ancho

[English](splits.en.md) · **Español** · [Documentación](README.md)

Estos casos son fallos conocidos del [panel anterior](../reports/panel/summary.md).
Las etiquetas y las respuestas originales se conservaron. Ninguno de los dos
mensajes se contó en el [estudio nuevo](../reports/hundred/summary.md).

## P23 · Conocer el reparto no implica tener todas las medidas

> El techo del quincho tiene 6 m de ancho en total. Ese ancho se divide en tres tramos. El primero mide 210 cm y el segundo 1,80 m. Me falta medir el último.

En v6, «falta medir» hizo que el reparto se marcara como parcial. El cliente
había descrito el reparto de todo el ancho en tres tramos y enviado dos
longitudes. Fue correcto pedir una aclaración, pero el indicador de reparto
completo no coincidió con el esperado.

En v7, [declared_design](../app/splits.py) comprueba que el mensaje indique cómo
se divide el ancho y cuántas partes hay en esa misma frase. Debe quedar pendiente
la medida de una parte identificable y haber menos tramos medidos que declarados.
Se guarda la frase original como evidencia. La
[verificación de la fuente](../app/source.py) vuelve a comprobarla.

| Campo | v6 | v7 |
|---|---|---|
| Reparto declarado completo | false | true |
| Tramos declarados / longitudes recibidas | 3 / 2 | 3 / 2 |
| Motivo | `count_mismatch` | `count_mismatch` |
| Diferencia | `null` | `null` |

El espacio restante no indica un error ni sirve de medida confirmada.
La aplicación pide las longitudes de los tres tramos. Una medición parcial por sí sola
no demuestra el reparto completo. La regla no se aplica si hay dudas sobre
el recuento o si falta un tramo cuando ya parece haber tantas medidas como tramos.

![P23 con tres tramos declarados, dos medidas y una pregunta](p23.png)

## P28 · Dos módulos cubren todo el ancho

> hola! ancho total de la cubierta 4250mm. los dos módulos juntos cubren todo el ancho: 2.5m el grande y 175cm el chico. pasame precio porfa

En v6, la palabra «ancho» antes de la lista hizo que los 2,5 m se tomaran por
otro total. La expresión «el grande y» rompió el vínculo con el tramo siguiente.
El resultado fue `conflicting_totals` sin cifra.

En v7, [list_context](../app/splits.py) reconoce un grupo de piezas seguido
de un verbo que indica qué cubren y una introducción a la lista. El tamaño
que aparece después de una medida puede referirse a esa misma pieza. Se
conservan el mensaje y las citas originales. Si se indica una altura, una
posición u otro total, se mantiene esa función.

El [cálculo](../app/domain.py) recibe un total y dos tramos. El resultado es
4 250 − (2 500 + 1 750) = **0 mm**. No se buscan combinaciones para que la suma
coincida. Una prueba de regresión comprueba expresamente un exceso de 10 mm.

![P28 con dos tramos que suman el ancho declarado](p28.png)

## Cómo comprobar ambos casos

- `make check` ejecuta [contraejemplos](../tests/test_splits.py) y
  [reprocesa](../tests/test_omissions.py) las respuestas de v6 del panel original.
  Así se aísla el efecto de los cambios en Python.
- `make up` y luego `make eval` vuelven a consultar el modelo para ambos casos
  y diez omisiones anteriores. Revisa las dos primeras filas del
  [archivo de regresión](../reports/hundred/regression.jsonl).
- Los [100 mensajes nuevos](../eval/HUNDRED.md) miden la capacidad de generalizar.
  Acertar estos dos casos conocidos no demuestra una mejora en mensajes nuevos.
