# Video 11 — Moto a 432 km/h, loops de 80 m y Muro Tron (Guion completo ~4:50 min)

**Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\11_Moto_432kmh_Gravedad_y_Tron\`

## 1. Ficha rápida

| Campo | Detalle real verificado |
|---|---|
| **Rama real** | `origin/main` (`MotorbikeSettings.ts`, `roads/` commits `2405677`, `c62720e`, `dfd58fa`, `e4d32d9`; HEAD `092a197`) |
| **Duración objetivo** | ~5:15–5:35 leído → **~4:40–5:05 min finales** tras `silenceremove` |
| **Hilo causal** | Velocidad base aburrida (79 km/h) → tope `432 km/h` + jetpack → loops `80 m` y peraltes `90°` → brocha que corta saltos + trucos/combos → Muro Tron + 2 asientos → rescate `lakitu.glb` (118 KB) → honestidad: solo 1 vehículo |
| **Estado de honestidad** | Solo existe **1 modelo de vehículo** (`Motorbike.glb`; sin coches, barcos ni drones). No repite el enfoque de modo cine/cámaras de V03/V04 |
| **Título borrador A** | `Puse una moto a 432 km/h… y tuve que inventar el rescate` |
| **Título borrador B** | `Una sola moto, loops de 80 metros y un muro que te borra` |

---

## 2. Guion completo palabra por palabra

### Gancho [0:00 – 0:20]
**[PANTALLA: Moto acelerando en pista alta dentro de Chrome → líneas de velocidad + FOV abriéndose → entrada limpia a loop gigante de 80 m]**

Mira esa velocidad.
Cuatrocientos treinta y dos kilómetros por hora.
Un loop de ochenta metros, un muro de luz que te elimina si lo rozas… y todo corriendo directo en una pestaña de Chrome.

### De setenta y nueve km/h al límite real [0:20 – 1:05]
**[PANTALLA: Moto a velocidad default `22 m/s` (`79 km/h`) en recta plana → subir `maxSpeed` a `120 m/s` (`432 km/h`) + `jetpackMaxSpeedBonus` + líneas `140` y FOV `+30°`]**

No te voy a volver a mostrar cámaras de cine ni ángulos bonitos de la moto, porque eso ya quedó atrás.
Lo que nos pasó de verdad fue mucho más simple: cuando pruebas una moto a setenta y nueve kilómetros por hora en una pista plana, a los diez segundos te duermes.

**Así que** subimos el tope hasta ciento veinte metros por segundo —cuatrocientos treinta y dos kilómetros por hora— y le sumamos el empujón extra del jetpack en aceleración y velocidad máxima.
Para que el cuerpo sienta esa locura sin leer un número en la esquina, a partir de ciento cincuenta kilómetros por hora entran líneas de velocidad en pantalla, se abre el campo de visión hasta treinta grados y salen estelas detrás de la moto.
Incluso puedes elegir si la moto aguanta golpes o revienta al chocar, con daño y radio de explosión de hasta cien metros.

**Pero** en cuanto aceleras así, una carretera plana deja de funcionar: la primera curva normal te escupe al vacío.

### Peraltes de 90° y loops de 80 m [1:05 – 1:50]
**[PANTALLA: `RoadBanking` inclinando un tramo hasta `90°` → `RoadLoops` armando un loop de radio `80 m` con verificación geométrica + moto atravesándolo gracias a `LoopAssist`]**

**Así que** tocó obligar a la pista a aguantar esa velocidad.
Metimos peraltes por tramo de hasta noventa grados —o giro completo— con sus rampas suaves de entrada y salida para que puedas tomar una curva casi en vertical.
Y encima montamos loops de hasta ochenta metros de radio con un asistente que revisa la geometría de entrada y salida antes de dejarte pasar, para que no salgas volando por un borde mal calculado.

**Pero** incluso yendo boca abajo a toda velocidad, si tus ruedas nunca se despegan del asfalto, te falta la mejor parte de un juego arcade.

### `[CLIP TIKTOK/SHORT #1 · ~26s]` Cortar la pista para hacer trucos [1:50 – 2:40]
**[PANTALLA: `RoadSectionBrush` cortando la carretera en dos → rampa de salto real → moto volando haciendo `Backflip`, `Barrel Roll` y `Spin 360°` con HUD de combo `x5` y aterrizaje perfecto]**

**Así que** creamos una brocha que literalmente corta la pista por la mitad y transforma ese tramo en una rampa de salto real.
Y para que lanzarte al vacío valga la pena, metimos un sistema de trucos que te cuenta todo en el aire: *frontflip* y *backflip* de doscientos cincuenta puntos, *barrel roll* de doscientos, giro de trescientos sesenta de ciento cincuenta y cincuenta puntos por segundo volando.
Si encadenas varios, el multiplicador sube de medio punto en medio punto hasta por cinco… y si clavas el aterrizaje, rematas con otros ciento cincuenta puntos.

### `[CLIP TIKTOK/SHORT #2 · ~26s]` Muro Tron letal y dos asientos [2:40 – 3:30]
**[PANTALLA: Barra de Chrome visible `2s` → moto encendiendo `VehicleTronWall` (`height` hasta `6 m`, `duration` `30 s`, `instantKill`) → corte a 2 jugadores en los 2 asientos con cámara de pasajero girando `85°`]**

**Pero** hacer piruetas solo se siente genial un rato; lo que enciende el desastre es cuando otro jugador te puede cerrar el camino.

**Así que** le pusimos un muro estilo Tron detrás de la moto.
Quien arma la pista decide si mide treinta centímetros o seis metros de alto, si aguanta un segundo o treinta, si crece poco a poco o aparece de golpe, y si al chocar solo empuja o te elimina al instante.
Y como no queríamos dejar a nadie mirando desde la orilla, la moto lleva dos asientos: el pasajero puede girar hasta ochenta y cinco grados en marcha para ver cómo el piloto casi se estampa contra el muro del otro equipo.

### `[CLIP TIKTOK/SHORT #3 · ~28s]` El rescate de 118 KB estilo Mario Kart [3:30 – 4:18]
**[PANTALLA: Moto cayéndose del borde de un loop de `80 m` → aparición de `lakitu.glb` (`118 KB`), aviso, recogida aérea, reparación y caída controlada en pista]**

**Pero** seamos realistas: junta loops de ochenta metros, peraltes de noventa grados, saltos sin red, cuatrocientos treinta y dos kilómetros por hora y muros letales.
La gente se va a caer al vacío. Mucho.

**Así que** en vez de castigarte con un pantallazo negro aburrido, metimos un rescate aéreo directo inspirado en Mario Kart: un modelo llamado `lakitu.glb` que pesa apenas ciento dieciocho kilobytes.
Puedes decidir hasta a qué distancia te lanza el aviso, cuándo te recoge, a qué altura te levanta y desde cuántos metros te vuelve a soltar en la pista.
Hasta elige si te devuelve en brazos sobre el asfalto, te deja a un lado o te repara la moto entera para que sigas corriendo sin cortar el ritmo.

### La verdad y cierre [4:18 – 4:50]
**[PANTALLA: Contraste honesto: solo `Motorbike.glb` en carpeta de vehículos + toma final de la moto acelerando entre muro Tron y loop]**

Ahora toca el dato que nadie presume: con todo este circo montado, hoy solo existe un modelo de vehículo.
Una sola moto. Ni coches deportivos, ni buggies, ni drones, ni barcos todavía.
Y claro, si alguien espera elegir entre veinte garajes distintos desde el primer día, todavía no hemos llegado ahí.

**Así que** la apuesta hasta aquí fue exprimir una sola moto hasta ver qué tan divertida se puede poner una pista en Chrome antes de añadir el segundo vehículo.
Y cuéntame: en una carrera con amigos, ¿me dejas el mando de piloto o te animas a ir atrás mirando cómo enciendo el muro?

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)

| Variante | Composición real | Texto (1–3 palabras) |
|---|---|---|
| **A** | Captura real 3K de la moto entrando al loop de `80 m` con estela/Muro Tron brillante detrás y sensación de velocidad extrema (`1280×720`) | `432 KM/H` |
| **B** | Captura real del instante exacto en que `lakitu.glb` rescata la moto suspendida en el aire sobre el abismo de la pista | `118 KB` |

---

## 4. Plan de metraje

### Reutilizar de clips 3K existentes
- `c:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\MaterialesParaVideosDeFondo\VIPER VIDEO\VIPER VIDEO\carretera 2.0\Grabación de pantalla 2026-12-18 a las 10.45.40 p. m..mov` (tomas de carretera, peraltes y tramos curvos).
- PNGs de referencia de `carretera 2.0\` (`Captura de pantalla 2026-12-18...png`) como apoyo rápido de diseño de pista.
- `C:\Users\Usuario\Desktop\YT-VIPER-IO\08_Recursos_Emotes_y_Poses\01_Clips_Transparentes_WebM\07_Musculo.webm` o `08_Saltar_alegria.webm` (opcional breve en combo perfecto / aterrizaje).

### Vistazos nuevos necesarios en OBS (máx ~7 min total)
1. **Default vs `432 km/h` (1 min):** 5 s a `22 m/s` (`79 km/h`) y luego recta al tope `120 m/s` + bonus jetpack + líneas de velocidad y FOV.
2. **Peraltes `90°` + loop `80 m` (1.5 min):** doblar un tramo con `RoadBanking`, crear loop con `RoadLoops` y cruzarlo a fondo.
3. **Brocha de saltos + combos (1.5 min):** usar `RoadSectionBrush` para abrir hueco y rampa, grabar 2–3 trucos (`Backflip`, `Barrel Roll`, `360°`) con aterrizaje perfecto.
4. **Muro Tron + 2 asientos + Chrome visible (1.5 min):** dejar barra de Chrome visible 2–3 s, encender muro Tron (`6 m`, `instantKill`) y grabar toma con 2 jugadores/asientos girando cámara del pasajero.
5. **Rescate `lakitu.glb` + carpeta honesta (1.5 min):** lanzarse al vacío a propósito y dejar correr el rescate completo (`carry` + `repair`), más plano de 2 s mostrando solo `Motorbike.glb`.

---

## 5. Descripción corta humana y comentario fijado

**Descripción:**
A 79 km/h cualquier pista se vuelve aburrida rápido. Así que llevamos la moto a 432 km/h en Chrome, doblamos peraltes hasta 90°, metimos loops de 80 metros, brocha de saltos, trucos, Muro Tron letal y hasta un rescate aéreo de 118 KB.

Todo con un solo modelo de vehículo por ahora (sí, todavía falta el segundo).

En una partida así: ¿te subes de **piloto** o de **pasajero**?

**Capítulos estimados:**
- `0:00` 432 km/h en una pestaña de Chrome
- `0:20` De 79 km/h al límite con jetpack
- `1:05` Peraltes de 90° y loops de 80 m
- `1:50` Cortar la pista para hacer trucos
- `2:40` Muro Tron letal y dos asientos
- `3:30` El rescate de 118 KB estilo Mario Kart
- `4:18` La única deuda (y cierre)

**Comentario fijado (stealth — cero ventas):**
Para los curiosos: todo esto corre en **Viper.io**, el motor de experiencias 3D en el navegador que estamos construyendo desde cero (aún no es público).

Y pregunta honesta para cuando metamos el segundo vehículo después de la única moto que hay hoy: ¿quieren **buggy de salto**, **coche de drift** o **dron**? 👇
