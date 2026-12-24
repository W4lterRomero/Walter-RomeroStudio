---
name: editar-video
description: Flujo completo y de bajo consumo de tokens para producir videos de YouTube/TikTok de Walter Romero (Viper.io - Motor de Experiencias 3D). Usar siempre que el usuario pida editar un video, escribir un guion, crear miniaturas o mejorar audio.
---

# Estudio de Video — Walter Romero (Viper.io)

## 1. Identidad y Posicionamiento
- **Canal:** Walter Romero (`@walterromero3d`) — **Viper.io** es un **motor de experiencias 3D en el navegador** (Three.js + Rapier3D WASM), NO solo un juego.
- **Estrategia de contenido ("Promocionar sin promocionar"):** El tema del video es un gancho viral masivo (misterio técnico, debate, experimento); Viper.io corre de fondo como laboratorio/prueba visual. Cero lenguaje de ventas; CTA solo en comentario fijado.
- **Guiones:** Directos al grano, cero analogías genéricas ("pastel congelado"), balance técnico justo (datos reales verificados del código: `200 bytes` horizonte, `5-80 KB` mapas JSON, `1 draw call`, motos `432 km/h`, muro Tron, IK, Viper Motion Studio `2-13 KB` JSON).

## 2. Rutas del Estudio
- **Workspace estudio:** `c:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\`
- **FFmpeg 9.1 / ffprobe:** `C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\`
- **Videos de fondo 3K (`.mov` + `carretera 2.0`):** `c:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\MaterialesParaVideosDeFondo\VIPER VIDEO\VIPER VIDEO\`
- **Audio / Branding:** `brand/bgm_energetico.mp3` (100 BPM loop, `-23` a `-24 dB`), `brand/rnnoise_voz.rnnn`, `brand/logo.jpg`.
- **Avatar 3D (Emotes y Poses):** `recursos/emotes_y_poses/` (`catalogo.json`, `01_Clips_Transparentes_WebM/`, `02_Clips_Fondo_Verde_MP4/`, `03_Poses_PNG_Transparente/`, `04_Vista_Previa/hoja_contacto_poses.png`).
- **Entregables ordenados:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\` (`00_Branding_Canal`, `01_...` a `06_...`, `08_Recursos_Emotes_y_Poses`, `ESTRATEGIA_GROWTH_VIPERIO.md`, `BANCO_TITULOS_VIRALES.md`).
- **Código fuente Viper.io:** `C:\Users\Usuario\Documents\ChatGPT\viperio\THREE-game` y worktrees en `C:\Users\Usuario\Desktop\Proyectos\THREE-game-claude`.

## 3. Reglas de Oro de Edición (Bloqueadas)
1. **Cortes de voz agresivos y dopamínicos SIN cortar palabras:**
   - Recortar primero solo las repeticiones/retakes (con `0.15s` de margen + `afade` de `25ms`).
   - **NUNCA** hacer micro-cortes con timestamps de palabras de Whisper (cortan sílabas).
   - Usar **siempre** `silenceremove` por onda real de audio:
     `silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14`
2. **Cadena de Voz Broadcast Pro (1 sola pasada — preferir audio limpio del celular `.m4a`):**
   ```
   aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,
   arnndn=m='brand/rnnoise_voz.rnnn':mix=0.68,afftdn=nf=-26:tn=1,
   silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,
   equalizer=f=150:t=q:w=1.1:g=2.4,equalizer=f=3400:t=q:w=1.3:g=2.6,equalizer=f=7500:t=q:w=1.6:g=-1.8,
   speechnorm=e=6:r=0.0001:l=1,acompressor=threshold=-16dB:ratio=3.0:attack=8:release=100:makeup=2,
   loudnorm=I=-15:TP=-1.2:LRA=9
   ```
   *(Si el audio viene de OBS con RNNoise ya activo, NO volver a aplicar `arnndn` para evitar doble filtro).*
3. **Video y Diseño:**
   - Usar clips 3K `.mov` recortados a 16:9 puro (`crop=3024:1700:0:150,scale=1920:1080:flags=lanczos,fps=30,setsar=1`) con `CRF 17`, cambiando de plano cada ~25–35s.
   - Tarjetas visuales limpias en ASS (estilo Veritasium/Fireship: fondo oscuro mate, texto plano blanco/cian, cero saturación).
   - **Memes:** Cero memes de relleno; solo meter un meme cuando remate de verdad un momento y dejarlo correr a su **duración completa**.
4. **Miniaturas y Títulos:**
   - **100% capturas reales en 3K** de Viper.io (CERO arte genérico de IA). Contraste visual fuerte (`200 BYTES? / VS 150 GB`, `1 CLIC → 5 MINUTOS`, `100% IA vs HUMANO`).
   - **1 sola idea fuerte por título** (nunca listas de 3 features tipo patch notes).

## 4. Ahorro de Tokens y Entorno Windows
- PowerShell 5.1: usar `;` (nunca `&&`).
- Windows Smart App Control bloquea binarios sin firma (`remotion.exe`, `PyAV`, `pyrnnoise`): usar siempre `ffmpeg.exe` firmado y `scripts/transcribir.py` (CPU `faster-whisper`).
- Al editar, leer solo `.guion.txt` o `.transcripcion.json` (nunca leer `catalogo.json` entero ni extraer imágenes innecesarias).

5. **Selección de tema para cada video nuevo (OBLIGATORIO):**
   - **SIEMPRE** que Walter diga que quiere sacar un nuevo video, desplegar primero **2 subagentes en paralelo**:
     1. **Agente de Marketing / Growth:** analiza métricas actuales del canal, tendencias del nicho, ángulo stealth ("promocionar sin promocionar"), promesa/título de 1 idea, conceptos de miniatura A/B 100% reales y ganchos para Shorts.
     2. **Agente de Programación / Auditor Técnico:** primero actualiza referencias remotas de forma segura (`git fetch --all --prune`, sin hacer merge/checkout destructivo) en los repos/worktrees de Viper.io y revisa los **commits recientes de todas las ramas** para contrastar qué está realmente hecho y qué no, más el metraje nuevo (cero humo).
   - Solo después de cruzar ambos informes proponer los mejores 2–3 temas.

## 5. Mesa de títulos para crecer en YouTube
Cuando Walter pida un título, usa 3 revisores independientes con el mismo contexto:
1. **Packaging:** claridad del título, clic potencial y pareja con miniatura.
2. **Audiencia:** alcance fuera de desarrolladores, encaje con el canal y oportunidad de crecimiento.
3. **Edición/retención:** promesa que el video sí paga, evidencia visual y gancho inicial.

Entrega a cada revisor el tema, guion/transcripción o metraje disponible, hechos comprobables, catálogo reciente para evitar repetición, preferencias del creador y analíticas fechadas. La marca es Walter Romero; Viper.io es el laboratorio visual (motor 3D de navegador), no el tema de venta. El tono es natural, profesional con toque gamer, ágil y sin clichés, analogías genéricas ni humo.

Pide 2–3 opciones por revisor con público, riesgo de promesa y miniatura. Sintetiza una recomendación y hasta dos variantes que prueben ángulos distintos, más texto de miniatura (1–3 palabras) y una frase de apertura de 5–10 segundos. No afirmes que un título subirá el CTR. Si no está confirmado que el metraje demuestra una promesa, marca la opción como condicional y da una alternativa verificable. Trata analíticas antiguas o pequeñas como indicativas, no concluyentes; busca guía oficial actual si el consejo depende de reglas recientes. La prueba A/B nativa de títulos/miniaturas aplica a videos largos elegibles y escoge por tiempo de reproducción; no recomendarla para Shorts.
