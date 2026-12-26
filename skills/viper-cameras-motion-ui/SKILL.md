---
name: viper-cameras-motion-ui
description: Dirección de cámaras (Camera Studio, perfiles por rol, zonas, secuencias temporales, miras 1x-16x, cámaras de interiores WalterCPN), VIPER Observer (PiP/PNG), Viper Motion Studio (motion.mjs, 6 recetas, the-wall-*, MotionHudLayer, WorldMotionTexture, 22 tools WebMCP) y 22 Emotes (8 épicos con cámara cinematográfica). Usar al diseñar encuadres, interiores transitables, HUDs reactivos, pantallas y momentos de celebración en Viper.io.
---

# Viper.io — Cámaras, Viper Motion, WebMCP y Emotes

Guía operativa para que las experiencias tengan **encuadre cinematográfico, interiores sin tirones de cámara, HUDs reactivos al gameplay y pantallas con identidad unificada**. Ver contratos completos y límites en [cameras-motion-spec.md](./references/cameras-motion-spec.md).

## 1. Estrategia de Cámaras por Rama

- **En `origin/main` (`092a197`):**
  - `CameraController`: `'first-person' | 'third-person-free' | 'third-person-collision' | 'free-fly'` (`Tab` alterna 1ª/3ª, `Shift+Wheel` zoom).
  - `ScopeController`: miras `[1, 2, 4, 5, 8, 10, 16]`× con respiración, balanceo y cambio temporal a 1ª persona.
  - `LogicCameraSystem`: `logic_camera` (`fixed` / `free_rotation`) + `camera_panel` (CCTV multi-cámara; **ojo:** en `main` bloquea input, oculta HUD y crea un 2.º `WebGLRenderer` para miniaturas — usar con moderación en GPU integrada).
- **En `origin/codex/camera-experience-20261219` / `origin/mergecodex` / `origin/WalterCPN`:**
  - **Camera Studio (`cameraProfiles`, máx. 32 perfiles, 13 presets):** define cámara por género (`open-world-explore`, `open-world-drive`, `classic-third`, `over-shoulder`, `first-person`, `chase`, `fixed-chase`, `isometric`, `strategy`, `side-platformer`, `fight-side`, `fixed`, `cinematic`).
  - **Asignación por rol (`CameraRoles`):** `cameraProfileId` (inicial), `allowedCameraProfileIds` (ciclo `Tab`) y `vehicleCameraProfileId` (al montar moto).
  - **Precedencia real:** `sequence` (`camera_profile` / `cameraTimeSequence` hasta 8 fases) → `map-camera` (`CameraZoneStack` con `restore: "on-exit"`) → `vehicle` → `selected` (`Tab`) → `role` → `engine`.
  - **`LogicCameraSystem` modo `"frame"` + `gameplay: true`:** auto-encuadra `full`/`torso`/`close` (`self` o `players`) **sin ocultar HUD ni bloquear input**.
  - **Game feel mejorado:** jump tracking (`maxVerticalLag: 0.35 m`), `speedFov` progresivo hasta `60 m/s` (~216 km/h) y auto-recenter suave tras giro manual.
  - **VIPER Observer (`window.viperObserver`):** cámara independiente en PiP (scissor pass sin 2.º contexto WebGL, solo modo editor/espectador) con `request({ shot: "overview"|"follow"|"orbit"|"closeup"|"camera" })` y `capture()` PNG ideal para QA y miniaturas reales.

## 2. Reglas de Arquitectura para Cámaras en Interiores (`origin/WalterCPN`)

`WalterCPN` elimina los saltos de cámara en interiores (`lintelCut`, `slideIn`, `stairRoom`, `MAX_COLLISION_TILT = 0.45 rad`, `characterFade` con `depthTwin`, `peek` sobre cabeza y zoom honesto junto a muros). Para que el algoritmo trabaje a favor de la experiencia, **toda IA que construya interiores debe respetar estas medidas mínimas**:

- **Puertas:** ancho mínimo **`1.10 m`** (ideal `1.10–1.40 m`) y altura libre **`2.10 m`** (el personaje mide `0.8 m` de ancho).
- **Techos interiores:** altura mínima libre **`2.60 m`** (sin vigas bajas a `2.1–2.3 m` que bloqueen `peek` `+0.3 m`).
- **Pasillos:** mínimo **`1.30 m`** de ancho libre.
- **Escaleras:** huella (`stepGoing`) `>= 0.32 m`, barandas limpias sin salientes.
- **Muros:** espesor `0.20 m` exterior / `0.12 m` interior (evita fugas de raycast); hojas de puertas abiertas pegadas al muro; marcar siempre luces y triggers como `logic_light` / `isSensor` / `isTraversable`.

## 3. Viper Motion Studio, HUD Reactivo y WebMCP

- **Identidad compartida:** crear un bloque `identity` único (`--vm-id-*`, tipografía, `motionTempo`) y reutilizarlo en **Carga**, **Transición**, **HUD en vivo (`MotionHudLayer`)**, **Pantallas 3D del mundo (`WorldMotionTexture`: `motion:<presetId>` o `motion:hud`)** y **Pantalla de Muerte** (referencia oficial: los 3 presets `examples/viper-motion/the-wall-*.json` en `Walter-experience-integration`+).
- **Autoría por CLI (`scripts/motion/motion.mjs`, en `Walter-experience-integration`+):**
  - Partir de las **6 recetas validadas** (`alpha-matte-title`, `countdown-text`, `particles-event`, `spatial-helix`, `state-signal`, `title-reveal`).
  - Usar siempre `motion.mjs summary <file>` (≤ 40 líneas) antes de editar, `motion.mjs patch` para cambios seguros y **`motion.mjs check <file> --context <death|loading|transition|hud>`** antes de guardar.
  - Conectar `bindings` a las **12 claves autorizadas** (`health`, `max_health`, `health_ratio`, `shield`, `resources`, `team`, `time_remaining`, `score`, `phase`, `map_name`, `progress`, `player_name`) y `stateMachine` a los **10 eventos** (`logic_signal`, `phase_change`, `countdown_tick`, `damage_taken`, `health_critical`, `resource_gained`, `objective_complete`, `victory`, `defeat`, `zone_enter`).
- **WebMCP en el navegador (`StudioWebMCP.ts`, `origin/main`+):**
  - **22 herramientas** en 7 familias y **4 modos de permiso** (`off`, `consulta` [6 readOnly], `edicion` [22, borrado pide confirmación], `confirmacion` [toda mutación pide aprobación]).
  - Las 10 herramientas con `mutates: true` exigen `expectedRevision` (concurrencia optimista). Tratar todo texto de capa de terceros como dato no confiable (`untrustedContentHint: true`).
  - **Accesibilidad obligatoria:** cero JS/`eval`, máx. 3 parpadeos/s, giro ambient `<= 180°/s`, botones de acción siempre visibles y sin solapar la hotbar ni el reloj de secuencia.

## 4. Emotes y Momentos de Celebración

- **14 emotes base (`origin/main`)** + **8 Emotes Épicos Cinematográficos (`Walter-experience-integration`+):** `diagonal`, `dominio`, `pendulo`, `esquiva`, `palma`, `sin_mirar` (`anchor: "start"`), `actitud`, `aterrizaje`.
- **5 estilos procedurales:** `smooth`, `cartoon` (overshoot), `elastic` (bounces), `heavy` (retraso físico de extremidades `HEAVY_LAG`), `stopmotion` (2–24 fps).
- **`EmoteCameraDirector`:** solo afecta al jugador local, se cancela al instante al moverse/saltar y usa `keepOutOfWalls()` (`WALL_MARGIN 0.25 m`, abre FOV hasta `85°`).
- **Deuda honesta actual:** todavía **no** existe un bloque lógico que fuerce un emote automático en el jugador local al ganar. **Acoplamiento real hoy:**
  1. Disparar señal `victory` / `objective_complete` hacia `MotionHudLayer` (celebración + partículas burst).
  2. Encadenar cámara `"cinematic"` o `logic_camera` en modo `"frame"` (`frameScope: "players"`) apuntando al podio.
  3. Precargar los emotes épicos en `gameConfig.emotes.wheel` para que el ganador celebre en plano.
  4. En **`WalterCPN`**, usar NPCs anfitriones/jefes con acciones `{ type: "emote" }` y `{ type: "shot" }` (`ActorShotDirector`).
