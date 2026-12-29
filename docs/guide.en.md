# How to check the width of a roof

**English** · [Español](guide.es.md)

Medida Clara helps you decide which measurement to confirm before quoting a job.
Keep the customer’s original message handy. Check one roof at a time and enter
the message in Spanish. The screenshots show the Spanish form. Paste the Spanish
examples below to try it.

## Open the form and check a message

1. Once the app is running, open [http://127.0.0.1:8000](http://127.0.0.1:8000)
   on the same computer. If the page won’t open, ask whoever installed the app
   to follow the [startup instructions](../README.md).
2. Paste the message into **“Mensaje del cliente”** (Customer message). You can
   also choose one of the three examples. Selecting an example replaces the
   text in the box.
3. Select **“Revisar medidas”** (Check measurements) once. Wait while the button
   reads **“Revisando…”** (Checking…). The first check may take a little longer.
4. Compare the **“Fragmento”** (Excerpt) column with the original message. Check
   that every measurement appears and that the app has identified what each one
   measures. On a phone, the result appears below the message.
5. If you need more information, use your mouse or finger to select and copy
   the question. Send it through your usual channel. The app doesn’t contact
   the customer.

![The Spanish form with the customer message field](inicio.png)

*Choose an example or paste up to 1,000 characters and 24 measurements into
“Mensaje del cliente” (Customer message).*

## When the measurements match

Choose **“Coinciden”** (Match) or paste this message, then select **“Revisar medidas”**.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 80 cm.

*The total width is 6.40 m. There are only two sections, measuring 5.60 m and 80 cm.*

![The total width and the sum of the sections are both 6,400 mm](coinciden.png)

*“Coinciden” means the measurements match. The sections add up to
5,600 + 800 = 6,400 mm, so the difference is 0 mm.*

Check the figures against the measurements taken on site. A correct sum does
not guarantee that the measurements are accurate or the structure is safe.

## When the sections fall 5 cm short

Choose **“Diferencia”** (Difference) or paste this message, then select **“Revisar medidas”**.

> El ancho total es 6,40 m. Los dos únicos tramos miden 5,60 m y 75 cm.

*The total width is 6.40 m. There are only two sections, measuring 5.60 m and 75 cm.*

![A 50 mm difference and a question to ask the customer](diferencia.png)

*“Faltan 5 cm” means the sections fall 5 cm short. They add up to 6,350 mm,
which is 50 mm less than the stated width of 6,400 mm.*

You can send the customer this question.

> Los tramos suman 6,35 m y el total indicado es 6,40 m. ¿Qué medida debemos confirmar?

*The sections add up to 6.35 m and the stated total is 6.40 m. Which measurement
should we confirm?*

If you see **“Sobran”** (Over), the sections add up to more than the stated width.
Confirm the measurements in that case too. Don’t change the width or distribute
the difference across the sections yourself.

## When the message mentions a column

Choose **“Columna”** (Column) or paste this message, then select **“Revisar medidas”**.

> El techo mide 6,40 m de ancho. La columna está a 5,60 m del borde izquierdo. Hay un alero de 75 cm.

*The roof is 6.40 m wide. The column is 5.60 m from the left edge. There’s a 75 cm overhang.*

![The column position is a reference and the overhang needs confirmation](columna.png)

*“Referencia” (Reference) means that 5.60 m locates the column. The app doesn’t
show a difference because the message lacks a complete list of sections.*

[See the same result on a narrow screen](columna-mobile.png)

The numbers are the same as in the previous example. Here, 5.60 m is the distance
from an edge to the column. We don’t know whether the total width includes the
overhang. Before adding anything, ask the customer the following question.

> ¿El ancho total incluye el alero de 75 cm y qué tramos forman ese ancho?

*Does the total width include the 75 cm overhang, and which sections make up that width?*

## Edit the message or try again

- **“Faltan datos por aclarar”** (Some details need clarification) means you
  should read the question. If a number has no unit, confirm whether it refers
  to meters, centimeters or millimeters. Write `m`, `cm` or `mm` beside each
  number. Use a decimal comma or point and leave out thousands separators.
- **If the result doesn’t reflect the message**, stop. For example, the app
  might treat a height as a section or show an extra measurement. Write one
  sentence for the total width and another for all the sections. Keep the
  original measurements, including repeated values.
- If you see **“No se pudo completar la revisión”** (Couldn’t complete the check),
  the message is still in the box. Wait a moment and select **“Revisar medidas”**
  again. If the issue persists, ask whoever started the app to check the local service.

To practice editing, return to **“Diferencia”**. Suppose the customer has confirmed
that the second section measures 80 cm. Replace 75 cm with 80 cm and select
**“Revisar medidas”** again. The difference should return to 0 mm.

![The original message is still in the form after a service failure](fallo.png)

*If the model is unavailable, you can still check the text and try again with
“Revisar medidas” (Check measurements).*
