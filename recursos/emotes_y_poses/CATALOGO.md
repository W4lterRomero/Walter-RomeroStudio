# Catálogo de Emotes y Poses para Videos (Viper.io)

Todos los clips y poses fueron renderizados **100% internamente** en `1080×1080` a `30 fps` directamente desde el motor 3D de Viper.io (`http://localhost:5187`), con **fondo transparente real (canal alfa RGBA)** y sin interfaz ni bordes.

## Estructura de carpetas

- **`01_Clips_Transparentes_WebM/`** — Video **VP9 con canal alfa (`alpha_mode=1`)**. Arrastrar y soltar directamente sobre la línea de tiempo en DaVinci Resolve, Premiere Pro, CapCut o OBS (no requiere chroma key).
- **`02_Clips_Fondo_Verde_MP4/`** — Video **H.264 sobre verde puro (`#00FF00`)**. Compatible con cualquier editor (incluyendo móvil).
- **`03_Poses_PNG_Transparente/`** — Poses fijas en **PNG transparente RGBA** en tres ángulos (`frente`, `3_4`, `busto`), ideales para stickers o avatar estático en pantalla.
- **`04_Vista_Previa/hoja_contacto_poses.png`** — Hoja de contacto con las 9 poses lado a lado para elegir rápido.

## Emotes exportados

### Principales (catálogo original)

| # | Recurso | Duración | Uso sugerido | WebM transparente | MP4 fondo verde | Poses PNG |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | **Pensar** | 2,40 s | Duda, pregunta, pausa antes de revelar un dato. | `01_Pensar.webm` | `01_Pensar_fondo_verde.mp4` | `frente`, `3_4`, `busto` |
| 02 | **Señalar** | 1,60 s | Presentar una cifra, una tarjeta o un elemento del video. | `02_Senalar.webm` | `02_Senalar_fondo_verde.mp4` | `frente`, `3_4`, `busto` |
| 03 | **No puede ser** | 2,40 s | Sorpresa, error inesperado o reacción (facepalm). | `03_No_puede_ser.webm` | `03_No_puede_ser_fondo_verde.mp4` | `frente`, `3_4`, `busto` |

### Bonus incluidos para edición

| # | Recurso | Duración | Uso sugerido | WebM transparente | MP4 fondo verde | Poses PNG |
| --- | --- | --- | --- | --- | --- | --- |
| 00 | **Neutral** | Fija | Avatar base en pantalla o miniatura limpia. | — | — | `frente`, `3_4`, `busto` |
| 04 | **Saludo** | 2,00 s | Intro, saludo inicial o despedida. | `04_Saludo.webm` | `04_Saludo_fondo_verde.mp4` | `frente`, `3_4` |
| 05 | **Reírse** | 1,60 s | Remate cómico, bug gracioso o blooper. | `05_Reirse.webm` | `05_Reirse_fondo_verde.mp4` | `frente`, `3_4` |
| 06 | **Actitud pro** | 2,60 s | Dato técnico impresionante, momento de seguridad. | `06_Actitud_pro.webm` | `06_Actitud_pro_fondo_verde.mp4` | `frente`, `3_4`, `busto` |
| 07 | **Músculo** | 1,80 s | Logro, rendimiento extremo, victoria. | `07_Musculo.webm` | `07_Musculo_fondo_verde.mp4` | `frente`, `3_4`, `busto` |
| 08 | **Saltar de alegría** | 1,30 s | Celebración, resultado épico, récord. | `08_Saltar_alegria.webm` | `08_Saltar_alegria_fondo_verde.mp4` | `frente`, `3_4`, `busto` |

## Notas técnicas

- **Origen:** Las animaciones salen directamente de `EmoteLibrary.ts` (`think`, `point`, `palma`, `wave`, `laugh`, `actitud`, `flex`, `cheer`) renderizadas con `PolygonModelSkin` e iluminación de estudio de `EmoteStudio.ts`.
- **Repositorio intacto:** No se modificó ningún archivo de `THREE-game-integration`.
- **Emotes editables en el juego:** Las 3 copias originales (`Pensar (mío)`, `Señalar (mío)`, `No puede ser (mío)`) siguen guardadas en Viper.io → Biblioteca y en el mapa `carreteras` (tecla `B` → «Crear o editar emotes»).
- **Notas de verificación:** Se retiraron automáticamente los archivos vacíos que no aplicaban (`03_No_puede_ser_camara`, `04_Saludo_busto.png`, `05_Reirse_busto.png`). En `03_No_puede_ser` (`palma`), la versión de cámara fija salió lista; si necesitás la versión con toma de cámara dinámica o algún otro emote de `EmoteLibrary.ts` (p. ej. `bachata`, `salsa`, `dembow`, `robot`, `dominio`, `aterrizaje`), se puede generar con el mismo script.
