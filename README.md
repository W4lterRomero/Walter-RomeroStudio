# Walter Romero Studio — Producción de Videos y Mundos AAA para Viper.io

Estudio completo de **Marketing/Growth, Auditoría Técnica (`Graphify First`), Diseño de Mundos 3D (EDD), Grabación en Sandbox Aislado (`Xvfb` + GPU WebGL2 + VAAPI/x264) y Edición Broadcast Pro (FFmpeg + Remotion)** para crear videos de YouTube y TikTok/Shorts sobre **Viper.io** (motor de experiencias 3D en el navegador basado en Three.js + Rapier3D WASM + WebSockets).

Diseñado para que **cualquier persona en cualquier computadora (Linux, Windows o macOS)** pueda clonar este repositorio, levantar Viper.io en local, construir mapas de demostración de alta calidad, grabar gameplay sin interrumpir su escritorio y renderizar videos listos para publicar.

---

## Inicio Rápido en Otra Computadora (5 minutos en Linux)

> Para la guía paso a paso completa (Linux, Windows con OBS y macOS), abre [docs/GUIA_OTRAS_COMPUTADORAS.md](./docs/GUIA_OTRAS_COMPUTADORAS.md).

```bash
# 1. Clona este estudio (incluye reglas AGENTS.md y las 11 skills de Antigravity/Codex)
git clone https://github.com/W4lterRomero/Walter-RomeroStudio.git
cd Walter-RomeroStudio
cp .env.example .env

# 2. Prepara Viper.io (clona CesarG503/THREE-game, levanta Docker Postgres/Redis/MinIO, Prisma, tsc y Graphify)
bash scripts/linux/setup_entorno_viper.sh

# 3. Arranca Viper.io en local (en una terminal aparte)
cd "${VIPER_REPO:-$HOME/ViperIO/THREE-game}"
npx concurrently -k -n web,api "npm run dev" "node ./dist/index.js"

# 4. Crea/actualiza los mundos AAA de demostración (V10 Complejo Balístico + V11 Costa Metrópolis)
cd -
node scripts/linux/build_aaa_worlds.mjs

# 5. Graba tomas 1280x720 30fps en SANDBOX AISLADO (100% invisible, sin tocar tu pantalla)
xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v11_sandbox.mjs
xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v10_sandbox.mjs

# 6. Procesa tu voz con la cadena Broadcast Pro (RNNoise + corte por onda real + BGM -24 dB)
python3 scripts/linux/build_audio_pro.py --input ~/audiosVideos/mi_voz.m4a --out-dir ~/VIDEOSVIPERIO/11_Moto/edicion --prefix v11

# 7. Renderiza YouTube 1080p + 2 miniaturas reales A/B + 3 TikToks verticales (1080x1920)
python3 scripts/linux/render_video_linux.py --video v11 --dir ~/VIDEOSVIPERIO/11_Moto_432kmh_Gravedad_y_Tron
```

---

## Arquitectura del Flujo de Producción

```mermaid
flowchart LR
  A["1. Idea + Guion<br/>Marketing + Auditor Graphify"] --> B["2. Mundo AAA en Viper.io<br/>Skills EDD + build_aaa_worlds.mjs"]
  B --> C["3. Grabación Limpia<br/>Linux Xvfb Sandbox / Windows OBS"]
  C --> D["4. Voz Broadcast Pro<br/>RNNoise + silenceremove + BGM -24dB"]
  D --> E["5. Render Pro FFmpeg<br/>1080p + ASS + 2 Miniaturas + 3 TikToks"]
  E --> F["6. QC Final<br/>ffprobe + Hojas de Contacto"]
```

---

## Las 11 Skills de IA Incluidas (`.agents/skills/` y `skills/`)

Al abrir esta carpeta en **Antigravity** (o en agentes compatibles con `.agents/skills/`), todas las skills se descubren automáticamente:

| Skill | Qué hace | Cuándo usarla |
|---|---|---|
| `departamento-video-viper` | Coordina Marketing/Growth + Auditoría Técnica (`Graphify First`) + Grabación + Edición | Al elegir tema, titular, guionar o producir cualquier video nuevo |
| `grabar-viper-io` | Runbook y `grabar_pantalla.sh` para captura en **sandbox `Xvfb` aislado** (VAAPI/x264) u OBS | Siempre que grabes gameplay, UI o B-roll de Viper.io |
| `viper-entorno-local` | Runbook y `check_viper.sh` para diagnosticar Docker, Postgres, Redis, MinIO, Prisma y Vite | Antes de grabar demos o reiniciar Viper.io local |
| `viper-experience-driven-dev` | Metodología **EDD** + mapa auditado de `origin/main` y las 10 ramas remotas (`branch-map.md`) | Al diseñar experiencias/mapas AAA coherentes para cualquier género |
| `viper-shaders-atmosphere` | Post-procesado (11 efectos, 4 Art Shaders), `ShaderProps`, `LightShaft`, `GrassPatch`, `ShaderBrew` (42) y Death Studio | Al ambientar, iluminar y dar dirección de arte a un mapa |
| `viper-cameras-motion-ui` | Camera Studio, cámaras de interiores (`WalterCPN`), Viper Motion Studio, WebMCP (22 tools) y 22 Emotes | Al dirigir encuadres, HUD reactivo y secuencias cinematográficas |
| `viper-actors-stats-mechanics` | Actores/NPCs (`WalterCPN`), Telemetría (18 tablas `feat/estadísticas`), armas, motos/Tron/Lakitu, Splatoon y carreteras | Al acoplar mecánicas jugables, circuitos y sistemas sociales |
| `editar-video` | Reglas de ritmo, subtítulos, tarjetas Veritasium/Fireship y control de calidad | Al editar YouTube 16:9 y TikToks/Shorts 9:16 |
| `viper-map-builder` | Construcción estructural de escenarios y prefabs | Al armar mapas y piezas modulares |
| `viper-gamedev-craft` | Principios de *game feel*, diseño de niveles y retroalimentación | Al pulir mecánicas y ritmo jugable |
| `viper-creator-store` | Estándares de prefabs y recursos reutilizables | Al empaquetar prefabs del Creator Store |

---

## Estructura del Repositorio

| Carpeta / Archivo | Contenido |
|---|---|
| `AGENTS.md` | Reglas maestras bloqueadas del canal (identidad, Graphify First, audio Broadcast Pro, sandbox `Xvfb`, cero ventas/humo) |
| `.agents/skills/` y `skills/` | Las 11 skills de IA + scripts (`grabar_pantalla.sh`, `check_viper.sh`) y referencias técnicas auditadas |
| `scripts/linux/` | Suite portable multi-máquina: `setup_entorno_viper.sh`, `build_aaa_worlds.mjs`, `catastro_to_viper.py`, `arqueologia_git_sandbox.sh`, `record_v10_sandbox.mjs`, `record_v11_sandbox.mjs`, `build_audio_pro.py`, `make_cards.py`, `render_video_linux.py` |
| `scripts/` | Scripts originales de Windows/FFmpeg (`build_v10_audio.py`, `make_v10_cards.py`, `render_v10_pro.py`, `transcribir.py`, etc.) |
| `brand/` | Identidad y audio base: `bgm_energetico.mp3`, `rnnoise_voz.rnnn`, `intro_music.mp3`, logos |
| `docs/` | Guías completas ([GUIA_OTRAS_COMPUTADORAS.md](./docs/GUIA_OTRAS_COMPUTADORAS.md), [GUIA_GRABACION_SANDBOX.md](./docs/GUIA_GRABACION_SANDBOX.md), [PAQUETES_PUBLICACION_V10_V11.md](./docs/PAQUETES_PUBLICACION_V10_V11.md), [ESTRATEGIA_4_FORMATOS_JASPERDEV_RTX.md](./docs/ESTRATEGIA_4_FORMATOS_JASPERDEV_RTX.md), [PROMPTS_Y_KITS_DM_12_PALABRAS.md](./docs/PROMPTS_Y_KITS_DM_12_PALABRAS.md)), plan de temporada 2, auditoría y guiones `05–19` |
| `internal-tools/mcp-viper/` | Utilidades MCP locales para manipular mapas de Viper.io |
| `remotion/` | Proyecto Remotion opcional para composiciones declarativas en React |
| `.env.example` | Plantilla segura de rutas y configuración local (sin secretos) |

---

## Reglas Bloqueadas del Estudio (Resumen)

1. **Graphify First:** antes de auditar o hacer afirmaciones técnicas sobre `THREE-game`, consultar `graphify query` sobre `graphify-out/graph.json` y citar el código real.
2. **Grabación en Sandbox Aislado (Linux):** nunca abrir Chrome ni tomar el cursor sobre el escritorio real del usuario (`DISPLAY=:0.0`). Usar siempre `xvfb-run -a -s "-screen 0 1280x808x24"` con WebGL2 por hardware (`--use-gl=angle --use-angle=gl-egl`) y captura `GRAB_OFFSET=0,88` para tomas sin bordes.
3. **Promocionar sin promocionar:** cero tono de ventas dentro del video; barra de Chrome visible ~2–3 s como micro-disparador natural; CTA únicamente en el comentario fijado.
4. **Audio Broadcast Pro:** cortes de silencio por onda real con `silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14`, limpieza neural con `brand/rnnoise_voz.rnnn`, y BGM `brand/bgm_energetico.mp3` a `-24 dB` con `alimiter=limit=0.92`.
5. **Estética y Miniaturas:** paleta `#0B0D12` / `#F8FAFC` / `#38BDF8` / `#E5B54A`, gráficos planos estilo Veritasium/Fireship, cero memes de relleno y **miniaturas 100 % capturas reales de Viper.io** (cero arte generado por IA).
