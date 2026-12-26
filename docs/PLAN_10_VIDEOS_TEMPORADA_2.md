# Plan Maestro de Temporada 2 — 10 Videos de Viper.io (`V10 → V19`)

**Canal:** Walter Romero (`@walterromero3d`) — **Viper.io** es un **motor de experiencias 3D en el navegador**, no solo un juego.  
**Fecha:** 25 dic 2026  
**Norte creativo:** Que la gente quiera **jugar, crear y divertirse** (*"promocionar sin promocionar"* — cero pitch de ventas dentro del video; CTA natural solo en comentario fijado).  
**Base técnica:** [audit_viper_10videos.md](file:///C:/Users/Usuario/.gemini/antigravity/brain/42d9ea8c-14d7-4978-81f2-0a0b5300a719/scratch/audit_viper_10videos.md) (auditoría real tras `git fetch --all --prune` en todas las ramas).  
**Referencia de analíticas (indicativas, muestra pequeña — 24 nov a 21 dic 2026):** `114 vistas` · `2.6 K impresiones` · `2.1% CTR` · `1:18 duración promedio`. *(No se predicen ganancias exactas de CTR).*

---

## 1. Síntesis de la Mesa Editorial de Títulos (3 Revisores Independientes)

Cruzando **Packaging/CTR**, **Audiencia fuera de devs** y **Retención/Gancho (`0:00–0:10`)**.  
> **Nota importante:** Como **ningún video `V10–V19` está grabado aún en OBS**, **todas las promesas visuales son CONDICIONALES** a comprobarse con la toma real grabada. En YouTube Studio, cuando un video largo tenga impresiones suficientes, usa **"Probar y comparar"** con la variante A/B (elige por tiempo de reproducción, no solo CTR; no aplica a Shorts).

| # | Tema (y rama real) | Título recomendado (≤60 chars, 1 idea) | Variante A/B (otro ángulo) | Miniatura real (1–3 pal.) | Apertura exacta `0:00–0:10` | Ajuste anti-caída `1:18` |
|---|---|---|---|---|---|---|
| **11** *(sugerido publicar 1.º)* | Motos `432 km/h`, Loops `80 m`, Tron, Rescate (`origin/main`) | `Puse una moto a 432 km/h y acabé inventando su rescate` (53) | `Puse una moto a 432 km/h en un loop… y casi siempre acaba mal` | `432 KM/H` (moto en loop + grúa real; no citar IP externa) | *"Puse una moto a 432 km/h en Chrome… y como todos se caían del loop, tuve que meter este rescate."* | **Adelantar 1.5s** del rescate en `0:06` (en el guion salía en `3:30`). |
| **10** *(publicar 2.º)* | Armas, `0–100` rebotes, área, rocket-jump (`origin/main`) | `Le di 100 rebotes a la pistola básica` (37) | `Le di 100 rebotes a una pistola… y el mapa no sobrevivió` | `100 REBOTES` (estela/VFX real rebotando) | *"Esta es una pistola normal en Chrome, pero le metí cien rebotes y la física suficiente para mandarme volando al techo."* | Recortar explicación de ejes de `MuzzleEditor` (`0:55–1:40`). |
| **12** *(publicar 3.º)* | Death Lab: 16 pantallas + `0 KB` Web Audio (`origin/main` + `Walter-pantallamuerte`) | `16 formas distintas de morir en el mismo mapa` (45) | `16 pantallas de muerte en 0 KB de MP3` *(ángulo dev/técnico)* | `16 MUERTES` (mosaico real de 3–4 pantallas) / `0 KB MP3` | *"Acabo de morir cuatro veces y cada pantalla golpeó distinto… pero entre todas suman exactamente cero kilobytes de audio."* | Mostrar 4–6 con audio y el resto en ráfaga (no leer lista `V01–V16`). |
| **13** *(publicar 4.º)* | Prefabs / Creator Store `225` piezas (`origin/main`) | `Armé un escenario entero en minutos directo en Chrome` (51) | `Un arma de 33 MB vs una baliza neón de 466 bytes` *(espaciar de `06`)* | `33MB vs 466B` (split real) / `EN MINUTOS` | *"Esta torreta pesa treinta y tres megas, y la ficha completa de esta baliza neón pesa cuatrocientos sesenta y seis bytes."* | Pasar conteos (`38, 26, 22...`) en montaje visual de 6s. Aclarar que `466 B` es ficha JSON. |
| **14** | Splatoon 3D / Territorio líquido (`origin/main` `caa0558`, `092a197`) | `Pintura tipo Splatoon en una plataforma móvil` (45) | `Hice un modo tipo Splatoon que corre directo en Chrome` | `NO SE DESPEGA` (plataforma inclinada/rotando pintada) | *"Mira esta plataforma: se mueve, gira en el aire y la pintura no se despega ni un milímetro."* | Reducir teoría RLE/`12.5 cm` a gráfico de 3s y volver al disparo móvil. |
| **15** | 22 herramientas WebMCP en Viper Motion (`origin/main` + `exp/luna-*`) | `Dejé a una IA usar mi editor de video sin poder borrar` (54) | `Dejé a una IA animar en Chrome… con solo 4 permisos` | `SOLO 4 PERMISOS` (editor sin ratón + aviso real) | *"Nadie está tocando el ratón: una IA está armando esta animación en mi editor… y cuando intenta borrar algo, el sistema la frena."* | **Adelantar 1.5s** del bloqueo de borrado en `0:07`. *(Es editor de animaciones/motion, NO de mapas).* |
| **16** | 1 consumible (`JetpackItem`) + drops persistentes (`origin/main`) | `Por qué es peligroso soltar un arma rota al suelo` (49) | `Tiré un solo ítem al suelo… y arruiné la partida` | `SIGUE ROTA` (arma tirada con stats intactas/VFX) | *"Si modifico este sniper y lo tiro al suelo, no vuelve a la normalidad: quien lo recoge hereda todo el desastre."* | **Subir drop persistente a `0:00`** (en el guion entraba en `1:15`) y dejar carpeta vacía para `0:25`. |
| **17** | Actores / NPCs vivos (`viper/actors-places`, aún fuera de `main`) | `Metí 24 personajes con rutina propia en Chrome` (47) | `Metí 24 NPCs vivos en Chrome… sin usar ni un solo LLM` | `24 RUTINAS` / `SIN LLM` (grupo real + diálogo) | *"Aquí hay veinticuatro NPCs siguiendo rutinas y respetándose el turno en Chrome… sin usar ni un solo LLM."* | Mostrar plano abierto con los **24 actores reales** desde el arranque; aclarar rama aparte. |
| **18** | Halftone CMYK + Cascada `X` + `slideIn` (`origin/main` + `WalterCPN`) | `Convertí mi escena 3D en un cómic real en Chrome` (48) | `Hice que Chrome se vea como cómic… sin marear al jugar` | `ANTES / DESPUÉS` (crudo vs Halftone CMYK real) | *"Si tu juego 3D se ve bonito pero te marea al cruzar una puerta, mira la diferencia entre esta cámara vieja y la nueva."* | **Subir split `slideIn()` a `0:00–0:08`** (antes salía en `3:18`). *"Cascada"* = siluetas Rim/Fresnel, no agua. |
| **19** | Multijugador KO + Observer PiP + Emotes (`exp/camera-observer`, `exp/neon-emotes`) | `Por fin hay gente real peleando en mi motor 3D` (46) | `Metí jugadores reales a mi experimento 3D en Chrome` | `PRIMER KO` (2 jugadores reales + PiP Observer) | *"Después de probar solo meses, metí gente real a una partida en Chrome… y agregué una cámara aparte para grabarla sin estorbar."* | **Subir Observer PiP a `0:00`** + exige ≥2 personas reales (no solo pestañas locales). |

---

## 2. Índices de los 10 Guiones Completos (listos para grabar en voz)

Todos tienen **`~701–747` palabras limpias** (`~4:35–5:00 min` tras `silenceremove`), **1 solo hilo causal `PERO / ASÍ QUE`**, **3 bloques `[CLIP TIKTOK/SHORT #X · ~25s]`**, miniaturas A/B 100% reales, plan de metraje reciclable + OBS corto, descripción humana y comentario fijado stealth:

1. [10_Armas_Que_No_Deberian_Existir/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/10_Armas_Que_No_Deberian_Existir/guion.md) (~736 pal.)
2. [11_Moto_432kmh_Gravedad_y_Tron/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/11_Moto_432kmh_Gravedad_y_Tron/guion.md) (~737 pal.)
3. [12_Death_Lab_16_Muertes_0KB/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/12_Death_Lab_16_Muertes_0KB/guion.md) (~702 pal.)
4. [13_Prefabs_Creator_Store_225_Piezas/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/13_Prefabs_Creator_Store_225_Piezas/guion.md) (~747 pal.)
5. [14_Splatoon_3D_Territorio_Liquido/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/14_Splatoon_3D_Territorio_Liquido/guion.md) (~718 pal.)
6. [15_IA_Controla_Viper_Motion_WebMCP/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/15_IA_Controla_Viper_Motion_WebMCP/guion.md) (~741 pal.)
7. [16_Consumibles_Drops_y_El_Unico_Item_Roto/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/16_Consumibles_Drops_y_El_Unico_Item_Roto/guion.md) (~747 pal.)
8. [17_NPCs_Actores_Vivos_24_Por_Mapa/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/17_NPCs_Actores_Vivos_24_Por_Mapa/guion.md) (~701 pal.)
9. [18_Shaders_Comic_Cascada_y_Camara_SlideIn/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/18_Shaders_Comic_Cascada_y_Camara_SlideIn/guion.md) (~730 pal.)
10. [19_Multijugador_KO_Observer_y_Prueba_Fuego/guion.md](file:///C:/Users/Usuario/Desktop/YT-VIPER-IO/19_Multijugador_KO_Observer_y_Prueba_Fuego/guion.md) (~731 pal.)

---

## 3. Plan de Grabación en Lote (3 tandas de ~15–20 min en OBS)

- **Tanda A (`origin/main` — Combate y Caos):** V10 (Armas 100 rebotes + rocket-jump + `MuzzleEditor`), V16 (Consumible `JetpackItem` + drop persistente con 2 ventanas), V12 (Death Lab con audio de escritorio limpio).
- **Tanda B (`origin/main` — Construcción, Pintura y Motion):** V13 (`torreta.glb` vs `shader_beacon` + armado rápido), V14 (Splatoon en plataforma móvil/rotatoria + barra `FluidMeter`), V15 (WebMCP sin ratón + intento de borrado bloqueado).
- **Tanda C (Motos + Ramas de laboratorio):** V11 (432 km/h + loop 80 m + peralte 90° + Muro Tron + rescate `lakitu.glb`), V17 (`viper/actors-places`: 24 actores reales + diálogo + turnos), V18 (`WalterCPN`: `slideIn()` + Halftone CMYK + tecla `X` + pasto), V19 (`exp/camera-observer` + `exp/neon-emotes`: partida real con ≥2 personas + PiP + emotes).

*(Voz siempre en celular `.m4a` mono 48 kHz sin música, a ~15 cm, pausando 1s si te equivocas. El ritmo agresivo lo aplica FFmpeg con `silenceremove` por onda real).*

---

## 4. Vistazos en Vivo (`http://127.0.0.1:5187`, modo Invitado / solo lectura)

*Probado por el navegador en `http://127.0.0.1:5187` (origen verificado, sin bloqueos) corriendo la rama local `exp/gravity-rush-circuit` — no `origin/main` ni `viper/actors-places`.*

- **Qué SÍ se vio en vivo hoy (15 capturas en `browser_sandbox/screenshots/` del subagente, más captura verificada por host `final_step_65.png`):**
  - Portal `VIPERIO` (`43 publicados`, `Actividad en vivo`, `Rankings`).
  - `QA NEON VELOCITY`: moto interactuable (`F`), velocímetro `MOTORBIKE`, `COMBUSTIBLE 100%`, `DURABILIDAD 1200/1200`, cronómetro y cuenta atrás `"Carrera en 3…"`.
  - `QA Pista Juguete` (`1070 objetos`, doble loop y sacacorchos), `GRAVITY RUSH CIRCUIT` (`200`), `DUALITY ARENA` (`382`, cámara lateral 1v1), `THE WALL`, `RETOS: Antigravity — Mirador Carmesí` (`226`) y `ECHOES OF THE FACILITY` (`212`).
  - Rueda de emotes (`B`) con **9 emotes** y **6 estilos** (`Estilo propio`, `Suave`, `Caricatura`, `Elástico`, `Pesado`, `Stop-motion`).
  - Menú `ESC` (`Primera/Tercera Persona`, `Puntero`, `Gráficos`, `Personaje`: `GLB`, `Poligonos`, `Poligono Skin`).
- **Hallazgo real para grabar OBS:** en modo **Invitado** se bloquean `Crear mapa` y `Biblioteca` (y no aparecen paneles de armas, consumibles, prefabs, Death Lab, Splatoon ni WebMCP). Además, la instancia activa `5187` está en `exp/gravity-rush-circuit` (no en `origin/main` `092a197`). Para grabar las **Tandas A/B/C**, hay que **iniciar sesión** y **cambiar a la rama correcta** según cada video (`origin/main`, `viper/actors-places`, `WalterCPN`, `exp/camera-observer`, `exp/neon-emotes`).
- **Detalle técnico honesto detectado:** en consola de `duality-arena` y `echoes-of-the-facility`, las texturas con esquema `animated:` registraron error CORS en Chromium (útil verificarlo antes de grabar planos de cerca).
- **Captura verificada por host:** [final_step_65.png](file:///C:/Users/Usuario/.gemini/antigravity/brain/42d9ea8c-14d7-4978-81f2-0a0b5300a719/browser_evidence/0e485749-680a-4912-813c-94d815f9033c/final_step_65.png) (`ECHOES OF THE FACILITY`).
