---
name: viper-shaders-atmosphere
description: Dirección de arte, post-procesado (11 efectos y 4 Art Shaders), Rim/Fresnel/Enfoque X en cascada, ShaderProps, LightShaft, SubsurfaceMaterial, SolarAtmosphere, Landscape, GrassMaterial, 42 presets ShaderBrew y Death Studio (20 recetas v3 + 16 audios Web Audio) en Viper.io. Usar al ambientar mapas, elegir shaders, iluminar escenas o diseñar pantallas de muerte.
---

# Viper.io — Shaders, Atmósfera y Dirección Visual

Guía operativa para construir mundos 3D con identidad visual cinematográfica, lectura cristalina y rendimiento estable en GPU integrada. Todos los sistemas aquí documentados viven en **`origin/main` (`092a197`)** salvo lo marcado explícitamente como `Walter-experience-integration`. Ver parámetros completos en [shaders-catalog.md](./references/shaders-catalog.md).

## 1. Arquitectura del Pipeline Visual (`origin/main`)

Orden real de ejecución en `CameraShaderPipeline.ts`:
1. **`WorldRenderPass`** dibuja el mundo 3D + **`RimSystem`** (sobre el mismo depth buffer, antes del post-procesado → el `neon` HDR de Rim alimenta directamente a **`BloomEffect`**).
2. **`CharacterMaskPass`** (opcional, 1 pasada): si alguna capa tiene `applyToCharacter: false`, protege al **personaje local** de la estilización (ideal sobre `vanGogh`, `dither`, `halftone`, `glitch`, `blur`).
3. **`EffectPass`** secuenciales por capa activa (`cameraEffects`: `chromatic`, `toon`, `vanGogh`, `kuwahara`, `halftone`, `dither`, `bloom`, `vignette`, `blur`, `glitch`, `ssao`).

## 2. Cómo Elegir la Firma Visual (1 Sola Firma Principal)

- **Pintura / Surrealismo navegable:** `vanGogh` con **`worldAnchor: 1`** (ancla pinceladas al mundo 3D sin "efecto ventana sucia") + `applyToCharacter: false`. *(Nota: `worldAnchor=1` pausa `animationSpeed`.)*
- **Fantasía / Ghibli / Naturaleza:** `kuwahara` Anisotrópico (`kernelMode: 1`), **`sampleQuality: 0` (25 taps)** y `radiusPx <= 5` en hardware modesto.
- **Cómic / Pop / Noir:** `halftone` CMYK (placas `15°/75°/0°/45°`, `depthRange` para escalar con distancia; `patternMode: 1` Líneas para noir/grabado), opcionalmente sobre `toon` suave.
- **Terror PS1 / Retro / Terminal:** `dither` (Bayer `4×4`, `colorMode: 2` Paleta de `4–8` tintas, `pixelSize: 2–3`) + `vignette: 0.55–0.70`.
- **Anime / Arcade Limpio:** `toon` (`toneSteps: 3–4`, `outlineWidth: 1.5`, `rimLight: 0.25`) + `bloom` sutil (`0.25–0.4`).
- **Cyberpunk / Alta Velocidad:** `bloom` (`0.55–0.75`) + `vignette` (`0.35–0.45`) + `chromatic` muy sutil (`<= 0.30`).

## 3. Rim / Fresnel / Enfoque `X` / Cascada (`RimSettings.ts`)

Sistema de lectura táctica y narrativa con tecla **`X`** (`toggle` o `hold`) que oscurece/desatura el fondo (`dim`, `desaturate`) y evalúa grupos por **`priority` (`0–100`)** con visibilidad separada en modo normal vs enfoque (`occluded`, `direct`, `both`, `hidden`).

- **Cascada inteligente:** un grupo de alta prioridad con `normalVisibility: "hidden"` y `focusVisibility: "occluded"` cede paso en visión normal a un grupo inferior y toma el mando al pulsar `X`.
- **Recetas rápidas por género:**
  - **Sigilo:** `focusKey: "hold"`, `dim: 80`, `desaturate: 95`; enemigos `when: "focus"`, `focusVisibility: "occluded"`, `radius: 20`.
  - **Shooter táctico:** aliados `same` en `normalVisibility: "occluded"` (azul suave sin neón); NO revelar enemigos tras muros salvo rol recon (`viewers: ["recon"]`).
  - **Puzzles:** pistas por color semántico en `normalVisibility: "hidden"` / `focusVisibility: "both"` con `focusBoost: true`.
  - **Carreras:** checkpoints/atajos en `normalVisibility: "both"`, `neon: true` (`emission: 4–6`, requiere `bloom` activo), `focusEnabled: false`.
  - **Terror:** desactivar wallhack; solo `normalVisibility: "direct"` con Fresnel alto (`3.2–3.5`) para brillos tenues.

## 4. Iluminación, Cielo, Paisaje y Materiales 3D

- **`SolarAtmosphere` + `SunMoonVisual`:** dispersión Rayleigh/Mie real (`fullSky: true` para cielo procedural o `false` para sumar disco solar + halo Mie sobre skybox). Mantener `ambientIntensity >= 0.72` en noche jugable (`>= 0.85` en día) salvo terror intencional con `RoomLogic` + focos.
- **`Landscape` (`6` biomas en ≤ 8 draw calls):** `mountains`, `neon_city`, `floating_islands`, `canyon`, `dead_forest`, `arena_ring` (`mode: "horizon"` o `"fixed"`). **Ojo:** `Landscape` fuerza `fog: false`; en mapas de terror con niebla densa usa `dead_forest` oscuro con `glow` bajo.
- **`ShaderProps` (7):** `shader_light_shaft`, `shader_beacon`, `shader_hologram`, `shader_shield`, `shader_fire`, `shader_dissolve`, `shader_pool` (`WaterCaustics` con dispersión cromática).
- **`LightShaft`:** foco `SpotLight` + haz volumétrico aditivo (12 controles: `shaftLength` `1–150 m`, `shaftAngle` `2–75°`, `shaftRays`, `shaftDensity <= 0.4` con bloom).
- **`SubsurfaceMaterial`:** Beer-Lambert SSS vía `textureSettings.subsurface.enabled` — reservar para hielo, cristales, cera, hojas o mármol.
- **`ShaderBrew` (42 presets en 9 temas + 4 proyectos multicapa):** reutilizar el mismo `animated:` path en varios objetos para compartir su render target `256×256`.

## 5. Death Studio y Audio Procedural (`DeathScreenTemplates.ts` + `DeathLabAudio.ts`)

- En producción usar las **20 recetas v3 editables** (no las 16 demos dev de `/dev/death-lab`):
  - **Competitivo / BR:** `killer_trace` (`cam_face_killer` + `fx_shot_trace` + `hud_killer_marker`, `sky: "map"`, sin decorado falso).
  - **Showcase por género:** `redline_wreck` (carreras), `freefall_flow` (parkour), `killcam_elite` (shooter), `confetti_ko` (party), `last_breath` (terror + señal `"dawn"`), o cósmicas (`supernova_lluvia_estelar`, `fuegos_artificiales`).
- **Audio 0 KB:** `DeathLabAudio.ts` sintetiza 16 firmas sonoras en Web Audio API sin `.mp3/.wav`.
- *(Solo en `origin/Walter-experience-integration`+)*: `cam_frame_character` y `fx_character_light` (5 looks de 3 puntos: `studio`, `neon`, `sunset`, `drama`, `hero`).

## 6. Reglas Anti-Cuello de Botella y Bugs Reales a Evitar

1. **NUNCA activar `toon` + `ssao` juntos:** `CameraShaderPipeline.ts` crea dos `NormalPass` redundantes.
2. **NO exceder `grassBladesPerPoint = 30`:** bug real en `GrassStreaming.ts` (buffer asignado para 30 hojas = 90 vértices aunque la UI permita hasta 60).
3. **Evitar `GrassPatch.ts` masivo:** corre 3 Simplex Noise 3D por vértice sin instancing; preferir `GrassMaterial` de terreno.
4. **Controlar luces reales:** `shader_beacon` y `shader_fire` crean `PointLight` reales; `LightShaft` con `shaftShadows=1` añade shadow map `512×512` (máx. 2–3).
5. **Controlar `ShaderBrew`:** máx. `3–4` paths `animated:` distintos con `pbr.enabled` por mapa.
6. **Controlar `Kuwahara`:** evitar `sampleQuality=2` (89 texture fetches/píxel) en GPUs integradas; usar `0` (25 taps).
7. **No apilar varios Art Shaders:** nunca juntar `vanGogh + halftone + dither`.
8. **`Rim` neón requiere `bloom`:** sin capa `bloom` en cámara, `emission > 1` solo clipea sin halo.
9. **`Rim` no tiene cooldown/batería:** no diseñar mecánicas competitivas asumiendo barra de energía automática para `X`.
