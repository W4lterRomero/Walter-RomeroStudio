# Guion Video 07: El secreto que hace que un personaje 3D deje de verse como un robot

- **Duración estimada:** 4 a 4.5 minutos (~650 palabras)
- **Tono:** Directo, ágil, seguro, sin relleno ni analogías forzadas.
- **Audio:** Grábalo con el celular (`.m4a` mono 48 kHz, sin música en la PC) a ~15 cm de la boca, erguido y marcando el final de las palabras. Si te equivocas, pausa 1 segundo y repite la frase limpia.
- **Video de fondo:** Capturas reales del **Emote Studio** de Viper.io (mostrando las 7 articulaciones, arrastrando la mano/pie con IK en vivo, y comparando el mismo emote en *Suave, Caricatura, Elástico, Pesado* y *Stop-motion*).

---

## 0:00 – 0:22 | GANCHO (directo al grano, cero "hola")

Puedes gastar diez horas modelando un personaje 3D increíble... y arruinarlo en dos segundos si se mueve como un robot.

**[PAUSA 0.5s]**

¿Por qué un personaje súper simple de cubos a veces se siente más vivo que uno hiperrealista?

La diferencia no está en los polígonos. Está en **tres trucos matemáticos** que cambian por completo cómo tu cerebro lee el movimiento. Hoy te los muestro en vivo dentro del editor de animaciones que estoy programando en el navegador.

---

## 0:22 – 1:25 | PUNTO 1: El error de animar articulación por articulación (y cómo lo arregla IK)

Cuando animas un personaje a mano, lo normal es rotar cada hueso uno por uno: el hombro, luego el codo, luego la muñeca. Si le fallas a un ángulo, el brazo atraviesa el cuerpo o se ve tieso.

Aquí es donde entra **IK** —cinemática inversa—.

En vez de pelear con tres rotaciones, **tú solo agarras la mano o el pie y lo arrastras adonde quieres que esté**. El motor calcula en tiempo real cuánto tiene que doblar el codo o la rodilla para llegar ahí.

En este editor, por ejemplo, solo hay **siete articulaciones** (`cabeza, torso, dos brazos, dos piernas y el cuerpo`). Súper ligero. Pero al resolver el IK en dos segmentos en tiempo real, posar al personaje te toma segundos en vez de minutos... y la silueta se ve natural desde la primera pose.

---

## 1:25 – 2:10 | PUNTO 2: La línea recta mata la vida (Interpolación)

Tener buenas poses no alcanza. Si el personaje va del punto A al punto B en **línea recta y a velocidad constante**, tu cerebro grita inmediatamente: *"eso es un robot"*.

En el mundo real nada se mueve así. Todo acelera, frena y se pasa un poquito del punto final antes de volver a su lugar.

Y lo más loco es que puedes tomar **exactamente las mismas poses** —sin mover un solo keyframe— y cambiar por completo la personalidad del personaje solo tocando las matemáticas que hay *entre* pose y pose.

---

## 2:10 – 3:35 | PUNTO 3: 5 estilos procedurales en el mismo emote

Mira este mismo movimiento en cinco estilos distintos:

1. **Suave:** curvas limpias que aceleran y frenan con calma. Funciona bien para gestos tranquilos, pero si todo en tu juego es así, se siente plano.
2. **Caricatura:** aquí entran dos trucos clásicos —**anticipación y overshoot**—. Antes de levantar el brazo, baja un poquito para agarrar impulso; y al llegar arriba, se pasa de largo y regresa. De golpe el personaje tiene intención.
3. **Elástico:** exagera ese rebote al final como si el personaje fuera de goma. Ideal para comedia o reacciones rápidas.
4. **Pesado:** agrega inercia. El cuerpo arranca primero y las extremidades se quedan un instante atrás. El mismo personaje de cubos de pronto se siente de tres toneladas.
5. **Stop-motion:** en vez de correr fluido a 60 FPS, congela la animación entre **2 y 24 cuadros por segundo**. Tu cerebro lo lee al instante como si estuviera hecho a mano, tipo *Spider-Verse*.

Mismas poses. Cero frames extra dibujados a mano. Solo cinco fórmulas distintas.

---

## 3:35 – 4:15 | CIERRE (pregunta para comentarios + gancho stealth)

Al final, animar bien no es tener más gráficos ni el rig más caro. Es decidir **cómo se siente el movimiento entre una pose y la otra**.

Dime en los comentarios: **de los 5 estilos que viste, ¿cuál se te hizo más vivo para un juego?**

Los leo todos abajo. Y si te gusta ver cómo se programa un motor 3D indie desde cero en el navegador, suscríbete que el próximo video se viene todavía más loco.

Nos vemos en el próximo.
