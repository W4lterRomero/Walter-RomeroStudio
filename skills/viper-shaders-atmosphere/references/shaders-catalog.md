# Catálogo Técnico de Shaders, Materiales, ShaderBrew y Death Studio (`origin/main`)

## 1. Efectos de Cámara (`src/client/fx/CameraShaderSettings.ts`)
11 efectos ordenables (`enabled`, `strength: 0..1`, `applyToCharacter?: boolean`):
- **`vanGogh`** (`PaintShaders.ts`): `worldAnchor` (`0/1`), `worldSize` (`0.03–2 m`), `strokeSize` (`3–32 px`), `brushWidth` (`0.15–0.8`), `brushAngle` (`-180..180°`), `swirl` (`0–2`), `flowScale` (`30–500`), `contour` (`0–1`), `pigment` (`0–1`), `impasto` (`0–1`), `canvasGrain` (`0–1`), `saturation` (`0–2.5`), `toning` (`0–1`), `shadowTint`, `lightTint`, `animationSpeed` (`0–2`, forzado a `0` con `worldAnchor=1`). Presets: *Noche azul*, *Pincel fino*, *Espátula*.
- **`kuwahara`** (`PaintShaders.ts`): `kernelMode` (`0` Clásica / `1` Anisotrópica), `radiusPx` (`1–16`), `sampleQuality` (`0` 25 / `1` 49 / `2` 81 taps), `anisotropy` (`0–1`), `sharpness` (`1–12`), `detail` (`0–1`). Presets: *Acuarela*, *Óleo definido*.
- **`halftone`** (`PrintShaders.ts`): `patternMode` (`0` Puntos / `1` Líneas), `spacingPx` (`2–32`), `rotationDeg` (`-180..180°`), `cyanAngle`/`magentaAngle`/`yellowAngle`/`keyAngle` (`0–180°`, defs `15/75/0/45`), `depthRange` (`1–500 m`), `depthScale` (`0.35–2`), `depthTurn` (`-45..45°`), `misprint` (`0–5 px`), `inkGain` (`0.3–2`), `printContrast` (`0–1`), `blackInk` (`0–1`), `paperColor`. Presets: *Papel prensa*, *Grabado*.
- **`dither`** (`PrintShaders.ts`): `matrixIndex` (`0` 2×2 / `1` 4×4 / `2` 8×8), `pixelSize` (`1–12`), `dithering` (`0–1`), `colorMode` (`0` RGB / `1` Grises / `2` Paleta), `levels` (`2–32`), `colorCount` (`2–8`), `ink0..ink7`. Presets: *Consola*, *Arcade*, *Monocromo*.
- **`toon`** (`ToonEffect.ts`): `toneSteps` (`2–12`), `outlineWidth` (`0–6 px`), `outlineColor`, `rimLight` (`0–1`), `hatching` (`0–1`).
- **`chromatic`** (`ChromaticEffect.ts`): `strength` (`0–3`), `centerX`/`centerY` (`-1..1`), `scale` (`0.5–2`), `animated`, `speed` (`0–5`).
- **`bloom`** (`luminanceThreshold: 0.8`, `intensity = 3*strength`), **`ssao`** (`radius: 0.09`, `samples: 12`, `intensity = 3*strength`), **`glitch`**, **`blur`**, **`vignette`**.
- **Presets combinados:** *Neón nocturno* (`bloom 0.75 + vignette 0.45`), *Señal inestable* (`glitch 0.65 + blur 0.15 + vignette 0.6`), *Relieve suave* (`ssao 0.65 + bloom 0.2`).
- **Alcance `CharacterMaskPass`:** solo protege al avatar local (`getActiveModelGroup()`), no a otros jugadores ni props.

## 2. Rim / Enfoque X (`src/client/fx/RimSettings.ts`)
- **Globales:** `enabled`, `focusEnabled`, `focusKey` (`"toggle"|"hold"`), `dim` (`0–100%`), `desaturate` (`0–100%`).
- **Por grupo:** `targetModes` (`objects|same|other|selected|all`), `viewers` (`null | roleIds[]`), `when` (`always|focus|normal`), `normalVisibility` & `focusVisibility` (`occluded|direct|both|hidden`), `focusBoost` (`+1px` + `×1.6` color), `style` (`outline|grid|fill`), `color`, `radius` (`1–100 m`, fade 68%→100%), `opacity` (`0–1`), `width` (`1–5 px`), `fresnel` (`2–3.5`), `fill` (`0.05–1`), `spacing` (`0.04–1 m`), `thickness` (`2–6%`), `pulse` (`0.1–2 Hz`, `amp 0–0.45`), `neon` + `emission` (`1–16`), `priority` (`0–100`).

## 3. ShaderProps, LightShaft, Subsurface y Atmósfera
- **7 `ShaderProps` (`shaderStrength` `0–8`, `shaderSpeed` `0–8`):** `shader_light_shaft`, `shader_beacon` (+PointLight), `shader_hologram`, `shader_shield`, `shader_fire` (+PointLight), `shader_dissolve`, `shader_pool` (`waveScale 0.4–3`, `dispersion 0–1`; dirección solar hardcoded en shader).
- **`LightShaft.ts` (12 controles):** `lightIntensity` (`0–2000`), `shaftLength` (`1–150 m`), `shaftAngle` (`2–75°`), `shaftPenumbra` (`0–1`), `shaftDecay` (`0–3`), `shaftDensity` (`0–1`), `shaftRays` (`1–40`), `shaftContrast` (`0–1`), `shaftSpeed` (`0–4`), `shaftYaw`/`shaftPitch` (`-180..180°`), `shaftShadows` (`0/1`, 512×512).
- **`SubsurfaceMaterial.ts`:** `enabled`, `strength` (`0–3`), `thickness` (`0–1`), `power` (`1–16`), `absorption` (`0–12`), `distortion` (`0–1`), `color`.
- **`SolarAtmosphere.ts` / `SunMoonVisual.ts`:** `useShaderSky`, `sunIntensity`, `sunSize`/`moonSize` (`0.2–3.5`), `skyTurbidity` (`0–20`), `skyRayleigh` (`0–4`), `skyMieCoefficient` (`0–0.1`), `skyMieDirectionalG` (`0–0.999`), `sunGlow*`/`moonGlow*`.
- **`Landscape.ts` (6 biomas, ≤8 draw calls, `fog: false`):** `mountains`, `neon_city`, `floating_islands`, `canyon`, `dead_forest`, `arena_ring`; `mode: "horizon" | "fixed"`, `seed: 1..99999`, `radius: 60..900 m`, `height: 0.2..4`, `density: 0.1..2`, `glow: 0..2`, `detail: low|medium|high`.

## 4. Catálogo Completo ShaderBrew (`public/shaderbrew/presets/manifest.json` — 42 entradas)
- **Cosmic (11):** `alien-nebula`, `aurora-borealis`, `black-hole`, `blood-moon`, `dark-matter`, `helix-nebula`, `lava-planet`, `quantum-foam`, `solar-chromosphere`, `starfield`, `supernova`.
- **Material (6):** `copper-patina`, `crystal-voronoi`, `dragon-scales`, `emerald-marble`, `mercury-pool`, `rust-metal`.
- **Nature (5):** `desert-sand`, `ocean-abyss`, `ocean-caustics`, `smoke-vortex`, `storm-eye`.
- **Bio (4):** `alien-flesh`, `bioluminescent-deep`, `neural-tissue`, `toxic-waste`.
- **Energy (3):** `electric-storm`, `plasma-ball`, `plasma-storm`.
- **Fire (3):** `fire-mandala`, `inferno-vortex`, `magma-channels`.
- **Sci-Fi (3):** `cyberpunk-circuit`, `digital-rain`, `neon-veins`.
- **Ice (2):** `frozen-lightning`, `ice-crystal`.
- **Abstract (1):** `sacred-geometry`.
- **Proyectos multicapa (`presets/projects/`, 4):** `nebula-bloom`, `firestorm-cascade`, `biotech-veil`, `void-singularity`.
- **6 texturas procedurales GPU sin FBO extra (`ProceduralGallery.ts`):** Voronoi, Lava, Mármol, Madera, Plasma, Arcos eléctricos.

## 5. Procedurales, Módulos 3D y Recetas de Death Studio (`origin/main`)
- **14 Props procedurales (`Props.ts`):** `pine_tree`, `dead_tree`, `rock`, `ruin_arch`, `neon_arch`, `finish_gate`, `race_barrier`, `traffic_cone`, `crate_stack`, `street_lamp`, `tombstone`, `broken_fence`, `balloon_cluster`, `podium`.
- **7 Emblemas HUD 3D (`Emblems.ts`):** `trophy`, `skull`, `medal`, `crown`, `checkered_flag`, `rank_chevron`, `stopwatch`.
- **7 Partículas 3D (`ParticlePresets.ts`, `three.quarks`, tiempo real incluso en slow-mo):** `confetti` (600), `sparks` (400), `embers` (200), `ash` (200), `fog_wisps` (40), `speed_lines` (300), `coins` (120).
- **Módulos 3D Death Studio:** `fx_landscape_3d`, `fx_prop_scatter`, `fx_particles_3d`, `hud_3d_emblem`, `cam_handheld`, `cam_flyby`, `tr_light_wipe` + Tirador: `cam_face_killer`, `fx_shot_trace`, `hud_killer_marker` + *(solo `Walter-experience-integration`+)* `cam_frame_character`, `fx_character_light` (`studio|neon|sunset|drama|hero`).
- **6 Plantillas Showcase + BR:** `redline_wreck`, `freefall_flow`, `killcam_elite`, `confetti_ko`, `last_breath`, `killer_trace` (+ 2 cósmicas en `main`: `supernova_lluvia_estelar`, `fuegos_artificiales`).
- **16 variantes Lab (`/dev/death-lab`, `V01..V16`) + `DeathLabAudio.ts`:** 16 sintetizadores Web Audio (`0 KB`); nota: `setMuted(true)` solo bloquea sonidos nuevos, no corta osciladores en curso.
