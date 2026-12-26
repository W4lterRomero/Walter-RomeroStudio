---
name: viper-actors-stats-mechanics
description: Diseño de mundos vivos con Actores/Lugares/Rutinas/Conversaciones (WalterCPN), acoplamiento de bucles de retención y social play a las 18 tablas de Telemetría/Analytics (feat/estadísticas), MatchTracker (KO) y sistemas jugables núcleo (Armas, Pintura Splatoon, Carreteras/Motos/Tron/Lakitu, Lógica Visual, Gravedad 6-ejes, Farmeo). Usar al diseñar mecánicas, misiones con NPCs o sistemas de juego en Viper.io.
---

# Viper.io — Actores, Telemetría/Social y Mecánicas Núcleo

Guía operativa para construir mundos poblados, bucles jugables acoplados y sistemas de progresión/retención respaldados por la arquitectura real del motor. Ver contratos completos, límites y deudas honestas en [actors-telemetry-mechanics.md](./references/actors-telemetry-mechanics.md).

## 1. Actores, Lugares, Rutinas y Conversaciones (`origin/WalterCPN`)

Sistema declarativo **sin LLM** y verificado por el servidor (`ActorRoom.ts` + `actorContract.ts`):
- **Cómo se guardan:** un actor es un objeto del mapa con `type: "viper_actor"` (`logicProperties.actor`); un **Lugar (`ActorPlace`)** vive en `logicProperties.places` de cualquier objeto del mapa (en coordenadas locales: si mueves o rotas el edificio, los lugares viajan con él).
- **Presupuesto (`ACTOR_LIMITS`):** `24` actores/mapa, `64` lugares/mapa (`8`/objeto), `6` rutinas/actor (`once|loop|pingpong`), `48` puntos/rutina (`world` o `place`, `stop: false` = "al pasar"), `12` acciones/punto (`wait`, `look`, `emote`, `say`, `talk`, `signal`, `shot`, `routine`), `8` conversaciones (`24` nodos, `5` opciones), `8` reacciones (`near|interact|signal|routine_end`).
- **Autoridad multijugador:** un cliente `host` simula movimiento (con failover automático si se desconecta), mientras el servidor valida velocidades/límites (`±5000`), conversaciones (`TALK_DISTANCE 6 m`, `LEAVE_DISTANCE 9 m`, silencio `120 s`), whitelist de frases/señales (`10/s`) y bloquea `RESERVED_SIGNALS` (`kill_player`, `trap_kill`, `checkpoint`, `set_checkpoint`).
- **Reglas de oro de diseño para IAs:**
  1. **NO hay NavMesh:** los actores caminan en **línea recta** entre puntos (pendiente máx `46°`). Coloca waypoints intermedios alrededor de columnas/esquinas para evitar el estado `blocked` (tras 3 choques reintenta cada 5 s).
  2. **Usa lugares compartidos (`work`, `guard`, `talk`, `rest`)** con `busy: "wait"` o `"skip"` para que varios NPCs alternen puestos con naturalidad.
  3. **Misiones sin estado/inventario nativo:** como los nodos no tienen `if (hasItem)`, modela el progreso encadenando elecciones `{ type: "signal" }` → `LogicSystem` (abre puertas/activa plataformas) y `{ type: "routine" }` (un guía camina hacia la siguiente zona y vuelve a `main`).
  4. **Prioridad de tecla `F`:** `ActorSystem` (`3 m`) cede prioridad a `interaction_button`, `gravity_sphere`, `camera_panel` y `motorbike` si están más cerca — separa un NPC guía al menos `1.5–2 m` de botones o motos.
  5. **Narrativa visual:** acopla `ActorShot` (`actor`, `player`, `actor_pov`, `player_pov`, `object`, `0.5–12 s`) en hitos clave (en `WalterCPN`, `ActorShotDirector` conmuta automáticamente a `"object"` si un muro tapa `actor_pov`).

## 2. Diseñar Alineado a Estadísticas, Social y Telemetría (`origin/feat/estadísticas`)

Esta rama (ya mergeada con `main`) incorpora **18 migraciones de analytics**, `FriendshipService`, `PresenceService`, `GameInviteService` (`30 s` TTL), `SocialPanel` y `HybridRecommender` (que eleva el peso social a `0.8` cuando un jugador entra en riesgo de churn `>= 0.85`). **Toda IA debe diseñar el mapa para ganar en estas métricas reales:**

- **Contra `bounceRate` (`< 10 s`) y `earlyAbandonRate` (`< 60 s`):** acción visible y primer micro-logro antes de los `8 s`; primer obstáculo punitivo recién después de `25–45 s`.
- **Contra `FatiguedMap` (3 partidas seguidas `< 20%` del promedio → cooldown `48 h`):** incluir rutas alternas, armas/objetivos variables, secretos o roles diferenciados para que la 3.ª partida se sienta fresca.
- **Calibrar `difficultyScore` (`1 - completed/started`):**
  - Party / Aventura / Social: `< 0.25` (`Easy`).
  - Shooter / Splatoon / Racing: `0.25–0.55` (`Medium`).
  - Parkour técnico / Horror: `0.60–0.80` (`Hard`, alimenta arquetipo `Competitivo`).
- **Maximizar `SocialAffinity` (co-play con vida media de 7 días) y `viralityFactor`:** fomentar sesiones compartidas de `>= 5–10 min` (motos de 2 asientos, territorio por equipos, botones cooperativos) y rondas ágiles (`2–6 min`) donde aceptar una invitación de `30 s` meta al amigo directo a la acción.
- **Maximizar `returnIntent` (IRI):** cerrar partidas con un `MatchEnd` claro y sin tiempos muertos eternos.

## 3. Acoplamiento de Mecánicas Núcleo (`origin/main` + `MatchTracker`)

- **Armas y Balística (`WeaponSettings`, `shotBlast`, `shotLiquid`, `ShotVfx`):**
  - Diferenciar las 5 armas base ajustando `shotSpeed`, `bulletDrop`, `bounceLimit` (`0..100`), `shotBlast` (`radius 0.1..100 m`, `damage 0..500`, `impacts 1..20`, `selfDamage`), `hasPlayerImpulseUp/Back` (rocket-jump vertical) y 7 perfiles `ShotVfx` (`quarks`, `burst`, `plasma`, `solar`, `arcane`, `comet`, `pulse`) para lectura visual inmediata.
  - Recordar deuda honesta: `CombatTracker` es *"minimal secure"* (limita cadencia/daño/origen, pero la víctima reporta su HP en local) y no hay melee ni granadas nativas (se simulan con rebote + caída + área).
- **Pintura / Territorio Splatoon-like (`PaintGrid`, `PaintSurface`, `PaintArea`, `FluidMeter`):**
  - Grilla `0.125 m`/celda (`4096` tiles suelo + `512` parches 3D en espacio local del collider → **funcionan sobre plataformas móviles y rotatorias**). Definir `PAINT_AREA` explícitos y usar `shotLiquid` con `useRoleColor: true`. *(Deuda: conectar condición de victoria por % aún no vive en `MatchTracker`.)*
- **Carreteras, Motos, Tron y Rescate (`RoadTrackObject`, `MotorbikeSettings`, `CircuitRecovery`):**
  - Calibrar velocidad (`maxSpeed 1..120 m/s` = hasta `432 km/h`) junto a la geometría de pista: usar `RoadLoops` (hasta `32`, radio `<= 80 m`, `assist: true`), `RoadBanking` (`±3600°`), `RoadJumps` (rampas Hermite) y **`CircuitRecovery` (`lakitu.glb` `118 KB`, `vehicle: "carry"`, `delay: 3–4 s`, `repair: true`)** para eliminar la frustración al caer.
  - Activar `VehicleTronWall` (`0.3–6 m`, `1–30 s`, `instantKill` o `knockback`), `twoSeatsEnabled` (`85°` giro pasajero) y `VehicleStuntTracker` (`+0.5x` hasta `x5.0`). *(Solo existe `Motorbike.glb`.)*
- **Lógica Visual, Gravedad 6-ejes e Ítems (`LogicSystem`, `gravity_sphere`, `JetpackItem`, `FarmingZone`):**
  - Usar `LogicSystem` (waypoints 3D) + los 14 módulos de `LogicItemsManager` (`InteractiveCollision`, `DamageLogic`, `EventSubscription`, `DianaLogic`, `LightLogic`, `FuelZone`, etc.) + `RoomLogic` (`logic_room` para atmósfera por cuarto).
  - Combinar `gravity_pad` / `gravity_sphere` (6 orientaciones, ya en `origin/main`) con `JetpackItem` (único consumible nativo, `30 s`, recargable en `FuelZone`) y `FarmingZone` por grupos (`groupId`).
  - **Victoria por KO (`MatchTracker`, en `WalterCPN`/`codex`/`mergecodex`):** solo soporta FFA `mode: "first-to"`, `koTarget: 1..20`, `timeLimitSeconds: 0..1800` sobre kills acreditados por `CombatTracker` (ignora suicidios y caídas).
