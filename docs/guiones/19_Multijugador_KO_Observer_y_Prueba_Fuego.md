# Video 19 — Multijugador, Victoria por KO, Observer y la Prueba de Fuego (Guion Completo)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\19_Multijugador_KO_Observer_y_Prueba_Fuego\`
- **Ramas reales:**
  - Victoria por KO (`MatchTracker.ts`) + **VIPER Observer PiP**: **`exp/camera-observer`** (`fac1b46` y `c0f9a90`, +273 / -30)
  - **8 emotes épicos cinematográficos** (22 totales): **`exp/neon-emotes`** (`f07910c`, +234 / -30)
  - **Joya social enterrada** (`SocialPanel.ts`, amigos/presencia/invitaciones): **`origin/feat/estadísticas`** (`fb698b6`, **-381 commits atrás**)
  - Límite de seguridad (`CombatTracker.ts`): **`origin/main`**
- **Duración estimada:** ~5:15–5:35 leído → **~4:45–5:05 min finales** tras `silenceremove`
- **Estado de honestidad:** **100% honesto.** Clímax de temporada. Confiesa sin filtros que el sistema social está enterrado en una rama **381 commits atrás** y que `CombatTracker.ts` todavía es *"minimal secure"* (*"victims still decide their own health locally"*).
- **Títulos borrador (1 sola idea fuerte):**
  - **A:** `Por fin metí personas reales a mi motor… y esto fue lo que se rompió`
  - **B:** `De probar solo a partidas reales en Chrome (con cámara PiP incluida)`

---

## 2. Guion completo palabra por palabra (~731 palabras de locución limpia)

### [0:00 – 0:20] GANCHO — La prueba que todos retrasan
**[PANTALLA: Dos ventanas de Chrome corriendo Viper.io lado a lado + una caída al vacío que NO suma punto + corte rápido a emote *Sin mirar atrás*]**

Construir un motor 3D tú solo se siente increíble… hasta el día que dejas de probar solo y metes a personas de verdad en la misma sala del navegador.

En el primer minuto aparecen preguntas que nunca te haces jugando contra una pared:
¿Quién gana si me tiro al vacío? ¿Cómo grabas la pelea sin robarle la cámara al jugador? ¿Y qué pasa cuando alguien hace trampa con su propia vida?

Hoy tocó la prueba de fuego.

---

### [0:20 – 1:18] Reglas de verdad: Victoria por KO (`MatchTracker`) `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: Barra de Chrome visible 2s + partida `first-to` corriendo en `exp/camera-observer` con `koTarget` `1–20` y reloj + prueba de suicidio/caída sin atacante siendo ignorada por el marcador]**

Lo primero que falla cuando entra gente real es el marcador.
Si tú decides en tu propia pantalla que ganaste, no es una partida — es una discusión.

**[INICIO CLIP TIKTOK/SHORT #1 · ~25s]**
Así que en la rama **`exp/camera-observer`** armamos **`MatchTracker`**: victoria por KO con autoridad de servidor.
Configuras modo *el primero en llegar* entre **uno y veinte KOs**, y un reloj opcional hasta **mil ochocientos segundos**.
Pero lo más sano está en lo que **ignora**: si te suicidas o te caes del mapa sin que nadie te haya pegado… no regala puntos gratis.
Solo cuentan bajas verificadas por **`CombatTracker`**, y si hay empate, el servidor resuelve.
**[FIN CLIP TIKTOK/SHORT #1]**

Con eso, al menos el final de una partida ya no depende de quién gritó primero en Discord. Si llegas a diez bajas verificadas, ganaste tú y punto; si alguien intenta farmear puntos tirándose por el barranco cinco veces seguidas, el servidor lo deja en cero.

---

### [1:18 – 2:10] Grabar sin estorbar: VIPER Observer PiP `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: Ventana principal con jugador jugando normal + recuadro PiP de `window.viperObserver` moviéndose en ángulo cinematográfico y disparando captura PNG limpia]**

Pero apenas tuvimos partidas reales, salió el segundo problema: yo quería ver y grabar qué pasaba sin arruinarle el control al que estaba jugando.

**[INICIO CLIP TIKTOK/SHORT #2 · ~25s]**
De ahí nació **VIPER Observer**.
Es una cámara independiente en **picture-in-picture** que recibe tomas por código (`window.viperObserver.request`) y saca **capturas PNG directas**… sin mover un milímetro la cámara del jugador.
Solo se habilita en modo editor o con rol espectador, para que nadie la use como radar ilegal en mitad de la pelea.
**[FIN CLIP TIKTOK/SHORT #2]**

Por primera vez pude dirigir tomas de una pelea real en vivo, mientras el otro seguía apuntando como si nada. Y cuando pasa una jugada loca, no tienes que editar un pantallazo raro con interfaz atravesada: disparas captura PNG limpia al instante desde esa misma cámara externa.

---

### [2:10 – 3:02] Presumir también es parte del juego: los 8 emotes épicos
**[PANTALLA: Montaje ágil de los 8 emotes nuevos de `exp/neon-emotes` (`f07910c`): *Golpe diagonal, Dominio absoluto, Péndulo frenético, Esquiva imposible, No puede ser, Sin mirar atrás, Actitud pro, Aterrizaje épico*]**

Ahora, cuando entran personas reales y alguien esquiva un tiro por milímetros o gana el último KO, nadie quiere cerrar la pestaña en silencio. Quiere presumir.

Por eso en **`exp/neon-emotes`** saltamos de catorce emotes base a **veintidós**, metiendo **ocho emotes épicos** con su propia cámara cinematográfica: *Golpe diagonal*, *Dominio absoluto*, *Péndulo frenético*, *Esquiva imposible*, *No puede ser*, *Sin mirar atrás*, *Actitud pro* y *Aterrizaje épico*.

Sí, el mismo botón que antes hacía saludar al personaje ahora te mete un plano de anime en medio del mapa.

---

### [3:02 – 4:10] Las dos verdades incómodas (social enterrado y seguridad real) `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: `git log` / `SocialPanel.ts` en `origin/feat/estadísticas` (`-381 commits`) → luego línea exacta en `CombatTracker.ts`: `"victims still decide their own health locally"`]**

**[INICIO CLIP TIKTOK/SHORT #3 · ~25s]**
Y como esto es la prueba de fuego, toca sacar los trapos sucios sin filtro.

Primero: ¿existe lista de amigos, presencia e invitaciones a partida? **Sí.** Hay servicios completos de amistad, estado en línea e invitaciones, metidos dentro de un **`SocialPanel`** de ochocientas cuarenta y cuatro líneas.
El problema honesto es que todo eso vive enterrado en **`origin/feat/estadísticas`**, una rama que se quedó **trescientos ochenta y un commits atrás** de `main`. Antes de abrirlo al público toca hacer el trabajo aburrido de rescatarla y actualizarla.

Y segundo, más importante: **`CombatTracker`** todavía es seguridad mínima. El propio código lo dice literal: *"las víctimas siguen decidiendo su propia vida en local"*.
El servidor valida origen, ritmo y ventana de crédito de diez segundos… pero todavía no calcula hitboxes ni vida autoritativa. Si alguien sabe tocar el navegador, ahí todavía hay una puerta que debemos cerrar antes de tomarnos un torneo en serio.
**[FIN CLIP TIKTOK/SHORT #3]**

Ahí te das cuenta de la diferencia entre hacer una demo bonita para grabar un clip y preparar un lugar donde de verdad puedes soltar desconocidos sin miedo a que te rompan todo.

---

### [4:10 – 4:58] CIERRE — Fin de temporada
**[PANTALLA: Plano final con personajes celebrando en el mapa en Chrome, cámara Observer alejándose despacio y fade final 1.5s]**

Con todo y esos pendientes —las ramas separadas, los amigos esperando rebase y la vida todavía pendiente de cerrar en servidor— haber llegado hasta aquí cambia por completo lo que es este proyecto.

Ya no es un experimento solitario con cubos grises.
Es un espacio en el navegador donde gente real ya puede **entrar, pelear con reglas, mirar desde otra cámara y reírse con un emote absurdo** al terminar.

Con esto cerramos esta temporada.
Dime en los comentarios qué priorizarías primero para la siguiente: **rescatar el sistema de amigos e invitaciones**, **blindar por completo el combate en servidor**, o **fusionar todas las ramas en un solo mapa gigante**. Nos vemos en el próximo.

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)
- **Miniatura A:** Captura real del jugador jugando a la izquierda + recuadro **VIPER Observer PiP** en esquina mostrando una baja/emote épico *Sin mirar atrás* en el mismo instante. Texto: **`PRUEBA REAL`** (blanco/cian).
- **Miniatura B:** Dos avatares en partida real con marcador KO de servidor visible y barra de Chrome arriba. Texto: **`SIN TRUCOS`** (rojo/blanco, cero datos falsos).

---

## 4. Plan de metraje
### Reutilizar de clips 3K existentes
- `08_Recursos_Emotes_y_Poses` (referencias breves solo si hace falta comparar emotes base) + clips 3K del 15 dic para respiros rápidos.

### Vistazos nuevos necesarios (máx 7–8 min de OBS)
1. **En `exp/camera-observer` — `MatchTracker` (2 min):** dos pestañas/jugadores en partida `first-to` (ej. `koTarget: 3`), mostrar una caída al vacío que **NO** suma punto y luego una baja verificada que sí suma + barra de Chrome visible 2s.
2. **En `exp/camera-observer` — VIPER Observer PiP (2 min):** vista jugador + recuadro PiP moviéndose y capturando un PNG real sin afectar al jugador.
3. **En `exp/neon-emotes` — 8 emotes épicos (2 min):** grabar 4–5 segundos de cada uno (*Golpe diagonal* a *Aterrizaje épico*) para montaje ágil.
4. **Contraste honesto (1 min):** scroll breve a `SocialPanel.ts` (`origin/feat/estadísticas`, mostrando `-381` en consola) y la línea literal de `CombatTracker.ts` sobre vida local.

---

## 5. Descripción corta y Comentario fijado

### Descripción corta (humana)
De probar solo a meter gente real en la misma sala del navegador: victoria por KO verificada por servidor, cámara espectadora VIPER Observer en PiP, 8 emotes épicos nuevos y las dos verdades que todavía nos faltan por arreglar.

Para la próxima temporada: ¿rescatamos el sistema de amigos, blindamos el combate en servidor o fusionamos todo en un solo mapa gigante? 👇

**Capítulos estimados:**
- `0:00` El día que metes personas reales
- `0:20` Victoria por KO (`MatchTracker`) sin suicidios gratis
- `1:18` Cámara espectadora VIPER Observer (PiP + PNG)
- `2:10` 8 emotes épicos con cámara cinematográfica
- `3:02` Social enterrado (-381 commits) y límite real de `CombatTracker`
- `4:10` Cierre de temporada

### Comentario fijado (stealth)
Gracias por acompañar toda esta temporada de experimentos en Chrome. Todo esto corre dentro de **Viper.io**, el motor 3D de navegador que estoy construyendo desde cero (todavía en desarrollo, no público).

Si eres de los que quieren entrar cuando abramos pruebas con gente real, deja tu voto: **1 (amigos e invitaciones)**, **2 (combate blindado en servidor)** o **3 (mapa gigante unificado)** 👀
