#!/usr/bin/env bash
# ==============================================================================
# Walter Romero Studio — Bootstrap 1-Comando para Viper.io en Linux
# Prepara cualquier PC Linux para levantar Viper.io, construir mundos AAA,
# grabar en sandbox aislado (Xvfb + GPU WebGL2 + VAAPI/x264) y editar videos.
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STUDIO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
VIPER_REPO="${VIPER_REPO:-$HOME/ViperIO/THREE-game}"
VIDEOS_DIR="${VIDEOS_DIR:-$HOME/VIDEOSVIPERIO}"
AUDIOS_DIR="${AUDIOS_DIR:-$HOME/audiosVideos}"

echo "=== 1. Verificando herramientas base ==="
MISSING=()
for bin in git docker node npm python3 ffmpeg ffprobe Xvfb xvfb-run; do
  if command -v "$bin" >/dev/null 2>&1; then
    echo "  [OK] $bin -> $(command -v "$bin")"
  else
    echo "  [FALTA] $bin"
    MISSING+=("$bin")
  fi
done

CHROME_BIN=""
for cand in google-chrome google-chrome-stable chromium chromium-browser; do
  if command -v "$cand" >/dev/null 2>&1; then
    CHROME_BIN="$(command -v "$cand")"
    echo "  [OK] Chrome/Chromium -> $CHROME_BIN"
    break
  fi
done
if [[ -z "$CHROME_BIN" ]]; then
  echo "  [FALTA] google-chrome / chromium"
  MISSING+=("google-chrome")
fi

if (( ${#MISSING[@]} > 0 )); then
  echo ""
  echo "Instala las dependencias faltantes (ejemplo Ubuntu/Debian):"
  echo "  sudo apt update && sudo apt install -y git ffmpeg xvfb x11-utils xdotool python3-pil python3-numpy"
  echo "  # Más Docker Engine, Node.js 20+ y Google Chrome / Chromium"
  exit 1
fi

echo ""
echo "=== 2. Comprobando aceleración de hardware VAAPI ==="
if [[ -e /dev/dri/renderD128 ]] && ffmpeg -hide_banner -loglevel error -f lavfi -i color=black:s=256x256:d=0.1 \
    -vaapi_device /dev/dri/renderD128 -vf 'format=nv12,hwupload' -c:v h264_vaapi -f null - >/dev/null 2>&1; then
  echo "  [OK] VAAPI hardware encode disponible (/dev/dri/renderD128)"
else
  echo "  [INFO] VAAPI no disponible; los scripts usarán libx264 automáticamente."
fi

echo ""
echo "=== 3. Clonando o actualizando Viper.io (THREE-game) en $VIPER_REPO ==="
mkdir -p "$(dirname "$VIPER_REPO")" "$VIDEOS_DIR" "$AUDIOS_DIR" "$STUDIO_DIR/.work"

if [[ ! -d "$VIPER_REPO/.git" ]]; then
  # Clon ligero compatible con equipos de poca RAM (4 GB+)
  git clone --single-branch --branch main --depth 30 \
    -c pack.threads=1 -c pack.windowMemory=100m \
    -c core.packedGitLimit=128m -c core.packedGitWindowSize=128m \
    https://github.com/CesarG503/THREE-game.git "$VIPER_REPO"
else
  echo "  Repo ya existe en $VIPER_REPO (rama: $(git -C "$VIPER_REPO" branch --show-current))"
fi

echo ""
echo "=== 4. Levantando contenedores Docker (Postgres :5433, Redis :6379, MinIO :9000) ==="
cd "$VIPER_REPO"
if [[ ! -f .env ]]; then
  if [[ -f .env.example ]]; then
    cp .env.example .env
    echo "  [OK] .env creado desde .env.example"
  else
    cat > .env <<'ENV'
DATABASE_URL="postgresql://game_user:game_password@localhost:5433/threejs_game?schema=public"
REDIS_URL="redis://localhost:6379"
S3_ENDPOINT="http://localhost:9000"
S3_ACCESS_KEY="minioadmin"
S3_SECRET_KEY="minioadmin123"
S3_BUCKET="game-assets"
PORT=8085
ENV
    echo "  [OK] .env local creado por defecto"
  fi
fi

docker compose up -d

echo ""
echo "=== 5. Instalando dependencias Node, Prisma y compilando backend ==="
npm install
npx prisma generate
npx prisma db push || echo "  [INFO] Si la BD ya tenía tablas creadas, continúa sin problema."
npx tsc

echo ""
echo "=== 6. Verificando Graphify (opcional, recomendado para Graphify First) ==="
if command -v graphify >/dev/null 2>&1; then
  echo "  [OK] graphify detectado -> $(command -v graphify)"
  if [[ ! -f "$VIPER_REPO/graphify-out/graph.json" ]]; then
    echo "  Construyendo grafo AST de Viper.io..."
    (cd "$VIPER_REPO" && graphify . --mode code --no-html || true)
  fi
else
  echo "  [INFO] Graphify no instalado aún. Puedes instalarlo con: pip install graphifyy"
fi

echo ""
echo "========================================================================"
echo " ¡ENTORNO LISTO!"
echo " 1) Arranca Viper.io:"
echo "    cd \"$VIPER_REPO\" && npx concurrently -k -n web,api \"npm run dev\" \"node ./dist/index.js\""
echo " 2) Crea los mundos AAA de demostración (V10 y V11):"
echo "    node \"$STUDIO_DIR/scripts/linux/build_aaa_worlds.mjs\""
echo " 3) Graba en sandbox aislado (sin tocar tu pantalla):"
echo "    xvfb-run -a -s \"-screen 0 1280x808x24\" node \"$STUDIO_DIR/scripts/linux/record_v11_sandbox.mjs\""
echo "========================================================================"
