# Contratos, Límites y Deudas Honestas: Actores, Telemetría y Mecánicas

## 1. Actores / Lugares (`origin/WalterCPN`)
- **Archivos:** `server/shared/actorContract.ts`, `actorNet.ts`, `actorTalk.ts`, `server/game/ActorRoom.ts`, `src/client/actors/*`, `src/client/camera/ActorShotDirector.ts`, `src/client/ui/actors/*` (19 archivos).
- **Límites (`ACTOR_LIMITS`):** `actorsPerMap: 24`, `placesPerObject: 8`, `placesPerMap: 64`, `routines: 6` (`main` garantizada), `points: 48`, `actionsPerPoint: 12`, `conversations: 8`, `nodes: 24`, `choices: 5`, `reactions: 8`, `name: 40`, `line: 240`, `choice: 80`, `signal: 80`, `scale: 0.5..2.5`, `speed: 0.5..8 m/s`, `waitMax: 120 s`, `emoteSecondsMax: 60 s`, `radius: 1..15 m`, `cooldown: 1..300 s`, `coordinate: ±5000`, `placeOffset: ±20`, `shotSeconds: 0.5..12 s`, `eyeOffset: ±1`.
- **Acciones (8):** `wait`, `look` (`player|point|object`), `emote`, `say`, `talk`, `signal`, `shot` (`ActorShot`), `routine`.
- **Estilos de conversación:** `dialogue | menu | bubble`. Resultados de opción: `goto | close | signal | emote | routine`.
- **Constantes de red/física:** `TALK_DISTANCE = 6 m` (cliente `TALK_REACH = 3 m`), `LEAVE_DISTANCE = 9 m` (cliente `6 m`), `BUBBLE_DISTANCE = 25 m`, `PLATE_DISTANCE = 30 m`, `AUDIENCE_DISTANCE = 8 m`, `SILENCE_MS = 120_000`, `SIGNALS_PER_SECOND = 10`, sync deltas `10 Hz` / completo `2 s`, pendiente máx `46°`, colisión capa `GROUPS = (0x0002 << 16) | 0xfffd` (no empuja jugadores).
- **Señales reservadas bloqueadas:** `kill_player`, `trap_kill`, `checkpoint`, `set_checkpoint`.
- **Deudas honestas:** sin NavMesh (solo segmentos rectos); reservas de `ActorPlace` solo en host (posible solapamiento breve en failover); sin condiciones `if (flag/item)` en diálogos; aún no fusionado en `origin/main`.

## 2. Estadísticas, Social y ML (`origin/feat/estadísticas` `fdd0534`)
- **Ingesta en vivo:** `EventBuffer` (`max 5000`, flush `500 ms` a Redis `analytics:event_queue`) → `EventWorker` (`BATCH_SIZE = 500`, `POLL = 1000 ms`, DLQ `analytics:event_dlq`).
- **18 Migraciones (`prisma/analytics_migrations/0001..0018`):**
  1. `0001` `RawEvent` (particionada mensual), `PlayerFeatures`, `MapFeatures` (trigger tiempo real: `totalJoins`, `bounceCount < 10 s`, `averageDuration`, `bounceRate`).
  2. `0002` `SocialAffinity` (co-play en misma `roomId`, vida media `7 días`).
  3. `0003` `explorerRatio` (Shannon $H \ge 1.0$ = `Explorer`, `< 1.0` = `Repeater`; ventana 7 d, mín 5 partidas).
  4. `0004` `popularitySensitivity` (clicks `MapCard` ponderados `1/(pos+1)`).
  5. `0005` `FatiguedMap` (3 últimas partidas `< 20%` del promedio en 14 d → TTL `48 h`, ignora desconexiones técnicas).
  6. `0006` `returnIntent` (IRI = `(completadas/iniciadas) * (1/latenciaMs)`).
  7. `0007` `medianPlaytime`, `completionRate`, `retentionCurve`.
  8. `0008` `scheduleProfile` (histogramas horario 24 h / semanal 7 d UTC).
  9. `0009` `difficultyScore` (`<0.25 Easy`, `<0.60 Medium`, `<0.85 Hard`, `>=0.85 Brutal`), `paceScore`, `earlyAbandonRate` (`< 60 s`).
  10. `0010` `stickyFactor` (DAU/MAU 30 d), `viralityFactor` ($K_m$).
  11. `0011` `DataQuarantine` (eventos > `+5 min` futuro o inválidos).
  12. `0012` `clusterId` (K-Means++ `k=3`, Elbow `1..5`).
  13. `0013–0018` `churnScore`/`atRisk` (`>= 0.85`), `temporalTag`, `archetypeWeights` (`Constructor`/`Social` [600 s coplay]/`Competitivo` [1200 s en `difficulty >= 0.60`]), `matchesWon`, `collaborativeEmbedding`, `Experiment` A/B (`splitA`).
- **Servicios sociales:** `FriendshipService` (`10 req/60 s`), `PresenceService` (`ONLINE|INVISIBLE|DND` en Redis), `GameInviteService` (`30 s` TTL), `SocialPanel` (tarjetas flotantes 30 s), `HybridRecommender` (Singleflight `5 s`, boost `w_soc = 0.8` si `atRisk`).
- **Deudas honestas:** batch jobs (`social_affinity`, `fatigue`, `difficulty`, `clustering`, `archetypes`) no corren en scheduler automático desde `server/index.ts`; `explorer_ratio` y `player_archetypes` colisionan escribiendo en `PlayerFeatures.playerProfile`; aún no fusionado en `origin/main`.

## 3. MatchTracker y CombatTracker
- **`MatchTracker.ts` (`WalterCPN`/`codex`/`mergecodex`):** `mode: "first-to"`, `koTarget: 1..20`, `timeLimitSeconds?: 0..1800`. Solo cuenta kills acreditados (`killerId !== null && killerId !== victimId`). Deuda: solo FFA por KOs, sin auto-reset de ronda ni persistencia a `prisma.match`.
- **`CombatTracker.ts` (`origin/main`+):** `maxShotsPerSecond: 30`, `maxTrackedShots: 512`, `shotTtlMs: 10000`, `maxDamagePerHit: 500`, `creditWindowMs: 10000`, `maxAssists: 3`.

## 4. Límites de Sistemas Jugables Núcleo (`origin/main`)
- **Armas (`WeaponSettings.ts`, `shotBlast.ts`, `shotLiquid.ts`):** `shotSpeed: 0..2000`, `dropScale: -100..100`, `bounceLimit: 0..100`, `blast.radius: 0.1..100 m`, `blast.damage: 0..500`, `blast.impacts: 1..20`; `liquid`: `flow 2..18`, `width 0.02..0.4`, `radius 0.15..4`, `droplets 0..48`, `duration 0..300 s` (`0` = permanente); 7 VFX GPU (`quarks`, `burst`, `plasma`, `solar`, `arcane`, `comet`, `pulse`, + `none`).
- **Pintura (`PaintGrid.ts`, `RoomPaint.ts`, `PaintSurface.ts`):** `density: 8` celdas/m (`12.5 cm`), tile `64×64` (`8 m`), RLE por red, máx `4096` tiles de suelo y `512` parches 3D en `BatchedMesh` local al collider, TTL de disparo `8 s`, `|‖n‖-1| <= 0.015`.
- **Motos & Carreteras:** `Motorbike` (`0.85×1.25×2.4 m`, `maxSpeed 1..120 m/s`, `jetpack` hasta `+80 m/s`, `2` asientos `85°`, `TronWall` `3000` pts / `250` colliders, `0.3–6 m`, `1–30 s`, `StuntTracker` umbral `330°`); `RoadLoops` máx `32`, radio `<= 80 m`, `dot >= 0.87`; `RoadBanking` `±3600°`; `RoadJumps` corte `>= 1.5 m`, rampa `±50°`; `CircuitRecovery` (`lakitu.glb`, `warning 2 m`, `distance 12 m`, `delay 4 s`, `lift 5 m`, `drop 5 m`, `carry|beside|player`).
- **Lógica & Ítems:** 14 módulos en `LogicItemsManager` + `RoomLogic` (`logic_room`); `ItemDropManager` (`10 Hz`, culling `3 m`); `JetpackItem` (`30 s`, `thrust 25`, `maxFlightHeight 20 m`, `FuelZone` `fuelRate 10 / cap 300`); `FarmingZone` (`3×0.2×3 m`, `groupId`). Deuda: `LogicSystem.ts:748` aún usa `alert()` legacy y sin motor unificado de variables entre sistemas.
