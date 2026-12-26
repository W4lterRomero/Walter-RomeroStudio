# Video 12 — Death Lab: 16 muertes en 0 KB (Guion completo ~4:45 min)

**Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\12_Death_Lab_16_Muertes_0KB\`

## 1. Ficha rápida

| Campo | Detalle real verificado |
|---|---|
| **Rama real** | `origin/main` (`src/client/dev/death-lab/variants/` + `DeathLabAudio.ts`) + mención honesta a `Walter-pantallamuerte` (`59101a5`) |
| **Duración objetivo** | ~5:00–5:20 leído → **~4:40–5:00 min finales** tras `silenceremove` |
| **Hilo causal** | Un "Game Over" gris mata la sesión → creamos Death Lab (16 variantes) → pero sin sonido se siente vacío y los MP3 pesan → 16 sintetizadores Web Audio en `0 KB` → cómo cambia el impulso de Reintentar → honestidad: 0 audios en `public/` y rama aparte |
| **Estado de honestidad** | **0 archivos MP3/WAV** en `public/`; las 5 plantillas 3D showcase y el editor simple viven en la rama `Walter-pantallamuerte` (aparte de `origin/main`) |
| **Título borrador A** | `Hice 16 formas distintas de morir… con 0 KB de audio` |
| **Título borrador B** | `La pantalla que decide si reintentas o cierras el juego` |

---

## 2. Guion completo palabra por palabra

### Gancho [0:00 – 0:20]
**[PANTALLA: Montaje seco de 4 muertes rápidas — `V03_ArenaUltrakill`, `V09_Horror`, `V11_MemeAbsurd`, `V15_RealityCorruption` — cada una con su propio sonido sintetizado al máximo contraste]**

Me acabo de morir dieciséis veces seguidas.
Y si prestas atención al sonido, cada muerte golpea completamente distinto.
El detalle más absurdo: todos esos efectos de sonido juntos pesan exactamente **cero kilobytes**. No hay ni un solo archivo MP3 en todo el proyecto.

### El segundo que decide si sigues jugando [0:20 – 1:05]
**[PANTALLA: Ejemplo simple de cartel genérico gris `"GAME OVER"` → corte a jugador quedándose quieto / cerrando pestaña vs botón `"Reintentar"`]**

La mayoría le mete semanas enteras a las armas, al mapa y a las físicas… **pero** cuando el jugador por fin pierde, le suelta un cuadro gris que dice *Game Over* y ya.

Y piénsalo por un segundo como jugador: ¿cuántas veces has cerrado un juego justo ahí?
No porque el mapa fuera malo, ni porque los controles fallaran… sino porque perder se sintió frío, mudo y sin gracia.
Ese instante de dos segundos después de morir es el punto más delicado de toda la partida: es donde tu cabeza decide si pulsar **Reintentar** con una sonrisa… o cerrar la pestaña y no volver nunca.
Cuando una derrota no tiene personalidad, se siente como un error del programa, no como parte de la experiencia.

### `[CLIP TIKTOK/SHORT #1 · ~28s]` Death Lab: 16 identidades sobre la misma caída [1:05 – 2:05]
**[PANTALLA: Recorrido ágil dentro de Death Lab en Chrome — barra visible `2s` — mostrando `V01_Tactical`, `V02_BattleRoyale`, `V03_ArenaUltrakill`, `V04_Cyberpunk`, `V05_CinematicStory`, `V06_DarkFantasy`, `V07_RetroArcade`, `V08_ComicBook`, `V09_Horror`, `V10_AnimeMecha`, `V11_MemeAbsurd`, `V12_Western`, `V13_SciFiSpace`, `V14_Esports`, `V15_RealityCorruption`, `V16_ViperSignature`]**

**Así que** armamos un laboratorio entero dedicado solo a ese segundo: **Death Lab**.
La idea no era diseñar un menú bonito para presumir, sino probar en vivo cómo cambia la misma muerte cuando le das dieciséis personalidades completamente distintas.

Tienes `Tactical` y `Battle Royale`, una pantalla frenética estilo `Arena Ultrakill`, `Cyberpunk`, `Cinematic Story`, `Dark Fantasy`, `Retro Arcade`, `Comic Book`, `Horror`, `Anime Mecha`, `Meme Absurd`, `Western`, `Sci-Fi Space`, `Esports`, `Reality Corruption` y la firma propia `Viper Signature`.
Es exactamente la misma caída y el mismo mapa… **pero** en cada variante cambia el ritmo del golpe, la paleta, el remate visual y la energía con la que quieres volver a entrar.
De repente un creador ya no tiene que tragarse la misma pantalla genérica para un mapa de terror y para un circuito arcade.

### `[CLIP TIKTOK/SHORT #2 · ~26s]` Cero MP3: 16 sintetizadores en código [2:05 – 3:05]
**[PANTALLA: Carpeta `public/` mostrando `0` archivos de audio → corte a `DeathLabAudio.ts` → probar 5 variantes seguidas (`V07_RetroArcade`, `V09_Horror`, `V11_MemeAbsurd`, `V12_Western`, `V15_RealityCorruption`) dejando el audio limpio de Web Audio al frente]**

**Pero** en cuanto tuvimos las dieciséis pantallas listas, apareció el muro clásico de la web: una pantalla de muerte muda no te mueve nada.
Y meter dieciséis paquetes de audio en MP3 o WAV dentro de Chrome implica peso extra, tiempos de carga lentos y archivos que administrar cada vez que alguien cambia un mapa o abre una sala nueva.

**Así que** no subimos ni un solo archivo de audio.
En `DeathLabAudio.ts` escribimos dieciséis sintetizadores distintos usando Web Audio API —más el sonido propio de cada clic— para que el propio navegador fabrique el golpe, el tono arcade, el susto seco o el fallo distorsionado **en vivo**, en el milisegundo exacto en que la pantalla aparece.
Cero descargas. Cero peticiones extra. Cero kilobytes de MP3.

### `[CLIP TIKTOK/SHORT #3 · ~25s]` Cómo cambia tu reacción al perder [3:05 – 3:52]
**[PANTALLA: Comparativa directa de la MISMA muerte tonta con 3 variantes seguidas: `V11_MemeAbsurd` (risa) → `V09_Horror` (tensión) → `V14_Esports` / `V03_ArenaUltrakill` (revancha inmediata)]**

**Pero** lo que más nos sorprendió no fue ahorrar peso; fue ver lo rápido que cambia tu reacción emocional cuando juntas imagen y síntesis.
La misma caída ridícula te da risa si te salta `Meme Absurd`, te deja tenso mirando el monitor si te cae `Horror`, y te enciende las ganas de revancha en un segundo si te golpea `Arena Ultrakill` o `Esports`.
No cambiaste ni una línea de la física del personaje, **pero** cambiaste por completo lo que siente quien está jugando.

Al final, la pantalla de muerte deja de ser el final de la partida y se convierte en el resorte que te lanza a la siguiente.

### La parte honesta: qué falta y dónde vive [3:52 – 4:32]
**[PANTALLA: Contraste visual rápido: carpeta pública sin archivos `.mp3`/`.wav` + vista de `git` mostrando rama aparte `Walter-pantallamuerte` (`59101a5`) con las 5 plantillas showcase: racing, parkour, shooter, party, horror]**

Ahora, la verdad completa sin maquillaje.
Primero: si hoy buscas archivos de música o efectos grabados en nuestra carpeta pública, literalmente no hay ninguno —seguimos en cero audios externos, así que todo lo que suena en Death Lab sale del sintetizador puro.
Eso es brutal para pesar cero kilobytes, **pero** también significa que todavía no tienes una biblioteca real de música o voces listas para arrastrar a un mapa.

Y segundo: las cinco plantillas 3D de demostración —racing, parkour, shooter, party y horror— junto con los paisajes alrededor y el editor simple para principiantes todavía viven en una rama aparte llamada `Walter-pantallamuerte`.
No todo está mezclado todavía en la rama principal; falta unirlo y pulirlo.

### Cierre [4:32 – 5:00]
**[PANTALLA: `V16_ViperSignature` en grande + botón Reintentar → fade seco 1.5s]**

**Así que** mientras otros siguen peleándose por un polígono extra, nosotros nos obsesionamos con ese segundo justo después de perder… porque ahí es donde un mapa te atrapa o te pierde.

Dime la tuya: si te matan en una partida con amigos, ¿cuál te hace pulsar **Reintentar** más rápido: **Horror**, **Cyberpunk** o **Meme Absurd**?

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)

| Variante | Composición real | Texto (1–3 palabras) |
|---|---|---|
| **A** | Cuadrícula real `2×2` con capturas nítidas de `V04_Cyberpunk`, `V09_Horror`, `V11_MemeAbsurd` y `V15_RealityCorruption` (`1280×720`) | `0 KB AUDIO` |
| **B** | Split real 50/50: izquierda `V01_Tactical` limpia / derecha `V16_ViperSignature` o `V03_ArenaUltrakill` intensa | `16 MUERTES` |

---

## 4. Plan de metraje

### Reutilizar de clips 3K existentes
- `C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\MaterialesParaVideosDeFondo\VIPER VIDEO\VIPER VIDEO\` (tomas cortas de fondo para el bloque psicológico del "Game Over" genérico).
- `C:\Users\Usuario\Desktop\YT-VIPER-IO\08_Recursos_Emotes_y_Poses\01_Clips_Transparentes_WebM\03_No_puede_ser.webm` (opcional breve en la muerte tonta comparada) y `05_Reirse.webm` (apoyo en `V11_MemeAbsurd`).
- `C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\grabaciones\shaders\shaders\` (cortes breves de estética si se ilustra un mundo con identidad visual).

### Vistazos nuevos necesarios en OBS (máx ~6 min total)
1. **Recorrido de las 16 variantes (2 min):** disparar `V01_Tactical` a `V16_ViperSignature` en Death Lab dentro de Chrome (dejar barra de Chrome visible 2–3 s) **con audio de escritorio limpio** para que suenen los 16 sintetizadores.
2. **Prueba comparativa de la misma caída (1 min):** misma muerte rápida en `V11_MemeAbsurd`, `V09_Horror` y `V14_Esports` / `V03_ArenaUltrakill`.
3. **Prueba visual `0 KB` (1 min):** mostrar `public/` sin archivos de audio (0 MP3/WAV) y plano breve de `DeathLabAudio.ts`.
4. **Rama `Walter-pantallamuerte` (1.5 min):** vistazo honesto a las 5 plantillas 3D showcase (`racing`, `parkour`, `shooter`, `party`, `horror`) y editor simple.

---

## 5. Descripción corta humana y comentario fijado

**Descripción:**
La pantalla de muerte suele ser un recuadro gris olvidado… pero es el segundo exacto que decide si reintentas o cierras el juego. Armamos 16 identidades distintas en Death Lab, con 16 sintetizadores en Web Audio y 0 KB de archivos MP3.

También cuento sin filtros lo que sigue vacío y qué vive todavía en rama aparte.

Si te eliminan en plena partida: ¿cuál te da más ganas de reintentar, **Horror**, **Cyberpunk** o **Meme Absurd**?

**Capítulos estimados:**
- `0:00` 16 muertes y 0 KB de audio
- `0:20` El segundo que decide la sesión
- `1:05` Recorrido por Death Lab (V01–V16)
- `2:05` 16 sintetizadores sin un solo MP3
- `3:05` La misma caída, 3 emociones distintas
- `3:52` Qué falta y qué sigue en rama aparte
- `4:32` Cierre y votación

**Comentario fijado (stealth — cero ventas):**
Por si te da curiosidad qué corre ahí en Chrome: es **Viper.io**, el motor de experiencias 3D que estamos programando desde cero (todavía no está abierto al público).

Aquí abrimos debate real: de las 16 variantes (`V01` a `V16`), ¿cuál dejarían **por defecto** si pudieran elegir solo una? 👇
