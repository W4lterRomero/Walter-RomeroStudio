# AGENTS.md — Instrucciones para Codex (Estudio de Video Walter Romero / Viper.io)

Este archivo contiene **todo el contexto, reglas bloqueadas, flujos técnicos, rutas y aprendizajes** del canal de YouTube/TikTok de **Walter Romero** y su motor **Viper.io**. Léelo completo antes de escribir guiones, editar videos, mejorar audio, diseñar miniaturas o proponer títulos.

---

## 1. Identidad del Canal y Posicionamiento

- **Nombre del canal:** `Walter Romero` (handle sugerido: `@walterromero3d`).
- **Producto:** **Viper.io** — es un **motor de experiencias 3D en el navegador** (Three.js + Rapier3D WASM + WebSockets), **NO** solo un juego. Trátalo siempre con esa precisión.
- **Tono y estilo:** Cercano, natural, directo, seguro, con energía. Cero tono corporativo, cero "hecho por IA", cero lenguaje de ventas.
- **Identidad visual:** Fondo oscuro mate `#0B0D12` / `#0A0B12`, blanco puro `#F8FAFC`, cian `#38BDF8` / `#00E5FF` y acento dorado `#E5B54A`. Sin brillos neón exagerados ni letras 3D metálicas "estilo IA".
- **Idioma:** Siempre responde al usuario en **español** de forma concisa y con enlaces clicables `file://` (con barras `/`).
- **Hardware del usuario:** Laptop Windows, Intel i5-1145G7 (4C/8T), GPU integrada Intel Iris Xe (QuickSync, 0.1 GiB VRAM), 16 GB RAM. Internet lento (~50–300 KB/s): evita descargas grandes.

---

## 2. Mapa de Rutas y Archivos

- **Estudio de edición:** `c:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\`
  - `brand/`:
    - `bgm_energetico.mp3` — **Pista por defecto actual** (Lo-Fi/Chill-Hop enérgico 100 BPM, loop 38.4s sin copyright).
    - `bgm_lofi.mp3` — copia de `bgm_energetico.mp3` (respaldo de la anterior en `bgm_lofi_old.mp3`).
    - `rnnoise_voz.rnnn` — modelo neural RNNoise (297 KB) para FFmpeg `arnndn`.
    - `logo.jpg`, `intro_music.mp3` (2.2s).
  - `scripts/`:
    - `transcribir.py` — `faster-whisper` (`small`, CPU `int8`), hace pipe PCM desde `ffmpeg.exe` para saltar PyAV bloqueado.
    - `preparar.py` — saca metadatos, corre `transcribir.py`, genera `<base>.guion.txt` y `<base>.storyboard.jpg`.
    - `renderizar_ffmpeg.py` — motor principal de render Pro (FFmpeg 9.1 + ASS + `.srt`). Soporta `--formato {youtube,short,ambos}`, `--sufijo`, `--1440p`.
  - `grabaciones/nuevas/` — grabaciones de OBS, transcripciones, guiones y `.plan.json`.
  - `MaterialesParaVideosDeFondo/VIPER VIDEO/VIPER VIDEO/`:
    - 4 clips **3K nativos `.mov`** (`3024x1964`, 120fps, ~65 Mbps) de Viper.io.
    - Subcarpeta `carretera 2.0/` con el clip **3K `.mov`** más reciente (`143.7s`).
  - `memes/catalogo.json` — **789 memes indexados** (38 SFX en `memes/sfx/<cat>/`, 504 videos en `memes/pack/...`, 247 videos en `memes/ulises_player/...`). **NO leer `catalogo.json` completo** (ahorrar tokens); buscar con un script Python corto.
  - `recursos/emotes_y_poses/` — **Avatar 3D de Viper.io listo para overlays (`1080x1080`, `30 fps`, transparente real RGBA + fondo verde `#00FF00`)**: 8 clips `WebM` alfa (`01_Clips_Transparentes_WebM/`), 8 clips `MP4` fondo verde (`02_Clips_Fondo_Verde_MP4/`), 25 poses `PNG` transparentes (`03_Poses_PNG_Transparente/`), hoja de contacto (`04_Vista_Previa/hoja_contacto_poses.png`), `CATALOGO.md` y `catalogo.json`.
  - `videos_finales/` — salidas crudas antes de ordenar.
- **Entregables ordenados para subir a YouTube:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\`
  - `00_Branding_Canal/` — banner `2560x1440` plano real + propuestas de avatar `800x800`.
  - `01_Editor_de_Emotes/` (+ `tiktoks/`)
  - `02_Editor_de_Calles_3D/`
  - `03_Pilares_Motos_y_Camaras/`
  - `04_Ciudades_Motos_y_Modo_Cine/`
  - `05_Juegos_IA_Vacios/`
  - `06_Mundos_3D_en_200_Bytes/`
  - `ESTRATEGIA_GROWTH_VIPERIO.md` — plan stealth completo.
  - `BANCO_TITULOS_VIRALES.md` — 15 títulos virales 100% reales respaldados por el código.
- **FFmpeg 9.1 / ffprobe:**
  `C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\`
- **Código fuente real de Viper.io:**
  - Repo principal: `C:\Users\Usuario\Documents\ChatGPT\viperio\THREE-game`
  - Worktree con `src/client/roads/` completo: `C:\Users\Usuario\Desktop\Proyectos\THREE-game-claude`

---

## 3. Estrategia de Contenido: "Promocionar sin Promocionar"

Con un canal nuevo (métricas al 21/12/2026, ventana 28 días: **114 vistas, 2.6 K impresiones de miniaturas, 2.1% CTR, 1:18 duración promedio** — histórico 18/12: 33 vistas, 358 impresiones, 2.8% CTR, 1:34), **nadie busca devlogs ni "patch notes" de un motor que aún no conoce**.

### Regla Obligatoria Antes de Cada Video Nuevo
Cada vez que Walter pida sacar un nuevo video, **desplegar siempre en paralelo 2 subagentes** antes de elegir el tema:
1. **Marketing / Growth:** métricas del canal, tendencias del nicho, ángulo Caballo de Troya ("promocionar sin promocionar"), ideas de título (1 sola idea fuerte) y miniaturas A/B reales.
2. **Programación / Auditor Técnico:** antes de analizar, ejecuta `git fetch --all --prune` (seguro, sin merge ni checkout destructivo) en los repos/worktrees de Viper.io y revisa los **commits de todas las ramas** (no solo el código del HEAD actual) para contrastar exactamente qué features están hechas, en qué rama viven y garantizar 100% honestidad técnica frente a los videos nuevos.

### Efecto Caballo de Troya
1. **El tema del video es un gancho masivo** (misterio técnico, debate de industria, experimento extremo).
2. **Viper.io es el laboratorio visual de fondo** donde se demuestra lo que se explica.
3. **Cero lenguaje de ventas** en el video (*nunca* decir "descarga/prueba mi motor"). El objetivo es que el espectador sienta que descubrió algo increíble por su cuenta y pregunte en comentarios *"¿qué juego/motor es ese?"*.

### 5 Micro-disparadores dentro de cada video
1. **Barra de Chrome visible 2 segundos** en plena acción (`"¿ESO CORRE EN EL NAVEGADOR?!"`).
2. **Desliz casual:** mostrar una feature absurda (ciudad en 1 clic, modo cine, moto a 300 km/h) sin explicarla y seguir hablando como si nada.
3. **Contraste técnico brutal en pantalla** (ej. `150 GB vs 200 BYTES`, `1 SOLO DRAW CALL`).
4. **Escasez real (sin vender):** *"Todavía no es público porque si entran 100 personas ahorita explota mi servidor."*
5. **Bug/extremo gracioso a propósito:** *"No sé si dejar esto como feature o arreglarlo."*

### Embudo (Comentario fijado)
Nunca vender en el video. El CTA real vive en el **comentario fijado** con pregunta para debate + mención natural a Viper.io y futura lista de testers/Discord.

### Multiplicador TikTok / Shorts
Reciclar **2–4 clips verticales (15–35s)** de cada video largo con gancho visual en el primer 1.5s y enlazarlos como "Video relacionado" en YouTube Shorts.

---

## 4. Capacidades Reales Verificadas de Viper.io (Cero Humo)

Solo afirmar cosas respaldadas por el código auditado:

- **Stack 100% navegador:** `Three.js 0.182.0` + `@dimforge/rapier3d-compat 0.19.3` (WASM) + `three.quarks` + `animejs` + React 19 + Vite 8 + backend Node/WebSockets/PostgreSQL/Redis/S3.
- **Peso real en KB (matizar siempre):**
  - El **JSON del mapa procedural** pesa normalmente **5–80 KB** (límite duro 2 MB en `MapService.ts`). Los modelos `.glb` externos o skyboxes sí pesan MB aparte.
  - Un **paisaje/horizonte 3D procedural** (`Landscape.ts`: montañas, ciudad neón, islas flotantes, cañón, estadio) pesa **< 200 bytes** (`kind, seed, radius, height, density, color`).
  - Composiciones de **Viper Motion** (`examples/viper-motion/*.json`) pesan **1.9–13.3 KB**.
- **Red urbana / Pistas (`src/client/roads/` en `THREE-game-claude`):**
  - Splines Catmull-Rom 3D con peralte, ancho variable, `autoBridges`, muros, pilares cuadrados/circulares/dobles, túneles en bóveda/cajón, pretiles.
  - Toda la red de asfalto y aceras se compila con `polygon-clipping` en **1 solo `BufferGeometry` (1 draw call)**.
  - *Matiz:* genera redes viales y skylines procedurales, **no** interiores de edificios tipo GTA.
- **Motos y físicas (`MotorbikeSettings.ts`):** +55 parámetros y ~35 toggles, hasta **432 km/h (120 m/s)**, gravedad personalizable (`gravityOrientation`), **muro estilo Tron** (`VehicleTronWall.ts`), **sistema de trucos/combos** (`VehicleStuntTracker.ts`: Frontflip, Backflip, Barrel Roll, 360°), jetpack y pads de impulso.
- **Emotes (`EmoteStudio.ts`):** IK de dos segmentos en tiempo real, 7 articulaciones, 5 estilos procedurales (*Suave, Caricatura, Elástico, Pesado, Stop-motion*). *(Matiz: aún no tiene timeline de keyframes de cámara libre dentro de cada clip de emote).*
- **Joyas técnicas ocultas:** **Viper Motion Studio** (mini *After Effects* en el navegador, compatible con agentes IA vía **WebMCP / `StudioWebMCP.ts`**), **Death Lab** (16 pantallas cinemáticas de muerte), Motor de Lógica Visual y Timeline Solar.

---

## 5. Guiones y Grabación de Voz

### Reglas de guion
- **Gancho en 0:00–0:20:** directo al problema/pregunta/dato loco. **Prohibido** empezar con *"Hola, bienvenidos..."* o *"Como les iba comentando..."*.
- **Cero analogías genéricas/X** (el usuario rechazó analogías tipo "el pastel congelado en camión"). Ve directo al punto con ejemplos reales.
- **Balance técnico justo:** suelta el dato técnico exacto donde impacta (`200 bytes`, `1 draw call`, `432 km/h`, `50 KB JSON`), pero mantén la mayoría del guion ágil y entendible para cualquiera.
- **Si el usuario se equivoca al grabar:** pausa de 1 segundo y repite la frase limpia para facilitar el corte.

### Tips de grabación y dicción
- **Priorizar siempre el celular (`.m4a` mono 48 kHz sin música de fondo)** sobre audífonos Bluetooth (los Bluetooth saturan en `0.0 dB` y recortan frecuencias) o grabaciones de OBS mezcladas con música de escritorio.
- Hablar a ~15 cm del micro, erguido o de pie, un **10% más pausado** y marcando el final de las palabras (especialmente términos en inglés como *draw call*, *splines*, *game feel*). La velocidad dopamínica la pone la edición, no correr al leer.

---

## 6. Reglas de Oro de Edición de Voz y Video (Bloqueadas)

### A. Cortes de voz (dopamínicos y agresivos SIN cortar palabras)
- **Paso 1:** Recortar únicamente los retakes/repeticiones/errores evidentes, dejando **~0.15s de margen** y `afade` de `25ms` en cada unión.
- **Paso 2 (CRÍTICO):** **NUNCA** hagas micro-cortes automáticos guiándote por timestamps de palabras de `faster-whisper` — eso corta sílabas y suena brusco (error reportado por el usuario en Video 06 v2).
- **Paso 3:** Usa **siempre `silenceremove` de FFmpeg por onda de audio real**, que respeta cada palabra y mantiene el ritmo agresivo:
  ```
  silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14
  ```
  *(Antes de dar por bueno el render, verificar duración con `ffprobe` y, si se usa `stream_loop` para el video de fondo, asegurar que audio y video queden sincronizados).*

### B. Cadena de Voz Broadcast Pro (1 sola pasada)
Usar cuando el audio viene **limpio** (ej. `.m4a` de celular sin RNNoise previo):
```text
aformat=sample_rates=48000:channel_layouts=stereo,
highpass=f=85,adeclick,
arnndn=m='brand/rnnoise_voz.rnnn':mix=0.68,
afftdn=nf=-26:tn=1,
silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,
equalizer=f=150:t=q:w=1.1:g=2.4,
equalizer=f=3400:t=q:w=1.3:g=2.6,
equalizer=f=7500:t=q:w=1.6:g=-1.8,
speechnorm=e=6:r=0.0001:l=1,
acompressor=threshold=-16dB:ratio=3.0:attack=8:release=100:makeup=2,
loudnorm=I=-15:TP=-1.2:LRA=9
```
- **OJO:** Si el audio viene de OBS **con RNNoise ya activo**, **NO** volver a aplicar `arnndn` (el doble filtro deja la voz metálica/apagada).
- **Música de fondo:** `brand/bgm_energetico.mp3` (loop) a **`-23 dB` a `-25 dB`**, con `afade` de salida de `2.5s` y `alimiter=limit=0.92` tras el `amix`.
- *Opcional externo:* Adobe Podcast AI Enhance Speech v2 (web gratis, 60–75% intensidad) o DeepFilterNet local si alguna grabación tiene demasiado eco de cuarto.

### C. Video de fondo y gráficos (ASS)
- Priorizar siempre los **clips 3K `.mov`** (`MaterialesParaVideosDeFondo/VIPER VIDEO/VIPER VIDEO/` + `carretera 2.0/`), bajando con Lanczos a 1080p `CRF 17`:
  ```text
  fps=30,crop=3024:1700:0:150,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=1.06:saturation=1.13,unsharp=5:5:0.4:5:5:0.0
  ```
- Cambiar de plano cada **~25–35 segundos** para sostener retención.
- Gráficos/tarjetas estilo **Veritasium / Fireship** en ASS: fondo oscuro mate (`BorderStyle=3`), texto plano blanco/cian/dorado, datos concretos (`150 GB vs 200 BYTES`, `1 SOLO DRAW CALL · 60 FPS`, tarjetas JSON, capítulos).
- Subtítulos quemados en YouTube 16:9: **solo en el gancho inicial (~10–12s)**; el resto va en archivo **`.srt` limpio y corregido** para YouTube CC (corregir siempre términos como `Viper.io`, `draw call`, `splines`, `emotes`, `pretiles`, `rotondas`).
- **Memes:** **CERO memes de relleno**. Solo insertar un meme cuando realmente remate un momento (fail, ironía, épico) y **dejarlo correr a su duración completa** para que respire y haga efecto, nivelado con `dynaudnorm=f=150:g=15:p=0.5,volume=-6dB,alimiter=limit=0.75`.
- **Si aparece el recuadro negro de webcam tapada** en grabaciones viejas de OBS (`20-23-47`), limpiarlo con `delogo` (ej. `delogo=x=1:y=1:w=552:h=312:enable='lt(t,dur-4.2)'`).

---

## 7. Miniaturas, Títulos y Descripciones

### Miniaturas (`1280×720`)
- **100% capturas reales de Viper.io** (preferentemente sacadas de los **clips 3K `.mov`**), compuestas con Python/Pillow.
- **PROHIBIDO** usar ilustraciones genéricas hechas por IA (el público gamedev/tech las rechaza porque se ven falsas y no muestran el motor real).
- **Formatos ganadores probados:**
  - Dato/pregunta enorme + llave blanca (estilo `97 KB?` de 1.9M vistas): ej. `200 BYTES?` + pill `VS 150 GB`.
  - Pantalla dividida de contraste brutal con línea blanca y flecha roja / círculo `VS`: `1 CLIC → 5 MINUTOS`, `NORMAL → MODO CINE`, `100% IA (gris) VS HUMANO (vibrante)`.
- Texto máximo **1–3 palabras** por lado, contorno negro limpio, excelente legibilidad en móvil.
- Generar **2 variantes (A y B)** cuando aplique para usar **"Probar y comparar"** (Test A/B) en YouTube Studio.

### Títulos
- **1 sola idea fuerte y clara** por título (curiosidad, contraste, historia o debate).
- **NUNCA** hacer listas de 3 funciones tipo *patch notes* (ej. *"Ciudades, motos y modo cine..."* es mal título).
- Buenos ejemplos:
  - `¿Por qué los juegos modernos pesan 150 GB? Yo metí un mundo 3D en 200 bytes`
  - `¿Por qué casi todos los juegos hechos con IA se sienten vacíos?`
  - `Hice un Editor para crear Ciudades y Pistas en 5 Minutos en mi Juego 3D`

### Descripciones
- **Cortas, humanas y naturales**, que parezcan escritas por el creador (2–3 líneas + pregunta para comentarios + capítulos con timestamps). Sin exceso de hashtags ni relleno de marketing.

### Mesa editorial de títulos (usar subagentes)
- Cuando Walter pida ideas o elegir un título, ejecutar una revisión con **3 subagentes independientes**: (1) packaging/CTR y pareja título-miniatura, (2) audiencia/crecimiento del canal, y (3) promesa editorial/retención y gancho inicial.
- Dar a cada agente el mismo brief compacto: canal Walter Romero; Viper.io es un motor de experiencias 3D en navegador; posicionamiento de curiosidad/experimentos con el motor como demostración, sin venderlo; tono humano, profesional con toque gamer; audiencia potencial amplia + devs; rechazo a clichés, analogías arbitrarias, patch notes y afirmaciones infladas; tema y evidencia del metraje/transcripción disponibles; catálogo de videos para evitar repetir ángulos; analíticas con fecha y formato, si existen.
- Antes de elegir una promesa, comprobar qué demuestra realmente el metraje, el guion y el código. Si falta ese dato, presentar el título como condicional y sugerir una variante segura; nunca convertir un límite configurado en un resultado observado.
- Pedir a cada agente 2–3 propuestas distintas, público al que apuntan, riesgo de promesa y miniatura sugerida. El editor sintetiza: una recomendación principal, hasta dos alternativas realmente diferenciadas, texto de miniatura (1–3 palabras) y un gancho de 5–10 s alineado con el título.
- Evaluar claridad, curiosidad, alcance fuera del nicho, prueba visual y correspondencia con el video; descartar títulos que ganen clics pero no puedan sostener la retención. No presentar una predicción de CTR como certeza.
- Usar analíticas reales y recientes cuando estén disponibles; etiquetar datos viejos como históricos y evitar decidir a partir de muestras diminutas. Si la decisión puede beneficiarse de cambios recientes en YouTube, verificar la guía oficial con navegación.
- Para videos largos elegibles, recomendar la prueba nativa de títulos/miniaturas de YouTube cuando haya impresiones suficientes. Diseñar variantes con ángulos distintos; la prueba oficial elige por tiempo de reproducción, no solo CTR. Para Shorts, no sugerir esa función.

---

## 8. Entorno Windows, PowerShell y Quirks de FFmpeg 9.1

- **PowerShell 5.1:** usar `;` y verificar `$LASTEXITCODE` (NUNCA `&&` ni `||`, ni utilidades POSIX).
- **Windows Smart App Control** bloquea binarios sin firma (`remotion.exe`, `PyAV`, `pyrnnoise`): usar siempre `ffmpeg.exe` firmado y `scripts/transcribir.py`.
- **FFmpeg 9.1 quirks:**
  - Usar `-filter_complex` inline (no `-filter_complex_script`).
  - Al concatenar clips distintos, aplicar `setsar=1` en todas las entradas de video para evitar errores de `SAR mismatch`.
  - Al concatenar audios previamente renderizados, aplicar `asetpts=PTS-STARTPTS` en cada entrada para evitar `Non-monotonic DTS` y desfase.
  - No usar `loudnorm` en memes casi silenciosos (produce `NaN`/`Inf`); usar `dynaudnorm` + `volume=-6dB` + `alimiter`.
  - En Python + FFmpeg con `silenceremove`, el parámetro actual en FFmpeg 9.1 es `stop_silence=0.14` (no `leave_silence`).
- **OBS Studio (ya optimizado):** 30 fps, `qsv` (Intel QuickSync), `hybrid_mp4`, `BrowserHWAccel=false`, filtros de micro en orden: `RNNoise` → `Noise Gate` → `Compressor`.

---

## 9. Ahorro de Tokens

- Al editar, leer solo `.guion.txt` o `.transcripcion.json` (nunca el `catalogo.json` entero).
- No leer imágenes/storyboards innecesarios; extraer solo hojas de contacto pequeñas cuando haga falta elegir una toma de miniatura o verificar un frame.
- Si una tarea es de video largo con FFmpeg, correr el script en segundo plano sin hacer polling agresivo.

---

## 10. Estado Actual del Canal (26/12/2026 — `@Bry4NN` / Walter Romero)

- **Métricas en vivo (26/12/2026, YouTube Studio):** **2 suscriptores** (`+1` en 28d), **478 vistas en las últimas 48 h**, **323 vistas / 3.7 h en 28d**, tráfico **51% Exploración / 27% Sugeridos**, **98% usuarios nuevos** (`0%` habituales), demografía principal indicativa **Hombre 25–34**.
- **Hito clave V09 (`No metí más polígonos...`):** **`468` vistas en 1 día 14 h** (**#1 de 8**), **`10` likes**, **`4` comentarios**, **`3.0%` CTR en vivo**, **`1:11` AVD** (~22% retención) → valida el empaquetado split `ANTES vs DESPUÉS` y marca la prioridad #1: subir retención más allá del `1:11` con bucles abiertos, re-ganchos `PERO/ASÍ QUE` y personalidad/Avatar 3D estilo **Walter Romero + JasperDev RTX**.
- **Playbooks activos de los 4 Formatos y Prompts:**
  - `docs/ESTRATEGIA_4_FORMATOS_JASPERDEV_RTX.md` (Diagnóstico `@Bry4NN`, F1 Caos/Divertidos, F2 Fails + Arqueología Git, F3 Ciudades con Catastros + Shooters, F4 Reels/TikTok 12 Palabras, Mesa de 8 Pilotos y Auditoría Técnica `Graphify First`).
  - `docs/PROMPTS_Y_KITS_DM_12_PALABRAS.md` (5 kits DM verificados de 12 palabras exactas para Viper.io + Three.js/Godot/Unity + 6 prompts operativos del estudio).

| # | Carpeta en `C:\Users\Usuario\Desktop\YT-VIPER-IO\` | Tema / Estado |
|---|---|---|
| 00 | `00_Branding_Canal` | Banner real plano `2560x1440` + opciones de avatar (usuario aún busca un avatar más memorable) |
| 01 | `01_Editor_de_Emotes` | Video + SRT + miniatura + 3 TikToks (pendiente descripción en YT) |
| 02 | `02_Editor_de_Calles_3D` | Video + SRT + miniatura (pendiente descripción en YT) |
| 03 | `03_Pilares_Motos_y_Camaras` | Video v2 + SRT + 3 miniaturas (A/B/C) |
| 04 | `04_Ciudades_Motos_y_Modo_Cine` | Video v2 combinado (sin recuadro negro, 3 memes completos) + SRT + miniatura (pendiente descripción en YT) |
| 05 | `05_Juegos_IA_Vacios` | Video (`New Recording 18.m4a` + `.mov` 3K) + SRT + 2 miniaturas A/B (`VACÍO` y `100% IA vs HUMANO`) |
| 06 | `06_Mundos_3D_en_200_Bytes` | **`06_video_v3_pro.mp4`** (aprobado — cortes agresivos por `silenceremove` onda real + `carretera 2.0` + `bgm_energetico.mp3` + miniatura 3K `200 BYTES?`) |
| 07 | `07_Personaje_3D_Sin_Verse_Robot` | **`07_video_v2_memes.mp4`** (Video8.m4a + Broadcast Pro + 3 memes completos + miniaturas A/B; pendiente descripción en YT) |
| 08 | `08_Recursos_Emotes_y_Poses` | 8 clips WebM alfa + 8 clips MP4 fondo verde + 25 poses PNG transparentes (copiados también en `walter-romero-studio/recursos/emotes_y_poses/`) |
| 09 | `09_El_Salto_Visual_3D` | **`09_video.mp4`** (`5:27 min`, 564.3 MB, `New Recording 20.m4a` + 3K `.mov` shaders + carreras moto + ASS + `09_subtitulos.srt` + 3 miniaturas A/B/C reales) |
| 10 | `10_Armas_Que_No_Deberian_Existir` | **`10_video.mp4`** (`5:02 min`, captura GPU en sandbox `Xvfb` + mapa `Complejo Balístico Horizon 800×800` + 6 tarjetas técnicas + `10_subtitulos.srt` + 2 miniaturas A/B + 3 TikToks verticales) |
| 11 | `11_Moto_432kmh_Gravedad_y_Tron` | **`11_video.mp4`** (`4:30 min`, captura GPU en sandbox `Xvfb` + mapa `Costa Metrópolis 1200×1200` con 3 rotondas, viaductos `bent`, túnel `arch`, loop 40m, peralte 85° y rescate Lakitu 118 KB + `11_subtitulos.srt` + 2 miniaturas A/B + 3 TikToks verticales) |

- **Siguientes pasos sugeridos:**
  1. Publicar Videos 10 y 11 usando los paquetes listos en `docs/PAQUETES_PUBLICACION_V10_V11.md`.
  2. Completar las 4 descripciones faltantes en YouTube Studio (`01`, `02`, `04`, `07`).
  3. Para nuevos videos, desplegar **agente de marketing + agente de programación (Graphify First)** en paralelo.

---

## 11. Entorno Multiplataforma (Linux / Windows / macOS), Sandbox `Xvfb` y Graphify First

Este repositorio está preparado para que cualquier colaborador o agente de IA pueda clonar el estudio en otra computadora y producir/grabar videos de **Viper.io** sin rutas hardcodeadas ni dependencias de una sola máquina.

### Regla Obligatoria: Graphify First
- Antes de responder preguntas de arquitectura, auditar código de `THREE-game` o `Walter-RomeroStudio`, o buscar archivos a mano con `grep`/`find`, consultar primero el grafo (`graphify query`, `graphify path`, `graphify explain`) cuando exista `graphify-out/graph.json`, citando siempre `source_location`.
- Actualizar el grafo con `graphify update` después de commits relevantes (la carpeta `graphify-out/` se regenera localmente y no se versiona en Git).

### Regla Estricta de Sandbox en Linux (NUNCA tomar el escritorio del usuario)
- **PROHIBIDO** abrir navegadores de prueba, mover el cursor o grabar sobre el escritorio activo (`DISPLAY=:0.0`).
- Todas las capturas automatizadas en Linux se ejecutan dentro de un display virtual aislado **`Xvfb`** (`1280×808x24`), recortando `1280×720` con `GRAB_OFFSET=0,88` (gameplay 100% sin barras) o `GRAB_OFFSET=0,0` (para demostrar que corre en Chrome), con aceleración GPU WebGL2 (`--use-gl=angle --use-angle=gl-egl --enable-webgl --ignore-gpu-blocklist`) y codificación FFmpeg VAAPI (`h264_vaapi`) o fallback automático `libx264`.
- Ver detalles completos en `docs/GUIA_GRABACION_SANDBOX.md` y `docs/GUIA_OTRAS_COMPUTADORAS.md`.

### Variables de Entorno Portables (`.env.example`)
- `VIPER_REPO` (default `$HOME/ViperIO/THREE-game`)
- `VIPER_WEB_URL` (default `http://127.0.0.1:4178`) y `VIPER_API_URL` (default `http://127.0.0.1:8085/api`)
- `VIDEOS_DIR` (default `$HOME/VIDEOSVIPERIO`) y `AUDIOS_DIR` (default `$HOME/audiosVideos`)
- `STUDIO_DIR` (raíz del repositorio `Walter-RomeroStudio`) y `WORK_DIR` (default `.work/`, ignorado en Git)

### 11 Skills de Antigravity Incluidas (`.agents/skills/` y `skills/`)
1. `departamento-video-viper` — Orquesta Marketing/Growth + Auditor Técnico (Graphify First) + Mesa Editorial + Producción.
2. `grabar-viper-io` — Runbook de grabación Linux (`Xvfb` + VAAPI/x264) y OBS Windows + `scripts/grabar_pantalla.sh`.
3. `viper-entorno-local` — Levanta/diagnostica Docker (Postgres `:5433`, Redis `:6379`, MinIO `:9000/:9001`), Prisma, Node y Vite + `scripts/check_viper.sh`.
4. `editar-video` — Pipeline de edición FFmpeg Pro, audio Broadcast Pro, ASS Veritasium/Fireship y miniaturas reales.
5. `viper-experience-driven-dev` — Metodología Experience-Driven Development (EDD) + mapa de ramas remotas.
6. `viper-shaders-atmosphere` — 11 efectos post-proceso, 4 Art Shaders, 42 presets ShaderBrew y Death Studio.
7. `viper-cameras-motion-ui` — Camera Studio, miras 1x–16x, Viper Motion Studio (22 tools WebMCP) y 22 Emotes.
8. `viper-actors-stats-mechanics` — Actores/Lugares/Rutinas (WalterCPN), 18 tablas Analytics, MatchTracker, armas, motos, Tron y Lakitu.
9. `viper-map-builder` — Construcción de mapas 3D profesionales con prefabs, carreteras, rotondas e intersecciones.
10. `viper-gamedev-craft` — Principios de diseño de juego y pulido de mecánicas 3D.
11. `viper-creator-store` — Integración con tienda/catálogo de creadores de Viper.io.
