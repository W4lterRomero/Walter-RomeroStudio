# Video 09 — El Salto Visual 3D (Guion Definitivo ~4:45 min)

**Carpeta:** `C:\Users\Usuario\Desktop\YT-VIPER-IO\09_El_Salto_Visual_3D\`
**Duración objetivo:** **~5:15 leído** → **~4:40–4:55 min finales** tras `silenceremove` (punto dulce igual que Video 06: 4:58).
**Regla:** Cero jerga de clase de WebGL. 100% honestidad visual. 3 bloques autocontenidos listos para sacar TikToks/Shorts después.

---

## Packaging (Test A/B nativo en YouTube Studio — solo video largo)

| Variante | Título (1 sola idea fuerte) | Miniatura real `1280×720` | Texto |
|---|---|---|---|
| **A** | `No metí más polígonos. Cambié cómo se pinta cada frame.` | `09_miniatura_A_no_es_4k.jpg` (Split gris → Van Gogh fuego 3K) | `NO ES 4K` |
| **B** | `De mapa gris a esto… sin salir del navegador` | `09_miniatura_B_en_chrome.jpg` (Split gris → Loop gigante Van Gogh 3K) | `EN CHROME` |
| **C (Respaldo)** | *(alternativa full-bleed)* | `09_miniatura_C_3d_o_cuadro.jpg` | `¿3D O CUADRO?` |

---

## GUION DEFINITIVO PARA GRABAR (celular `.m4a`, sin música, ~15 cm, 10% más pausado)

### [0:00 – 0:18] GANCHO — Choque visual *(cero saludo)*
**[TOMA: Clip viejo plano/gris (`02`) → wipe seco al 1.5s a Clip 4 loop gigante Van Gogh → corte a Clip 1 atardecer dorado + fuego]**

De esto… a esto.
Mismo proyecto. Mismo navegador. Sin instalar ni descargar nada.

Y antes de que pienses que metí millones de polígonos o texturas en 4K… no.
Lo que ves sigue siendo geometría súper básica.
Lo que cambió de raíz fue **cómo se pinta cada frame**.

---

### [0:18 – 0:58] PASO 1 — La luz hace el trabajo pesado
**[TOMA: Clip 2 — Timeline Solar `Noche → Amanecer → Mediodía → Atardecer` + fogata iluminando la espalda del personaje]**

La mayoría cuando quiere mejorar los gráficos de un mundo 3D hace lo mismo: baja modelos más pesados, mete texturas gigantes y reza para que no se trabe.

Pero mira qué pasa cuando quitas un fondo plano y le das luz física al cielo.
Aquí puedo mover la hora en vivo: noche, amanecer, mediodía, atardecer.
El sol, la niebla y la luz ambiental se mueven juntos.

No hay nada complejo en las formas del mapa.
Pero cuando esa fogata cálida le pega en la espalda al personaje contra un cielo frío… tu cerebro inmediatamente lee volumen, distancia y atmósfera.
Con eso solo ya dejaste atrás la mitad del aspecto de "proyecto barato".

---

### [0:58 – 1:52] PASO 2 — Romper el realismo: Van Gogh en vivo *(Clip 1 TikTok/Short)*
**[TOMA: Clip 1 — `Noche azul`, `Pincel fino`, `Espátula`, sliders de relieve/remolinos, activar `Fijar pinceladas al mundo` + 2s breves de PNGs/estilos]**

Y una vez que la luz funciona, pasa algo todavía más interesante: ya ni siquiera tienes que copiar la realidad.

Todo este estilo de pintura tipo Van Gogh vive en **ciento sesenta y una líneas de código**. Siete coma cinco kilobytes.
Puedes cambiar en vivo entre noche azul, pincel fino, espátula, mover el relieve de las cerdas y la fuerza de los remolinos.

Pero aquí viene el truco que separa un filtro de Instagram de un juego de verdad.
Casi todos los filtros artísticos se ven falsos porque están **pegados a la pantalla**: giras la cámara y las pinceladas se resbalan como una pegatina sobre el vidrio.

Cuando activo esta opción, el motor calcula dónde está el suelo, la pared y el cielo en 3D… y **clava cada pincelada al mundo**.
Si te mueves, el cuadro se mueve contigo.
Y con el mismo sistema también probé acuarela, cómic de puntos y estilo retro de pocos colores.

---

### [1:52 – 2:45] PASO 3 — Rayos X: cuando la estética se vuelve mecánica *(Clip 2 TikTok/Short)*
**[TOMA: Clip 3 — Rayos X apagando el mundo a gris con pilares cian/verde + panel `Quién puede ver` → corte a Clip 4 mira x16 disparando al jugador rojo tras el muro]**

Ahora, el otro gran salto ni siquiera busca verse "bonito".
Busca que **entiendas qué está pasando en una fracción de segundo**.

Mira este cambio: el motor apaga el noventa por ciento del mundo en gris con trazos negros y enciende solo lo que importa. Un objetivo en cian. Un enemigo en rojo.
Puedes elegir hasta **quién puede ver** esos objetos y activarlos con una sola tecla.

Y aquí hay un problema clásico que casi nadie nota hasta que lo programa: si haces unos Rayos X simples, el brazo de atrás del personaje atraviesa su propio torso y la figura se vuelve una mancha rara.
Aquí se resuelve limpiando la silueta primero para que incluso una caja plana tenga borde limpio.
Por eso cuando apuntas con la mira a dieciséis aumentos, sabes al instante dónde está el jugador detrás del muro.

---

### [2:45 – 3:38] LA VERDAD — Lo que todavía no encaja
**[TOMA: Clip 3 de día (cubos blancos + pasto saturado) → Clip 1 personaje Minecraft frente al cielo al óleo → 2s `paint-halftone.png`]**

Ahora toca la parte que muchos se saltan cuando enseñan sus proyectos: **un buen shader no arregla un mapa feo. Al contrario, lo delata.**

Mira esta toma de día. Arriba hay un cielo estilo óleo que llama muchísimo la atención… pero abajo tienes cubos blancos lisos, un pasto verde demasiado plano y un personaje cuadrado que choca durísimo con la pintura.
Y en pruebas como el modo cómic, los puntos todavía son tan grandes que se comen al personaje entero.
También pasa algo curioso: en cuanto apagas la niebla suave o no hay contraste entre luz y sombra, un filtro como Van Gogh solo convierte algo plano en manchas borrosas.

Si decides que tu mundo va a parecer una pintura o un cómic, todo —el mapa, el personaje, la mira y la interfaz— tiene que hablar el mismo idioma. Si no, se notan todas las costuras.

---

### [3:38 – 4:25] EL PRECIO REAL — Lo que esto implica en el navegador *(Clip 3 TikTok/Short)*
**[TOMA: Clip 4 arriba del loop gigante + barra de Chrome visible 2 segundos + cortes rápidos Van Gogh / cielo / Rayos X]**

Y toda esta libertad viene con una factura que en la web se paga rapidísimo.

Cuando corres un juego en Chrome, la gente siempre le echa la culpa a los triángulos.
Pero con filtros así, el problema real es cuántas veces la tarjeta gráfica tiene que leer cada píxel.

Uno solo de estos estilos de pintura en calidad alta hace hasta **ochenta y nueve lecturas por cada píxel**.
A 1080p, eso son más de **ciento ochenta millones de lecturas en un solo frame**.
Además, en cuanto enciendes cualquier efecto de cámara se apaga el suavizado de bordes normal, y si activas varios estilos pesados al mismo tiempo el rendimiento en una laptop cae en picada.

O sea: esto no es apretar un botón y listo. Cada efecto visual te obliga a elegir dónde vale la pena gastar y dónde toca frenar.

---

### [4:25 – 5:00] CIERRE — La tesis y el siguiente paso
**[TOMA: Clip 4 — personaje arriba del loop gigante con cielo Van Gogh irradiando → fade final 1.5s]**

Con todo y esas fallas, haber llegado hasta aquí me dejó una idea clarísima.

Perseguir fotorrealismo dentro de un navegador contra motores gigantes es una carrera perdida.
Pero **la dirección de arte estilizada en la web** —mundos que reconoces en un solo fotograma, luz real, pintura viva, Rayos X— es un terreno prácticamente abierto.

Y por eso en el próximo video voy a **arreglar justo los choques que viste hoy**, pero en un mapa completo y coherente — no en cubos de prueba.
Comenta **1** si quieres que ese mapa sea estilo **Van Gogh**, o **2** si lo quieres táctico con **Rayos X y Sniper**. Suscríbete para ver cómo queda el que gane.

---

## Descripción corta (humana)
Dejé de meter más polígonos y cambié cómo se pinta cada frame en el navegador: luz física, pinceladas clavadas al mundo y Rayos X para leer la escena en un instante.

También muestro sin filtros lo que todavía choca y lo que cuesta de verdad en rendimiento.

¿Para el próximo video: **1 (Van Gogh)** o **2 (Rayos X / Sniper)**? Te leo 👇

## Comentario fijado (embudo natural — cero ventas)
Para los que preguntan qué corre ahí en Chrome: se llama **Viper.io**, es un motor de experiencias 3D que estoy programando desde cero (todavía no es público).

Vota **1** (mapa completo estilo **Van Gogh**) o **2** (mapa táctico **Rayos X / Sniper**) y el que gane lo armo para el próximo video 👀
