# Especificación Técnica: Cámaras, Observer, Viper Motion, WebMCP y Emotes

## 1. Esquema `CameraProfile` (`codex/camera-experience-20261219`+)
- Máximo **32 perfiles** por mapa en `gameConfig.cameraProfiles`.
- `style`: `"third-person" | "first-person" | "fixed" | "top-down"`.
- Encuadre: `distance` (`1.5..20`), `height` (`0.5..10`), `shoulder` (`-10..10`), `fov` (`30..120`), `smoothing` (`0..1`), `anchorCameraId` (UUID de `logic_camera`).
- Dinámica: `pitchMin`/`pitchMax` (`-π/2..π/2`), `yawLock` (`-180..180°`), `speedFov` (`0..30°`, escala sobre `60 m/s`), `framing` (`"single"|"pair"`), `anticipationSeconds` (`0..1 s`, tope look-ahead `min(2, dist*0.35)`).
- Orientación: `orientationMode` (`"free"|"auto"|"locked"`), `orientationReference` (`"target-heading"|"movement"|"world"`), `recenterDelaySeconds` (`0..10`), `recenterSpeed` (`0.2..12`), `recenterDeadZoneDeg` (`0..30`), `recenterPitch`, `maxAngularLagDeg` (`0..45`).
- Colisión: `collisionResponse` (`"rise"|"pull-in"|"none"`), `collisionMinDistance` (`0.3..6`), `collisionMaxRise` (`0..8`, def `1` en `WalterCPN`), `collisionRecoverSpeed` (`0.5..20`).
- Transición: `transition` (`"cut"|"smooth"`), `transitionSeconds` (`0..5`).
- **13 presets oficiales:** `open-world-explore`, `open-world-drive`, `classic-third`, `over-shoulder`, `first-person`, `chase`, `fixed-chase`, `isometric`, `strategy`, `side-platformer`, `fight-side`, `fixed`, `cinematic`.
- **`cameraTimeSequence`:** hasta `8` fases (`startSeconds` `0..3600`, requiere `>= 2` fases y `>= 2` perfiles distintos).

## 2. Mejoras de Interiores (`origin/WalterCPN`)
- `sightRoom`: evalúa `[1, 0.75, 0.5, 0.25, 0]` de hombro con margen `0.18 m`.
- `lintelCut` + `loweredArm`: muestrea 4 puntos futuros (`speed * 0.2 s`) conservando longitud real del brazo al cruzar dinteles `1.10×2.10 m`.
- `MAX_COLLISION_TILT = 0.45 rad` (~25.8°): preserva el horizonte en esquinas.
- `stairRoom`: suaviza ascensos/descensos (`|climbRate| > 0.5`) con rayos verticales `[0, ±0.18]`.
- `slideIn`: desliza por aire libre (`exp(-dt / 0.08)`) cuando `excess >= 0.35 m` y `freeTowards` confirma despeje.
- `Shift+Wheel`: multiplicativo `exp(delta * 0.0013)` suave; ignora intento de alejar si `armBlocked` contra muro.
- `characterFade.ts`: histéresis `1.15 m` (ocultar manteniendo sombras) / `1.35 m` (mostrar) + `depthTwin` temporal (`renderOrder 9000/9001`) para desvanecer sin mostrar geometría interna.
- `peek`: sube hasta `+0.3 m` sobre la cabeza cuando un muro cierra el hombro a `< 3.5 m` y `velocity <= 2.5 m/s`.

## 3. VIPER Observer (`src/client/observer/`, `codex`+)
- Solo disponible en modo editor con `interaction.canEdit` o `spectator.allowFollow`.
- Renderiza PiP vía scissor pass en el mismo `WebGLRenderer` (cero contextos extra).
- API `window.viperObserver`:
  - `request({ shot: "overview" | "follow" | "orbit" | "closeup" | "camera", target?, cameraId?, durationSeconds?: 0..120 })`
  - `capture()` → `{ mimeType, size, dataUrl }` (PNG)
  - `targets()`, `cameras()`
- Director determinista: `started→overview`, `checkpoint→follow`, `finished→closeup`, `spawn|trigger→orbit`, `death→overview`.

## 4. Contrato Viper Motion (`server/shared/viperMotionContract.ts`)
- **Límites duros:** `jsonBytes: 49152`, `cssBytes: 8192`, `layers: 48` (`visibleLayers: 32`), `tracks: 96` (`activeTracks: 64`), `durationMs: 30000`, `precomps: 8` (`maxDepth: 3`), `dataBindings: 24`, `states: 12`, `stateTransitions: 32`, `particlesPerLayer: 300` (`total: 600`), `spatialInstances: 256`, `spatialModels: 4`.
- **13 primitivas Spatial 3D:** `box`, `sphere`, `torus`, `cylinder`, `cone`, `icosahedron`, `octahedron`, `dodecahedron`, `capsule`, `plane`, `ring`, `torusKnot` (+ `instances`, `model`, `extrude`).
- **7 propiedades de binding:** `text`, `opacity`, `scaleX`, `scaleY`, `widthPct`, `color`, `backgroundColor`.
- **12 claves de datos:** `health`, `max_health`, `health_ratio`, `shield`, `resources`, `team`, `time_remaining`, `score`, `phase`, `map_name`, `progress`, `player_name`.
- **10 eventos:** `logic_signal`, `phase_change`, `countdown_tick`, `damage_taken`, `health_critical`, `resource_gained`, `objective_complete`, `victory`, `defeat`, `zone_enter`.
- **CLI `scripts/motion/motion.mjs`:** `check`, `summary`, `ref`, `patch`, `diff`, `recipes [--verify]`.
- **6 recetas (`scripts/motion/recipes/`):** `alpha-matte-title`, `countdown-text`, `particles-event`, `spatial-helix`, `state-signal`, `title-reveal` (+ `_base.json`).
- **Ejemplos `the-wall-*`:** `the-wall-identidad.json` (precomps + trackMatte), `the-wall-apertura-interactiva.json` (5 estados + crítico `health_ratio <= 0.25`), `the-wall-hud.json` (HUD en vivo conectado a señales `pared_aviso`/`pared_centro`/`pared_cerrar`).

## 5. 22 Herramientas WebMCP (`StudioWebMCP.ts`)
- **Read-only (6, permitidas en `consulta`):** `viper_get_context`, `viper_get_composition`, `viper_list_effects`, `viper_validate`, `viper_get_layer_code`, `viper_export`.
- **Mutantes (10, exigen `expectedRevision`):** `viper_set_layer_code` (máx 60 KB), `viper_add_text`, `viper_add_shape` (9 formas), `viper_update_layer`, `viper_delete_layer` (**consequential**: pide confirmación incluso en `edicion`), `viper_apply_effect`, `viper_update_animation`, `viper_remove_animation`, `viper_undo`, `viper_redo`.
- **UI/Transporte (6):** `viper_select_layer`, `viper_play`, `viper_pause`, `viper_seek` (`0..60000 ms`), `viper_open_window`, `viper_use_workspace`.
- **Persistencia segura:** al reabrir el Studio, nunca recuerda `edicion` ni `confirmacion` (vuelve a `off` o `consulta`).

## 6. Emotes y `EmoteCamera`
- Límites `gameConfig.emotes`: máx. `32` clips custom (`c_*`), `48` keys, `10` slots rueda, `0.1..20 s`; 7 articulaciones + 4 flexiones.
- `EMOTE_CAMERA_LIMITS`: `maxKeys: 16`, `maxPos: ±12`, `maxTarget: ±3`, `fov: 15..100`, `orbit: -90..90°/s`, `anchor: "follow"|"start"`, `ease: "cut"|"fast"|"smooth"|"slow"|"custom"`.
- Precedencia cámara (`WalterCPN`): `actorDirector > logicCameraSystem > deathCamera > emoteCameraDirector > cameraController`.
