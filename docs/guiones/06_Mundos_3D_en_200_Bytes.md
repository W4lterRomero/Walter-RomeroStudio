# Guion Video 06: ¿Por qué los juegos modernos pesan 150 GB? Yo metí un mundo 3D entero en 200 bytes

- **Duración estimada:** 5 a 5.5 minutos (~780 palabras)
- **Tono:** Conversacional, seguro, curioso (estilo *Veritasium / Fireship* pero cercano y natural).
- **Audio:** Grábalo con el celular (como `New Recording 18.m4a`) a ~15 cm de la boca, sin música de fondo en la PC. Si te equivocas en una línea, haz 1 segundo de silencio y repítela limpia.
- **Video de fondo:** Reutilizaremos tus clips 3K `.mov` + tus mejores tomas de ciudades, autopistas y motos en Viper.io (con el nuevo beat `bgm_energetico.mp3` de fondo).

---

## 0:00 – 0:30 | GANCHO (directo al grano, cero "hola")

Hoy para instalar un juego nuevo tienes que borrar media computadora. Ciento cincuenta gigas. Doscientos gigas. Tres horas descargando... solo para entrar a un mapa.

**[PAUSA 0.5s]**

Pero esto que estás viendo de fondo —un mundo 3D con autopistas, puentes, pilares, físicas y una moto a más de doscientos kilómetros por hora— **no pesa cien gigas**. Ni siquiera pesa cien megas.

El paisaje entero pesa **menos de doscientos bytes**. Y una pista completa con ciudad y rotondas... pesa menos que una foto borrosa de WhatsApp.

Y corre directo en Chrome. Sin descargar nada.

¿Cómo diablos es eso posible... y por qué los estudios gigantes nos siguen obligando a descargar doscientos gigas? Hoy te lo explico sin vueltas.

---

## 0:30 – 1:45 | PUNTO 1: El truco de la receta vs. el pastel congelado

Imagina que quieres mandarle un pastel a un amigo.

Tienes dos opciones.
La primera es meter el pastel entero en una caja gigantesca, congelarlo y enviarlo en camión. Eso es exactamente lo que hace un juego AAA moderno.

Te mandan millones de polígonos ya horneados, miles de texturas en 4K sin comprimir y gigas de audio en doce idiomas que nunca vas a usar. Por eso el archivo explota a ciento cincuenta gigas.

**[PAUSA 0.5s]**

La segunda opción es mandar **la receta en un mensaje de texto**.

Tres líneas. *"Harina, azúcar, veinte minutos al horno"*. Pesa menos de un kilobyte... y cuando llega a la casa de tu amigo, el pastel se hornea en el momento.

En desarrollo 3D eso se llama **generación procedural**. Y es el secreto detrás de lo que estás viendo en pantalla.

---

## 1:45 – 3:05 | PUNTO 2: Qué hay realmente dentro de esos 200 bytes

Cuando tú ves un horizonte 3D lleno de edificios, montañas o islas flotantes en un motor procedural como este que estoy programando en el navegador, el archivo **no guarda ni un solo triángulo**.

Solo guarda cinco datos en texto plano: el tipo de paisaje, una semilla numérica, el radio, la altura y el color. Literalmente menos de doscientos bytes de JSON.

Y pasa lo mismo con las carreteras y las pistas extremas.

En vez de guardar un modelo 3D pesadísimo de cada puente, cada pilar y cada túnel... solo guardas **unos cuantos puntos de una curva matemática** —splines 3D— junto con la altura y el peralte.

Cuando abres el mapa, el navegador lee esos cincuenta kilobytes de texto, calcula las curvas y construye las autopistas, los dobles pilares, las rotondas y los pasos peatonales **al vuelo en menos de un segundo**.

Incluso toda la red de calles y aceras se fusiona matemáticamente en **un solo objeto** para que la tarjeta gráfica lo dibuje de un solo golpe —un solo *draw call*— y corra fluido hasta en una laptop normal.

---

## 3:05 – 4:10 | PUNTO 3: Entonces, ¿por qué los juegos AAA no hacen esto?

Aquí viene la verdad incómoda.

No es que los ingenieros de los estudios grandes no sepan hacer esto. Claro que saben. El problema es otro: **el fotorrealismo artesanal y las prisas**.

Si quieres que cada ladrillo de una calle tenga un grafiti único pintado a mano por un artista y texturas escaneadas con láser en 8K, necesitas guardar esa información píxel por píxel. Las matemáticas puras no pueden adivinar ese grafiti exacto.

Además, optimizar y comprimir cuesta tiempo y dinero. Y muchas veces, las empresas prefieren que tú compres otro disco duro antes que retrasar el lanzamiento tres meses para limpiar cincuenta gigas de basura.

**[PAUSA 0.5s]**

Pero cuando tu objetivo no es presumir poros de la piel en 8K, sino **velocidad, creatividad y que cualquiera pueda entrar a jugar con un clic**... guardar matemáticas en vez de gigas cambia las reglas por completo.

---

## 4:10 – 5:10 | CIERRE (curiosidad stealth + pregunta para comentarios)

Piénsalo: en un mundo donde un mapa entero pesa cincuenta kilobytes, puedes crear una pista loca en cinco minutos, mandarle un link a un amigo... y en dos segundos ya están los dos corriendo en el mismo servidor, sin instalar nada y sin borrar ningún juego de su disco.

Todavía lo estoy construyendo y puliendo —porque si entran cien personas ahorita probablemente explote mi servidor—, pero me vuela la cabeza lo lejos que se puede llegar hoy corriendo 3D y físicas reales directo en una pestaña del navegador.

Ahora dime tú en los comentarios: **¿cuál es el juego que más espacio te ha robado en el disco duro y terminaste borrando por rabia?**

Los leo a todos abajo. Y si te gusta ver cómo se construye un motor 3D indie desde cero sin humo, suscríbete que el próximo experimento va a romper todas las leyes de la física.

Nos vemos en el próximo.
