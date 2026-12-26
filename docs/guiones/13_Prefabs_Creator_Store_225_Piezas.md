# Video 13 — 225 Piezas en Bytes (Creator Store y la Deuda Real)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\13_Prefabs_Creator_Store_225_Piezas\`
- **Rama real:** `origin/main` (`092a197`) + `viper-internal-tools\creator-store\index.json`
- **Duración estimada:** **~5:05 leído** → **~4:40–4:55 min finales** tras `silenceremove`
- **Estado de honestidad:** 100% verificado. Los **225 items** del índice interno, los **7 `ShaderProps`** (`ShaderProps.ts`, ~9.4 KB) y los pesos reales de archivos (`torreta.glb` **33.31 MB**, `cesarM.glb` **13.38 MB**, `hierro` **8.33 MB**, **4 texturas PBR**, **0 audios en `public/`**) salen directo del repo. Se precisa con honestidad que los JSON custom (`466 bytes` baliza cian, `1.16 KB` moto Tron) son **fichas de configuración** que reutilizan el shader o el modelo base `Motorbike.glb`, no mallas nuevas. En `origin/main` solo hay 1 entrada listada directo en `public/assets/skybox` pese a haber 26 presets en el índice, y el único vehículo real sigue siendo `Motorbike.glb`.
- **Título borrador A (1 sola idea):** `Un arma de 33 MB vs una baliza neón de 466 bytes`
- **Título borrador B (1 sola idea):** `Tengo 225 piezas listas en el navegador… y cero archivos de audio`

---

## 2. Guion completo (para grabar en voz — celular `.m4a`, sin música, ~15 cm)

### [0:00 – 0:22] GANCHO — La torreta contra la baliza
**[PANTALLA: Split seco. Izquierda: `torreta.glb` girando lento con etiqueta `33.31 MB`. Derecha: `Baliza cian Torre del Caos` (`shader_beacon`) del Creator Store con etiqueta `466 BYTES (JSON)`. Corte rápido a barra de Chrome visible 2s.]**

Esta torreta pesa treinta y tres coma treinta y un megas.
La ficha completa de esta baliza neón cian… pesa **cuatrocientos sesenta y seis bytes**.
Lo mismo que dos mensajes de WhatsApp.

Y aquí está el problema cuando armas un mundo 3D dentro de Chrome: metes tres modelos pesados como esa torreta y un personaje de trece megas… y ya mataste el mapa antes de que nadie pueda jugar.

---

### [0:22 – 1:15] PERO hacer todo desde cero mata las ganas
**[PANTALLA: Vista rápida de un cubo gris vacío en el editor → zoom out a `06_sky_santuario_esmeralda` y `01_deathlab_gauntlet` ya armados.]**

**Pero** si por miedo al peso te pones a armar cada mapa desde cero con cubos grises, pasa algo peor: te aburres a los diez minutos y nadie quiere entrar a jugar ahí.

La verdad es que yo mismo caía en eso. Cada vez que quería probar una pista de carreras, un shooter o un mapa raro, volvía a colocar muros, luces, cámaras y cielo desde la nada.

**Así que** construí un almacén interno reutilizable — lo llamo **Creator Store** — que hoy tiene **doscientas veinticinco piezas** ya listas para soltar en escena.
No es una tienda para cobrar: es mi caja de LEGO para no reinventar la rueda.

---

### [1:15 – 2:10] ASÍ QUE 225 piezas… y cómo se reparten `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: Scroll rápido y limpio por `creator-store/index.json` / panel de piezas mientras saltan contadores grandes: `38` ShaderBrew, `26` Skyboxes, `22` Emotes, `19` Death Lab, `17` Construcción, `17` Lógica, `17` VFX, `14` Props, `6` Entornos, `6` Plantillas.]**

> **[INICIO CLIP TIKTOK/SHORT #1]**
Mira cómo se reparte eso cuando quieres armar una escena en dos minutos en vez de dos semanas.
Tienes treinta y ocho presets de ShaderBrew, veintiséis cielos distintos, veintidós emotes, diecinueve variantes del laboratorio de muerte, diecisiete piezas de construcción, diecisiete de lógica, diecisiete efectos visuales, catorce props procedurales, seis entornos y seis plantillas de mapa enteras.

¿Quieres montañas, ciudad neón, islas flotantes, cañón desértico, bosque muerto o un estadio? No modelas nada: lo sueltas y ya estás jugando.
> **[FIN CLIP TIKTOK/SHORT #1]**

Y ojo a esto que casi nadie aprovecha: una vez que ya tienes el shader o la moto base, cada variante personalizada vive en un JSON chiquitito. La baliza cian son cuatrocientos sesenta y seis bytes. Y la configuración de la moto Tron con muro láser, estelas y dos asientos cabe en uno coma dieciséis kilobytes.
Si lo que creas son recetas ligeras en vez de duplicar archivos gigantes, iterar se vuelve adictivo.

---

### [2:10 – 3:12] PERO sin props vivos se ve plano… ASÍ QUE entran los 7 ShaderProps `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: `03` o captura nueva poniendo en fila los 14 props procedurales (arco neón, pino, podium, valla, barrera de carrera) → corte seco a los 7 `ShaderProps`: piscina con cáusticas, holograma, escudo, fuego, haz de luz, baliza, disolver. Etiqueta: `ShaderProps.ts — 9.4 KB`.]**

**Pero** aquí viene el truco: aunque tengas diecisiete bloques de construcción —paredes, rampas, escaleras, suelo de pinchos, tubo dobladizo—, si todo son superficies quietas, el mapa se siente muerto.

> **[INICIO CLIP TIKTOK/SHORT #2]**
**Así que** además de los catorce props procedurales —pinos, rocas, arcos de neón, vallas, semáforos y podio— metí siete objetos que directamente se dibujan con código: **ShaderProps**.

Un haz de luz, una baliza, un holograma, un escudo de energía, fuego, efecto de disolver y hasta una piscina con cáusticas que refracta el color.
Los siete juntos viven en un solo archivo de menos de diez kilobytes.
Sin videos de fondo, sin secuencias pesadas, todo vivo en tiempo real dentro del navegador.
> **[FIN CLIP TIKTOK/SHORT #2]**

O sea, pasé de sufrir por una torreta de treinta y tres megas… a llenar un santuario entero con efectos que pesan menos que la miniatura de este video.

---

### [3:12 – 4:18] PERO la deuda real es imposible de esconder `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: Carpeta `public/` abierta mostrando `0` archivos de audio → corte a `DeathLabAudio.ts` sonando en vivo. Después 4 texturas PBR (`brick`, `concrete`, `wood`, `hierro — 8.33 MB`), luego `cesarM.glb` (`13.38 MB`), `torreta.glb` (`33.31 MB`) y `Motorbike.glb` como único vehículo.]**

**Pero** ahora toca la parte honesta, porque si solo enseño lo que brilla, esto parece magia… y no lo es.

> **[INICIO CLIP TIKTOK/SHORT #3]**
El propio índice de mi Creator Store me tira los trapos sucios a la cara.
Número uno: en la carpeta pública hay **cero archivos de audio**. Cero. Todo lo que suena en Death Lab está sintetizado con código en Web Audio.
Número dos: tengo apenas **cuatro texturas PBR** —ladrillo, concreto, madera y hierro—, y solo la textura de hierro pesa ocho coma treinta y tres megas.
Número tres: mi personaje `cesarM` pesa trece coma treinta y ocho megas, la torreta treinta y tres coma treinta y uno, y de vehículos reales solo tengo **una moto**. Ni auto, ni bote, ni dron.
> **[FIN CLIP TIKTOK/SHORT #3]**

Ah, y un detalle gracioso de mi propia auditoría: el índice lista veintiséis cielos, pero en la carpeta base de `origin/main` solo vive uno cargado directo; y el agua del terreno procedural se ve linda, sí, pero es puro decorado: todavía no puedes nadar ni flotas.
Sí, así de crudo está Viper.io cuando le abres el capó.

---

### [4:18 – 4:58] CIERRE — Jugar con lo que tienes y el siguiente paso
**[PANTALLA: Montaje rápido 3K del mapa `06_sky_santuario_esmeralda` + personaje saltando en la moto + faro neón cian y piscina con cáusticas. Barra de Chrome visible 2s.]**

**Así que** al final esa limitación es justo lo que hace divertido crear aquí.
No tengo un estudio de trescientas personas modelando cincuenta vehículos ni grabando librerías de sonido.
Tengo doscientas veinticinco piezas listas, siete shaders que pesan nada, una sola moto… y muchas ganas de armar cosas que se sientan frescas y ligeras.

Si te dieran a elegir qué hueco debo tapar primero —**1: un pack de audio real**, **2: vehículos nuevos** o **3: optimizar esas texturas y modelos gigantes**—, déjamelo en comentarios.
Nos vemos en el próximo video, donde por fin vamos a pintar todo esto de verdad.

---

## 3. Miniaturas (100% capturas reales, 1–3 palabras, cero IA)
- **Miniatura A:** Split diagonal real en 1280×720. Izquierda: `torreta.glb` gris/pesada (`33.31 MB` pequeño arriba). Derecha: faro cian neón + piscina con cáusticas brillando (`466 B` pequeño). Texto grande: **`33 MB vs 466 B`**
- **Miniatura B:** Captura real de `06_sky_santuario_esmeralda` con los 7 `ShaderProps` alineados y el menú del Creator Store entreabierto atrás. Texto grande: **`225 PIEZAS`** (subtítulo mini opcional: `0 AUDIOS`)

---

## 4. Plan de metraje
### Reutilizar de clips existentes (`YT-VIPER-IO`)
- `06_Mundos_3D_en_200_Bytes\06_video_v3_pro.mp4`: 4–6 s del contraste de tamaño de archivo / carga rápida en navegador.
- `04_Ciudades_Motos_y_Modo_Cine\04_video.mp4`: 4–5 s de `Motorbike.glb` en escena (para reforzar "solo tengo 1 vehículo").
- `09_El_Salto_Visual_3D\09_video.mp4`: 3–4 s de transición de cubo plano/gris → escena iluminada.
- `08_Recursos_Emotes_y_Poses\01_Clips_Transparentes_WebM\03_No_puede_ser.webm` y `05_Reirse.webm`: 1.5 s para rematar la parte de "0 audios" y el agua solo visual.

### Vistazos nuevos en OBS (máx. 6–7 min totales)
1. **(60 s)** Órbita lenta a `torreta.glb` + órbita al faro neón cian (`custom_chaos_cyan_beacon`), con **barra de Chrome visible** al menos 3 s.
2. **(45 s)** Scroll limpio por el panel de Creator Store / `creator-store/index.json` mostrando categorías y una plantilla (`06_sky_santuario_esmeralda` o `01_deathlab_gauntlet`).
3. **(90 s)** Fila limpia de props procedurales (arco neón, pino, podio, valla, barrera) + los **7 `ShaderProps`** juntos en buena luz (especial atención a `shader_pool` cáusticas, `shader_hologram`, `shader_shield`, `shader_fire` y `shader_light_shaft`).
4. **(45 s)** Captura rápida de `public/` (sin audio), `hierro.png` (8.33 MB), `cesarM.glb` (13.38 MB) y 1 demo corta de sonido sintético en Death Lab.
5. **(30 s)** Demo rápida entrando al agua del terreno procedural para mostrar de forma graciosa que solo es visual.

---

## 5. Descripción corta y comentario fijado

**Descripción (humana, 2–3 líneas + pregunta + capítulos):**
Una sola torreta 3D me pesa 33.31 MB, pero un faro entero en JSON cabe en 466 bytes. Aquí te enseño las 225 piezas reutilizables que uso para armar mundos rápido en el navegador, los 7 objetos con shader que viven en menos de 10 KB… y los huecos reales que todavía me faltan (como tener cero archivos de audio).

¿Qué deuda atacarías primero: **1 (audio real)**, **2 (vehículos nuevos)** o **3 (bajar el peso de los modelos)**? 👇

**Capítulos estimados:**
- `0:00` La torreta de 33 MB vs el faro de 466 bytes
- `0:22` Por qué armé un almacén interno (Creator Store)
- `1:15` Las 225 piezas listas para usar
- `2:10` Los 7 ShaderProps en menos de 10 KB
- `3:12` La verdad: 0 audios, 4 texturas y deudas reales
- `4:18` Jugar con lo que tienes

**Comentario fijado (stealth):**
Para los que preguntan qué corre ahí en Chrome: es **Viper.io**, un motor de experiencias 3D que estoy haciendo desde cero (todavía privado/en desarrollo).

Déjame **1** (audio real), **2** (más vehículos) o **3** (optimizar `torreta.glb` y `hierro`) y ataco el que más salga en la próxima ronda 👀
