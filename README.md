# Walter Romero Studio

## Cómo se usa
1. Graba con OBS (codificador: QuickSync H.264, 1080p 30fps, formato MKV o MP4).
2. Deja el archivo en `grabaciones/nuevas/`.
3. Pídele a Antigravity: **"edita el video X (YouTube y/o Short)"**.

Antigravity hace:
- `python scripts/transcribir.py grabaciones/nuevas/X.mp4` → transcripción + silencios (IA local).
- Revisa fotogramas para saber qué pasa en pantalla.
- Escribe `remotion/src/ediciones/X.json` (cortes, zooms, subtítulos, capítulos, memes).
- Copia el video y los memes usados a `remotion/public/`.
- Renderiza en `videos_finales/` y mueve la grabación a `grabaciones/procesadas/`.

## Carpetas
| Carpeta | Contenido |
|---|---|
| `brand/` | logos, identidad |
| `memes/sfx/<etiqueta>/` | efectos de sonido (error, exito, incomodo, revelacion, ironia, transicion, hispano) |
| `memes/imagenes/`, `memes/clips/` | reacciones y clips (pantalla verde) |
| `memes/catalogo.json` | lista etiquetada que usa Antigravity para elegir memes |
| `recursos/emotes_y_poses/` | avatar 3D de Viper.io para overlays: 8 clips `WebM` alfa, 8 `MP4` fondo verde, 25 poses `PNG` transparentes, `CATALOGO.md` y `catalogo.json` |
| `grabaciones/nuevas` → `procesadas` | grabaciones de OBS |
| `videos_finales/` | resultados |

## Previsualizar / renderizar a mano
```powershell
cd remotion
npx.cmd remotion studio          # vista previa en el navegador
npx.cmd remotion render Youtube ..\videos_finales\salida.mp4 --props=src/ediciones/X.props.json
```
(`X.props.json` = `{"edicion": <contenido de X.json>, "vertical": false}`; para Short usa `Short` y `"vertical": true`.)

## Agregar memes
- `python scripts/descargar_memes.py` (edita la lista `SET` para agregar más búsquedas).
- O suelta archivos en `memes/...` y pide a Antigravity que actualice el catálogo.
