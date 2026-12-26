---
name: viper-map-builder
description: Flujo estructurado para diseñar, montar por partes, validar y publicar mapas y experiencias 3D en Viper.io usando el MCP interno y el Creator Store. Usar siempre que se cree o edite un mapa de Viper.io.
---

# Viper Map Builder — Montar Experiencias por Partes

## Flujo obligatorio (6 fases)
1. **Concepto en 1 frase + presupuesto:**
   - Define objetivo del jugador (entendible en **3 segundos**), cielo/atmósfera y tamaño ideal (`< 80 KB` en JSON procedural; límite duro `2 MB`).
2. **Blockout (geometría base y escala humana):**
   - Crea el archivo con `viper_map_new` (`skyType`, `landscapeKind`).
   - Escalas reales del motor: jugador ~`1.8m`, moto `0.85 x 1.25 x 2.4m`, calle `8–12m`, plataforma cómoda `5 x 0.5 x 5m`, pared `5 x 3 x 0.5m`.
   - Deja el `spawn_point` mirando hacia el **punto focal principal** (nunca contra un muro).
3. **Entorno y atmósfera:**
   - Configura `environmentConfig.skyType` (`skybox:/assets/skybox/Cubemap/Cubemap_Sky_XX-512x512.png`, 01..25 o 99), `landscape3d` (`mountains | neon_city | floating_islands | canyon | dead_forest | arena_ring`) y `solarVisualTimeline`.
4. **Mecánicas y lógica interactiva:**
   - Solo usar bloques reales de `gameConfig.sequences[]`: `start_signal`, `emit_signal`, `time_wait`, `camera_profile`, `kill_player`, `checkpoint`, `end_game`, `loop_game`.
   - Para puertas/plataformas móviles: usa `movement_controller` apuntando `logicProperties.targetUuid` al `uuid` del objeto real.
   - Para vehículos: `type: "motorbike"` (activa `tronWallEnabled: true` para muro Tron).
   - *Regla:* consulta `viper_context_query` antes de usar cualquier campo que no recuerdes de memoria.
5. **Validación local (esquema + QA visual):**
   - Corre **siempre** `viper_map_validate` y **corrige también los `warnings` visuales** (paleta monocolor, riesgo de mapa oscuro sin `dayNightTimeline`, bloqueo visual frente al spawn, iluminación escasa o falta de `road_track` en pistas largas).
   - **Prohibido publicar "a ciegas":** abre la experiencia en el navegador y verifica luz, color 60-30-10, encuadre del spawn y jugabilidad real antes de darla por lista.
6. **Publicación:**
   - `viper_auth_register` / `viper_auth_login` → `viper_maps_create` (o `viper_maps_update`) → `viper_maps_publish(isPublished: true)`.
   - Entrega **ID, slug, peso en KB y URL local**.

## Errores frecuentes a evitar
- Usar `stadium` en `landscape3d.kind` → el nombre real es **`arena_ring`**.
- Poner `JetpackItem`, armas o `.glb` arbitrarios dentro de `objects[]` → **no existen** como `type` en `MapObjectItem.createObjectInWorld()`.
- Asumir bloques de lógica para "abrir puerta" o "cambiar sol" en `gameConfig.sequences` → **no existen**; las puertas se mueven con `movement_controller`.
- Olvidar `uuid` únicos o dejar `targetUuid` apuntando a un id borrado.
