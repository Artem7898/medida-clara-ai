# Cómo revisar el ancho de un techo

[English](docs/guide.en.md) · [Español](docs/guide.es.md) · [Documentación](docs/README.md)

Medida Clara te ayuda a decidir qué medida confirmar antes de cotizar. Ten a mano
el mensaje del cliente. Revisa un solo techo por vez.

## Abrir y usar el formulario

1. Cuando la aplicación esté encendida, abre [http://127.0.0.1:8000](http://127.0.0.1:8000)
   en la misma computadora. Si la página no abre, pide a quien la instaló que siga
   el [inicio del proyecto](README.md).
2. Pega el texto en **Mensaje del cliente**. También puedes elegir uno de los tres
   ejemplos. Al elegirlo, el texto que tengas en el cuadro se reemplaza.
3. Pulsa **Revisar medidas** una sola vez. Espera mientras veas **Revisando…**.
   La primera revisión puede tardar un poco más.
4. Lee la columna **Fragmento** junto al texto original. Comprueba que estén
   todas las medidas y que la función de cada una sea correcta. En el teléfono,
   el resultado aparece debajo del mensaje.
5. Si falta algo, copia la pregunta con el mouse o el dedo y envíala tú por tu
   canal habitual. La aplicación no contacta al cliente.

![Formulario abierto y campo Mensaje del cliente](docs/inicio.png)

*Elige un ejemplo o pega un mensaje de hasta 1 000 caracteres y 24 medidas.*

## Cuando las medidas coinciden

Pulsa **Coinciden** o copia este mensaje y revisa las medidas.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 80 cm.

![El ancho y la suma dan 6400 mm](docs/coinciden.png)

*Los dos tramos suman 5 600 + 800 = 6 400 mm. La diferencia es cero.*

Verifica que estas medidas correspondan a la obra. Una suma correcta no garantiza
que se haya medido bien ni que la estructura sea segura.

## Cuando faltan 5 cm

Pulsa **Diferencia** o copia el siguiente mensaje.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm.

![Resultado con 50 mm de diferencia y pregunta para el cliente](docs/diferencia.png)

*Los tramos suman 6 350 mm. Faltan 50 mm para llegar a 6 400 mm. Eso equivale a 5 cm.*

Puedes preguntar al cliente lo siguiente.

> Los tramos suman 6,35 m y el total indicado es 6,40 m. ¿Qué medida debemos confirmar?

Si ves **Sobran**, la suma de los tramos supera el ancho. También hay que confirmar
la medida. No cambies el ancho ni repartas la diferencia por tu cuenta.

## Cuando aparece una columna

Pulsa **Columna** o copia este texto.

> El techo mide 6,40 m de ancho. La columna está a 5,60 m del borde izquierdo. Hay un alero de 75 cm.

![Columna como referencia y alero por confirmar](docs/columna.png)

[Ver la misma revisión en una pantalla angosta](docs/columna-mobile.png)

*La referencia ubica la columna. No hay una lista completa de tramos y no se muestra
una diferencia.*

Aunque los números sean los mismos que en el ejemplo anterior, sumar la posición
y el alero daría una conclusión sin fundamento. Pregunta lo siguiente.

> ¿El ancho total incluye el alero de 75 cm y qué tramos forman ese ancho?

## Corregir el texto o volver a intentar

- **Faltan datos por aclarar**. Lee la pregunta. Si un número viene sin unidad,
  confirma si se refiere a metros, centímetros o milímetros. Escribe la abreviatura
  m, cm o mm junto a cada cifra. Usa coma o punto decimal y evita separadores de miles.
- **El resultado no refleja el mensaje**. Si una altura figura como tramo o aparece
  una medida de más, detente. Escribe una oración para el ancho total y otra
  para todos los tramos. Conserva las medidas originales, incluidas las repetidas.
- **No se pudo completar la revisión**. El texto sigue en el cuadro. Espera un
  momento y pulsa **Revisar medidas** de nuevo. Si el problema continúa, pide a
  quien inició la aplicación que revise el servicio local.

Para practicar la corrección, vuelve a **Diferencia**. Supón que el cliente ya
confirmó que el segundo tramo mide 80 cm. Sustituye 75 cm por 80 cm y vuelve
a pulsar **Revisar medidas**. El nuevo resultado debería indicar que coinciden.

![Mensaje conservado después de un fallo del servicio](docs/fallo.png)

*Cuando el modelo no está disponible, aún puedes revisar el texto y volver a intentar.*
