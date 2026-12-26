# Guía Técnica de Grabación en Sandbox Aislado (`Xvfb` + GPU WebGL2 + VAAPI)

Esta técnica permite automatizar pruebas, capturas y grabaciones completas de **Viper.io** en Linux **sin abrir ninguna ventana sobre el escritorio activo (`DISPLAY=:0.0`)** ni secuestrar el teclado o el ratón del usuario.

---

## 1. Por qué usamos `1280×808` + `GRAB_OFFSET=0,88`

Dentro de un display virtual `Xvfb` sin gestor de ventanas (sin XFCE/GNOME), Chrome dibuja su barra superior (pestañas + URL) en los **88 píxeles superiores (`y = 0..87`)** y el viewport real WebGL ocupa exactamente los `1280×720` píxeles inferiores (`y = 88..807`):

- **Toma con micro-disparador de navegador (barra de Chrome visible):**
  - Ventana Chrome: `--window-size=1280,720`
  - Captura FFmpeg: `GRAB_SIZE=1280x720 GRAB_OFFSET=0,0`
  - Resultado: barra de URL limpia arriba, **cero barra de tareas del sistema operativo**.
- **Tomas de acción cinematográfica (100 % sin bordes):**
  - Display virtual: `xvfb-run -a -s "-screen 0 1280x808x24"`
  - Ventana Chrome: `--window-size=1280,808` + Playwright `viewport: { width: 1280, height: 720 }`
  - Captura FFmpeg: `GRAB_SIZE=1280x720 GRAB_OFFSET=0,88`
  - Resultado: **1280×720 nativo puro del canvas 3D**, sin barra de URL, sin bordes, sin recortar ni deformar la relación `16:9`.

---

## 2. Flags de Chrome para WebGL2 por Hardware en `Xvfb`

### Intel (UHD / Iris Xe) y AMD (Mesa DRI `/dev/dri/renderD128`)
```text
--use-gl=angle --use-angle=gl-egl --enable-webgl --ignore-gpu-blocklist --disable-dev-shm-usage
```
Verifica qué GPU está renderizando dentro del sandbox:
```bash
xvfb-run -a -s "-screen 0 1280x720x24" node -e '
const { chromium } = require("playwright-core");
(async () => {
  const b = await chromium.launch({
    executablePath: "/usr/bin/google-chrome", headless: false,
    args: ["--window-size=1280,720","--disable-dev-shm-usage","--use-gl=angle","--use-angle=gl-egl","--enable-webgl","--ignore-gpu-blocklist"]
  });
  const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  const r = await p.evaluate(() => {
    const g = document.createElement("canvas").getContext("webgl2");
    const e = g && g.getExtension("WEBGL_debug_renderer_info");
    return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : "NO_WEBGL";
  });
  console.log("DISPLAY:", process.env.DISPLAY, "| GPU:", r);
  await b.close();
})();
'
```

### Equipos sin GPU Linux / servidores headless (CPU fallback)
Reemplaza `--use-angle=gl-egl` por `--use-angle=swiftshader` (más lento en FPS, útil para capturas estáticas o pruebas funcionales).

---

## 3. Captura con `grabar_pantalla.sh`

El script `.agents/skills/grabar-viper-io/scripts/grabar_pantalla.sh` soporta variables de entorno portables:

```bash
DISPLAY="$DISPLAY" FPS=30 AUDIO=0 GRAB_SIZE=1280x720 GRAB_OFFSET=0,88 \
  bash .agents/skills/grabar-viper-io/scripts/grabar_pantalla.sh salida.mkv 25
```

- Si `/dev/dri/renderD128` y `h264_vaapi` están operativos, codifica por hardware (`-c:v h264_vaapi -qp 18`).
- En caso contrario, cambia automáticamente a `-c:v libx264 -preset ultrafast -crf 17`.

---

## 4. Trucos Clave al Automatizar Viper.io con Playwright

1. **Autenticación instantánea:** inyectar `localStorage.setItem('veta.auth', JSON.stringify(auth))` antes de abrir `/editor/<slug>` o `/play/<slug>`.
2. **Armas (`AdvancedWeaponConfigPanel`):**
   - Expandir `<summary>Armas</summary>`, pulsar la tarjeta del arma y luego el botón `Config. Avanzada`.
   - `#awc-equip-btn` equipa el arma en el primer hueco libre del hotbar (slots `6`, `7`, `8`).
   - **Siempre activar explícitamente la tecla del slot (`6`/`7`/`8`)** antes de hacer clic izquierdo; de lo contrario, el slot `1` (Pared) coloca bloques o abre el Inspector.
3. **Motocicletas (`VehicleSystem` / `MotorbikePhysics`):**
   - `FORWARD = (0, 0, -1)` → rotar `rot.y = Math.PI` si la recta apunta hacia `+Z`.
   - **`W` acelera; `Shift` es freno/drift (NO turbo).**
   - `F` sube/baja, `Space` salta, `W`/`S`/`A`/`D` en el aire hacen flips y giros 360°, `R` cambia al 2º asiento de pasajero.
4. **Rescate aéreo (`CircuitRecovery` — `lakitu.glb` 118 KB):**
   - El `checkpoint_collision` debe incluir `logicProperties.roadId` apuntando al `uuid` del `road_track`, más `recovery.enabled = true` y `recovery.helper = true`.
   - Se pueden colocar volúmenes `interactive_collision` (`isTraversable: true`, `recoveryCircuitId`, `recoveryVehicle: "carry"`) en los bordes para disparos deterministas en grabaciones.
5. **Nunca abrir dos instancias de Chrome simultáneas** en equipos con ≤ 4 GB de RAM.
