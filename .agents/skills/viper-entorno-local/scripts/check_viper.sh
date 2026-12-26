#!/usr/bin/env bash
set -euo pipefail

REPO="${VIPER_REPO:-$HOME/ViperIO/THREE-game}"
echo "=== REPO ==="
if [[ -d "$REPO/.git" ]]; then
  echo "Rama: $(git -C "$REPO" branch --show-current)"
  git -C "$REPO" log -n 3 --oneline
  [[ -f "$REPO/graphify-out/graph.json" ]] && echo "Graphify: OK" || echo "Graphify: FALTA graphify-out/graph.json"
  [[ -f "$REPO/.env" ]] && echo ".env: OK" || echo ".env: FALTA"
else
  echo "Repo no clonado aún en $REPO"
fi

echo "=== DOCKER ==="
docker ps --filter "name=threejs-game" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo "=== PUERTOS CLAVE ==="
ss -tlnp 2>/dev/null | grep -E ":(5433|6379|9000|9001|8085|8080|3000|5173|5187)\b" || echo "Sin puertos app adicionales activos"

echo "=== RAM ==="
free -h | head -n 2
