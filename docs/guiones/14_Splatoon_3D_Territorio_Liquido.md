# Video 14 — Pintura 3D que Viaja Pegada (Territorio Líquido tipo Splatoon)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\14_Splatoon_3D_Territorio_Liquido\`
- **Rama real:** `origin/main` (commits `caa0558` y `092a197`)
- **Duración estimada:** **~5:00 leído** → **~4:35–4:50 min finales** tras `silenceremove`
- **Estado de honestidad:** 100% verificado en `PaintGrid.ts`, `RoomPaint.ts`, `PaintTiles.ts`, `PaintSurface.ts`, `ExposedSurfaces.ts`, `FluidMeter.ts` y `PaintHUD.ts`. Límites reales declarados sin maquillar (**4,096 tiles** de suelo, **512 manchas en objetos** FIFO, y el servidor valida orden/normal/cuota en vez de re-simular la física completa del proyectil).
- **Título borrador A (1 sola idea):** `Pinté una plataforma en movimiento… y la pintura no se despegó`
- **Título borrador B (1 sola idea):** `Cómo hacer territorio tipo Splatoon en Chrome sin que explote`

---

## 2. Guion completo (para grabar en voz — celular `.m4a`, sin música, ~15 cm)

### [0:00 – 0:20] GANCHO — La prueba loca
**[PANTALLA: Disparo líquido de pintura cian cayendo sobre un cubo/plataforma que está rotando y moviéndose en el aire. La mancha gira clavada a la cara del cubo. Corte de 2s mostrando barra de Chrome.]**

Mira esa plataforma: se mueve, gira en el aire… y la pintura **no se despega ni un milímetro**.

Si intentas hacer un juego de pintar territorio en un navegador con una textura gigante en 4K, a los diez disparos te quedas sin memoria y la pestaña se muere.

---

### [0:20 – 1:18] PERO pintar en la web se ahoga rápido… ASÍ QUE partimos el suelo
**[PANTALLA: Diagrama limpio y rápido en pantalla sobre el gameplay real: grilla de `12.5 × 12.5 cm` (`density=8`) dentro de un tile `8 × 8 m` (`64 × 64` celdas). Animación simple de ráfaga RLE: "60 celdas cian" en vez de 60 datos sueltos.]**

**Pero** pintar un suelo plano en solitario es fácil. Lo difícil es hacerlo con varios jugadores disparando a la vez, que no pese por la red y que se sienta instantáneo.

**Así que** no mandamos imágenes ni polígonos extra.
El suelo se divide en celdas de **doce coma cinco por doce coma cinco centímetros** — ocho celdas por metro — agrupadas en bloques de **ocho por ocho metros**.

Y aquí viene la jugada que salva la red: antes de mandar un bloque por internet o a alguien que acaba de entrar, el servidor lo comprime por rachas — **RLE**. En vez de enviar sesenta celdas azules una por una, literalmente dice: "sesenta azules seguidas".

Y en tu tarjeta gráfica va **un solo píxel por celda**. Además, aunque caigan treinta disparos encimados en el mismo instante, la textura se sube **máximo una vez por frame**. Ni una más.

---

### [1:18 – 2:15] PERO en objetos móviles la pintura se volvía fantasma `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: Gameplay disparando a una caja móvil, a un muro y a un cilindro que giran. Primer plano del borde recortado exacto en el cubo y envuelto curvo en el cilindro (`PaintSurface.ts`).]**

> **[INICIO CLIP TIKTOK/SHORT #1]**
**Pero** cuando pusimos cajas y plataformas en movimiento, apareció el bug más feo de todos: disparabas, la caja se iba… y la mancha se quedaba flotando en el aire como un fantasma.

**Así que** en vez de guardar la mancha en coordenadas del mundo, la guardamos en el **espacio local del colisionador de física** con Rapier3D.
Si la plataforma sube, cae o da vueltas, la pintura viaja literalmente pegada a ella.
Y para que no sobresalga en las esquinas, se recorta exacto en cubos y sigue la curva en cilindros.
> **[FIN CLIP TIKTOK/SHORT #1]**

Da gusto cuando disparas en una arena llena de bloques móviles y el caos visual se mantiene totalmente pegado a lo que golpeas.

---

### [2:15 – 3:18] PERO el marcador mentía… ASÍ QUE restamos lo escondido `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: Escena con una caja apoyada sobre el suelo pintable → esquema rápido mostrando el rectángulo de suelo "tapado" restándose del total (`ExposedSurfaces.ts`). Luego primer plano de la barra líquida Canvas 2D (`FluidMeter.ts`) subiendo y bajando entre dos equipos sin pasar nunca de 100%.]**

**Pero** en cuanto quisimos saber quién iba ganando, salió una trampa matemática absurda.
Tenías cajas apoyadas encima del suelo pintable… y nadie podía pintar debajo de esas cajas, así que el total estaba inflado y nunca llegabas ni cerca del cien por ciento.
Y encima, las barras de los dos equipos se movían por separado y por un instante sumaban ciento uno por ciento.

> **[INICIO CLIP TIKTOK/SHORT #2]**
**Así que** el motor ahora detecta y **resta las áreas ocultas** debajo de la geometría, y suma las caras expuestas de los bloques que sí puedes pintar.

Y para el marcador hicimos una barra líquida animada en Canvas 2D donde los dos equipos comparten el mismo reloj y la misma frontera móvil.
Se mueven con el mismo factor exacto: **la suma jamás puede pasar del cien por ciento**.
Porcentaje con un decimal, metros cuadrados con dos, y todo fluyendo como líquido vivo.
> **[FIN CLIP TIKTOK/SHORT #2]**

---

### [3:18 – 4:15] PERO toda fiesta tiene tope (y el servidor no es tonto) `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: Ráfaga loca disparando decenas de manchas sobre objetos hasta ver desaparecer la más vieja (efecto FIFO). Luego rótulo rápido en pantalla: `4,096 tiles suelo` / `512 manchas en objetos (FIFO)` / `caducidad 8 s`. Barra de Chrome visible 2s.]**

**Pero** no todo es infinito, y aquí va el límite honesto antes de que alguien intente romperlo.

> **[INICIO CLIP TIKTOK/SHORT #3]**
En cada sala hay un presupuesto exacto: máximo **cuatro mil noventa y seis bloques de suelo** y **quinientas doce manchas en objetos**.
Si llegas al límite de suelo, no te deja abrir terreno nuevo, pero sí puedes seguir disputando los bloques ya pintados.
Y si te pones loco disparando a las cajas, al pasar la mancha quinientos doce… la primera empieza a desaparecer en fila para darle sitio a la nueva.
> **[FIN CLIP TIKTOK/SHORT #3]**

Ah, y un pequeño desliz de honestidad técnica: en Viper.io el servidor **no** vuelve a simular la física de cada gota en el servidor.
Lo que sí hace es llevar la cuenta de cada disparo, revisar que los impactos lleguen en orden, comprobar que la normal de la superficie sea válida y caducar los disparos a los ocho segundos. Sencillo, barato y suficiente para que nadie invente manchas desde la otra punta del mapa.

---

### [4:15 – 4:52] CIERRE — Jugar en vez de mirar fórmulas
**[PANTALLA: Montaje ágil de tiros rápidos alternando colores de equipo, plataforma girando pintada y el `FluidMeter.ts` oscilando cerca de 50/50.]**

**Así que** cuando juntas celdas pequeñas, compresión por rachas, manchas locales y un marcador líquido que no miente, deja de importar cuánto código hay detrás.
Lo único que importa es la sensación de soltar una ráfaga, robarle una esquina entera al otro equipo en pleno salto y ver esa barra doblarse a tu favor en vivo.

En el próximo video quiero llevar esto a un nivel todavía más absurdo: **¿y si en vez de pintarlo nosotros, una inteligencia artificial controla mi propio editor de Viper en directo?**
Te leo abajo: ¿qué tipo de arena te gustaría jugar con esta mecánica de pintura?

---

## 3. Miniaturas (100% capturas reales, 1–3 palabras, cero IA)
- **Miniatura A:** Captura real del cubo/plataforma girando en el aire con pintura cian y magenta pegada + flecha de movimiento sutil. Texto grande: **`NO SE DESPEGA`**
- **Miniatura B:** Captura real del suelo con bloques pintados en contraste fuerte + `FluidMeter.ts` visible arriba. Texto grande: **`12.5 CM`** (subtítulo mini opcional: `EN CHROME`)

---

## 4. Plan de metraje
### Reutilizar de clips existentes (`YT-VIPER-IO`)
- `09_El_Salto_Visual_3D\09_video.mp4`: 2–3 s del loop/escena iluminada para contraste inicial o cierre.
- `07_El_secreto_del_movimiento\07_video_pro.mp4`: 2–3 s de movimiento rápido del personaje (si hace falta ritmo de transición).
- `08_Recursos_Emotes_y_Poses\01_Clips_Transparentes_WebM\06_Actitud_pro.webm` y `02_Senalar.webm`: 1.5 s para acompañar la explicación del `FluidMeter.ts` y el cierre.

### Vistazos nuevos en OBS (máx. 6–8 min totales)
1. **(90 s)** Prueba estrella: disparar ráfagas líquidas de 2 colores sobre una plataforma móvil/rotatoria (un cubo y un cilindro) para ver la mancha pegada y recortada exacto. **Incluir barra de Chrome visible 2–3 s**.
2. **(60 s)** Disparo continuo en suelo plano (mostrando que las manchas encimadas no tiran los FPS y la nitidez de la grilla `12.5 × 12.5 cm`).
3. **(60 s)** Duelo/cambio rápido de pintura con una caja apoyada en el suelo para enseñar `ExposedSurfaces.ts` + primer plano de la barra líquida `FluidMeter.ts` cambiando con decimales y m².
4. **(45 s)** Prueba del límite FIFO: disparar rápido sobre objetos para ver (o explicar con contador en pantalla) cómo se recicla la mancha más vieja tras 512.
5. **(30 s)** Toma panorámica final de una arena colorida con ambos equipos disputando una zona.

---

## 5. Descripción corta y comentario fijado

**Descripción (humana, 2–3 líneas + pregunta + capítulos):**
Quería pintura y control de territorio tipo Splatoon corriendo en el navegador sin reventar la memoria ni la red. Celdas de 12.5 cm, compresión RLE, manchas pegadas a plataformas en movimiento con Rapier3D y un marcador líquido que jamás suma 101%.

¿En qué tipo de mapa probarías esta mecánica de pintura primero (arena compacta, parkour vertical o con motos)? 👇

**Capítulos estimados:**
- `0:00` La pintura que no se despega en el aire
- `0:20` Celdas de 12.5 cm, RLE y 1 subida por frame
- `1:18` Manchas pegadas a plataformas móviles
- `2:15` Restar suelo oculto y barra líquida real
- `3:18` Los límites honestos: 4,096 tiles y 512 manchas
- `4:15` Lo que importa: jugar

**Comentario fijado (stealth):**
Para los que preguntan qué corre ahí en Chrome: es **Viper.io**, el motor de experiencias 3D que estoy programando desde cero (todavía en desarrollo privado).

Cuéntame qué arena loca armarías si pudieras pintar paredes y plataformas móviles en pleno salto 👀
