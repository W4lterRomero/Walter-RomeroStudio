#!/usr/bin/env bash
# ==============================================================================
# Walter Romero Studio — Arqueología Git Segura en Sandbox Xvfb (Formato 2)
#
# Levanta un commit histórico de THREE-game en un git worktree temporal (/tmp),
# con puertos alternos (API 8095 / Vite 5179) y DB temporal viper_arch (si aplica),
# captura 15s + screenshot 1280x720 en Xvfb aislado SIN tocar el repo principal,
# el daemon activo ni el escritorio real (DISPLAY=:0.0), y limpia todo al salir.
#
# Uso:
#   bash scripts/linux/arqueologia_git_sandbox.sh <COMMIT_HASH> [SEGUNDOS=15] [OUT_DIR]
#
# Hitos verificados de THREE-game:
#   1e3f611  (2026-05-14) Era primitiva sin carreteras, terreno ni shaders
#   9bb440a  (2026-05-27) Primer editor de armas + fail textura pad invertida
#   09af61b  (2026-11-28) Primer salto a Carreteras 3D + Ciudad + Motos Tron
#   be2eb81  (2026-12-06) Llegada de postprocessing y ShaderProps
#   b90988b  (2026-12-20) Explosión Art Shaders (Van Gogh / Kuwahara / Halftone)
# ==============================================================================
set -euo pipefail

COMMIT="${1:-}"
DUR="${2:-15}"
OUT_DIR="${3:-${VIDEOS_DIR:-$HOME/VIDEOSVIPERIO}/_arqueologia_git}"
VIPER_REPO="${VIPER_REPO:-$HOME/ViperIO/THREE-game}"
API_PORT="${ARCH_API_PORT:-8095}"
WEB_PORT="${ARCH_WEB_PORT:-5179}"

if [[ -z "$COMMIT" ]]; then
  echo "Uso: bash $0 <COMMIT_HASH> [SEGUNDOS=15] [OUT_DIR]" >&2
  exit 1
fi

if [[ ! -d "$VIPER_REPO/.git" ]]; then
  echo "❌ No se encontró repo Git en VIPER_REPO=$VIPER_REPO" >&2
  exit 1
fi

SHORT_HASH="$(git -C "$VIPER_REPO" rev-parse --short "$COMMIT")"
WT="/tmp/viper-arch-${SHORT_HASH}"
CHR_PROFILE="/tmp/chrome-arch-${SHORT_HASH}"
mkdir -p "$OUT_DIR"

API_PID=""
WEB_PID=""
HAS_DB="0"

cleanup() {
  echo "🧹 Limpiando procesos, worktree y recursos temporales..."
  [[ -n "$API_PID" ]] && kill "$API_PID" 2>/dev/null || true
  [[ -n "$WEB_PID" ]] && kill "$WEB_PID" 2>/dev/null || true
  rm -rf "$CHR_PROFILE"
  git -C "$VIPER_REPO" worktree remove --force "$WT" 2>/dev/null || rm -rf "$WT"
  git -C "$VIPER_REPO" worktree prune 2>/dev/null || true
  if [[ "$HAS_DB" == "1" ]] && docker ps --format '{{.Names}}' | grep -qx "threejs-game-postgres"; then
    docker exec threejs-game-postgres psql -U "${POSTGRES_USER:-game_user}" -d postgres \
      -c "DROP DATABASE IF EXISTS viper_arch;" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

echo "⛏️  Creando worktree aislado para commit ${SHORT_HASH} en ${WT}..."
git -C "$VIPER_REPO" worktree remove --force "$WT" 2>/dev/null || rm -rf "$WT"
git -C "$VIPER_REPO" worktree add --detach "$WT" "$COMMIT"

if [[ -f "$WT/prisma/schema.prisma" ]]; then
  HAS_DB="1"
  echo "🗄️  Preparando base temporal viper_arch en Postgres..."
  PG_USER="$(grep -E '^POSTGRES_USER=' "$VIPER_REPO/.env" 2>/dev/null | cut -d= -f2- | tr -d '"' || echo "game_user")"
  docker exec threejs-game-postgres psql -U "$PG_USER" -d postgres -c "DROP DATABASE IF EXISTS viper_arch;" >/dev/null
  docker exec threejs-game-postgres psql -U "$PG_USER" -d postgres -c "CREATE DATABASE viper_arch;" >/dev/null
  sed -E \
    -e "s|^PORT=.*|PORT=${API_PORT}|" \
    -e "s|^VITE_DEV_PORT=.*|VITE_DEV_PORT=${WEB_PORT}|" \
    -e "s|(postgresql://[^/]+/)[^?]+|\1viper_arch|" \
    "$VIPER_REPO/.env" > "$WT/.env"
  echo "API_PROXY_TARGET=http://127.0.0.1:${API_PORT}" >> "$WT/.env"
  (cd "$WT" && npm ci --prefer-offline --no-audit --no-fund && npx prisma generate && npx prisma db push --skip-generate)
else
  echo "📦 Commit pre-Prisma detectado (sin Postgres requerido)..."
  (cd "$WT" && npm ci --prefer-offline --no-audit --no-fund)
fi

echo "🚀 Levantando API en :${API_PORT} y Vite en :${WEB_PORT}..."
(cd "$WT" && PORT="$API_PORT" npx tsc && PORT="$API_PORT" node ./dist/index.js > "/tmp/arch-api-${SHORT_HASH}.log" 2>&1) &
API_PID=$!
(cd "$WT" && VITE_DEV_PORT="$WEB_PORT" API_PROXY_TARGET="http://127.0.0.1:${API_PORT}" \
  npx vite --host 127.0.0.1 --port "$WEB_PORT" --strictPort > "/tmp/arch-web-${SHORT_HASH}.log" 2>&1) &
WEB_PID=$!

for _ in $(seq 1 30); do
  if curl -fsS "http://127.0.0.1:${WEB_PORT}" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

CHROME_BIN="$(command -v google-chrome || command -v google-chrome-stable || command -v chromium || command -v chromium-browser)"
OUT_MP4="${OUT_DIR}/arch_${SHORT_HASH}.mp4"
OUT_PNG="${OUT_DIR}/arch_${SHORT_HASH}.png"

echo "🎥 Grabando ${DUR}s + captura PNG en sandbox virtual Xvfb (sin tocar DISPLAY=:0.0)..."
xvfb-run -a -s "-screen 0 1280x720x24" bash -c '
  set -euo pipefail
  "'"$CHROME_BIN"'" --no-sandbox --disable-dev-shm-usage \
    --window-size=1280,720 --window-position=0,0 \
    --use-gl=angle --use-angle=gl-egl --enable-webgl --ignore-gpu-blocklist \
    --user-data-dir="'"$CHR_PROFILE"'" --app="http://127.0.0.1:'"$WEB_PORT"'" &
  CHR_PID=$!
  sleep 7
  if [[ -e /dev/dri/renderD128 ]]; then
    ffmpeg -y -hide_banner -loglevel error -f x11grab -video_size 1280x720 -framerate 30 -i "$DISPLAY" \
      -vaapi_device /dev/dri/renderD128 -vf "format=nv12,hwupload" \
      -c:v h264_vaapi -qp 20 -t "'"$DUR"'" "'"$OUT_MP4"'"
  else
    ffmpeg -y -hide_banner -loglevel error -f x11grab -video_size 1280x720 -framerate 30 -i "$DISPLAY" \
      -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -t "'"$DUR"'" "'"$OUT_MP4"'"
  fi
  ffmpeg -y -hide_banner -loglevel error -ss 2 -i "'"$OUT_MP4"'" -frames:v 1 "'"$OUT_PNG"'"
  kill "$CHR_PID" 2>/dev/null || true
'

echo "✅ Arqueología completada:"
echo "   Video: ${OUT_MP4}"
echo "   Foto:  ${OUT_PNG}"
