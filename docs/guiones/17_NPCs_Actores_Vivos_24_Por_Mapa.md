# Video 17 — NPCs y Actores Vivos: 24 por Mapa sin LLM (Guion Completo)

## 1. Ficha rápida
- **Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\17_NPCs_Actores_Vivos_24_Por_Mapa\`
- **Rama real:** `viper/actors-places` (`6acb4e0`, Dic 22 2026 — **+37 / -30**, rama de laboratorio **aún NO fusionada a `origin/main`**)
- **Duración estimada:** ~5:10–5:30 leído → **~4:45–5:00 min finales** tras `silenceremove`
- **Estado de honestidad:** **100% honesto.** Se aclara explícitamente que vive en una rama de laboratorio aún no fusionada a `main`, que el servidor **no** tiene motor de física (usa un cliente host para simular movimiento/suelo), que **no** es un LLM libre ni navmesh completo, y que si un NPC reacciona mientras camina solo pausa su rutina (`8d1e90e`). *(Distinto a V07: cero repetición de IK/poses).*
- **Títulos borrador (1 sola idea fuerte):**
  - **A:** `Metí 24 NPCs vivos en Chrome… sin usar ni un solo LLM`
  - **B:** `Por qué NO necesitas IA pesada para que un mundo se sienta vivo`

---

## 2. Guion completo palabra por palabra (~701 palabras de locución limpia)

### [0:00 – 0:20] GANCHO — La moda de meterle IA a cada piedra
**[PANTALLA: Plaza 3D completamente vacía 1.5s → corte seco a la misma plaza con NPCs caminando entre mesas, esperando turno y saludando al acercarse]**

Un mundo 3D vacío se siente muerto en diez segundos.
Hoy casi todo el mundo contesta lo mismo cuando pasa eso: *"pues métele un LLM a cada NPC y que improvisen"*.

Pero en el navegador, si veinticuatro personajes le preguntan cosas a una IA en la nube cada vez que pasa un jugador, pagas latencia, facturas y diálogos que alucinan cualquier cosa.
Así que probé el camino opuesto. Y lo hice en una rama de laboratorio que todavía ni siquiera fusiono a `main`.

---

### [0:20 – 1:15] La promesa honesta: 24 actores y 64 lugares que viajan con el mapa
**[PANTALLA: Barra de Chrome visible 2s + editor de `viper/actors-places` mostrando la rama + arrastrar un objeto/mesa en 3D y ver cómo sus lugares marcados se mueven pegados a él]**

Primero, transparencia total: esto vive en **`viper/actors-places`**, no está todavía en la versión principal del motor.

La idea central no es que los personajes "piensen" como humanos. Es que **el mapa sepa qué lugares existen**.
Cada mapa aguanta hasta **veinticuatro actores** y **sesenta y cuatro lugares**, con hasta **ocho lugares pegados a un mismo objeto**.
Y aquí está el detalle que te ahorra horas: esos lugares son **locales al objeto**.
Si mueves una barra, una mesa o una plataforma entera… todos los puestos de trabajo, de descanso o de charla viajan pegados con ella. No tienes que volver a acomodar ni un punto.

Encima, cada actor puede tener hasta **seis rutinas** —de una pasada, en bucle o ida y vuelta— con **cuarenta y ocho puntos** cada una y doce acciones por punto: esperar, mirar, hacer emote, decir algo, hablar o disparar una señal.

---

### [1:15 – 2:18] Turnos sin encimarse y el truco real `[CLIP TIKTOK/SHORT #1 · ~25s]`
**[PANTALLA: Dos NPCs caminando hacia el mismo lugar compartido → uno espera su turno (`busy: "wait"`) mientras el otro lo usa → variante rápida con `busy: "skip"` y preset *Trabaja y conversa*]**

**[INICIO CLIP TIKTOK/SHORT #1 · ~25s]**
¿Qué pasa cuando tres NPCs quieren usar la misma silla o el mismo mostrador al mismo tiempo?
En la mayoría de los prototipos baratos, se meten uno dentro del otro y parecen un bug con patas.

Aquí cada lugar compartido funciona por **turnos**: o el actor **espera** (`wait`) a que se desocupe… o **salta** (`skip`) al siguiente punto de su rutina.
Y si solo quieres probar rápido, ya trae tres presets listos: *se queda y saluda*, *recorre un camino* o *trabaja y conversa*.
**[FIN CLIP TIKTOK/SHORT #1]**

No es magia ni cerebro cuántico. Son reglas súper aburridas bien puestas… pero cuando ves a dos personajes respetándose el turno mientras otro camina hacia la puerta, el cerebro deja de ver un mapa vacío y empieza a ver una rutina.

---

### [2:18 – 3:25] El problema brutal del multijugador `[CLIP TIKTOK/SHORT #2 · ~25s]`
**[PANTALLA: Diagrama limpio en pantalla `Servidor SIN física` vs `Cliente Host` + jugador intentando hablar de lejos (bloqueado) y acercándose a `< 6 m` en `ActorRoom.ts`]**

Pero apenas metes un segundo jugador real en la sala, todo se complica.
Porque nuestro servidor **no tiene motor de física**. Cero.
Entonces, ¿quién mueve a los veinticuatro actores sobre el suelo sin que cada navegador los vea en un sitio distinto… y quién impide que un jugador haga trampa hablando con el vendedor desde la otra esquina del mapa?

**[INICIO CLIP TIKTOK/SHORT #2 · ~25s]**
Lo partimos en dos en **`ActorRoom`**.
El servidor elige **un solo cliente como host** para simular el movimiento sobre el suelo.
Pero el servidor sí manda en las reglas importantes: valida las **ocho conversaciones** de hasta **veinticuatro nodos** y cinco opciones cada una.
Comprueba que estés a menos de **seis metros** para empezar a hablar —y te cierra la charla si te alejas a **nueve**—, frena el spam a **diez señales por segundo** y corta conversaciones abandonadas a los **ciento veinte segundos**.
**[FIN CLIP TIKTOK/SHORT #2]**

O sea: el cliente carga con la física; el servidor hace de árbitro frío para que nadie duplique efectos ni rompa el diálogo.

---

### [3:25 – 4:15] Lo que todavía se rompe (y la diferencia con un LLM) `[CLIP TIKTOK/SHORT #3 · ~25s]`
**[PANTALLA: NPC caminando que reacciona y pausa su rutina (`8d1e90e`) + deshacer/rehacer rápido (`undo/redo`) en el editor duplicando una ruta completa]**

**[INICIO CLIP TIKTOK/SHORT #3 · ~25s]**
¿Es esto un LLM que te responde cualquier locura que escribas? No.
¿Tiene un navmesh completo para esquivar laberintos improvisados por sí solo? Tampoco.
Y tiene un detalle curioso todavía pendiente: si un actor reacciona mientras va caminando, la reacción solo **pausa la rutina** donde se quedó.

A cambio, todo es predecible, rapidísimo en Chrome, **cuesta cero en tokens** y tienes **`undo/redo` completo** en el editor hasta para duplicar rutas enteras con sus lugares.
**[FIN CLIP TIKTOK/SHORT #3]**

Ah, y cuando le metes **`8` reacciones** bien pensadas y señales conectadas al mapa, nadie se da cuenta de que detrás no hay un modelo gigante quemando tarjetas gráficas en un centro de datos.

---

### [4:15 – 4:52] CIERRE — Cuándo usar reglas y cuándo IA
**[PANTALLA: Toma aérea 3K de la plaza con actores siguiendo rutinas simultáneas, un jugador acercándose a conversar y cámara alejándose suavemente + fade 1.5s]**

No estoy en contra de usar IA en juegos.
Pero para que un mercado, una base o una ciudad en el navegador **parezca viva**, casi nunca necesitas improvisación infinita. Necesitas lugares con sentido, turnos que se respeten y diálogos que no se rompan cuando entra gente real.

Si construyeras el primer mapa con estos veinticuatro actores, ¿qué armarías primero: un **pueblo con misterios y pistas** o un **circuito lleno de público y jueces**? Déjalo abajo y te leo.

---

## 3. Miniaturas A y B (100% capturas reales, cero IA)
- **Miniatura A:** Captura real en Chrome de varios NPCs interactuando en una plaza/escena con la interfaz de nodos de conversación abierta sutilmente de fondo. Texto: **`24 NPCS · 0 IA`** (blanco/cian mate).
- **Miniatura B:** Dos actores frente a frente respetando turno en un lugar compartido con etiqueta limpia de distancia `6 m` / árbol de diálogo real. Texto: **`SIN LLM`** (contraste alto oscuro/verde neón).

---

## 4. Plan de metraje
### Reutilizar de clips 3K existentes
- `Grabación de pantalla 2026-12-15 a las 12.19.59 p. m..mov` — planos generales del entorno 3D/avatar (sin reciclar los de IK/poses de V07).
- `Captura de pantalla 2026-12-18 a las 4.26.30 p. m..png` (y demás capturas del 18 dic) como apoyo visual rápido.

### Vistazos nuevos necesarios (máx 6–7 min de OBS en `viper/actors-places`)
1. **Plaza vacía → plaza viva (1.5 min):** mover un objeto con lugares pegados (`placesPerObject`) mostrando que viajan con él + barra de Chrome visible 2–3s.
2. **Turnos `wait` vs `skip` (1.5 min):** dos actores yendo al mismo lugar compartido, probando ambos modos + los 3 presets (*Se queda y saluda*, *Recorre un camino*, *Trabaja y conversa*).
3. **Prueba multijugador de conversación (2 min):** acercarse a `< 6 m` para abrir diálogo de nodos, alejarse a `> 9 m` para que el servidor lo cierre, e intentar repetir rápido para mostrar que no duplica efectos.
4. **Reacción + `undo/redo` (1 min):** interrumpir una rutina con una reacción (pausa honesta), duplicar una ruta y hacer Ctrl+Z / redo.

---

## 5. Descripción corta y Comentario fijado

### Descripción corta (humana)
Todos hablan de meterle LLMs a cada NPC, pero en el navegador eso sale caro y lento. En una rama de laboratorio armé 24 actores y 64 lugares por turnos con diálogos verificados por servidor — cero tokens de IA.

Si armaras tu primer mapa con estos 24 actores, ¿qué harías: un pueblo de misterios o un circuito lleno de vida? 👇

**Capítulos estimados:**
- `0:00` Por qué no le metí un LLM a cada NPC
- `0:20` 24 actores y 64 lugares pegados a objetos
- `1:15` Turnos (`wait` / `skip`) sin encimarse
- `2:18` Servidor sin física: cómo se valida el diálogo
- `3:25` Límites honestos (y por qué cuesta cero tokens)
- `4:15` Qué mapa armar primero

### Comentario fijado (stealth)
Nota rápida para los que preguntan si ya se puede usar: esto vive en la rama de laboratorio `viper/actors-places` de **Viper.io** (mi motor 3D de navegador, aún no fusionada a `main` ni pública).

Dato nerd real del código: el servidor no tiene física, así que elige un cliente host para mover cuerpos pero verifica distancias exactas (`6 m` / `9 m`) y tasa de señales (`10/s`). ¿Lo probarías en un mapa narrativo o competitivo? 👀
