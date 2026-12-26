# Video 15 — Una IA Controla Mi Editor 3D (22 Herramientas WebMCP)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\15_IA_Controla_Viper_Motion_WebMCP\`
- **Ramas reales:**
  - `origin/main` (`092a197`): **`StudioWebMCP.ts`** con **22 herramientas WebMCP** + **4 modos de permiso**.
  - Ramas de laboratorio **no mergeadas aún a `origin/main`**: `exp/luna-extrude` (`c37369b`, SVG → 3D tope 60,000 triángulos), `exp/claude-interactive` (`ed11127`, Motion HUD en vivo) y `exp/luna-toolkit` (`c0d4407`, CLI `motion.mjs`).
- **Duración estimada:** **~5:05 leído** → **~4:40–4:55 min finales** tras `silenceremove`
- **Estado de honestidad:** Separación explícita en el propio guion entre lo que **ya vive en `origin/main`** (22 herramientas WebMCP y 4 permisos) y lo que **todavía está en ramas experimentales** (`luna-extrude`, `claude-interactive`, `luna-toolkit`).
- **Título borrador A (1 sola idea):** `Dejé que una IA manejara mi editor 3D… sin dejarla borrar nada`
- **Título borrador B (1 sola idea):** `Un MP4 pesa cientos de megas. Esta animación en IA pesa kilobytes.`

---

## 2. Guion completo (para grabar en voz — celular `.m4a`, sin música, ~15 cm)

### [0:00 – 0:20] GANCHO — Sin tocar el ratón
**[PANTALLA: Manos fuera / cursor quieto mientras en Viper Motion Studio se añade un título, cambia una capa, aplica un efecto y le da Play solo. Rótulo discreto: `22 herramientas WebMCP`. Barra de Chrome visible 2s.]**

Nadie está tocando el ratón.
Una inteligencia artificial dentro del propio navegador acaba de abrir mi editor de motion graphics, crear un título, acomodar una forma, aplicarle un efecto, mover la línea de tiempo… y darle Play.

Sin hackear botones. Y sin romper el proyecto entero.

---

### [0:20 – 1:18] PERO darle control a una IA suele acabar en desastre… ASÍ QUE usamos el mismo contrato
**[PANTALLA: Vista rápida de `StudioWebMCP.ts` / `StudioAgentPanel.ts` con nombres reales legibles: `viper_add_text`, `viper_apply_effect`, `viper_seek`, `viper_validate`, `viper_undo`, `viper_redo`, `viper_export`.]**

**Pero** casi siempre que ves demos de "una IA controlando una app", hacen trampa: o le dan acceso sucio para clickear a ciegas, o le piden que escupa código gigante que a la segunda prueba te cuelga la pestaña.

**Así que** en Viper Motion Studio hicimos lo contrario.
A través de `StudioWebMCP.ts` — que ya vive en la rama principal — expusimos **veintidós herramientas reales** por WebMCP.
Son exactamente el mismo contrato validado que uso yo como humano.

Puede leer el contexto y la composición, listar efectos, añadir texto o formas, editar capas, meter animaciones, mover el cursor de tiempo, deshacer, rehacer, validar que nada esté roto… y exportar.
Si algo no cumple las reglas del editor, simplemente se rechaza.

---

### [1:18 – 2:10] PERO igual da miedo que te borre todo `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: Selector de los 4 modos de permiso en `StudioAgentPanel.ts`: `off`, `consulta`, `edicion`, `confirmacion`. Demo de una acción de borrado pidiendo confirmación explícita en modo `edicion`.]**

> **[INICIO CLIP TIKTOK/SHORT #1]**
**Pero** seamos honestos: por muy validado que esté, dejarle a una IA el botón de borrar tu trabajo da un poco de vértigo.

**Así que** le metimos **cuatro modos de permiso** directos en el panel. En modo apagado ni siquiera se conecta. En modo consulta solo puede mirar la escena y revisar si hay errores. En modo edición ya puede crear y modificar capas, pero cualquier borrado te pide permiso antes. Y en modo confirmación, literalmente cada cambio espera tu clic de aprobación.

La IA trabaja rápido, sí… pero el mando nunca sale de tus manos.
> **[FIN CLIP TIKTOK/SHORT #1]**

Incluso puedes dejarla armando un primer borrador de una pantalla de intro mientras tú vas por agua, volver, apretar deshacer si algo no te gustó y retocarlo a mano al instante.

---

### [2:10 – 3:08] ASÍ QUE el secreto real no es la IA: es el peso `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: Contraste visual bruto estilo V06. Izquierda: composición de Viper Motion en JSON (`pocos KB`, texto nítido). Derecha: archivo de video `.mp4` renderizado (`cientos de MB`, icono pesado). Corte rápido a la misma pantalla animándose en vivo dentro de Viper.]**

> **[INICIO CLIP TIKTOK/SHORT #2]**
Y aquí viene la parte que más me voló la cabeza cuando lo junté todo.
En un flujo normal, haces una pantalla de título o un HUD, lo exportas a MP4… y te queda un archivo muerto de **cientos de megas**.
Si quieres cambiar una palabra o hacer que reaccione al juego, tienes que volver a renderizar todo.

Aquí una composición completa es un **JSON de pocos kilobytes**.
Por eso una IA puede leerla entera en un instante, editar una capa, validarla y dejarla viva en pantalla… sin esperar diez minutos de render.
> **[FIN CLIP TIKTOK/SHORT #2]**

En la web, la diferencia entre mover kilobytes de estructura y mover cientos de megas de video es la diferencia entre crear en vivo o estar mirando una barra de carga. Y como en Viper.io cada pantalla vive dentro del mismo motor, no estás pegando un clip encima de la partida: es código vivo reaccionando contigo.

---

### [3:08 – 4:18] PERO ojo: qué está en producción y qué sigue en laboratorio `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: Etiqueta clara `origin/main` sobre `StudioWebMCP.ts` → cambio de etiqueta `RAMAS EXPERIMENTALES` mostrando 3 cortes: (1) logo/SVG extruido a 3D en `exp/luna-extrude` con rótulo `tope 60,000 triángulos`, (2) HUD reaccionando a vida/daño en `exp/claude-interactive`, (3) terminal ejecutando `motion.mjs` en `exp/luna-toolkit`.]**

**Pero** para no vender humo: vamos a separar qué está ya en la rama principal y qué todavía vive en mi laboratorio.
En `origin/main` están las **veintidós herramientas WebMCP** con sus cuatro modos de permiso. Punto. Ni más ni menos.

Y aparte, en tres ramas experimentales que todavía no he mezclado a la principal, estoy probando tres juguetes que me vuelan la cabeza:

> **[INICIO CLIP TIKTOK/SHORT #3]**
Uno: en `exp/luna-extrude`, puedes tirar un **SVG plano y extruirlo a sólido 3D**.
Y para que la pestaña no se suicide si alguien mete un vector ridículo, tiene un tope automático de **sesenta mil triángulos**.

Dos: en `exp/claude-interactive`, el **Motion HUD se conecta en vivo** a señales reales del mapa: vida, daño recibido, salud crítica y cuenta regresiva.

Y tres: en `exp/luna-toolkit`, un script de terminal — `motion.mjs` — con seis recetas listas, como cuentas regresivas, hélice espacial o títulos revelados, para que creadores o agentes generen escenas enteras desde línea de comandos.
> **[FIN CLIP TIKTOK/SHORT #3]**

Imagina juntar todo eso en una misma partida: un logo SVG tuyo convertido en pieza 3D, un marcador que vibra cuando te queda poca vida y una IA ajustando el tiempo de la intro en directo.

---

### [4:18 – 4:58] CIERRE — Quitar lo tedioso para jugar y crear
**[PANTALLA: Barra de Chrome visible 2s con composición en vivo en Viper Motion Studio → corte rápido a una partida 3D con interfaz estilizada → cierre limpio.]**

Ah, y como detalle gracioso: ese tope de sesenta mil triángulos nació porque, obvio, si le das vía libre a una IA creativa con SVGs complejos, te arma un monstruo que derrite el portátil en cinco segundos.

**Así que** al final el objetivo nunca fue que una IA haga el proyecto por mí.
Es quitarme la parte repetitiva — colocar capas, alinear tiempos, validar errores — para que yo y cualquiera que entre a Viper podamos dedicarnos a inventar cosas raras, jugar y divertirnos.

Si mañana tuvieras esas veintidós herramientas abiertas, ¿qué pantalla o minijuego le pedirías a la IA que te arme primero? Te leo abajo.

---

## 3. Miniaturas (100% capturas reales, 1–3 palabras, cero IA)
- **Miniatura A:** Captura real de Viper Motion Studio con una capa recién creada/animada y el panel de permisos (`consulta / edicion / confirmacion`) visible. Texto grande: **`IA AL MANDO`** (subtítulo mini opcional: `22 TOOLS`)
- **Miniatura B:** Split bruto real estilo V06. Izquierda: bloque JSON limpio en fondo oscuro (`KB`). Derecha: escena 3D/HUD vivo con SVG extruido (`3D VIVO`). Texto grande: **`NO ES MP4`**

---

## 4. Plan de metraje
### Reutilizar de clips existentes (`YT-VIPER-IO`)
- `06_Mundos_3D_en_200_Bytes\06_video_v3_pro.mp4`: 3–4 s del ritmo de contraste de tamaño (`bytes/KB` vs archivos gigantes).
- `05_Juegos_IA_Vacios\05_video.mp4`: 2–3 s rápidos al decir "demos de IA que rompen o escupen código roto".
- `08_Recursos_Emotes_y_Poses\01_Clips_Transparentes_WebM\01_Pensar.webm` y `04_Saludo.webm`: 1.5 s para puntuación visual ligera.

### Vistazos nuevos en OBS (máx. 6–8 min totales)
1. **(90 s)** Demo en vivo de `origin/main` (**barra de Chrome visible 3 s**): agente invocando `viper_add_text`, `viper_apply_effect`, `viper_seek` y `viper_play` sobre Viper Motion Studio.
2. **(45 s)** Mostrar `StudioAgentPanel.ts` cambiando entre `off`, `consulta`, `edicion` y `confirmacion`, incluyendo un prompt de borrado frenado por permiso.
3. **(45 s)** Vista rápida de `JSON` real de una composición `pantallas_motion` (al lado del peso real de un `.mp4` cualquiera de `YT-VIPER-IO`, ej. `09_video.mp4` o `04_video.mp4`, en Explorador de Windows).
4. **(90 s)** Ramas de laboratorio (**con rótulo visible `EXPERIMENTAL`**):
   - `exp/luna-extrude`: SVG plano convirtiéndose en sólido 3D + prueba/aviso del tope de 60k triángulos.
   - `exp/claude-interactive`: HUD cambiando al bajar la vida / disparar señal del mapa.
   - `exp/luna-toolkit`: ejecución rápida en terminal de `node scripts/motion/motion.mjs` creando una de las 6 recetas.

---

## 5. Descripción corta y comentario fijado

**Descripción (humana, 2–3 líneas + pregunta + capítulos):**
Conecté 22 herramientas WebMCP en mi editor de motion graphics en el navegador para que una IA lo maneje por el mismo contrato validado que un humano, con 4 modos de permiso para que no borre nada sin avisar. También te muestro qué ya está en `main` y qué sigue en ramas de laboratorio (SVG → 3D, HUD reactivo y CLI).

Si tuvieras esas 22 herramientas abiertas hoy, ¿qué pantalla o efecto le pedirías primero? 👇

**Capítulos estimados:**
- `0:00` La IA usando el editor sin tocar el ratón
- `0:20` 22 herramientas WebMCP (mismo contrato humano)
- `1:18` Los 4 modos de permiso
- `2:10` JSON de kilobytes vs MP4 de cientos de megas
- `3:08` Qué está en main vs laboratorio (SVG 3D, HUD, CLI)
- `4:18` Quitar lo tedioso para crear y jugar

**Comentario fijado (stealth):**
Para los que preguntan qué corre ahí en Chrome: es **Viper.io**, el motor de experiencias 3D que estoy programando desde cero (todavía privado/en desarrollo).

Las 22 herramientas WebMCP ya están en la rama principal; el SVG a 3D (tope 60k triángulos), el HUD reactivo y `motion.mjs` siguen en ramas de prueba. ¿Cuál querrías ver en vivo primero? 👀
