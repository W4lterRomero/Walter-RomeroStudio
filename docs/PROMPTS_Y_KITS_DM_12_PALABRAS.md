# Banco Maestro de Prompts y Kits DM ("12 Palabras") — Walter Romero Studio

> Todos los prompts de 12 palabras están **verificados palabra por palabra (`12/12`)** y auditados contra código real de **Viper.io (`THREE-game`)** + **Three.js / Godot 4 / Unity URP** (cero humo).

---

## PARTE 1 — Los 5 Kits DM Listos para Enviar (Serie IG Reels / TikTok: "12 Palabras")

### Kit 1 — Iluminación Atmosférica + Fresnel + Bloom (`Palabra clave: LUZ`)
- **Las 12 palabras exactas (`12/12`):**
  > `Agrega niebla atmosférica, sol bajo cálido, borde Fresnel brillante y bloom suave.`
- **Aplicación real en Viper.io (`main`):**
  - `SolarAtmosphere` (`src/client/core/SolarAtmosphere.ts`): `solarPathMaxElevation: 18`, `solarVisualSunsetColor: "#ff9a5c"`, `solarVisualSunGlowIntensity: 1.4` + niebla exponencial en `SceneManager.scene.fog`.
  - `RimSystem` (`src/client/fx/RimSettings.ts`): `enabled: true`, `style: "outline"`, `fresnel: 2.6`, `neon: true`, `emission: 6`.
  - `CameraShaderPipeline` (`CameraShaderSettings.ts`): `bloom` (`strength: 0.75`) + `vignette` (`strength: 0.45`).
- **Plantilla lista para enviar por DM (Mensaje 1):**
  ```text
  ¡Qué onda! Aquí tienes las 12 palabras exactas del video 👇

  🔹 Las 12 palabras:
  "Agrega niebla atmosférica, sol bajo cálido, borde Fresnel brillante y bloom suave."

  🔹 Cómo aplicarlo en Viper.io:
  Atmósfera Solar (elevación ~18°, atardecer cálido) + Rim Fresnel (2.6, neón) + Bloom (0.75) + Vignette (0.45).

  🔹 Cómo aplicarlo en tu motor:
  • Three.js: THREE.FogExp2(0xffb88c, 0.008) + Sky + BloomEffect (luminanceThreshold: 0.85, intensity: 0.7) + rim pow(1.0 - max(dot(N,V), 0.0), 2.6).
  • Godot 4: WorldEnvironment (ProceduralSkyMaterial sol a 14°, volumetric_fog_enabled, glow_bloom = 0.35, ACES) + StandardMaterial3D.rim_enabled = true.
  • Unity URP: Volume (Bloom 0.6 / Threshold 0.9, ACES) + DirectionalLight a 15° #FFB27A + Shader Graph Fresnel Effect (Power 2.6 → Emission).
  ```

---

### Kit 2 — Dirección de Arte con Máscara de Personaje (`Palabra clave: ARTE`)
- **Las 12 palabras exactas (`12/12`):**
  > `Aplica pinceladas impresionistas al entorno, mantén limpio al personaje y satura colores.`
- **Aplicación real en Viper.io (`main`):**
  - `ArtSettings.ts` + `CameraShaderSettings.ts` (commit `f4772b7`): capa `vanGogh` con `applyToCharacter: false`, `worldAnchor: 1`, `swirl: 0.8`, `contour: 0.86`, `impasto: 0.56`, `saturation: 1.45` (intercambiable en 1 clic por `kuwahara`, `halftone` o `dither`).
- **Plantilla lista para enviar por DM (Mensaje 1):**
  ```text
  ¡Aquí van las 12 palabras para transformar cualquier mapa en arte estilizado 👇

  🔹 Las 12 palabras:
  "Aplica pinceladas impresionistas al entorno, mantén limpio al personaje y satura colores."

  🔹 En Viper.io:
  Capa de cámara Van Gogh (o Kuwahara/Halftone) con "Fijar pinceladas al mundo" (worldAnchor: 1) y "Aplicar al personaje: OFF" (applyToCharacter: false).

  🔹 En tu motor:
  • Three.js: EffectComposer + shader Kuwahara anisotrópico + stencilWrite: true en el jugador para excluirlo del filtro.
  • Godot 4: Shader Kuwahara en ColorRect sobre hint_screen_texture + SubViewport/CompositorEffect para renderizar al personaje nítido encima.
  • Unity URP: Full Screen Pass Renderer Feature (Kuwahara leyendo Stencil != 1) + Render Objects escribiendo Stencil Ref = 1 en la layer Player.
  ```

---

### Kit 3 — Cámara Cinematográfica + FOV Dinámico (`Palabra clave: CAMARA`)
- **Las 12 palabras exactas (`12/12`):**
  > `Suaviza la cámara al hombro, anticipa el movimiento y amplía FOV corriendo.`
- **Aplicación real en Viper.io:**
  - `origin/mergecodex` (`cameraProfiles.ts` / `cameraPresets.ts` preset `open-world-explore`): `shoulder: 0.38`, `smoothing: 0.22`, `anticipationSeconds: 0.16`, `fov: 68`, `speedFov: 16`, `collisionResponse: "pull-in"`.
  - En `main` (motos, `MotorbikeSettings.ts`): `speedEffectFovBonus: 18`–`30°`, `speedEffectLines: 200`.
- **Plantilla lista para enviar por DM (Mensaje 1):**
  ```text
  ¡Listo! Estas son las 12 palabras que quitan la sensación de cámara tiesa 👇

  🔹 Las 12 palabras:
  "Suaviza la cámara al hombro, anticipa el movimiento y amplía FOV corriendo."

  🔹 En Viper.io:
  Perfil "open-world-explore" (shoulder 0.38, smoothing 0.22, anticipationSeconds 0.16, speedFov +16°; en moto speedEffectFovBonus hasta +30°).

  🔹 En tu motor:
  • Three.js: pos.lerp(target + vel*0.16 + right*0.38, 1 - Math.exp(-9*dt)) + camera.fov = lerp(68, 86, speedRatio).
  • Godot 4: SpringArm3D con offset X=0.38 + position_smoothing + lookahead velocity*0.16 + camera.fov = lerpf(68.0, 86.0, speed_ratio).
  • Unity URP: CinemachineThirdPersonFollow (ShoulderOffset (0.38,0.2,0), Damping 0.22, LookaheadTime 0.16) + ajuste dinámico de Lens.FieldOfView.
  ```

---

### Kit 4 — Disparo con Game Feel + Rocket-Jump (`Palabra clave: ARMA`)
- **Las 12 palabras exactas (`12/12`):**
  > `Añade retroceso real, estela luminosa, impacto explosivo con área y salto cohete.`
- **Aplicación real en Viper.io (`main`):**
  - `AdvancedWeaponConfigPanel.ts` + `Ballistics.ts` + `ShotVfx.ts` + `shotBlast.ts`: `recoil: 8` (`hybrid`), `hasTracer: true`, `shotStyle: { flashVfx: "plasma", flightVfx: "comet" }`, `blast: { enabled: true, radius: 6, damage: 80, falloff: true }`, `playerImpulseUpForce: 18`, `playerImpulseBackForce: 8`.
- **Plantilla lista para enviar por DM (Mensaje 1):**
  ```text
  ¡Ahí van las 12 palabras para que tu disparo deje de sentirse de cartón 👇

  🔹 Las 12 palabras:
  "Añade retroceso real, estela luminosa, impacto explosivo con área y salto cohete."

  🔹 En Viper.io:
  Retroceso híbrido (8) + trazadora/estela Plasma-Comet + daño en área con caída lineal (radio 6 m, 80 dmg) + impulso al jugador (Up 18, Back 8).

  🔹 En tu motor:
  • Three.js + Rapier: applyImpulse({x:-dir.x*8, y:18, z:-dir.z*8}) + kick de cámara +0.04 rad + ribbon emisivo + explosión con falloff radial.
  • Godot 4: velocity += -cam_forward * 8.0 + Vector3.UP * 18.0 + GPUParticles3D one-shot + Area3D esférico por distancia.
  • Unity URP: Rigidbody.AddForce(-cam.forward*8f + Vector3.up*18f, ForceMode.Impulse) + TrailRenderer HDR + Physics.OverlapSphere.
  ```

---

### Kit 5 — Pantalla de Muerte Cinematográfica + Audio 0 KB (`Palabra clave: MUERTE`)
- **Las 12 palabras exactas (`12/12`):**
  > `Congela el impacto, orbita tu caída, sintetiza audio dramático y anima tipografía.`
- **Aplicación real en Viper.io (`main`):**
  - `DeathScreenTemplates.ts` (20 recetas v3 como `viper_overdrive` / `killer_trace`) + `DeathLabAudio.ts` (16 sintetizadores Web Audio API `0 KB`) + `StudioWebMCP.ts` / `MotionTextSplit.ts`.
- **Plantilla lista para enviar por DM (Mensaje 1):**
  ```text
  ¡Aquí tienes las 12 palabras para cambiar un "GAME OVER" aburrido por una muerte AAA 👇

  🔹 Las 12 palabras:
  "Congela el impacto, orbita tu caída, sintetiza audio dramático y anima tipografía."

  🔹 En Viper.io:
  Death Studio (receta v3 viper_overdrive / killer_trace) + DeathLabAudio (sintetizador Web Audio 0 KB) + tipografía animada por caracteres.

  🔹 En tu motor:
  • Three.js: hit-stop (timeScale 0.08 por 350 ms) + órbita circular sobre el punto de caída + Web Audio OscillatorNode sawtooth 140→28 Hz + split text.
  • Godot 4: Engine.time_scale = 0.1 con Tween + pivot Node3D orbitando Camera3D + pitch_scale 0.6 + AnimationPlayer TRANS_BACK.
  • Unity URP: Time.timeScale = 0.1f (WaitForSecondsRealtime 0.35s) + CinemachineOrbitalFollow + pitch-drop + DOTween en TMP_Text.
  ```

### Mensaje 2 Universal del Embudo DM (enviar 20–60 s después, 100 % humano)
```text
Por curiosidad, ¿en qué motor estás haciendo tu proyecto (Unity, Godot, Unreal o web)?
(Si algún día quieres probar estos presets en vivo desde Chrome sin instalar nada, estoy armando un grupo chico de primeros testers de Viper.io — dime y te paso acceso cuando abra cupo).
```

---

## PARTE 2 — Los 6 Prompts Operativos de Producción de Walter Romero Studio

### Prompt 1 — Guionista Formato 1 (Videos Divertidos / Caos con Amigos estilo JasperDev RTX)
```text
Actúa como guionista de YouTube especializado en entretenimiento gamedev (fusión entre la autoridad técnica de Walter Romero y el ritmo cómico/caótico de JasperDev RTX).
Contexto: Mi motor es Viper.io (motor de experiencias 3D en el navegador, NO solo un juego). Regla de oro: "promocionar sin promocionar" (cero ventas; barra de Chrome 2 s de pasada). Cero memes de relleno; solo remates reales a duración completa.
Tema del reto de hoy: [PEGAR IDEA Y MECÁNICAS VERIFICADAS DE VIPER.IO]
Participantes: [EJ. 2 AMIGOS EN MULTIJUGADOR]

Entrega:
1. Gancho de 0:00–0:10 s que arranque en medio del caos (prohibido saludar) con un bucle abierto hasta el final.
2. Escaleta de 6–7 min con 3 rondas (Normal → Caos → Imposible) usando conectores PERO / ASÍ QUE cada 45–60 s para evitar caída al 1:11.
3. Marca 4–5 inserciones quirúrgicas (1.5–2.5 s) de mi Avatar 3D transparente (Pensar, Señalar, No puede ser, Reírse, Actitud pro, Músculo, Saltar de alegría) sin cringe.
4. 3 cortes verticales (20–30 s) extraíbles del gameplay + comentario fijado con votación para el próximo video.
```

### Prompt 2 — Guionista Formato 2 (Fails + Features con Arqueología Git)
```text
Actúa como guionista y director editorial de Walter Romero (Viper.io, motor 3D en navegador).
Quiero un guion de 5:30–6:30 min (~750–850 palabras habladas limpias) en formato "Arqueología Git + Fails reales" con humor autocrítico estilo JasperDev y 100 % honestidad técnica.
Material real verificado:
- Commits viejos y fails reales: [PEGAR HASHES / BUGS REALES]
- Feature final y datos exactos: [KB, DRAW CALLS, FPS, ARCHIVOS]
- Deuda técnica honesta (lo que aún falta): [PEGAR VERDAD]

Estructura obligatoria:
- 0:00–0:10: Choque visual versión vieja rota vs actual + confesión graciosa.
- 3 bloques con regla PERO / ASÍ QUE (ningún bloque técnico puro >20 s sin volver a un fail o prueba límite).
- 4 marcas de tarjetas ASS estilo Veritasium/Fireship y 4 reacciones breves del Avatar 3D.
- Cierre en 5 s tras el payoff con pregunta para comentarios.
```

### Prompt 3 — Guionista Formato 3 (Ciudades Reales con Catastros + Shooters)
```text
Actúa como guionista viral de YouTube para público amplio hispanohablante (NO solo programadores).
Voy a recrear [PUEBLO/CIUDAD REAL] usando datos reales de [CATASTRO INSPIRE / NYC OPEN DATA / OSM] dentro de Viper.io (zona icónica 1:1 de 200–450 m en Chrome) y convertirlo en un mapa shooter jugable.
Limitaciones honestas que DEBES respetar: [VOLÚMENES EXTERIORES OBB, CALLES REALES SIN INTERIORES, FPS REALES EN MI EQUIPO].

Escribe un guion de ~7 minutos:
1. 0:00–0:10: Gancho geográfico directo (de dónde bajé los planos + corte seco al tiroteo en Chrome).
2. Bloque 1 (Datos → 3D): El reto de meter planos catastrales en el navegador + 2 fails graciosos reales al importar.
3. Bloque 2 (Tour reconocible): 3 lugares icónicos exactos para disparar comentarios locales ("¡mi casa está ahí!").
4. Bloque 3 (Tiroteo caos): Escalada con armas/azoteas/motos reales de Viper.io.
5. CTA geográfico: "Comenta tu pueblo o ciudad; el más votado es el próximo mapa".
```

### Prompt 4 — Generador Serie Formato 4 (IG Reels / TikTok "12 Palabras" + Embudo DM)
```text
Actúa como estratega de video corto (Instagram Reels y TikTok) para Walter Romero / Viper.io.
Tema del episodio "CÓMO MEJORAR UN JUEGO CON 12 PALABRAS": [ILUMINACIÓN / ARMAS / SHADERS / CÁMARA / MUERTE / CIUDADES].
Cambio real Antes → Después disponible en video: [DESCRIBIR TOMA REAL].

Entrega:
1. Un prompt de EXACTAMENTE 12 palabras en español (cuéntalas 1 a 1 y confirma 12/12) basado en principios técnicos reales.
2. Guion cronometrado de 35–40 s (0–1.5 s choque visual, 1.5–7 s promesa anti-humo, 7–25 s 3 capas activándose en vivo, 25–32 s guiño navegador + validez en otros motores, 32–40 s CTA palabra clave).
3. Copy corto para Instagram (comentar palabra clave) y Copy para TikTok (DM directo + comentario).
4. Kit DM en 2 mensajes: Mensaje 1 entrega las 12 palabras + parámetros reales en Viper.io + equivalente real en Three.js, Godot 4 y Unity URP; Mensaje 2 pregunta en qué motor trabaja y abre puerta suave a testers de Viper.io.
```

### Prompt 5 — Mesa Editorial de Títulos, Miniaturas 100 % Reales y Gancho 0–10 s
```text
Actúa como Mesa Editorial de 3 revisores independientes para el canal Walter Romero (@Bry4NN · Viper.io = motor 3D en navegador, 100 % capturas reales en miniatura, cero IA, 1–3 palabras en miniatura, 1 sola idea por título, prohibido estilo patch notes).

Brief:
- Formato: [F1 Caos / F2 Arqueología Git / F3 Catastro-Ciudad / F4 12 Palabras]
- Evidencia REAL en el metraje: [QUÉ SE VE DE VERDAD]
- Títulos recientes publicados (no repetir ángulo): [LISTA]

Ejecuta 3 revisiones separadas: (1) Packaging/CTR estilo V09 + toque JasperDev, (2) Audiencia/Crecimiento fuera del nicho dev, (3) Promesa/Retención (evitar fuga al 1:11).
Entrega tabla final: Título principal (≤65 chars), Variante A/B con ángulo distinto, Miniatura A/B 100 % real y Gancho exacto 0:00–0:10 s.
```

### Prompt 6 — Briefing de Edición "Modo JasperDev RTX sin Cringe"
```text
Revisa este guion/transcripción de Walter Romero y conviértelo en plan de montaje de alta retención (AVD >2:30 min) respetando las reglas bloqueadas del estudio:
- Cortes por onda real (silenceremove), BGM energético a -24 dB, ZERO memes de relleno (solo remates completos de fails/ironía nivelados a -6 dB).
- Marca todo tramo explicativo >20 s sin conflicto visual y propone un re-gancho (dato ASS, split Antes/Después o giro PERO/ASÍ QUE).
- Marca 4–6 puntos exactos para insertar el Avatar 3D (recursos/emotes_y_poses/) durante 1.5–2.5 s en esquina inferior derecha solo como remate emocional.
- Indica el mejor momento de 2 s para dejar visible la barra de Chrome sin explicarla.

Guion/transcripción:
[PEGAR TEXTO AQUÍ]
```
