# Auditoría Técnica de Viper.io — Inventario Real para Videos 10–19 (`@walterromero3d`)

> **Alcance y método:** Auditoría estrictamente de **solo lectura** ejecutada sobre `C:\Users\Usuario\Desktop\Proyectos\THREE-game-integration`, `C:\Users\Usuario\Desktop\Proyectos\viper-internal-tools\` y listado de entradas `.md` en los `.zip` de `C:\Users\Usuario\Desktop\`. Cada afirmación indica **rama exacta**, **archivo/ruta**, **números/límites verificados en código** y **deudas/bugs honestos**. Cero humo.

---

## Mapa rápido de divergencia de ramas (vs `origin/main` `092a197`)

| Rama / Ref | Commit HEAD | Adelante / Atrás de `origin/main` | Estado clave |
|---|---|---|---|
| `origin/main` | `092a197` | 0 / 0 | Armas avanzadas, rebote, área, líquido, pintura/territorio, carreteras (loops/peraltes/saltos/recuperación), Rim/Fresnel/cascada, Van Gogh/Kuwahara/Halftone/Dither, Death Lab 16 variantes, WebMCP |
| `WalterCPN` | `3134139` | +54 / 0 | Adelantada a `origin/main`: cámara que se desliza por aire abierto (`slideIn`), mejoras de hombro/escaleras/barandas y panel del editor |
| `viper/actors-places` | `6acb4e0` | +37 / -30 | Actores/NPCs con rutinas, lugares por turnos, conversaciones verificadas por servidor y undo/redo |
| `exp/camera-observer` | `fac1b46` | +273 / -30 | VIPER Observer (PiP + captura PNG) + victoria por KO con autoridad de servidor (`MatchTracker.ts`) |
| `exp/gravity-rush-circuit` | `b225d07` | (base `9db3c9a`) | FOV de velocidad ortogonal, reset en teletransporte, exclusión de decal `FinishLine` |
| `codex/gravity-rush-circuit` | `2f997d3` | (base `9db3c9a`) | Permite cambiar cámaras de vehículo de rol mientras se está montado |
| `exp/neon-emotes` | `f07910c` | +234 / -30 | 22 emotes totales (14 base en `origin/main` + 8 épicos con cámara cinematográfica) |
| `exp/claude-interactive` | `ed11127` | +67 / -30 | Motion HUD en vivo impulsado por señales reales del mapa y vida/tiempo |
| `exp/luna-vfx` | `4f8d857` | +81 / -30 | Familias Creative VFX (brillo, interferencia, disolver, exposición) |
| `exp/luna-extrude` | `c37369b` | +199 / -30 | Extrusión vectorial SVG → sólido 3D (`ExtrudeGeometry`, tope 60k triángulos) |
| `exp/luna-geometry-lab-2` | `ff7ee41` | — | Paleta por instancia (`cycle`, `gradient`, `random`) y distribución Catmull-Rom sobre trayectoria |
| `exp/luna-audio` | `6f92add` | — | Pistas de audio declarativas (hasta 8 cues) en composiciones Viper Motion |
| `exp/luna-toolkit` | `c0d4407` | +210 / -30 | CLI de autoría `scripts/motion/motion.mjs` para creadores y agentes IA |
| `exp/viper-context` | `dd7f93f` | — | `scripts/viper-context.mjs` genera catálogo `VIPER_CONTEXT.md` + JSON consultable |
| `Walter-pantallamuerte` | `59101a5` | — | 5 plantillas 3D showcase, editor simple para principiantes, paisajes y props procedurales |
| `origin/feat/estadísticas` | `fb698b6` | +50 / -381 | **Oculta:** sistema social (amigos, presencia, invitaciones, telemetría) + cono y suelo con pinchos |
| `origin/migrate-ts` | `a7776d2` | +14 / -427 | Refactor de ítems a clases específicas + esfera de gravedad y disco de dirección de gravedad |
| `origin/StartPanel` | `0d7d0bd` | 0 / 0 | Ya integrada en `origin/main`: drop conserva propiedades, UID, sync jetpack |

---

## 1. ARMAS, BALÍSTICA, REBOTE, ÁREA, VFX Y LÍQUIDO

- **Rama:** `origin/main` (`092a197`, con commits de César: `a0de5a4`, `abc4f28`, `0a6b3f9`, `bec4824`).
- **Archivos clave:**
  - `src/client/items/WeaponSettings.ts`
  - `src/client/items/GunItem.ts`
  - `src/client/ui/AdvancedWeaponConfigPanel.ts`
  - `src/client/camera/ScopeController.ts` y `src/client/camera/scope/ScopeSettings.ts`
  - `src/client/weapons/`: `Ballistics.ts`, `BallisticRibbon.ts`, `Projectile.ts`, `ProjectileStep.ts`, `ProjectileBlast.ts`, `ShotVfx.ts`, `Muzzle.ts`, `LiquidFX.ts`, `PaintMask.ts`, `PaintSurface.ts`
  - `server/shared/`: `shotStyle.ts`, `shotBlast.ts`, `shotLiquid.ts`
  - `server/game/CombatTracker.ts`, `server/game/deathSchema.ts`
- **Armas reales incluidas (`WEAPONS_CONFIG` en `WeaponSettings.ts`):**
  1. `gun_pistol` (Pistola): daño `15`, cooldown `0.2s`, semi, recoil `4.0`, velocidad `60 m/s`
  2. `gun_p90` (P90): daño `8`, cooldown `0.1s`, auto, recoil `2.0`, velocidad `80 m/s`
  3. `gun_rifle` (Rifle de Asalto): daño `20`, cooldown `0.15s`, auto, recoil `5.0`, velocidad `100 m/s`
  4. `gun_shotgun` (Escopeta): daño `70`, cooldown `1.0s`, semi, recoil `10.0`, velocidad `40 m/s`, `bulletDrop: 2.0`
  5. `gun_sniper` (Francotirador): daño `100`, cooldown `1.5s`, semi, recoil `15.0`, velocidad `150 m/s`, `bulletDrop: 0.1`, `hasTracer: true`
  - Además existen ítems ofensivos/balísticos aparte: `PelotaItem.ts` (proyectil rebotón), `TurretItem.ts` (torreta, modelo `torreta.glb` de **33.31 MB**!).
- **Scopes (`ScopeSettings.ts`):** `[1, 2, 4, 5, 8, 10, 16]`× con `defaultFov: 75`, respiración (`enableBreathing`), glitch (`enableGlitch`), balanceo (`swayIntensity: 2`), fuerza cambio a primera persona temporal si disparas con mira desde 3ª persona.
- **Commits nuevos de César (verificados):**
  - `a0de5a4` (*mejora de partículas*): introduce `BallisticRibbon.ts`, `Ballistics.ts`, `ProjectileStep.ts`, `ShotControls.ts`, `ShotPreview.ts` y `server/shared/shotStyle.ts`.
  - `abc4f28` (*recursos VFX y trazabilidad*): agrega atlas MIT de **Three.Quarks** (`quarks-atlas.png`) y **WebGPU VFX** (`burst-flash.png`, `ember-streak-sharp.png`, `flame.png`, `magic-wisp.png`), editor de boca de cañón (`MuzzleEditor.ts` con ejes X/Y/Z en `step="0.001"`), `ShotVfx.ts` y 8 recursos declarativos: `quarks`, `burst`, `plasma`, `solar`, `arcane`, `comet`, `pulse`, `none`.
  - `0a6b3f9` (*rebote y daño por área*): `BlastControls.ts` + `ProjectileBlast.ts` + `server/shared/shotBlast.ts`.
    - `blast.radius`: **0.1–100 m** (default `5`)
    - `blast.damage`: **0–500** (`DEATH_LIMITS.maxDamagePerHit = 500`, default `50`)
    - `blast.impacts`: **1–20** (cuántos rebotes detonan área, default `1`)
    - `falloff` (atenuación lineal) y `selfDamage` configurables.
    - `maxBounces`: **0–100** (`0` = comportamiento clásico por tiempo de vida).
  - `bec4824` (*proyectil líquido y salpicadura*): `LiquidControls.ts`, `LiquidFX.ts`, `PaintMask.ts`, `PaintSurface.ts`, `server/shared/shotLiquid.ts`.
    - Parámetros: `flow` (`2–18`), `width` (`0.02–0.4`), `spread` (`0–1`), `radius` (`0.15–4 m`), `splatter` (`0–1`), `droplets` (`0–48`), `dropSize` (`0.3–2.5`), `splashPower` (`0.25–2`), `duration` (`0–300 s`, `0` = permanente), `continuous`, `useRoleColor`.
- **Otros extras de armas en `GunItem.ts` / `AdvancedWeaponConfigPanel.ts`:**
  - Retroceso con modos (`manual`, `recenter`, `hybrid`) + resorte físico en Z (`SPRING_STIFFNESS: 0.1`, `SPRING_DAMPING: 0.85`).
  - Impulso propio al disparar (`hasPlayerImpulseUp` default `15.0` con reducción aérea `50%`, `hasPlayerImpulseBack` default `5.0` → ¡rocket jump / retroceso tipo Force-a-Nature!).
  - Guía de puntería (`aimGuide`) y compensación de caída (`compensateDrop`).
  - `shotStyle`: estela principal (`lineWidth` `0.01–0.6`, `fresnel` `0–4`, `phaseSpeed` `-15 a 15`) y estela de humo (`smokeWidth`, `smokeOpacity`, `smokeLife`, `smokeRise`).
  - **Límites del servidor (`deathSchema.ts`):** `maxDamagePerHit: 500`, `maxProjectileSpeed: 2000`, `maxDistance: 5000`, `shotTtlMs: 10_000`, `creditWindowMs: 10_000`.
- **Deudas / Bugs honestos:**
  - **No hay armas melee (espadas/cuchillos) ni granadas nativas** como clases propias en `src/client/items/` (se simulan con rebote + área + caída).
  - **Seguridad "minimal secure":** `CombatTracker.ts` dice literalmente *"victims still decide their own health locally"*. El servidor valida origen, rate limit y ventana de crédito, pero no calcula hitboxes ni HP autoritativos.
  - `torreta.glb` pesa **33.31 MB** (muy pesado para web).

---

## 2. CONSUMIBLES, ITEMS, INVENTARIO, HOTBAR, LOOT / DROPS

- **Ramas:** `origin/main` (ya incluye `origin/StartPanel` `0d7d0bd`) y `origin/migrate-ts` (`a7776d2`, muy atrás: -427 commits).
- **Archivos clave:** `src/client/items/`: `InventoryManager.ts`, `ItemDropManager.ts`, `DroppedItem.ts`, `ItemNetworkSerializer.ts`, `JetpackItem.ts`, `Fuel.ts`, `FuegoItem.ts`, `FarmingZoneItem.ts`, `ImpulseItem.ts`, `PelotaItem.ts`, `TurretItem.ts`.
- **Qué existe realmente:**
  - **Hotbar/Inventario (`InventoryManager.ts`):** ranuras enlazadas a `.inventory-slot`, teclas `1..N`, rueda del ratón, drag & drop, prevención de UID duplicados y barra de porcentaje para `type === "consumable"` (`consumableUse / maxConsumableUse`).
  - **Único consumible real con código dedicado:** `JetpackItem.ts` (`consumableUse: 30`, `maxConsumableUse: 30`, `airLimit`, `thrust`, `particleVFX`). El combustible se comparte vía `Fuel.ts`.
  - **Drops físicos con persistencia de propiedades (`origin/StartPanel` ya en `origin/main`):** `ItemDropManager.ts` + `DroppedItem.ts` + `ItemNetworkSerializer.ts`. Al soltar un arma modificada (ej. sniper líquido con rebote 10 y explosión 500), **conserva sus propiedades exactas y su UID** al recogerla otro jugador (`0d7d0bd`, `9b43dba`).
  - **Coleccionable + Farming:** `FuegoItem.ts` (`type: "collectible"`, `groupId`, textura personalizable) + `FarmingZoneItem.ts` (`type: "logic"` que suelta ítems periódicamente).
  - **Refactor en `origin/migrate-ts` (`a7776d2`):** divide `MapObjectItem.ts` (920 líneas) en 13 clases específicas (`GravityPadObject`, `GravitySphereObject`, `ImpulsePadObject`, `InteractionButtonObject`, `InteractiveCollisionObject`, `LadderObject`, `MovementControllerObject`, `RampObject`, `SpawnPointObject`, `StairsObject`, `TargetObject`, `FarmingZoneObject`, `DefaultMapObject`). **No está mergeado en `origin/main`.**
- **Deudas / Bugs honestos:**
  - **NO existen pociones, botiquines, comida, escudos bebibles, buffs de velocidad/salto/gravedad, munición ni sistema de crafteo/tienda/economía** como clases nativas. El único `type: "consumable"` en `src/client/items/` es `JetpackItem.ts`. No prometer un RPG de pociones si no se construye con `DamageLogic`/`LogicSystem`.

---

## 3. PREFABS, BLOQUES, PROPS Y CREATOR STORE

- **Rutas:** `C:\Users\Usuario\Desktop\Proyectos\viper-internal-tools\creator-store\index.json` + `origin/main` (`src/client/ui/ConstructionMenu.ts`, `src/client/roads/`, `src/client/terrain/`, `src/client/fx/ShaderProps.ts`, `src/client/ui/logic_items/`).
- **Números verificados en `creator-store/index.json` (`totalItems: 225`):**
  - `shaderbrew`: **38** presets
  - `skyboxes`: **26** entradas (nota: en `public/assets/skybox` de `origin/main` solo hay **1** directorio/archivo listado en `ls-tree --name-only`, revisar ruta real de assets/presets)
  - `emotes`: **22** presets (incluye los 8 épicos)
  - `death_lab`: **19** entradas (**16** variantes `V01–V16` + 3 base/index)
  - `construccion`: **17** piezas
  - `logica`: **17** ítems (en `src/client/ui/logic_items/` hay **18** archivos TS)
  - `vfx`: **17** (`7` `particle_preset` + `10` `vfx_json`)
  - `props_procedurales`: **14** (`pine tree`, `dead tree`, `rock`, `ruin arch`, `neon arch`, `finish gate`, `race barrier`, `traffic cone`, `crate stack`, `street lamp`, `tombstone`, `broken fence`, `balloon cluster`, `podium`)
  - `camaras`: **13** presets
  - `modelos_3d`: **11**
  - `pantallas_motion`: **8** (`digital-collapse`, `kinetic-reactor`, `spatial-studio-study`, `tactical-override`, `the-wall-apertura-interactiva`, `the-wall-hud`, `the-wall-identidad`, `viper-core`)
  - `shaders`: **8**
  - `entornos`: **6** (`Montañas Procedurales`, `Ciudad Neón (Skyline)`, `Islas Flotantes`, `Cañón Desértico`, `Bosque Muerto`, `Estadio / Anillo de Arena`)
  - `plantillas_mapa`: **6** (`01_deathlab_gauntlet` a `06_sky_santuario_esmeralda`)
  - `vehiculos`: **3**
  - Custom registrados en `creator-store/custom/`: **4** JSON (`custom_chaos_cyan_beacon`, `custom_mirrors_edge_moto`, `custom_runners_vision_beacon`, `custom_tron_showcase_motorbike`).
- **Construcción en `origin/main` (`ConstructionMenu.ts`):** pared, muro bajo, suelo, plataforma, pilar, cubo S/L, rampa, gradas, escalera, torre, esfera, cilindro, cono, **suelo de pinchos** (`spiked_floor`), círculo con superficie, **tubo dobladizo** (`bendAngleX/Y`), cámara decorativa, grama.
- **`ShaderProps` (7 props con shader propio en `ShaderProps.ts`):** `shader_light_shaft`, `shader_beacon`, `shader_hologram`, `shader_shield`, `shader_fire`, `shader_dissolve`, `shader_pool` (piscina con cáusticas y dispersión cromática).
- **Terreno procedural (`src/client/terrain/README.md`):** Perlin + fBm + crestas + esculpido cenital (deshacer hasta **50** cambios locales), streaming de **2 sectores/frame** con colisión Rapier3D. **Advertencia honesta:** el agua del terreno es solo visual (sin natación ni flotabilidad) y la vegetación del bioma es color (no instancias de plantas).
- **Gaps reales reportados por el propio `creator-store/index.json`:**
  - `Audio / SFX`: **0 archivos de audio en `public/`** (todo el audio actual de Death Lab es Web Audio procedural).
  - `Texturas PBR`: solo **4** (`brick`, `concrete`, `hierro` **8.33 MB**, `wood`).
  - `Vehículos`: solo **`Motorbike.glb`** (sin auto deportivo, buggy, dron ni bote).
  - Assets pesados: `cesarM.glb` (**13.38 MB**), `torreta.glb` (**33.31 MB**).

---

## 4. SALPICADURA Y CONTROL DE TERRITORIO (Splatoon-like)

- **Rama:** `origin/main` (`caa0558` y `092a197`, César, Dic 22 2026).
- **Archivos clave:** `server/shared/PaintGrid.ts`, `server/shared/PaintShape.ts`, `server/game/RoomPaint.ts`, `src/client/paint/` (`PaintSystem.ts`, `PaintTiles.ts`, `PaintArea.ts`, `PaintContour.ts`, `FluidMeter.ts`, `PaintHUD.ts`, `PaintHUD.css`, `ExposedSurfaces.ts`, `TerrainPaint.ts`, `WetPaint.ts`), `src/client/weapons/PaintSurface.ts`.
- **Cómo funciona exactamente (muy inteligente técnicamente):**
  - **Grilla lógica en servidor/cliente (`PaintGrid.ts`):**
    - `density = 8` celdas por metro (1 celda = **12.5 × 12.5 cm**), `side = 64` celdas por tile → cada tile mide **8 × 8 m** (`tileSize = 64/8 = 8`).
    - Tiles empaquetados con **run-length encoding** (`packTile`: `colors` + `runs`) para envío eficiente por red y snapshot al unirse.
    - En `PaintTiles.ts`: **1 texel por celda de propiedad**, se sube a GPU **máximo 1 vez por frame** aunque caigan decenas de disparos encimados.
  - **Superficies 3D móviles/rotadas (`PaintSurface.ts`):** los parches viven en **espacio local del collider Rapier3D** (hasta `capacity = 512` manchas en objetos; si un cubo/plataforma se mueve o rota, ¡la pintura viaja pegada!). Recorte geométrico exacto para `Cuboid` y curvo para `Cylinder`.
  - **Cálculo de territorio (`PaintSystem.ts` + `ExposedSurfaces.ts` + `PaintArea.ts`):** resta áreas ocultas por geometría sobre el suelo para no inflar el denominador y suma las caras expuestas de objetos pintables (`paint_area` con borde personalizable).
  - **HUD líquido (`FluidMeter.ts` + `PaintHUD.ts`, commit `092a197`):** barra animada en Canvas 2D donde ambos equipos comparten reloj y frontera móvil — **interpolan con el mismo factor para que la suma nunca supere 100%**; muestra porcentaje con 1 decimal y m² con 2 decimales, y respeta `prefers-reduced-motion`.
  - **Validación en servidor (`RoomPaint.ts`):** cada disparo líquido se registra (`paintShot`), los contactos llegan en orden (`ordinal === shot.ordinal + 1`), expiran en **8 s** y valida vector normal unitario (`|‖n‖ - 1| <= 0.015`).
- **Límites reales y deudas honestas:**
  - **Presupuesto de sala (`RoomPaint.ts`):** máximo **4,096 tiles** de suelo (al llegar al tope permite disputar tiles ya ocupados, pero no abrir nuevos) y **512 manchas en objetos** (`PaintGrid.objects.length === 512`, FIFO).
  - Coordenadas acotadas a `±1e6`. El servidor no re-ejecuta física de proyectil (valida orden, normal y cuota).

---

## 5. ACTORES / NPCs CON RUTINAS, LUGARES Y CONVERSACIONES

- **Rama:** `viper/actors-places` (`6acb4e0`, Dic 22 2026) — **NO está en `origin/main` aún** (+37 / -30).
- **Archivos clave:** `server/shared/actorContract.ts`, `actorNet.ts`, `actorTalk.ts`, `server/game/ActorRoom.ts`, `src/client/actors/` (8 archivos), `src/client/ui/actors/`. (Evidencia detallada listada en `VIPER_IO_ACTORS_PLACES_V1_EVIDENCIAS.zip` con 14 `.md` internos).
- **Límites exactos (`ACTOR_LIMITS` en `actorContract.ts`):**
  - `actorsPerMap`: **24**
  - `placesPerObject`: **8** / `placesPerMap`: **64** (puntos locales ligados al objeto: si mueves el objeto, el lugar se mueve)
  - `routines`: **6** por actor (`once`, `loop`, `pingpong`)
  - `points`: **48** por rutina (`world` o `place`, con acciones `al pasar` o `al llegar`)
  - `actionsPerPoint`: **12** (`wait`, `look`, `emote`, `say`, `talk`, `signal`)
  - `conversations`: **8**, `nodes`: **24**, `choices`: **5** (`goto`, `close`, `signal`, `emote`, `routine`)
  - `reactions`: **8** (presets incluidos: *Se queda y saluda*, *Recorre un camino*, *Trabaja y conversa*)
  - `speed`: **0.5–8**, `scale`: **0.5–2.5**, `radius`: **1–15 m**, `waitMax`: **120 s**, `cooldown`: **1–300 s**.
- **Arquitectura multijugador honesta (`ActorRoom.ts`):**
  - El servidor **NO tiene motor de física**; elige **un cliente host** para simular movimiento/suelo, mientras el servidor verifica conversaciones, distancia (`TALK_DISTANCE = 6 m`, `LEAVE_DISTANCE = 9 m`), silencio (`120 s`), tasa de señales (`10/s`) y evita efectos duplicados.
  - Incluye undo/redo completo (`6acb4e0`), duplicación de rutas con sus lugares, y lugares compartidos por turnos (`busy: "wait" | "skip"`).
- **Deudas honestas:** si el NPC reacciona mientras camina, la reacción solo pausa la rutina (explicitado en `8d1e90e`). No es IA LLM libre ni navmesh completo; son rutas/rutinas declarativas + máquinas de diálogo verificadas.

---

## 6. VEHÍCULOS, MOTOS, MURO TRON, TRUCOS Y GRAVEDAD

- **Rama:** `origin/main` (`MotorbikeSettings.ts`, `roads/` `2405677`, `c62720e`, `dfd58fa`, `e4d32d9`). Gravedad esférica extra en `origin/migrate-ts` (`ba99c41`, `1782b62`).
- **Parámetros reales verificados (`MotorbikeSettings.ts`):**
  - `maxSpeed`: default `22 m/s` (79 km/h), **tope `120 m/s` = `432 km/h`** ✅
  - `reverseSpeed`: default `5 m/s` (máx `15 m/s`)
  - `acceleration`: default `9 m/s²` (máx `40`), `braking`: `18 m/s²` (máx `60`)
  - `jetpackAccelerationBonus`: +`12 m/s²` (máx `80`), `jetpackMaxSpeedBonus`: +`10 m/s` (máx `80` → ¡potencialmente combinable!)
  - `twoSeatsEnabled`: **2 asientos** con giro relativo del pasajero hasta **85°** (`MAX_PASSENGER_YAW`).
  - **Durabilidad y explosión:** `maxDurability` (`1–100,000`), `explosionDamage` (`0–100,000`), `explosionRadius` (`0–100 m`).
  - **Efectos de velocidad:** líneas en pantalla (`20–300`, default `140` desde `150 km/h`), expansión FOV (`0–30°`), estelas 3D (`2–12`, hasta `10 m`).
  - **Muro Tron (`VehicleTronWall.ts`):** altura **0.3–6.0 m**, duración **1–30 s**, descenso **0.2–5 s**, vel. mínima **1–120 km/h**, modo `grow` o `instant`, colisión, daño fijo/% o `instantKill`, knockback, configurable a jugadores y/o vehículos.
  - **Trucos y combos (`VehicleStuntTracker.ts`):** Frontflip (`250`), Backflip (`250`), Barrel Roll (`200`), Spin 360° (`150`), aire (`50 pts/s`, mín `0.3 s`), multiplicador (`+0.5x`, máx `+5.0x`), aterrizaje perfecto (`150`).
- **Pistas avanzadas (`src/client/roads/`, `origin/main`):**
  - **Loops (`dfd58fa`, `RoadLoops.ts`):** radio hasta **80 m** con `LoopAssist.ts` y verificación geométrica automática de entrada/salida.
  - **Peraltes por tramo (`c62720e`, `RoadBanking.ts`):** hasta **90°** (o giro completo `spin`) con rampas de entrada/salida automáticas.
  - **Cortes y saltos (`2405677`, `RoadJumps.ts`):** `RoadSectionBrush.ts` y `RoadJumpPanel.ts` para partir la pista y crear rampas de salto reales.
  - **Recuperación estilo Mario Kart (`e4d32d9`, `CircuitRecovery.ts`):** incluye modelo **`public/assets/vehiculos/lakitu.glb` (118 KB)**! Modos `carry`, `beside`, `player`; parámetros `warning` (0–100 m), `distance` (0–500 m), `drop` (1–100 m), `lift` (1–50 m), `repair`.
- **Esfera de gravedad (`origin/migrate-ts` `ba99c41`, `1782b62`):** existe en rama vieja (disco de dirección + esfera de gravedad), **no integrada** con el `origin/main` actual (aunque `MotorbikeSettings.ts` ya soporta `gravityOrientation` en `origin/main`).
- **Deuda honesta:** solo hay **1 modelo de vehículo** (`Motorbike.glb`). No hay coches/barcos/drones todavía.

---

## 7. DEATH LAB (16 PANTALLAS), MODOS, MATCH/KO, CHECKPOINTS Y LÓGICA VISUAL

- **Death Lab (`origin/main` `src/client/dev/death-lab/variants/`):** **16 variantes exactas** (`V01_Tactical`, `V02_BattleRoyale`, `V03_ArenaUltrakill`, `V04_Cyberpunk`, `V05_CinematicStory`, `V06_DarkFantasy`, `V07_RetroArcade`, `V08_ComicBook`, `V09_Horror`, `V10_AnimeMecha`, `V11_MemeAbsurd`, `V12_Western`, `V13_SciFiSpace`, `V14_Esports`, `V15_RealityCorruption`, `V16_ViperSignature`).
  - Además **Audio Web Audio procedural** (`DeathLabAudio.ts`): **16 sintetizadores distintos** + `playClick()` con **cero archivos de audio externos**.
  - `Walter-pantallamuerte` (`59101a5`) añade **5 plantillas 3D showcase** (racing, parkour, shooter, party, horror), paisajes 3D alrededor del mapa y editor simple para principiantes.
- **Victoria por KO con autoridad de servidor (`exp/camera-observer` `fac1b46`):**
  - `server/game/MatchTracker.ts`: modo `first-to`, `koTarget` **1–20**, `timeLimitSeconds` **0–1800 s**, solo cuenta kills verificados por `CombatTracker` (ignora suicidios y caídas sin atacante), resuelve empate/ganador en servidor.
- **Checkpoints (`origin/main`):**
  - `acbd7a1`: **bifurcación de roles por punto** (`requiredForLap` / `recoveryPoint` independientes → checkpoints solo de vuelta, solo de rescate, ambos o ninguno).
  - `56396a1`: **inversión de sentido de carrera** manteniendo el punto 1 como salida.
  - `2c25874` / `af7c538` / `fcef0c6`: modo **solo flecha HUD** (`RaceDirectionHUD.ts`) con flechas 3D mejoradas.
- **Lógica visual (`origin/main` `src/client/ui/logic_items/` + `LogicSystem.ts`):** **18 archivos TS** cubriendo `spawn_point`, `movement_object`, `interaction_button`, `target` (diana), `movement_controller`, `damage_controller`, `interactive_collision`, `logic_camera`, `camera_panel`, `logic_light`, `impulse_jump`, `impulse_lateral`, `impulse_neon`, `gravity_pad`, `fuel_zone`, `farming_zone`, `road_track`.
- **Timeline Solar (`origin/main` `SolarAtmosphere.ts` + `SunMoonVisual.ts`):** modelo atmosférico **Rayleigh/Mie** sobre Three.js `Sky` con sol/luna, halo HDR y controles de dispersión (`solarRadius`, `solarEdgeSoftness`, `solarStrength`).

---

## 8. SHADERS, RAYOS X, MÁSCARA, RIM/FRESNEL Y RESALTADO EN CASCADA

> *Nota para Marketing:* **Van Gogh** y **Rayos X + Sniper** ya salieron en el Video 09. Aquí está todo lo demás verificable en `origin/main`.

- **Art Shaders no repetidos (`src/client/fx/ArtSettings.ts`, `PaintShaders.ts`, `PrintShaders.ts`, `b90988b`):**
  - **`halftone` (Cómic CMYK):** trama `Puntos` o `Líneas`, **4 ángulos independientes de placa CMYK** (Cian `15°`, Magenta `75°`, Amarillo `0°`, Negro `45°`), transición de escala y giro por profundidad (`1–500 m`).
  - **`kuwahara` (Óleo y acuarela):** variante `Clásica` o `Anisotrópica`, muestreo `25 / 49 / 81`, elongación y recuperación de detalle.
  - **`dither` (Bayer y paleta):** retro/pixel print.
- **Otros efectos en `src/client/fx/`:**
  - `ToonEffect.ts` (`66f63de` Cartoon light), `ChromaticEffect.ts` (`a54b3e9` Aberración cromática), `LightShaft.ts` (haces volumétricos), `SubsurfaceMaterial.ts` (SSS), `WaterCaustics.ts` (cáusticas con dispersión cromática), `CharacterMaskPass.ts` (`f4772b7` máscara de personaje).
- **Rim / Fresnel + Enfoque separación de la visión + Resaltado en cascada (`dda19ab`, `55428f7`, `0333b08`, `2a92813`):**
  - `RimSettings.ts`: 5 modos de target (`objects`, `same`, `other`, `selected`, `all`), 3 estilos (`outline`, `grid`, `fill`), **4 modos de visibilidad separados para normal vs enfoque X** (`occluded`, `direct`, `both`, `hidden` — añadido en `2a92813`!).
  - Prioridad en cascada (`priority: 0–100`), `neon` (`emission: 1–16`), `fresnel` (`2–3.5`), pulso (`0.1–2 Hz`), oscurecimiento y desaturación del fondo durante X.
  - Permite, por ejemplo: **ver enemigos tras paredes en rojo solo con X**, **ocultar aliados con X**, y **marcar un objetivo en rejilla neón con prioridad 100**.
- **GrassMaterial (`src/client/terrain/GrassMaterial.ts`):** **1 solo triángulo compartido por hoja** (clusters instanciados, sin matrices ni vértices duplicados), crecimiento animado por distancia (`uGrowDuration`), viento de doble onda y LOD dinámico.
- **ShaderBrew + GLSL:** **38 presets ShaderBrew** indexados en `creator-store/index.json` (41 archivos en `src/client/vendor/shaderbrew/`) + **10 archivos shader/FX con GLSL propio** en `src/client/fx/` (la cifra "52 custom GLSL" no se pudo confirmar con `grep` simple sin contar variantes inline/vendor).

---

## 9. VIPER MOTION STUDIO, WEBMCP (IA EN EL EDITOR), SPATIAL STUDIO Y EMOTES

- **WebMCP (`origin/main` `src/client/ui/studio/webmcp/StudioWebMCP.ts`) — ¡BOMBA VIRAL!**
  - Expone **22 herramientas reales** vía `document.modelContext.registerTool` para que **agentes IA del navegador controlen Viper Motion Studio** por el mismo contrato validado que un humano:
    - Lectura: `viper_get_context`, `viper_get_composition`, `viper_list_effects`, `viper_validate`, `viper_get_layer_code`, `viper_export`
    - Edición/animación: `viper_add_text`, `viper_add_shape`, `viper_update_layer`, `viper_delete_layer`, `viper_select_layer`, `viper_apply_effect`, `viper_update_animation`, `viper_remove_animation`, `viper_set_layer_code`
    - Transporte/UI: `viper_play`, `viper_pause`, `viper_seek`, `viper_undo`, `viper_redo`, `viper_open_window`, `viper_use_workspace`
  - **4 modos de permiso integrados:** `off`, `consulta`, `edicion` (borrados piden permiso), `confirmacion` (todo cambio pide aprobación).
- **Ramas Luna / Claude (pendientes de mergear a `origin/main`):**
  - `exp/claude-interactive` (`ed11127`): **Motion HUD en vivo** conectado a señales reales del mapa (`logic_signal`), salud (`healthChanged`, `damage_taken`, `health_critical`) y temporizador (`time_remaining`, `countdown_tick`).
  - `exp/luna-extrude` (`c37369b`): **extruye cualquier capa vectorial SVG a sólido 3D** (`SVGLoader` + `ExtrudeGeometry`), con tope automático de **60,000 triángulos**.
  - `exp/luna-geometry-lab-2` (`ff7ee41`): color por instancia (`cycle`, `gradient`, `random` con semilla) y distribución sobre curvas **Catmull-Rom** (2–16 puntos) orientada a la tangente.
  - `exp/luna-spatial` (`5ff8c83`): 8 primitivas 3D nuevas (cono, icosaedro, octaedro, dodecaedro, cápsula, plano, anillo, nudo toroidal).
  - `exp/luna-vfx` (`4f8d857`): familias VFX declarativas (*brillo, interferencia con semilla, disolver, exposición*).
  - `exp/luna-audio` (`6f92add`): hasta **8 audio cues** por composición (`at`, `volume`, `fadeIn/Out`, `trimStartMs`, `loop` solo en `ambient`).
  - `exp/luna-toolkit` (`c0d4407`): **CLI `scripts/motion/motion.mjs`** con 6 recetas (`alpha-matte-title`, `countdown-text`, `particles-event`, `spatial-helix`, `state-signal`, `title-reveal`) para creadores y agentes IA.
  - `exp/viper-context` (`dd7f93f`): `scripts/viper-context.mjs` genera `docs/VIPER_CONTEXT.md` + JSON (2,160 líneas) como memoria del motor para agentes.
- **Emotes (`exp/neon-emotes` `83a843f`, `f07910c`):** **22 emotes totales** (14 en `origin/main` + **8 emotes épicos nuevos con cámara cinematográfica**: *Golpe diagonal, Dominio absoluto, Péndulo frenético, Esquiva imposible, No puede ser, Sin mirar atrás, Actitud pro, Aterrizaje épico*).

---

## 10. CÁMARAS, OBSERVER, GRAVITY RUSH CIRCUIT Y `WalterCPN`

- **`WalterCPN` (`3134139`, +54 commits SOBRE `origin/main`, 0 atrás):**
  - `slideIn()` en `CameraController.ts`: cuando un marco de puerta o un árbol se interpone, **la cámara viaja suavemente por el aire libre** (`Math.exp(-dt / 0.05)`) en vez de dar un salto brusco de metros, verificando raycast (`freeTowards`) para nunca atravesar una pared.
  - Commits previos en la misma rama: `aca2644` (cierra hombro y acorta brazo antes de escaleras/barandas), `c3a32c7` (conserva horizonte en esquinas, cuartos de giro en grupos), `60fcc37` (cruza puertas sin salto, undo de grupos).
- **VIPER Observer (`exp/camera-observer` `c0f9a90`):** cámara independiente en **picture-in-picture** (`window.viperObserver.request/capture`) con tomas declarativas y **captura PNG directa**, sin mover la cámara del jugador (solo editor o rol espectador).
- **Gravity Rush Circuit:**
  - `exp/gravity-rush-circuit` (`b225d07`): proyección ortogonal del FOV de velocidad, reset al teletransportar, exclusión de decal `FinishLine` de colisión de cámara.
  - `codex/gravity-rush-circuit` (`2f997d3`): permite cambiar cámaras de vehículo de rol **estando montado**.

---

## 11. JOYAS OCULTAS DESCUBIERTAS

1. **Sistema social completo en rama aparte (`origin/feat/estadísticas` `fb698b6`):** lista de amigos (`FriendshipService.ts`), estado de presencia (`PresenceService.ts`), invitaciones a partida (`GameInviteService.ts`), `SocialPanel.ts` (844 líneas) y telemetría de engagement (Phases 51–55). Ojo: **381 commits atrás** de `origin/main`, requiere rebase/port para producción.
2. **Cono y suelo con pinchos (`origin/feat/estadísticas` `62787d9`, ya parcial en `ConstructionMenu.ts` de `origin/main`).**
3. **Rescate estilo Lakitu (`public/assets/vehiculos/lakitu.glb` en `origin/main` `e4d32d9`):** literalmente trae un asistente aéreo 3D para rescatar moto/jugador.
4. **Audio 100% sintetizado en código (`DeathLabAudio.ts`):** 16 identidades sonoras distintas en Web Audio API con **0 KB de archivos MP3/WAV**.
5. **Chat en juego (`src/client/network/ChatManager.ts`)** y **preferencias de skins (`src/client/platform/skinPreferences.ts`)**.
6. **Bordes/Z-fighting/Móviles:** `PaintSurface.ts` ata manchas en **espacio local de collider Rapier3D** (funciona incluso en plataformas en movimiento o rotación).
