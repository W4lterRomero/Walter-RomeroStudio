# Video 16 — Consumibles, Drops y el Único Ítem Roto (Guion Completo)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\16_Consumibles_Drops_y_El_Unico_Item_Roto\`
- **Rama real:** `origin/main` (`092a197`, ya integra `origin/StartPanel` `0d7d0bd` y `9b43dba`)
- **Duración estimada:** ~5:05–5:25 leído → **~4:40–5:00 min finales** tras `silenceremove`
- **Estado de honestidad:** **100% honesto.** No existen pociones RPG, comida, botiquines, escudos bebibles, buffs ni munición/economía como clases nativas en `src/client/items/`. El único consumible real dedicado es `JetpackItem.ts` (`consumableUse: 30`, combustible compartido en `Fuel.ts`). Todo el caos sale de combinar ese límite con `ItemDropManager` / `DroppedItem` (que preservan UID y propiedades completas al soltar un arma), `FarmingZoneItem` y `FuegoItem`.
- **Títulos borrador (1 sola idea fuerte):**
  - **A:** `Solo programé 1 consumible… y ya rompió el mapa entero`
  - **B:** `Por qué tirar un arma rota al suelo en mi motor es un peligro`

---

## 2. Guion completo palabra por palabra (~747 palabras de locución limpia)

### [0:00 – 0:20] GANCHO — La mentira de las pociones
**[PANTALLA: Abrir hotbar vacía + carpeta `src/client/items/` en editor 1.5s + corte seco a sniper disparando pintura líquida y rebotes explotando]**

Fui a armar un mapa de supervivencia en el navegador y lo primero que busqué fue una poción de vida. O un botiquín. O aunque sea una manzana.

No hay nada.
Ni pociones, ni comida, ni escudos, ni munición.
Si abres la carpeta de ítems de mi motor, literalmente existe **un solo consumible real**.
Y aun así, ese único ítem —junto con un detalle rarísimo al soltar armas al suelo— ya alcanza para romper una partida completa.

---

### [0:20 – 1:15] La verdad incómoda: el único sobreviviente
**[PANTALLA: Barra de Chrome visible 2s + `InventoryManager.ts` mostrando barra de porcentaje + personaje usando jetpack en mapa de prueba con `consumableUse: 30`]**

Me pasa todo el tiempo cuando reviso proyectos propios: juras que ya tienes medio RPG armado en la cabeza, hasta que miras el código.
En el inventario sí está toda la base: teclas del uno al nueve, rueda del ratón, arrastrar y soltar, control para que no se dupliquen IDs y una barrita de porcentaje para los objetos consumibles.

Pero cuando filtras qué clase usa de verdad esa barrita… solo aparece una: **`JetpackItem`**.
Treinta usos. Empuje hacia arriba, límite en el aire y partículas. Nada más.
Encima, el combustible ni siquiera vive solo en el ítem: lo comparte con **`Fuel.ts`**. Si otro jugador o tú queman la reserva, se siente al instante.

Y ahí pensé: listo, sin pociones ni granadas nativas ni espadas, ¿cómo haces que un mapa se sienta vivo y caótico cuando la gente entra a jugar?

---

### [1:15 – 2:20] EL GIRO — Lo que pasa cuando la sueltas `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: Panel `AdvancedWeaponConfigPanel.ts` → configurar sniper con rebote `10`, área `blast` `500` y pintura líquida permanente → soltar al suelo → otro jugador la recoge y la dispara]**

**[INICIO CLIP TIKTOK/SHORT #1 · ~25s]**
Pero entonces probé soltar un arma al suelo… y me acordé de lo peligroso que quedó este sistema.

Normalmente, en muchos juegos, cuando tiras un arma y otro la levanta, vuelve a su versión de fábrica.
Aquí no.
Cuando soltamos un arma con **`ItemDropManager`** y **`DroppedItem`**, el motor guarda su **UID** y **todas sus propiedades modificadas**.
Así que si yo agarro un francotirador, le meto diez rebotes, explosión en área de daño quinientos y chorro de pintura líquida que no se borra nunca… y la tiro en medio del mapa… el primero que la recoge hereda exactamente ese monstruo roto.
**[FIN CLIP TIKTOK/SHORT #1]**

Y ahí me di cuenta de un desliz bien gracioso: yo había configurado el sniper para hacer pruebas de laboratorio, lo solté distraído para probar el jetpack… y cuando otro jugador lo agarró, empezó a rebotar balas por toda la pista como si hubiera encontrado un cheat oficial del mapa.
Nadie programó un menú de armas legendarias. Salió solo porque el drop no borra los datos del arma.

---

### [2:20 – 3:18] Cómo un solo ítem + una fábrica de caos rompen el mapa `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: `FarmingZoneItem` escupiendo ítems periódicamente sobre plataforma + `FuegoItem` brillando como coleccionable + jugadores corriendo con jetpack disputando el loot]**

Así que, ya que no tengo botiquines, decidí no fingir que los tengo y jugar con lo que sí rompe la partida.

**[INICIO CLIP TIKTOK/SHORT #2 · ~25s]**
Puse una **`FarmingZoneItem`**, que básicamente es una zona lógica que escupe ítems cada cierto tiempo en el mapa.
En lugar de llenar el suelo de cosas iguales, ahí solté la versión modificada del arma que ya no pierde sus propiedades.
Y del otro lado metí **`FuegoItem`**, que es un coleccionable con grupo y textura propia, justo donde solo llegas quemando tus treinta usos de **`JetpackItem`**.

¿Resultado? En menos de quince segundos tienes a la gente decidiendo entre gastar su único combustible para ir por el fuego… o tirarse al vacío a robar el arma que alguien dejó caer con diez rebotes y pintura líquida.
**[FIN CLIP TIKTOK/SHORT #2]**

Sin una sola poción. Sin una tienda. Sin moneda virtual.
Solo escasez de un jetpack compartido y un arma que conserva todo su desastre cuando cambia de manos.

---

### [3:18 – 4:10] El límite honesto (y el fallo que te delata) `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: Contraste rápido: `DamageLogic` / `LogicSystem` vs lista vacía de pociones + explosión con `selfDamage` matando al propio jugador que soltó el arma]**

**[INICIO CLIP TIKTOK/SHORT #3 · ~25s]**
Ahora, la parte sin humo: si entras esperando armar un RPG clásico de pociones, comida y crafteo con un clic, hoy no existe.
No hay armas cuerpo a cuerpo nativas ni granadas separadas — las explosiones que ves las simulamos mezclando rebote, caída y daño en área.
Y si quieres un bloque que cure o te quite vida al tocarlo, lo armas con lógica visual del mapa, no buscando una pócima en el menú.

Además, si a esa arma rota le dejas activado el daño propio… la misma persona que la inventó se vuela sola en el primer rebote. Me pasó dos veces grabando esto.
**[FIN CLIP TIKTOK/SHORT #3]**

---

### [4:10 – 4:50] CIERRE — Menos menú, más reglas que chocan
**[PANTALLA: Toma abierta en 3K del mapa caótico en Chrome con jetpack volando, `FarmingZone` soltando ítems y pintura líquida regada por el suelo + fade 1.5s]**

Al final, abrir esa carpeta vacía me quitó una idea tonta de la cabeza: creer que un juego es divertido por tener sesenta íconos en la mochila.

A veces con **un solo consumible limitado**, una zona que escupe loot y un sistema de drops que **no olvida nada** de lo que tocaste en un arma… ya tienes suficiente fricción para que cualquier partida se salga de control en el mejor sentido.

La pregunta es: si tuvieras que meter **un solo consumible más** después del jetpack para romper este tipo de mapas, ¿qué meterías primero? ¿Gancho, escudo temporal o granada de gravedad? Te leo abajo.

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)
- **Miniatura A:** Captura real del `JetpackItem` volando + sniper roto en el suelo brillante con `FarmingZone` y pintura líquida alrededor + barra de 30 usos visible. Texto: **`1 SOLO ÍTEM`** (blanco/cian mate, sombra dura).
- **Miniatura B:** Split real: izquierda inventario vacío / texto de clase; derecha explosión de rebote y área (`blast 500`) saliendo del arma recogida del suelo. Texto: **`DROP ROTO`** (amarillo/rojo alerta).

---

## 4. Plan de metraje
### Reutilizar de clips 3K existentes
- `Grabación de pantalla 2026-12-15 a las 11.47.26 a. m..mov` / `12.03.52 p. m..mov` — planos rápidos de personaje, skybox y movimiento en mapa para respiros visuales.
- `Grabación de pantalla 2026-12-18 a las 10.45.40 p. m..mov` — tomas amplias de prueba en mapa 3D.

### Vistazos nuevos necesarios (máx 6 min de OBS en `origin/main`)
1. **Hotbar + `JetpackItem` (1 min):** mostrar teclas `1..N`, barra de porcentaje y `consumableUse: 30` bajando en vivo (con barra de Chrome visible 2–3s).
2. **Sniper roto + Drop persistente (2 min):** editar sniper en `AdvancedWeaponConfigPanel` (`maxBounces: 10`, `blast.damage: 500`, líquido permanente), disparar, **soltar al suelo**, recoger con otro perfil/ventana y disparar mostrando que conserva todo. (Incluir 1 toma graciosa de `selfDamage` volándote solo).
3. **`FarmingZoneItem` + `FuegoItem` (1.5 min):** zona escupiendo ítems en bucle + vuelo corto con jetpack para recoger coleccionable `FuegoItem`.
4. **Vista rápida de `src/client/items/` (30s):** scroll honesto de la carpeta demostrando que solo existe `JetpackItem.ts` como consumible (contraste técnico limpio).

---

## 5. Descripción corta y Comentario fijado

### Descripción corta (humana)
Busqué una poción de vida en mi propio motor y descubrí que solo existe un consumible real: un jetpack de 30 usos. Pero al juntarlo con drops que conservan el UID y todas las propiedades rotas de un arma, el mapa se salió de control en segundos.

Si pudieras agregar un solo consumible nuevo después del jetpack, ¿cuál elegirías para romper partidas? 👇

**Capítulos estimados:**
- `0:00` La carpeta vacía de pociones
- `0:20` El único consumible real (`JetpackItem`)
- `1:15` Qué pasa al soltar un arma rota al suelo
- `2:20` Fábrica de caos con `FarmingZone` y `FuegoItem`
- `3:18` Lo que honestamente NO existe todavía
- `4:10` Por qué menos ítems a veces rompen mejor el mapa

### Comentario fijado (stealth)
Para los que preguntan qué corre ahí en Chrome: es **Viper.io**, el motor 3D de navegador que estoy construyendo desde cero (todavía en desarrollo, no público).

Si hoy armaras un mapa con **solo** el jetpack de 30 usos y un sniper modificado que conserva sus rebotes al caer al suelo… ¿qué regla loca le pondrías? Los leo 👀
