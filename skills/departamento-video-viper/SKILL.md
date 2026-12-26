---
name: departamento-video-viper
description: Coordina el departamento de Marketing/Growth, Programación/Auditor Técnico (Graphify-first), Grabación y Edición FFmpeg usando Walter Romero Studio para el canal de Viper.io en Linux. Usar cuando el usuario pida planear, elegir tema, titular, producir o editar un video nuevo.
---

# Departamento de Video — Walter Romero / Viper.io

## 1. Roles y Flujo Obligatorio

Antes de elegir tema o producir un video nuevo:
1. **Agente Marketing / Growth** (en paralelo):
   - Revisa métricas fechadas del canal (`Walter-RomeroStudio/AGENTS.md` §10), tendencias del nicho y estrategia **"promocionar sin promocionar"** (Caballo de Troya).
   - Propone 1 idea fuerte por título, miniaturas A/B 100% reales y clips TikTok/Shorts (15–35 s).
2. **Agente Programación / Auditor Técnico** (en paralelo):
   - Usa **Graphify First** (`graphify query` en `${VIPER_REPO:-$HOME/ViperIO/THREE-game}`).
   - Corre `git fetch --all --prune` seguro (sin merge/checkout destructivo) y audita commits reales en todas las ramas para garantizar **cero humo**.
3. **Mesa Editorial de Títulos (3 revisores independientes):**
   - Packaging/CTR + pareja título-miniatura, Audiencia/Crecimiento y Promesa/Retención (`0:00–0:10`).
4. **Grabación en Viper.io:** activar skill `grabar-viper-io`.
5. **Edición y Render (Linux + `Walter-RomeroStudio`):**
   - Audios fuente: `${AUDIOS_DIR:-$HOME/audiosVideos}/` (nunca borrar originales).
   - Carpeta de salida ordenada: `${VIDEOS_DIR:-$HOME/VIDEOSVIPERIO}/<NN>_<Tema>/` (`audio_original.m4a`, `guion.md`, `grabaciones/`, `tiktoks/`, `<NN>_video.mp4`, `<NN>_subtitulos.srt`, miniaturas A/B).
   - Estudio de assets/scripts: `${STUDIO_DIR:-$(pwd)}/` (`brand/bgm_energetico.mp3`, `brand/rnnoise_voz.rnnn`, `recursos/emotes_y_poses/`, `memes/catalogo.json`).

## 2. Reglas Bloqueadas de Audio y Video

- **Cortes de voz:** solo quitar retakes evidentes con `~0.15s` margen + `afade` `25ms`. **Nunca** micro-cortes por timestamps de Whisper. Usar siempre onda real:
  `silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14`
- **Cadena Broadcast Pro (1 pasada, audio limpio `.m4a`):**
  `aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,arnndn=m='brand/rnnoise_voz.rnnn':mix=0.68,afftdn=nf=-26:tn=1,silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,equalizer=f=150:t=q:w=1.1:g=2.4,equalizer=f=3400:t=q:w=1.3:g=2.6,equalizer=f=7500:t=q:w=1.6:g=-1.8,speechnorm=e=6:r=0.0001:l=1,acompressor=threshold=-16dB:ratio=3.0:attack=8:release=100:makeup=2,loudnorm=I=-15:TP=-1.2:LRA=9`
  *(No volver a aplicar `arnndn` si el audio ya trae RNNoise de OBS).*
- **BGM:** `brand/bgm_energetico.mp3` en loop a `-23` a `-25 dB`, `afade` salida `2.5s`, `alimiter=limit=0.92`.
- **Gráficos:** tarjetas estilo Veritasium/Fireship en ASS oscuro mate (`#0B0D12`, blanco `#F8FAFC`, cian `#38BDF8`, dorado `#E5B54A`).
- **Subtítulos:** quemados solo en el gancho (`~10–12 s`) en 16:9; el resto en `.srt` limpio y corregido (`Viper.io`, `draw call`, `splines`, `emotes`, `pretiles`, `rotondas`).
- **Memes:** cero relleno; solo usar para rematar y dejar correr su duración completa (`dynaudnorm=f=150:g=15:p=0.5,volume=-6dB,alimiter=limit=0.75`).
- **Miniaturas `1280×720`:** 100% capturas reales (cero arte IA), 1–3 palabras, variantes A y B con ángulos distintos.
