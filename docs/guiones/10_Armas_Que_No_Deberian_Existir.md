# Video 10 — Armas que no deberían existir (Guion completo ~4:50 min)

**Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\10_Armas_Que_No_Deberian_Existir\`

## 1. Ficha rápida

| Campo | Detalle real verificado |
|---|---|
| **Rama real** | `origin/main` (commits `a0de5a4`, `abc4f28`, `0a6b3f9`, `bec4824`; HEAD `092a197`) |
| **Duración objetivo** | ~5:15–5:35 leído → **~4:40–5:05 min finales** tras `silenceremove` |
| **Hilo causal** | Mira x16 de V09 sin *game feel* → desbloquear física + `MuzzleEditor` → rebotes `0–100` + área + rocket-jump → VFX y estela para leer el caos → verdad cómica de `"minimal secure"` |
| **Estado de honestidad** | Sin armas melee ni granadas nativas (simuladas con rebote/caída/área); `torreta.glb` pesa `33.31 MB`; seguridad `"minimal secure"` (la víctima decide su HP en local) |
| **Título borrador A** | `Una pistola base… pero con 100 rebotes y física rota` |
| **Título borrador B** | `Por qué 5 armas aburridas son mejores que 100 clonadas` |

---

## 2. Guion completo palabra por palabra

### Gancho [0:00 – 0:20]
**[PANTALLA: Disparo de pistola base contra una pared en Chrome → la bala rebota varias veces, detona un área gigante y una escopeta modificada lanza al personaje por los aires]**

Esto que acaba de pasar salió de una pistola normal.
Sin mods. Sin descargar un parche. Y dentro de una pestaña normal del navegador.
Le metí cien rebotes, un área de explosión ridícula y la física suficiente para que un disparo me mande volando hacia el techo.

### El problema que dejó el video anterior [0:20 – 0:55]
**[PANTALLA: Clip corto de V09 con mira `x16` y Rayos X → corte a disparo plano de pistola `15` daño sin efectos]**

Si viste el video anterior, recordarás la mira a dieciséis aumentos con Rayos X.
**Pero** justo grabando esa toma me quedé con una espina rara: cuando el disparo solo es una línea que le baja un número al otro, ni la mejor mira del mundo te hace sentir que disparaste algo de verdad.

**Así que** en vez de ponernos a clonar cincuenta armas casi iguales, agarramos las cinco armas base que ya tenemos —pistola, P90, rifle, escopeta y francotirador— y abrimos casi todas sus tripas para jugar con ellas.

### La boca del cañón y el resorte físico [0:55 – 1:40]
**[PANTALLA: Panel `AdvancedWeaponConfigPanel` + `MuzzleEditor` moviendo ejes X/Y/Z con `step="0.001"` + disparo de escopeta `70` dmg / retroceso `10` / resorte en Z]**

Al principio suena técnico, **pero** en vivo se nota al segundo.
El arma tiene retroceso configurable —manual, con regreso automático o híbrido— montado sobre un resorte físico que te mueve el cañón.
La escopeta, por ejemplo, pega setenta de daño, cae fuerte por gravedad y te patea con diez de retroceso; el francotirador sale a ciento cincuenta metros por segundo con casi cero caída.
Y si el tiro sale dos centímetros chueco respecto al modelo 3D, abres el editor de boca de cañón y lo clavas en ejes X, Y y Z con precisión de un milímetro.

**Pero** incluso con el disparo saliendo perfecto… una bala que muere en cuanto toca la pared se sigue quedando corta cuando lo que quieres es inventar desastres divertidos con amigos.

### `[CLIP TIKTOK/SHORT #1 · ~28s]` Rebotes, área y rocket-jump [1:40 – 2:35]
**[PANTALLA: Slider `maxBounces` subiendo a `100` → ráfaga rebotando en pasillo cerrado → panel `BlastControls` (`radius: 0.1–100 m`, `damage: 500`, `impacts: 1–20`) → salto con escopeta (`playerImpulseUp=15`, `Back=5`)]**

**Así que** soltamos el freno en dos sitios al mismo tiempo.
Primero: rebotes de cero a cien.
Si lo dejas en cero, la bala vive lo de siempre; si lo subes, empieza a rebotar por suelos, rampas y paredes como una trampa viviente en un pasillo cerrado.

Segundo: cada impacto puede abrir un área de daño de hasta cien metros de radio y quinientos puntos de vida, repartidos entre uno y veinte golpes distintos, con caída lineal y daño propio si te atreves.
**Pero** el momento en que todo se rompe para bien es cuando conectas el disparo con tu propio cuerpo: con impulso hacia arriba de quince y hacia atrás de cinco, una escopeta modificada te convierte en un cohete improvisado.

### `[CLIP TIKTOK/SHORT #2 · ~25s]` Ocho VFX para leer el caos en Chrome [2:35 – 3:25]
**[PANTALLA: Barra de Chrome visible `2s` → selector `ShotVfx` alternando `quarks`, `burst`, `plasma`, `solar`, `arcane`, `comet`, `pulse` → disparo con `BallisticRibbon` + humo → mira `x16` con respiración y balanceo]**

**Pero** cuando en la pantalla hay balas rebotando, explosiones y gente volando por los aires, aparece otro problema: si todo parece un chispazo blanco cualquiera, no entiendes ni de dónde te vino el tiro.

**Así que** integramos ocho perfiles de efectos declarativos apoyados en atlas libres de Three.Quarks y WebGPU VFX —desde ráfagas `burst` y `plasma` hasta `solar`, `arcane`, `comet` y `pulse`—, junto con una cinta de trayectoria y estela de humo para que leas la curva del disparo mientras viaja.
Y si activas la mira —que va de uno hasta dieciséis aumentos, con respiración, balanceo y cambio rápido a primera persona— todo eso sigue corriendo aquí mismo, dentro de Chrome.
Cuando alguien arma su mapa de francotiradores o de caos total, no tiene que esperar una compilación eterna para probar si una idea es divertida.

### `[CLIP TIKTOK/SHORT #3 · ~28s]` La verdad cómica: sin espadas y con seguridad ingenua [3:25 – 4:20]
**[PANTALLA: Zoom rápido a `CombatTracker.ts` con la línea `"victims still decide their own health locally"` + `torreta.glb` mostrando `33.31 MB` + prueba fallida improvisando una "granada" con rebote y caída]**

**Pero** antes de que alguien me acuse de vender humo, toca contar lo que todavía da risa o falta por arreglar.
Primero: no hay armas cuerpo a cuerpo ni granadas reales como objetos propios; si quieres un cuchillo o una granada hoy, los simulas a base de rebote, caída y daño por área.
Segundo: la torreta todavía pesa treinta y tres megas, una locura para la web.

**Y** tercero, mi favorito: la seguridad del combate hoy se llama literalmente *minimal secure*.
El servidor sí revisa el origen del disparo, el ritmo de fuego y una ventana de crédito de diez segundos… **pero** el propio archivo admite la verdad en un comentario: la víctima sigue decidiendo su propia vida en local.
Así que sí: técnicamente un amigo muy tramposo podría mirar una explosión de quinientos puntos de daño y decidir que hoy no se muere.

### Cierre [4:20 – 4:50]
**[PANTALLA: Montaje ágil de escopeta rocket-jump + bala `comet` rebotando en mapa abierto + avatar emote `05_Reirse` o `06_Actitud_pro` breve]**

**Así que** obviamente falta blindar esa parte cuando toque jugar en serio.
**Pero** mientras tanto, lo que ves es la prueba de que con cinco armas base, buena física y libertad para exagerar los números, ya puedes inventar partidas que ningún juego cerrado te dejaría tocar.

Dime una sola cosa: ¿qué probarías primero en un mapa con amigos? ¿La escopeta rocket-jump o la pistola de cien rebotes en un cuarto pequeño?

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)

| Variante | Composición real | Texto (1–3 palabras) |
|---|---|---|
| **A** | Captura real en primer plano de la pistola/escopeta disparando `comet`/`solar` con múltiples estelas rebotando en un pasillo cerrado (`1280×720`) | `100 REBOTES` |
| **B** | Captura real del personaje en pleno aire por el `playerImpulseUp=15` con una explosión de área debajo y el deslizador de `500` daño visible en esquina | `FÍSICA ROTA` |

---

## 4. Plan de metraje

### Reutilizar de clips 3K existentes
- `C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\grabaciones\shaders\shaders\Grabación de pantalla 2026-12-21 a las 9.41.09 p. m..mov` (toma de mira `x16` + Rayos X para el puente con V09).
- `C:\Users\Usuario\Desktop\YT-VIPER-IO\08_Recursos_Emotes_y_Poses\01_Clips_Transparentes_WebM\05_Reirse.webm` y `06_Actitud_pro.webm` (remate del momento `"minimal secure"` y cierre).
- `C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\MaterialesParaVideosDeFondo\VIPER VIDEO\VIPER VIDEO\` (tomas abiertas rápidas de respaldo para transiciones).

### Vistazos nuevos necesarios en OBS (máx ~6 min total)
1. **Pistola loca (1 min):** 1 disparo base vs disparo con `maxBounces = 100` en un cuarto cerrado de cubos.
2. **`MuzzleEditor` + retroceso (1 min):** mover ejes X/Y/Z (`0.001`) y disparar escopeta/sniper viendo el resorte en Z.
3. **Área + Rocket-jump (1.5 min):** panel `BlastControls` (`radius` grande, `damage = 500`, `impacts > 1`) y 3 saltos seguidos con `playerImpulseUp=15` + `Back=5`.
4. **8 VFX + estela + Chrome visible (1.5 min):** alternar `quarks`, `burst`, `plasma`, `solar`, `arcane`, `comet`, `pulse` disparando en cielo oscuro (dejar barra de Chrome visible 2–3 s) + cambio a mira `x16`.
5. **Toma honesta (1 min):** abrir rápido `CombatTracker.ts` (resaltar `"victims still decide their own health locally"`), carpeta con peso de `torreta.glb` (`33.31 MB`) y prueba improvisada de "granada" con rebote + caída.

---

## 5. Descripción corta humana y comentario fijado

**Descripción:**
Las cinco armas base ya estaban hechas, pero no se sentían lo bastante locas. Así que abrimos su física: hasta 100 rebotes, daño por área, rocket-jump, 8 estilos de VFX y una mira de hasta 16 aumentos corriendo dentro de Chrome.

También muestro sin adornos lo que todavía falta —incluida una línea muy graciosa en la seguridad del daño—.

¿Qué pruebas primero con amigos: **escopeta rocket-jump** o **pistola de 100 rebotes**?

**Capítulos estimados:**
- `0:00` La pistola que no debería existir
- `0:20` De la mira x16 al game feel real
- `0:55` Resorte y boca de cañón al milímetro
- `1:40` 100 rebotes, área y rocket-jump
- `2:35` 8 efectos para leer el caos en Chrome
- `3:25` La verdad cómica de la seguridad
- `4:20` Cierre y debate

**Comentario fijado (stealth — cero ventas):**
Por si preguntas qué corre ahí en el navegador: se llama **Viper.io**, el motor de experiencias 3D que estamos armando desde cero (todavía en desarrollo).

Abrimos votación seria: para una partida entre amigos, ¿prohíben la **pistola de 100 rebotes** o la **escopeta con rocket-jump**? 👇
