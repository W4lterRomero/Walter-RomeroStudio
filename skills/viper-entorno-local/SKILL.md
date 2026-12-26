---
name: viper-entorno-local
description: Runbook para levantar, diagnosticar y cambiar ramas de Viper.io (THREE-game) en Linux usando Docker (Postgres, Redis, MinIO), Prisma, npm y Graphify. Usar antes de grabar demos, auditar código o reiniciar el servidor local.
---

# Entorno Local de Viper.io (`THREE-game`)

Ubicación dedicada: `${VIPER_REPO:-$HOME/ViperIO/THREE-game}`

## 1. Regla Graphify First
Antes de explorar o auditar código de `THREE-game`:
- Ejecutar `graphify query "<pregunta>"` (si existe `graphify-out/graph.json`).
- Tras hacer `git fetch` o cambiar de rama con cambios grandes, actualizar el grafo (`graphify update` o rebuild).

## 2. Diagnóstico Rápido
Ejecutar [check_viper.sh](./scripts/check_viper.sh) para revisar:
- Contenedores Docker (`threejs-game-postgres :5433`, `threejs-game-redis :6379`, `threejs-game-minio :9000/:9001`).
- Rama actual y commits recientes.
- Existencia de `.env`, `node_modules` y `graphify-out/graph.json`.
- Puertos activos (`5433`, `6379`, `9000`, `9001`, API y Vite).

## 3. Levantamiento Completo (Linux)
1. **Docker (si algún contenedor está detenido):**
   `cd ${VIPER_REPO:-$HOME/ViperIO/THREE-game} && docker compose up -d` (o `docker start threejs-game-postgres threejs-game-redis threejs-game-minio`).
2. **Variables `.env`:** copiar desde `.env.example` si no existe y asegurar credenciales compatibles con Docker (`POSTGRES_DB=threejs_game`, `POSTGRES_USER=game_user`, `POSTGRES_PASSWORD=game_password`, puerto `5433`, Redis `6379`, MinIO `9000`).
3. **Dependencias:** `npm install` (o por paquete según `package.json` del repo).
4. **Prisma:** `npx prisma generate` y `npx prisma migrate deploy` (o `npx prisma db push` solo si no hay migraciones pendientes/conflictivas).
5. **Arranque ligero (3.6 GiB RAM):** levantar solo API + Vite dev sin servicios innecesarios. Anotar exactamente qué puertos respondieron (`curl -sS http://127.0.0.1:<API_PORT>/api/health`).

## 4. Cambio de Rama Seguro (antes de auditar o grabar)
- Ejecutar siempre `git fetch --all --prune` sin hacer merge ni checkout destructivo.
- Revisar `git status` antes de cambiar de rama para no perder archivos `.env` o cambios locales.
- Verificar rama objetivo antes de grabar:
  - `origin/main` → V10, V11, V12, V13, V14, V15, V16
  - `viper/actors-places` → V17
  - `WalterCPN` → V18
  - `exp/camera-observer` / `exp/neon-emotes` → V19
