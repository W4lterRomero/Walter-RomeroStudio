#!/usr/bin/env bash
set -euo pipefail

OUT="${1:-}"
DUR="${2:-60}"
DISPLAY_TARGET="${DISPLAY:-:0.0}"
FPS="${FPS:-30}"
AUDIO="${AUDIO:-0}"
GRAB_SIZE="${GRAB_SIZE:-}"
GRAB_OFFSET="${GRAB_OFFSET:-0,0}"

if [[ -z "$OUT" ]]; then
  echo "Uso: $0 <archivo_salida.mkv> [segundos=60]" >&2
  echo "Env opcionales: FPS=30 AUDIO=0|1 DISPLAY=:0.0" >&2
  exit 1
fi

command -v ffmpeg >/dev/null 2>&1 || { echo "ERROR: ffmpeg no está instalado." >&2; exit 1; }
mkdir -p "$(dirname "$OUT")"

if [[ -n "$GRAB_SIZE" ]]; then
  RES="$GRAB_SIZE"
else
  RES="$(xdpyinfo -display "$DISPLAY_TARGET" 2>/dev/null | awk '/dimensions:/ {print $2; exit}' || true)"
  if [[ -z "$RES" ]]; then
    RES="$(xrandr --current 2>/dev/null | awk '/\*/ {print $1; exit}' || echo "1280x720")"
  fi
fi

AUDIO_ARGS=()
ACODEC_ARGS=()
if [[ "$AUDIO" == "1" ]]; then
  MONITOR_SRC="$(pactl list short sources 2>/dev/null | awk '/\.monitor/ {print $2; exit}' || true)"
  if [[ -n "$MONITOR_SRC" ]]; then
    AUDIO_ARGS=(-f pulse -i "$MONITOR_SRC")
    ACODEC_ARGS=(-c:a aac -b:a 192k)
    echo "Audio escritorio: $MONITOR_SRC"
  else
    echo "AVISO: no se detectó fuente .monitor; grabando sin audio." >&2
  fi
fi

USE_VAAPI=0
if [[ -e /dev/dri/renderD128 ]] && ffmpeg -hide_banner -encoders 2>/dev/null | grep -q "h264_vaapi"; then
  if ffmpeg -hide_banner -loglevel error -f lavfi -i color=black:s=256x256:d=0.2 \
      -vaapi_device /dev/dri/renderD128 -vf 'format=nv12,hwupload' -c:v h264_vaapi -f null - >/dev/null 2>&1; then
    USE_VAAPI=1
  fi
fi

echo "Grabando ${RES} @ ${FPS}fps durante ${DUR}s -> ${OUT} (VAAPI=${USE_VAAPI})"

if [[ "$USE_VAAPI" == "1" ]]; then
  exec ffmpeg -y -hide_banner -loglevel warning \
    -thread_queue_size 1024 -f x11grab -video_size "$RES" -framerate "$FPS" -i "${DISPLAY_TARGET}+${GRAB_OFFSET}" \
    "${AUDIO_ARGS[@]}" \
    -t "$DUR" \
    -vaapi_device /dev/dri/renderD128 \
    -vf "format=nv12,hwupload" \
    -c:v h264_vaapi -qp 18 \
    "${ACODEC_ARGS[@]}" \
    "$OUT"
else
  exec ffmpeg -y -hide_banner -loglevel warning \
    -thread_queue_size 1024 -f x11grab -video_size "$RES" -framerate "$FPS" -i "${DISPLAY_TARGET}+${GRAB_OFFSET}" \
    "${AUDIO_ARGS[@]}" \
    -t "$DUR" \
    -c:v libx264 -preset ultrafast -crf 17 -pix_fmt yuv420p \
    "${ACODEC_ARGS[@]}" \
    "$OUT"
fi
