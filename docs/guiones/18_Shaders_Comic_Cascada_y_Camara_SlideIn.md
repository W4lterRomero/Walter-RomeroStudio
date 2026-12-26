# Video 18 — Shaders Cómic, Cascada de Siluetas y Cámara `slideIn()` (Guion Completo)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\18_Shaders_Comic_Cascada_y_Camara_SlideIn\`
- **Ramas reales:**
  - Shaders (`halftone`, `kuwahara`, `dither`), **Rim/Fresnel + resaltado en cascada** (`2a92813`) y **`GrassMaterial`**: **`origin/main`** (`092a197`)
  - Cámara **`slideIn()`**: **`WalterCPN`** (`3134139`, **+54 commits sobre `origin/main`**, 0 atrás)
- **Duración estimada:** ~5:05–5:25 leído → **~4:40–5:00 min finales** tras `silenceremove`
- **Estado de honestidad:** **100% honesto.** Secuela visual del Video 09 (**NO repite Van Gogh ni Rayos X + Sniper**). Aclara explícitamente que "cascada" es **prioridad en cascada de siluetas** (NO una cascada de agua) y que `slideIn()` vive en `WalterCPN`, adelantada 54 commits a `origin/main`.
- **Títulos borrador (1 sola idea fuerte):**
  - **A:** `Cómic real en Chrome, pasto de 1 triángulo y una cámara que no brinca`
  - **B:** `Dejamos de "hacerlo bonito" y arreglamos por qué tu 3D marea`

---

## 2. Guion completo palabra por palabra (~730 palabras de locución limpia)

### [0:00 – 0:20] GANCHO — Cuando el estilo se vuelve ruido
**[PANTALLA: Toma de cómic CMYK limpio → corte a pasto en movimiento → corte a cámara golpeando un marco de puerta en versión vieja (brinco seco) vs `slideIn()` suave]**

En el video pasado viste cómo cambiamos un mapa entero sin meter más polígonos.
Hoy es la parte que nadie te enseña: cuando ya tienes **cómic real, óleo y pasto por todos lados**… la escena empieza a gritar y la cámara empieza a marear.

Así que me metí a resolver tres cosas muy concretas: que los filtros parezcan imprenta de verdad, que puedas **apagar a tus aliados con una tecla**, y que cruzar una puerta deje de pegarte un latigazo en la pantalla.

---

### [0:20 – 1:25] Halftone CMYK, Kuwahara y Dither (sin repetir Van Gogh) `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: `ArtSettings.ts` → `halftone` alternando `Puntos`/`Líneas` y ángulos CMYK `15° / 75° / 0° / 45°` → cambio a `kuwahara` (`25/49/81`) → cambio rápido a `dither` Bayer + barra de Chrome visible 2s]**

**[INICIO CLIP TIKTOK/SHORT #1 · ~25s]**
Casi todos los filtros de "cómic" en la web solo ponen puntitos negros encima de la imagen y listo.
Aquí en **`halftone`** separamos las **cuatro placas reales de imprenta CMYK** con sus ángulos clásicos: cian a **quince grados**, magenta a **setenta y cinco**, amarillo a **cero** y negro a **cuarenta y cinco**.
Encima puedes elegir puntos o líneas y ajustar cómo cambia el tamaño según la profundidad, desde **uno hasta quinientos metros**.
**[FIN CLIP TIKTOK/SHORT #1]**

Si quieres algo más pictórico, **`kuwahara`** —clásico o anisotrópico— te deja subir el muestreo entre veinticinco, cuarenta y nueve y **ochenta y uno**, estirando la pincelada y recuperando detalle justo en los bordes.
Y cuando buscas estilo retro puro de consola vieja, **`dither`** con matriz Bayer recorta la paleta en vivo para que cada sombra parezca tramada a mano.

Pero apenas enciendes cualquiera de estos estilos sobre un campo abierto, te topas con el primer cuello de botella del navegador: **el pasto**.

---

### [1:25 – 2:10] Un triángulo por hoja
**[PANTALLA: Zoom cercano al pasto moviéndose con doble onda de viento + `uGrowDuration` creciendo por distancia + contador visual `1 triángulo = 1 hoja`]**

Un mapa estilizado se ve triste si el suelo es una alfombra verde plana.
Pero si metes miles de matas de pasto tradicionales, Chrome te mira mal y caen los fotogramas.

Así que en **`GrassMaterial`** cada hoja de pasto es literalmente **un solo triángulo**.
Compartido por grupos instanciados, sin duplicar vértices ni matrices, con viento de doble onda y crecimiento animado por distancia.
Pasas de una plancha verde muerta a un campo que respira… gastando una miseria de geometría.

---

### [2:10 – 3:18] La "cascada" que no es agua: prioridad de siluetas `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: Escena con varios personajes y props → pulsar tecla `X` → aliados desaparecen en modo `hidden` (`2a92813`) mientras objetivo queda en rejilla neón con prioridad `100`]**

Ahora viene el lío grande: si ya tienes cómic o óleo y pasto por todas partes, en una partida rápida **no sabes a quién mirar**.

Y ojo con el nombre, porque suena a río y no tiene nada que ver: cuando digo **resaltado en cascada** en este código, hablo de **prioridad en cascada de siluetas**, no de una cascada de agua.

**[INICIO CLIP TIKTOK/SHORT #2 · ~25s]**
En **`RimSettings`** cada cosa tiene una prioridad del **cero al cien**, cinco modos de selección —un objeto, los del mismo tipo, los otros, lo seleccionado o todo—, tres estilos de borde, rejilla o relleno, y cuatro reglas distintas para cuando miras normal o pulsas la tecla **`X`**.
La que agregamos último es mi favorita: el modo **`hidden`**.
Pulsas **`X`** en medio del caos… el fondo se apaga y desatura, y **los aliados desaparecen por completo**.
Mientras tanto, tu objetivo salta al frente en rejilla neón con prioridad cien, emisión hasta dieciséis, curva Fresnel y un pulso suave que no te deja perderlo de vista.
**[FIN CLIP TIKTOK/SHORT #2]**

Puro silencio visual justo cuando tu cerebro necesita decidir en medio segundo.

---

### [3:18 – 4:18] El golpe que arruinaba todo: la cámara `slideIn()` `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: Split/comparación antes vs después en `WalterCPN` (`3134139`) cruzando un marco de puerta, un árbol, escaleras y barandas — mostrando el deslizamiento suave y el horizonte firme]**

Pero incluso con buena imprenta, pasto ligero y siluetas limpias, quedaba un fallo que me sacaba de quicio cada vez que grababa.
Cruzas una puerta o pasas detrás de un árbol en tercera persona… y la cámara da un brinco brusco de tres metros directo a tu nuca.

**[INICIO CLIP TIKTOK/SHORT #3 · ~25s]**
Así que en la rama **`WalterCPN`** —que hoy va **cincuenta y cuatro commits por delante de `main`**— metimos **`slideIn()`**.
En vez de teletransportarse, la cámara **se desliza por el aire libre** con amortiguación suave, pero revisando un raycast constante para no meterse nunca dentro de una pared.
También se cierra el hombro antes de escaleras y barandas, y mantiene el horizonte firme en las esquinas.
**[FIN CLIP TIKTOK/SHORT #3]**

Un detalle pequeño, sí. Y admito que ajustando el raycast al inicio una vez la cámara se me quedó pegada mirando una rama como si fuera documental de árboles.
Pero una vez que la ves cruzar puertas sin pegar tirones, ya no quieres volver a la versión vieja.

---

### [4:18 – 4:52] CIERRE — Lo bonito atrae; lo legible te deja jugando
**[PANTALLA: Plano continuo en 3K atravesando una puerta hacia un campo de pasto con estilo Cómic CMYK y pulsación rápida de `X` + fade 1.5s]**

Un buen shader llama la atención en el primer segundo.
Pero lo que de verdad te dan ganas de quedarte en un mapa es **leer rápido la escena**, no matar tu laptop con pasto pesado y mover la cámara sin que te maree.

De lo que viste hoy, ¿qué te gustaría probar primero en un mapa completo: **estilo Cómic CMYK**, **óleo Kuwahara** o **un modo táctico usando el apagado de aliados con `X`**? Te leo abajo.

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)
- **Miniatura A:** Captura real del modo **Halftone Cómic CMYK** con el personaje en primer plano, pasto alrededor y zoom sutil de los puntos de color `C/M/Y/K` en una esquina. Texto: **`CÓMIC EN WEB`** (100% captura real).
- **Miniatura B:** Split real: izquierda escena normal llena de gente/ruido; derecha tras pulsar **`X`** con aliados ocultos (`hidden`) y objetivo en rejilla neón. Texto: **`SOLO CON X`** (negro/cian).

---

## 4. Plan de metraje
### Reutilizar de clips 3K existentes
- `Grabación de pantalla 2026-12-15 a las 1.26.35 p. m..mov` — tomas rápidas de contexto en escena antes del cambio.
- `Captura de pantalla 2026-12-18 a las 4.31.17 p. m..png` y `4.32.59 p. m..png` — referencias breves.

### Vistazos nuevos necesarios (máx 7 min de OBS)
1. **En `origin/main` — Art Shaders (2 min):** activar `halftone` (`Puntos` / `Líneas`, mover profundidad `1–500 m` y mostrar ángulos `15° / 75° / 0° / 45°`), pasar a `kuwahara` (`25 / 49 / 81`), cerrar con `dither` Bayer. (Incluir 2s con barra de Chrome visible).
2. **En `origin/main` — `GrassMaterial` (1 min):** toma baja a ras de suelo con viento de doble onda y crecimiento por distancia.
3. **En `origin/main` — Cascada + `hidden` (1.5 min):** escena con aliados y objetivo, pulsar `X` mostrando aliados desaparecer en modo `hidden` (`2a92813`) y objetivo en rejilla neón prioridad `100`.
4. **En `WalterCPN` (`3134139`) — `slideIn()` (2 min):** cruzar una puerta, pasar detrás de un árbol y subir escaleras/barandas (con una toma rápida del bug/brinco antiguo si se tiene, o comparación directa).

---

## 5. Descripción corta y Comentario fijado

### Descripción corta (humana)
Secuela visual sin repetir Van Gogh ni Rayos X: cómic CMYK con sus 4 ángulos de imprenta reales, pasto de un solo triángulo por hoja, resaltado en cascada que oculta aliados con la tecla X y la nueva cámara `slideIn()`.

¿Qué estilo te gustaría ver en un mapa entero: Cómic CMYK, Kuwahara o táctico con `X`? 👇

**Capítulos estimados:**
- `0:00` Cuando los filtros y la cámara marean
- `0:20` Halftone CMYK (`15°/75°/0°/45°`), Kuwahara y Dither
- `1:25` Pasto con 1 solo triángulo por hoja
- `2:10` Resaltado en cascada (no de agua) + ocultar aliados con `X`
- `3:18` Cámara `slideIn()` en `WalterCPN`
- `4:18` Lo bonito atrae, lo legible retiene

### Comentario fijado (stealth)
Aclaración honesta para los curiosos: los shaders, `GrassMaterial` y el modo `hidden` de la tecla `X` ya están en `origin/main` de **Viper.io** (mi motor 3D de navegador, aún no público). La cámara `slideIn()` vive en mi rama **`WalterCPN`**, 54 commits por delante.

Y no, "cascada" no era un río: es prioridad de siluetas de 0 a 100. ¿Cuál de las tres cosas te parece más útil en un juego? 👀
