---
name: grabar-viper-io
description: Runbook y scripts para grabar tomas de alta calidad de Viper.io en Linux (X11, OBS o FFmpeg VAAPI/x11grab), verificar calidad con ffprobe y checklists exactos por video (V10, V11 y nuevos). Usar siempre que el usuario pida grabar gameplay, demos, paneles o B-roll de Viper.io.
---

# Grabar Viper.io (Alta Calidad en Linux)

Skill operativa para capturar tomas reales, nítidas y sincronizadas de **Viper.io** en `${VIDEOS_DIR:-$HOME/VIDEOSVIPERIO}/<NN>_<Tema>/grabaciones/`.

## 1. Pre-vuelo Obligatorio (antes de grabar)

1. **Verificar entorno local:** activar la skill `viper-entorno-local` y confirmar Docker (`postgres :5433`, `redis :6379`, `minio :9000`), API y cliente Vite en línea.
2. **Verificar rama y sesión (CRÍTICO):**
   - Revisar `git -C ${VIPER_REPO:-$HOME/ViperIO/THREE-game} branch --show-current` — debe coincidir con el video (`origin/main` para V10/V11/V12/V13/V14/V15/V16; ramas específicas para V17/V18/V19).
   - **Nunca grabar en modo Invitado** si la toma requiere editor de armas, `MuzzleEditor`, `BlastControls`, `RoadBanking`, `RoadLoops`, `RoadSectionBrush` o biblioteca.
3. **Cuidar RAM (`3.6 GiB`):** cerrar pestañas extra y apps pesadas antes de lanzar captura.
4. **Regla visual stealth ("promocionar sin promocionar"):** dejar la **barra de Chrome visible durante 2 segundos** en una toma de acción clave (micro-disparador de *"¿eso corre en el navegador?"*).
5. **Confirmar consola limpia:** revisar que no haya errores CORS de texturas `animated:` ni glitches visibles antes de la toma principal.

## 2. Captura Recomendada (Sandbox Aislado — Sin tocar `:0.0`)

### Opción A — Sandbox Virtual `Xvfb` + GPU ANGLE EGL + FFmpeg VAAPI (OBLIGATORIA para automatización)
**Nunca abrir ventanas de Chrome ni tomar el teclado/ratón del escritorio real del usuario (`DISPLAY=:0.0`).** Ejecutar todo dentro de un display virtual `Xvfb`:

```bash
xvfb-run -a -s "-screen 0 1280x720x24" bash -c '
  # Chrome corre dentro de $DISPLAY (:99) con aceleración GPU real Intel UHD 600 (ANGLE gl-egl)
  # y grabar_pantalla.sh captura $DISPLAY con h264_vaapi sin barra de tareas ni interrupciones
  DISPLAY="$DISPLAY" bash ".agents/skills/grabar-viper-io/scripts/grabar_pantalla.sh" \
    "${VIDEOS_DIR:-$HOME/VIDEOSVIPERIO}/10_Armas_Que_No_Deberian_Existir/grabaciones/toma01_rebotes.mkv" \
    30
'
```

- Flags obligatorios de Chrome dentro de `Xvfb` para WebGL 2 por hardware (Intel UHD 600):
  `--window-size=1280,720 --window-position=0,0 --disable-dev-shm-usage --use-gl=angle --use-angle=gl-egl --enable-webgl --ignore-gpu-blocklist`.
- Cero ventanas en `:0.0`, cero interferencia con el ratón/teclado del usuario y cero barra de tareas XFCE en el video (`1280x720` limpio al 100%).
- Si `/dev/dri/renderD128` está disponible y `h264_vaapi` funciona, usa codificación por hardware (**Intel UHD 600**, bajo CPU); si no, cae automáticamente a `libx264 -preset ultrafast -crf 17`.

### Opción B — OBS Studio (si Walter graba manualmente)
- Perfil recomendado en este hardware: `1280x720` `30 fps`, contenedor `MKV` (o `hybrid_mp4`), encoder `FFmpeg VAAPI H.264` (`CQP 18–20`) o `x264 ultrafast CRF 17`.
- **No mezclar música de escritorio** en las grabaciones con voz. La voz final siempre se prioriza desde celular (`.m4a` mono 48 kHz) en `${AUDIOS_DIR:-$HOME/audiosVideos}/`.

### Opción C — Lanzar Chrome limpio para grabar
```bash
google-chrome --new-window --window-size=1280,720 --window-position=0,0 \
  --disable-gpu-sandbox --autoplay-policy=no-user-gesture-required \
  "http://127.0.0.1:5173" &
```
*(Ajustar puerto si Vite levanta en `5187` u otro; confirmar con `ss -tlnp`.)*

## 3. Checklists de Tomas por Video

### V10 — Armas (`10_Armas_Que_No_Deberian_Existir`)
Consultar también `${VIDEOS_DIR:-$HOME/VIDEOSVIPERIO}/10_Armas_Que_No_Deberian_Existir/broll_plan.json`:
1. Pistola base vs `maxBounces = 100` en cuarto cerrado (`~1.5 min`).
2. `AdvancedWeaponConfigPanel` + `MuzzleEditor` (ejes `X/Y/Z` `step=0.001`) + escopeta retroceso `10` / sniper (`~1 min`).
3. `BlastControls` (`radius`, `damage = 500`, `impacts > 1`) + 3 saltos **rocket-jump** (`playerImpulseUp=15`, `Back=5`) (`~1.5 min`).
4. Selector `ShotVfx` (8 perfiles: `quarks`, `burst`, `plasma`, `solar`, `arcane`, `comet`, `pulse`, etc.) + estela `BallisticRibbon` con barra Chrome visible `2–3 s` + mira `x16` (`~1.5 min`).
5. Toma honesta: `CombatTracker.ts` resaltando `"victims still decide their own health locally"` + tamaño de `torreta.glb` (`33.31 MB`) + "granada" improvisada con rebote + caída (`~1 min`).

### V11 — Moto 432 km/h (`11_Moto_432kmh_Gravedad_y_Tron`)
1. Moto a default `22 m/s` (`79 km/h`) vs tope `120 m/s` (`432 km/h`) + jetpack + líneas de velocidad y FOV `+30°` (`~1.5 min`).
2. `RoadBanking` hasta `90°` + `RoadLoops` de radio `80 m` atravesado con `LoopAssist` (`~1.5 min`).
3. `RoadSectionBrush` cortando pista en rampa + `Backflip`, `Barrel Roll`, `Spin 360°` y HUD combo `x5` (`~1.5 min`).
4. `VehicleTronWall` (`height` hasta `6 m`, `instantKill`) con barra Chrome visible `2 s` + vista pasajero 2 asientos girando `85°` (`~1 min`).
5. Rescate `lakitu.glb` (`118 KB`) cayendo de un loop + toma honesta de carpeta de vehículos (solo `Motorbike.glb`) (`~1 min`).

## 4. Validación Obligatoria Post-Grabación

Siempre verificar cada clip capturado antes de editar:

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,avg_frame_rate,bit_rate \
  -show_entries format=duration,size -of default=noprint_wrappers=1 "<archivo.mkv>"
```

Y sacar una hoja de contacto ligera para descartar congelamientos, pantallas negras o menús colados:

```bash
ffmpeg -y -i "<archivo.mkv>" -vf "fps=1/5,scale=320:-1,tile=4x3" -frames:v 1 "/tmp/check_toma.jpg"
```

Si una toma tiene glitches, UI no deseada o caída brusca de FPS, repetir únicamente ese plano.
