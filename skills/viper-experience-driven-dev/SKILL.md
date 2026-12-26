---
name: viper-experience-driven-dev
description: Metodología maestra de Experience-Driven Development (EDD) para que las IAs diseñen y construyan experiencias 3D extraordinarias, acopladas, ambientadas, coherentes, cohesivas y disfrutables de cualquier género en Viper.io. Usar siempre que una IA deba idear, diseñar, integrar o auditar una experiencia jugable completa en Viper.io.
---

# Viper.io — Experience-Driven Development (EDD)

Guía maestra para pasar de *"poner bloques y mecánicas sueltas"* a crear **experiencias completas con identidad, ritmo, atmósfera, game feel y retención medible** en **Viper.io**.

> **Regla Graphify First:** antes de asumir nombres de campos o comportamientos del motor en `${VIPER_REPO:-$HOME/ViperIO/THREE-game}`, consulta `graphify query "<tema>"` sobre `graphify-out/graph.json`.

## 1. Filosofía EDD: 6 Pilares Acoplados

Una experiencia extraordinaria **nunca** arranca colocando objetos al azar. Empieza por la **fantasía central** y acopla **los 6 pilares** bajo una sola identidad visual, sonora y mecánica:

1. **Fantasía y Gancho en `< 8 s`:** el jugador entiende qué hacer, ve el punto focal en `t = 0` y recibe su primer feedback placentero antes de los `10 s` (evita `bounceRate < 10 s` y `earlyAbandonRate < 60 s`).
2. **Atmósfera y Dirección Visual Coherente** → activar skill [`viper-shaders-atmosphere`](../viper-shaders-atmosphere/SKILL.md): paleta `60-30-10`, iluminación en 3 capas (`SolarAtmosphere` + `Landscape` + `LightShaft`/`logic_light`), 1 firma visual clara (`Art Shaders` / `Rim + Enfoque X` / `ShaderBrew` con presupuesto GPU), jamás negro sobre negro.
3. **Cámara, Encuadre y Arquitectura Legible** → activar skill [`viper-cameras-motion-ui`](../viper-cameras-motion-ui/SKILL.md): perfil de cámara por rol y vehículo (`CameraProfile`), zonas de cámara, respeto estricto de métricas de interiores (`puerta >= 1.10×2.10 m`, `techo >= 2.60 m`, `pasillo >= 1.30 m`) y `CharacterMaskPass` / `characterFade` cuando corresponda.
4. **Bucle Jugable Acoplado** → activar skill [`viper-actors-stats-mechanics`](../viper-actors-stats-mechanics/SKILL.md): mecánicas que se potencian entre sí (ej. `shotLiquid` + plataformas móviles que retienen pintura, o `432 km/h` + `RoadLoops` + `RoadSectionBrush` + `CircuitRecovery` `lakitu.glb` para cero frustración).
5. **Mundo Vivo e Interfaz Diegética:** NPCs con `ActorPlace`, rutinas y diálogos verificados (`ActorRoom`), señales lógicas enlazadas a **Viper Motion HUD** (`the-wall-hud` / `MotionHudLayer`), monitores 3D en el mundo (`WorldMotionTexture`) y pantalla de muerte coherente (`DeathScreenTemplates` v3).
6. **Ritmo, Variación y Retención Social:** ritmo emocional (*respiro → confianza → bifurcación → tensión → clímax → recompensa*), variación en ronda 3+ para evitar `FatiguedMap` (TTL 48 h), y ganchos sociales (`2 asientos`, equipos, rondas de 3–6 min) alineados con `SocialAffinity`, `returnIntent` y `viralityFactor`.

## 2. Verificación Obligatoria de Ramas (Cero Humo)

No todos los subsistemas conviven aún en `origin/main`. **Antes de prometer o construir una experiencia**, verifica en qué rama vive cada capacidad consultando [branch-map.md](./references/branch-map.md):

| Capacidad | Rama real verificada | En `origin/main` |
|---|---|---|
| Art Shaders (`vanGogh`, `kuwahara`, `halftone`, `dither`), `Toon`, `Chromatic`, `CharacterMaskPass`, `Rim/Enfoque X/Cascada`, `LightShaft`, `Subsurface`, `ShaderBrew` (42), `Death Studio` (20 recetas v3 + `killer_trace`), Armas (0–100 rebotes, área, líquido, 8 VFX), Pintura Splatoon (`PaintGrid`/`FluidMeter`), Carreteras (loops/peraltes/saltos/Lakitu), Motos (432 km/h, Tron, stunts), Gravedad 6-ejes (`gravity_sphere`/`gravity_pad`), Farmeo por grupos, WebMCP (22 tools) | `origin/main` (`092a197`) | **Sí** |
| Viper Motion v1 (`motion.mjs`, 6 recetas, `the-wall-*`), `MotionHudLayer`, `WorldMotionTexture`, **8 Emotes Épicos** (`EmoteCameraDirector`), `cam_frame_character` / `fx_character_light` | `origin/Walter-experience-integration` (`5638c22`) + heredado en `codex`/`mergecodex`/`WalterCPN` | **No** *(carece de shaders/pintura del 17–22 dic)* |
| **Camera Studio** (`cameraProfiles` 32, 13 presets, `CameraRoles`, `CameraZoneStack`, `cameraTimeSequence`), **VIPER Observer** (PiP + PNG), `MatchTracker` (KO `1..20`), `GUIA_CREADORES.md` / `REFERENCIA.md`, jump/high-speed/auto-recenter | `origin/codex/camera-experience-20261219` (`9db3c9a`), `origin/mergecodex` (`f27400f`), `origin/WalterCPN` (`805f6e6`) | **No** |
| **Actores / Lugares / Rutinas / Conversaciones / `ActorShotDirector`** (`24` actores, `64` lugares) + **Cámaras de interiores** (`lintelCut`, `slideIn`, `stairRoom`, `characterFade`, `peek`, zoom proporcional honesto) | `origin/WalterCPN` (`805f6e6`) | **No** |
| **Estadísticas, Telemetría (18 migraciones), ML, Amigos, Presencia, Invitaciones 30 s, `SocialPanel`, `HybridRecommender`** | `origin/feat/estadísticas` (`fdd0534`, ya mergeada con `main`) | **No** |

> **Advertencia de integración:** hoy ninguna rama única fusiona simultáneamente `origin/main` (Art Shaders + Rim/X + Pintura Splatoon) con `origin/WalterCPN` (Actores + Camera Studio + Motion HUD + MatchTracker) y `origin/feat/estadísticas` (Social/Analytics). Si el diseño cruza ramas, decláralo explícitamente al usuario y prioriza las capacidades de la rama objetivo.

## 3. Planos Maestros por Género (Cómo Acoplar Todo)

| Género | Atmósfera & Shaders | Cámara & HUD | Mecánicas & Actores | Death / Clímax & Telemetría |
|---|---|---|---|---|
| **Parkour / Runner** | Mirror's Edge (`60%` claro `#f1f5f9`, `30%` acero/vidrio, `10%` rojo/naranja), `SolarAtmosphere` día brillante (`ambient >= 0.88`), `Rim` en objetivos/atajos | `classic-third` o `open-world-explore`, jump tracking (`maxVerticalLag`), `MotionHudLayer` con `time_remaining` | `LogicSystem` (plataformas móviles), `gravity_pad`/`gravity_sphere`, `impulse_jump`, `JetpackItem` limitado + `FuelZone`, checkpoints cada 15–25 s, NPC guía con nameplate `"near"` | `freefall_flow`; objetivo `difficultyScore 0.55–0.75`, primer salto trivial `< 8 s` |
| **Racing / Acrobacia** | Trackmania/Cyber atardecer `18:00` + `mountains` o `neon_city`, `bloom` suave + `chromatic` ligero (`<=0.25`) a alta velocidad, `Rim` neón en checkpoints/rampas | `open-world-drive` o `chase` (`speedFov: 20–30`), `cameraTimeSequence` de salida, `vehicleCameraProfileId` dedicado | `RoadTrackObject` + `RoadLoops` (`assist: true`) + `RoadBanking` + `RoadJumps`, `Motorbike` (`maxSpeed` calibrada, 2 asientos, `VehicleTronWall` opcional), `CircuitRecovery` (`lakitu.glb` `carry`, `delay: 3–4 s`), `VehicleStuntTracker` | `redline_wreck`; carreras de 2–4 min, `completionRate > 0.70`, biplaza impulsa `SocialAffinity` |
| **Shooter Táctico / Caos** | Paleta limpia de contraste figura-fondo, `ssao` suave (no junto a `toon`), `Rim` aliados `same`/`occluded` azul sin neón, `ShotVfx` diferenciados por arma | `over-shoulder` + `ScopeController` (`1x–16x`), `WalterCPN` en interiores, `MotionHudLayer` con `health_ratio <= 0.25` crítico | 5 armas diferenciadas por `shotSpeed`/`bulletDrop`/`bounceLimit`/`shotBlast`/`playerImpulseUp`, armas en suelo vía `ItemDropManager`, `MatchTracker` (`koTarget: 10–15`, `300–420 s`) | `killer_trace` (competitivo, `sky: "map"`) o `killcam_elite`; `difficultyScore 0.35–0.55` |
| **Splatoon / Territorio** | Base neutra clara (`#e2e8f0`) para que la tinta domine visualmente, `toon` ligero o luz diurna limpia, cero post-proceso oscuro | `classic-third` con ángulo ligeramente elevado (`height: 2.4–3`), `PaintHUD` + `FluidMeter` | `shotLiquid` (`useRoleColor: true`, `duration: 0` o `45 s`), `PAINT_AREA` cubriendo suelo y plataformas móviles (`PaintSurface` local al collider), `gravity_pad` para pintar paredes/techos | `confetti_ko` o cierre rápido; feedback instantáneo al primer disparo (`bounceRate < 0.10`) |
| **Aventura Narrativa / Mundo Vivo** | `kuwahara` (`sampleQuality=0`) o `vanGogh` (`worldAnchor=1`, `applyToCharacter=false`), `SolarAtmosphere` + `WaterCaustics` + `LightShaft` | `open-world-explore` + `WalterCPN` en interiores + `CameraZoneStack` + `ActorShotDirector` (`object` / `actor_pov`) | `ActorRoom` (`ActorPlace` `work/guard/talk/rest`, `busy: "wait"`, diálogos `dialogue`/`menu` emitiendo señales a puertas/luces/rutinas de guías — sin LLM, sin NavMesh: tramos rectos despejados) | `minimal` o `last_breath` suave; `medianPlaytime` alta, rutas secundarias anti-`FatiguedMap` |
| **Terror Psicológico** | `RoomLogic` oscuro (`ambientIntensity ~ 0.05`) + `LightShaft` focales (`<=2` con sombras) + `dither` (Bayer 4×4 paleta 4–8 tintas) o `vignette 0.65`, `Rim` solo `direct` Fresnel alto (sin wallhack) | `first-person` o `over-shoulder` cerrado, `LogicCameraLogic` + `CameraPanelLogic` (CCTV), `ActorShot` `cut` corto (`0.8–1.5 s`) | Patrullas `pingpong` sin nameplate + reacción `near` que dispara señales de puertas/trampas (`DamageLogic`), `dead_forest` oscuro (`glow` bajo porque `Landscape` ignora fog) | `last_breath` + señal `"dawn"`; primer susto tras 45–60 s para evitar `earlyAbandonRate` |
| **Party / Minijuegos** | Vibrante y legible (`halftone` suave o `toon` limpio), `arena_ring` + `balloon_cluster`/`podium` procedurales | `top-down`/`isometric` o `fight-side` (`framing: "pair"`), `WorldMotionTexture` (`motion:hud`) en pantallas gigantes del estadio | `VehicleTronWall` (`instantKill`), `FarmingZone` por grupos, `PelotaItem`, `gravity_sphere` (`dynamic`), NPC presentador en `style: "bubble"`, rondas de 90–180 s | `confetti_ko` + emotes épicos en podio (`aterrizaje`, `dominio`, `actitud`); máxima `viralityFactor` |

## 4. Checklist de Control de Calidad EDD (8 Puertas)

Antes de entregar o publicar cualquier experiencia, comprobar las 8 puertas (complementa `viper-gamedev-craft` y `viper-map-builder`):

1. **Coherencia de rama:** toda feature usada existe en la rama donde se ejecutará el mapa.
2. **Primeros 8 segundos:** al aparecer (`t = 0`), la cámara mira al punto focal sin obstrucciones y hay acción o guía clara en `< 8 s`.
3. **Geometría anti-glitches:** `topY` correcto (`pos.y = topY - scale.y` en suelos/azoteas), cero objetos flotando, interiores con `puerta >= 1.10×2.10 m`, `techo >= 2.60 m`, `pasillo >= 1.30 m`.
4. **Legibilidad visual:** regla `60-30-10`, contraste figura-fondo claro, `ambientIntensity` saludable (salvo terror intencional con luz focal).
5. **Presupuesto GPU/Web (hardware modesto Intel UHD 600):** máx. 1 shader artístico pesado, **nunca** `toon + ssao` juntos (doble `NormalPass`), `grassBladesPerPoint <= 30`, máx. `3–4` recetas `ShaderBrew` con PBR, máx. `2–3` `LightShaft` con sombras, evitar `torreta.glb` (33 MB) y `cesarM.glb` (13 MB).
6. **Identidad unificada:** paleta y tipografía coherentes entre mundo 3D, `MotionHudLayer`, `WorldMotionTexture` y pantalla de muerte.
7. **Señales y contratos válidos:** `viper_map_validate` con `0` errores/warnings; composiciones Motion validadas con `motion.mjs check --context <ctx>`; actores sin `RESERVED_SIGNALS` y con tramos rectos transitables.
8. **QA en vivo:** abrir el mapa en navegador (o capturar con `VIPER Observer` / `grabar-viper-io`) y comprobar spawn, tramo medio, clímax y pantalla de muerte.
