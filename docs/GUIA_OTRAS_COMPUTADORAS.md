# Guía Completa para Grabar y Editar Videos de Viper.io en Otras Computadoras

Esta guía permite que **cualquier persona en otra PC (Linux, Windows o macOS)** monte exactamente el mismo entorno de producción de **Walter Romero Studio** para levantar **Viper.io**, construir mundos AAA, grabar tomas limpias y renderizar videos de YouTube y TikTok/Shorts.

---

## 1. Requisitos Previos

| Herramienta | Versión recomendada | Para qué se usa |
|---|---|---|
| **Git** | 2.35+ | Clonar `Walter-RomeroStudio` y `CesarG503/THREE-game` |
| **Docker + Docker Compose** | 24+ | Levantar PostgreSQL (`:5433`), Redis (`:6379`) y MinIO S3 (`:9000/:9001`) |
| **Node.js + npm** | 20 LTS+ | Ejecutar cliente Vite (`:4178`), backend API/WS (`:8085`) y Playwright |
| **Python 3 + Pillow + NumPy** | 3.10+ | Generar tarjetas técnicas, miniaturas reales A/B y orquestar FFmpeg |
| **FFmpeg + ffprobe** | 6.0+ (con `arnndn`, `ass`, `loudnorm`) | Grabación `x11grab` (Linux), audio Broadcast Pro y render 1080p/9:16 |
| **Google Chrome / Chromium** | Reciente | Render WebGL2 de Viper.io |
| **Xvfb + xdotool** *(solo Linux)* | Estándar de distro | Sandbox virtual invisible para grabar sin tocar el escritorio real |
| **OBS Studio** *(Windows/macOS o manual)* | 30+ | Grabación manual con QuickSync / NVENC / VideoToolbox |
| **Graphify (`graphifyy`)** *(recomendado)* | `pip install graphifyy` | Grafo de conocimiento AST para auditar código de Viper.io en segundos |

### Instalación rápida de paquetes en Ubuntu / Debian / Mint / Pop!_OS
```bash
sudo apt update
sudo apt install -y git curl ffmpeg xvfb x11-utils xdotool python3 python3-pip python3-pil python3-numpy
pip install --user graphifyy
```
*(Instala también Docker Engine, Node.js 20 LTS y Google Chrome/Chromium si no los tienes.)*

### Instalación rápida en Windows 11/10 (PowerShell)
```powershell
winget install Git.Git OpenJS.NodeJS.LTS Python.Python.3.12 Gyan.FFmpeg OBSProject.OBSStudio Docker.DockerDesktop
pip install pillow numpy graphifyy
```

---

## 2. Clonar el Estudio y Activar las 11 Skills de IA

```bash
git clone https://github.com/W4lterRomero/Walter-RomeroStudio.git
cd Walter-RomeroStudio
cp .env.example .env
```

Si abres la carpeta `Walter-RomeroStudio` en **Antigravity**, las **11 skills** dentro de `.agents/skills/` y las reglas de `AGENTS.md` quedan activas automáticamente.

Edita `.env` solo si deseas cambiar las carpetas por defecto (`VIPER_REPO`, `VIDEOS_DIR`, `AUDIOS_DIR`).

---

## 3. Levantar Viper.io en Local (`CesarG503/THREE-game`)

### Opción automática en Linux (1 comando)
```bash
bash scripts/linux/setup_entorno_viper.sh
```

### Opción manual (Linux / Windows / macOS)
1. **Clonar el motor (modo ligero recomendado en equipos de 4–8 GB RAM):**
   ```bash
   mkdir -p ~/ViperIO
   git clone --single-branch --branch main --depth 30 \
     -c pack.threads=1 -c pack.windowMemory=100m \
     https://github.com/CesarG503/THREE-game.git ~/ViperIO/THREE-game
   cd ~/ViperIO/THREE-game
   ```
   *(Opcional: si vas a grabar videos de ramas específicas como `WalterCPN`, `feat/estadísticas` o `Walter-experience-integration`, consulta `.agents/skills/viper-experience-driven-dev/references/branch-map.md`.)*

2. **Configurar `.env` local** (dentro de `THREE-game/.env`):
   ```env
   DATABASE_URL="postgresql://game_user:game_password@localhost:5433/threejs_game?schema=public"
   REDIS_URL="redis://localhost:6379"
   S3_ENDPOINT="http://localhost:9000"
   S3_ACCESS_KEY="minioadmin"
   S3_SECRET_KEY="minioadmin123"
   S3_BUCKET="game-assets"
   PORT=8085
   ```

3. **Levantar infraestructura Docker, Prisma y compilar backend:**
   ```bash
   docker compose up -d
   npm install
   npx prisma generate
   npx prisma db push
   npx tsc
   ```

4. **Construir el grafo de código Graphify (regla Graphify First):**
   ```bash
   graphify . --mode code --no-html
   ```

5. **Iniciar Viper.io (cliente + servidor API/WebSocket):**
   ```bash
   npx concurrently -k -n web,api "npm run dev" "node ./dist/index.js"
   ```
   Verifica salud en otra terminal:
   ```bash
   curl -s http://127.0.0.1:8085/api/health
   # Debe responder: {"ok":true}
   ```
   El cliente web abrirá en `http://127.0.0.1:4178/`.

---

## 4. Construir los Mundos AAA de Demostración

En vez de grabar sobre un plano gris vacío, el estudio incluye un generador que crea y publica automáticamente una cuenta local de desarrollo y **dos mundos arquitectónicos completos**:

```bash
cd Walter-RomeroStudio
node scripts/linux/build_aaa_worlds.mjs
```

Esto genera en tu instancia local:
- **`v10-armas-100-rebotes` (Complejo Balístico Horizon, `800×800 m`):** campus con 2 rotondas, galería de concreto/acero con tragaluz, haces de luz volumétricos, deflectores angulados para 100 rebotes, holograma 3D, escudo de energía, pasarelas rocket-jump y torre francotirador a 145 m.
- **`v11-moto-432kmh-loop-tron` (Costa Metrópolis, `1200×1200 m`):** red urbana `CityStreetNetwork` con 3 rotondas con césped 3D y fuentes de cáusticas, intersecciones, autopista elevada con viaductos (`bent`), túnel abovedado (`arch`), loop vertical de 40 m, peralte de 85°, rascacielos multicapa, 3 motos y rescate aéreo `lakitu.glb` (118 KB).

*(Las credenciales de sesión local se guardan únicamente en `.work/studio_auth.json`, carpeta ignorada por `.gitignore`.)*

---

## 5. Grabar Tomas de Alta Calidad

### Opción A — Linux en Sandbox Virtual Aislado (`Xvfb`, recomendado)
No abre ventanas en tu pantalla ni toma tu ratón/teclado. Ver todos los detalles técnicos en [GUIA_GRABACION_SANDBOX.md](./GUIA_GRABACION_SANDBOX.md).

```bash
# Grabar las 5 tomas de V11 (1280x720 @ 30fps, hardware VAAPI o x264 automático)
xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v11_sandbox.mjs

# Grabar las 6 tomas de V10
xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v10_sandbox.mjs
```

### Opción B — Grabación Manual con OBS (Windows / macOS / Linux)
1. Configura OBS en **1920×1080** (o **1280×720** en laptops modestas) a **30 fps** (o 60 fps si tu GPU sobra), formato **MKV**, encoder **QuickSync H.264 / NVENC / Apple VT** (`CQP 18` o `18–25 Mbps`).
2. **NO grabes música de escritorio** encima de tu voz. Graba la voz aparte con celular (`.m4a` mono 48 kHz) en lugar silencioso.
3. Abre `http://127.0.0.1:4178/play/<slug>` o `/editor/<slug>` con sesión iniciada (nunca en modo Invitado si vas a abrir `Config. Avanzada` de armas o carreteras).
4. En **una sola toma clave** deja visible la **barra de URL de Chrome durante 2–3 segundos** (micro-disparador stealth). El resto en pantalla completa (`F11`).

### Validación obligatoria tras grabar (hoja de contacto + `ffprobe`)
```bash
ffprobe -v error -select_streams v:0 \
  -show_entries format=duration:stream=codec_name,width,height,r_frame_rate \
  -of compact=p=0:nk=1 toma.mkv

ffmpeg -y -v error -i toma.mkv -vf "fps=1/3,scale=426:240,tile=3x3" -frames:v 1 check_toma.jpg
```

---

## 6. Editar Audio, Video 1080p, Miniaturas A/B y TikToks

### Paso 1: Audio Broadcast Pro
```bash
python3 scripts/linux/build_audio_pro.py \
  --input ~/audiosVideos/mi_audio.m4a \
  --out-dir ~/VIDEOSVIPERIO/11_Moto_432kmh_Gravedad_y_Tron/edicion \
  --prefix v11
```
*(Usa `--keep "0.5-30.2,36.0-120.4"` si repetiste alguna frase y quieres conservar solo las tomas limpias antes de correr `silenceremove`.)*

### Paso 2: Render Final (16:9 YouTube + 2 Miniaturas Reales + 3 Shorts 9:16)
```bash
python3 scripts/linux/render_video_linux.py \
  --video v11 \
  --dir ~/VIDEOSVIPERIO/11_Moto_432kmh_Gravedad_y_Tron
```
- Detecta automáticamente **Intel VAAPI** (`/dev/dri/renderD128`); si estás en NVIDIA, AMD o solo CPU, cae automáticamente a **`libx264 -preset veryfast -crf 17`** (puedes forzar CPU con `FORCE_X264=1`).
- En Windows puedes usar los scripts dedicados en `scripts/render_v10_pro.py` o `scripts/renderizar_ffmpeg.py`.

---

## 7. Solución de Problemas Comunes

| Síntoma | Causa más común | Solución |
|---|---|---|
| `No se pudo cargar la experiencia.` al abrir `/editor/<slug>` | El JSON del mapa no tiene `gameConfig: { sequences: [], triggers: [] }` | Usa `build_aaa_worlds.mjs` o asegura `sequences: []` en `gameConfig` |
| La moto acelera y frena de golpe | En Viper.io `Shift` es `crouch` (freno/drift), no nitro | Para acelerar a tope mantén solo `W`; `Space` salta, `R` cambia al 2º asiento |
| El jugador no puede subirse a la moto con `F` | El spawn por defecto en `/play/` es `(0, 0, 0)` y la moto está a >3 m (o la pista está >0.6 m por encima del spawn bloqueando el raycast) | Coloca la moto dentro de 2 m de `(0, 0, 0)` y mantén la pista de salida en `y ≈ 0.24 m` |
| WebGL en negro dentro de `Xvfb` | Falta mesa EGL o GPU en contenedor sin DRI | Usa `--use-gl=angle --use-angle=gl-egl` (GPU real) o `--use-angle=swiftshader` (software CPU fallback) |
| Error `OOM` al clonar `THREE-game` en PC de 4 GB RAM | `git index-pack` consume demasiada memoria | Clona con `--single-branch --depth 30 -c pack.threads=1 -c pack.windowMemory=100m` |
