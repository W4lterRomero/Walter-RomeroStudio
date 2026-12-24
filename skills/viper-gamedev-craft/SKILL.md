---
name: viper-gamedev-craft
description: Oficio de Game Design, dirección de arte, matemáticas anti-glitches 3D y reglas "human-feel" para experiencias en Viper.io.
---

# Game Dev Craft — Oficio para Experiencias 3D que se Sienten Humanas

## 1. Regla de Color 60-30-10 (PROHIBIDO monocolor o negro sobre negro)
- **60% Base legible:** tonos neutros medios o claros que reflejen la luz (concreto/blanco `#f1f5f9`–`#e2e8f0` en día, asfalto `#475569`–`#64748b` en atardecer/noche).
- **30% Estructura / Silueta secundaria:** pilares, barandas, vidrio translúcido (`opacity: 0.35`), acero `#64748b`–`#94a3b8` o azul pizarra `#334155`.
- **10% Acento con función clara:**
  - Cian `#00e5ff` / verde `#10b981`: ruta segura, checkpoints, movimiento.
  - Rojo `#ef4444` / naranja `#f97316`: impulso, saltos, "Runner's Vision", peligro (siempre con contexto claro).

## 2. Iluminación en 3 Capas (obligatoria)
1. **Luz global real (`dayNightTimeline`):** Define siempre al menos 1 keyframe con `sunIntensity`, `ambientIntensity` (`>= 0.70` en noche, `0.85–0.95` en día) y `fog` suave para profundidad atmosférica.
2. **Contraste cálido vs. frío:** ej. sol cálido (`#fff4e0` / `#ffd2a6`) vs. luz ambiental azul cielo (`#bfdbfe` / `#93c5fd`).
3. **Acentos puntuales (`logic_light`):** 1 luz cada ~25–35m en puntos focales, con `castShadow: false` en luces secundarias para cuidar FPS.

## 3. Matemáticas Anti-Glitches 3D (cero objetos flotando o enterrados)
Las IAs fallan en 3D cuando adivinan coordenadas. **Aplica siempre:**
- **Fórmula `topY` REAL de Viper.io (`MapObjectItem.ts:1743`):**
  - El motor suma automáticamente `+scale.y / 2` a la mayoría de los objetos (`wall`, `pillar`, `ramp`, `stairs`, `spiked_floor`, `ladder`, `shader_*`, `checkpoint_collision`, `interaction_button`, `impulse_*`). **Es decir, `pos.y` es la BASE (bottom), NO el centro.**
  - Para colocar un suelo/azotea cuya superficie superior esté en `topY`: **`pos.y = topY - scale.y`** (dejar siempre `topY >= 2.0` para no chocar con el suelo base en `y = 0` y evitar z-fighting).
  - Para apoyar un objeto encima de `topY`: **`pos.y = topY`** (`spawn_point`, `motorbike` y `tube` NO reciben el offset automático).
- **Orientación de spawn y rampas:**
  - La cámara inicial mira hacia **`+Z`**. Construye la ruta avanzando hacia `+Z` (con `spawn_point` al inicio en `z` menor).
  - `RampUtils.ts`: una rampa con `rot.y = +π/2` sube hacia **`+Z`** (`-π/2` sube hacia `-Z`).
- **Cuadrícula limpia:** usar múltiplos de `0.5m` o `1.0m`.
- **Rotaciones solo en ángulos rectos** para primitivas (`0`, `π/2`, `π`, `-π/2` en `rot.y`; `0` en `rot.x`/`rot.z`). Para curvas o peraltes reales, usar **`road_track`**.
- **Escala humana real:**
  - Jugador: ~`1.8m` de alto.
  - Salto cómodo horizontal: **`3m` a `5m`** (máx `6m` sin `impulse_jump`).
  - Escalón/subida sin rampa: **`<= 1.2m`**.
  - Pasarela mínima: **`3m`** (cómoda **`4m–6m`**; con moto **`10m–16m`**).
- **Línea de visión limpia en `t = 0`:** NUNCA pongas plataformas/vigas elevadas justo encima o delante del `spawn_point`.

## 4. Diseño "Human-Feel" (que NO se sienta hecho por IA)
1. **Romper la simetría perfecta:** evita poner todo centrado en `x = 0`. Desplaza plataformas lateralmente, gira la ruta hacia vistas del horizonte y alterna espacios estrechos (tensión) con terrazas abiertas (vértigo/respiro).
2. **Ritmo emocional:** *Mirador/respiro inicial → salto de confianza → bifurcación (camino seguro vs. atajo arriesgado) → pasillo tenso / sorpresa mecánica → clímax veloz → mirador de recompensa*.
3. **Detalles con intención (environmental storytelling):** antenas, respiraderos de azotea, barandas de vidrio, pequeños muros bajos o espejos de agua (`shader_pool`) que no "sirven para ganar", pero hacen que el mundo se sienta habitado y diseñado.
4. **Regla 80/20:** la IA construye el **80%** limpio y sólido (estructura, `topY`, luz, lógica, validación); un humano juega 2 minutos y pule el **20%** final (sensación de saltos, timing, personalidad).

## 5. Referencias Visuales Recomendadas (encajan con Viper.io)
- **Mirror's Edge (Top para parkour/trampas):** `60%` blanco/gris claro (`#f1f5f9`/`#e2e8f0`) · `30%` acero/vidrio (`#64748b`, `#93c5fd` `opacity:0.35`) · `10%` rojo/naranja *Runner's Vision* (`#ef4444`/`#f97316`) + día brillante (`time:14.2`, `ambientIntensity:0.92`, `Cubemap_Sky_04`).
- **Trackmania / F-Zero:** `road_track` gris `#334155` con líneas ámbar/blancas, pilares `bent`, atardecer dorado `18.0h`, `mountains` o `canyon`.
- **TRON: Legacy:** **nunca negro puro**; base azul pizarra `#1e293b`–`#2c3e55` con `ambientIntensity >= 0.72`, `arena_ring`/`neon_city`, contraste `#00e5ff` vs `#ff3b6b`.
- **Monument Valley:** `floating_islands` o `canyon`, amanecer pastel, minimalismo geométrico + `shader_pool`.
- **Superhot / Neon White:** base muy limpia (`#f8fafc` o `#d6d3d1`) + objetivos/peligro en `#ef4444`.
- **Portal 2:** salas claras `#94a3b8` + paneles `#334155` + `logic_light` focal guiando botón → puerta.

## 6. QA Visual Obligatorio (NO publicar a ciegas)
Pasar `viper_map_validate` (0 errores, 0 warnings) es solo el paso 1. Antes de entregar cualquier experiencia:
1. Abrir `http://localhost:5187/play/<slug>` (o puerto activo).
2. Verificar **frame de spawn**, **sección media** y **meta**.
3. Confirmar que **no haya objetos flotando, cortes negros, zonas apagadas ni cámara tapada**.
