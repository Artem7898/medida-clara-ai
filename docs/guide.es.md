# Cómo revisar el ancho de un techo

[English](guide.en.md) · **Español**

Medida Clara te ayuda a decidir qué medida confirmar antes de cotizar. Ten a mano
el mensaje original del cliente. Revisa un solo techo por vez y escribe en español.

## Abrir el formulario y revisar un mensaje

1. Con la aplicación en marcha, abre [http://127.0.0.1:8000](http://127.0.0.1:8000)
   en la misma computadora. Si la página no abre, pide a quien la instaló que siga
   las [instrucciones de inicio](../README.md).
2. Pega el texto en **«Mensaje del cliente»**. También puedes elegir uno de los tres
   ejemplos. Al elegirlo, se reemplaza el texto que tengas en el cuadro.
3. Pulsa **«Revisar medidas»** una sola vez. Espera mientras veas **«Revisando…»**.
   La primera revisión puede tardar un poco más.
4. Compara la columna **«Fragmento»** con el mensaje original. Comprueba que estén
   todas las medidas y que la función de cada una sea correcta. En el teléfono,
   el resultado aparece debajo del mensaje.
5. Si falta algún dato, selecciona y copia la pregunta con el mouse o el dedo.
   Envíala tú por tu canal habitual. La aplicación no contacta al cliente.

![Formulario abierto con el campo «Mensaje del cliente»](inicio.png)

*Elige un ejemplo o pega un mensaje de hasta 1 000 caracteres y 24 medidas.*

## Cuando las medidas coinciden

Elige **«Coinciden»** o pega este mensaje. Luego pulsa **«Revisar medidas»**.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 80 cm.

![El ancho y la suma de los tramos son de 6 400 mm](coinciden.png)

*Los dos tramos suman 5 600 + 800 = 6 400 mm. La diferencia es de 0 mm.*

Verifica que estas medidas correspondan a la obra. Una suma correcta no garantiza
que se haya medido bien ni que la estructura sea segura.

## Cuando faltan 5 cm

Elige **«Diferencia»** o pega este mensaje. Luego pulsa **«Revisar medidas»**.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm.

![Resultado con 50 mm de diferencia y una pregunta para el cliente](diferencia.png)

*«Faltan 5 cm» indica que los tramos suman 6 350 mm. Faltan 50 mm para llegar a 6 400 mm.*

Puedes enviarle esta pregunta al cliente.

> Los tramos suman 6,35 m y el total indicado es 6,40 m. ¿Qué medida debemos confirmar?

Si ves **«Sobran»**, la suma de los tramos supera el ancho. También en ese caso
hay que confirmar la medida. No cambies el ancho ni repartas la diferencia por tu cuenta.

## Cuando aparece una columna

Elige **«Columna»** o pega este mensaje. Luego pulsa **«Revisar medidas»**.

> El techo mide 6,40 m de ancho. La columna está a 5,60 m del borde izquierdo. Hay un alero de 75 cm.

![La columna figura como referencia y el alero queda por confirmar](columna.png)

*«Referencia» indica que los 5,60 m ubican la columna. Falta una lista completa
de los tramos, por lo que no se muestra una diferencia.*

[Ver la misma revisión en una pantalla angosta](columna-mobile.png)

Las cifras son las mismas que en el ejemplo anterior. Aquí los 5,60 m miden
la distancia desde un borde hasta la columna. No sabemos si el alero forma parte
del ancho total. Antes de sumar, pregunta al cliente lo siguiente.

> ¿El ancho total incluye el alero de 75 cm y qué tramos forman ese ancho?

## Corregir el texto o volver a intentar

- Si ves **«Faltan datos por aclarar»**, lee la pregunta. Si un número viene sin
  unidad, confirma si se refiere a metros, centímetros o milímetros. Escribe
  `m`, `cm` o `mm` junto a cada cifra. Usa coma o punto decimal y evita los
  separadores de miles.
- **Si el resultado no refleja el mensaje**, detente. Por ejemplo, puede que
  una altura figure como tramo o que aparezca una medida de más. Escribe una
  oración para el ancho total y otra para todos los tramos. Conserva las medidas
  originales, incluidas las repetidas.
- Si ves **«No se pudo completar la revisión»**, el texto sigue en el cuadro.
  Espera un momento y pulsa **«Revisar medidas»** de nuevo. Si el problema
  continúa, pide a quien inició la aplicación que revise el servicio local.

Para practicar, vuelve a **«Diferencia»**. Supón que el cliente ya confirmó
que el segundo tramo mide 80 cm. Sustituye 75 cm por 80 cm y vuelve a pulsar
**«Revisar medidas»**. La diferencia debería volver a 0 mm.

![El mensaje sigue en el formulario después de un fallo del servicio](fallo.png)

*Cuando el modelo no está disponible, puedes revisar el texto y volver a intentarlo.*
