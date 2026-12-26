#!/usr/bin/env node
/**
 * Walter Romero Studio — Grabador Portable en Sandbox Xvfb para Video 11 ("Costa Metrópolis 432 km/h")
 *
 * Ejecutar SIEMPRE dentro de Xvfb (NUNCA toca la pantalla real :0.0 del usuario):
 *   xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v11_sandbox.mjs
 *
 * Variables de entorno opcionales:
 *   VIPER_REPO    (default: $HOME/ViperIO/THREE-game)
 *   VIPER_WEB_URL (default: http://127.0.0.1:4178)
 *   WORK_DIR      (default: <repo>/.work)
 *   OUT_DIR       (default: $HOME/VIDEOSVIPERIO/11_Moto_432kmh_Gravedad_y_Tron/grabaciones)
 *   CHROME_BIN    (auto-detecta google-chrome / chromium)
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, execSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const STUDIO_DIR = path.resolve(__dirname, '../..');
const VIPER_REPO = path.resolve(process.env.VIPER_REPO || path.join(os.homedir(), 'ViperIO/THREE-game'));
const WEB_URL = (process.env.VIPER_WEB_URL || 'http://127.0.0.1:4178').replace(/\/$/, '');
const WORK_DIR = path.resolve(process.env.WORK_DIR || path.join(STUDIO_DIR, '.work'));
const OUT_DIR = path.resolve(
  process.env.OUT_DIR || path.join(process.env.VIDEOS_DIR || path.join(os.homedir(), 'VIDEOSVIPERIO'), '11_Moto_432kmh_Gravedad_y_Tron/grabaciones')
);
const REC_SH = path.join(STUDIO_DIR, '.agents/skills/grabar-viper-io/scripts/grabar_pantalla.sh');

const VDISP = process.env.DISPLAY;
if (!VDISP || VDISP === ':0' || VDISP === ':0.0') {
  console.error('BLOQUEADO: no se permite grabar sobre el escritorio activo:', VDISP);
  console.error('Usa: xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v11_sandbox.mjs');
  process.exit(1);
}

function findChrome() {
  if (process.env.CHROME_BIN && fs.existsSync(process.env.CHROME_BIN)) return process.env.CHROME_BIN;
  for (const cand of ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser']) {
    if (fs.existsSync(cand)) return cand;
  }
  try {
    return execSync('which google-chrome google-chrome-stable chromium chromium-browser 2>/dev/null | head -n 1', { encoding: 'utf8' }).trim();
  } catch {
    throw new Error('No se encontró google-chrome ni chromium. Define CHROME_BIN=/ruta/a/chrome');
  }
}

const require = createRequire(path.join(VIPER_REPO, 'package.json'));
const { chromium } = require('playwright-core');
const CHROME_BIN = findChrome();

const authPath = path.join(WORK_DIR, 'studio_auth.json');
const mapsPath = path.join(WORK_DIR, 'studio_maps.json');
if (!fs.existsSync(authPath) || !fs.existsSync(mapsPath)) {
  console.error('Falta sesión/mapas locales. Ejecuta primero: node scripts/linux/build_aaa_worlds.mjs');
  process.exit(1);
}
const auth = JSON.parse(fs.readFileSync(authPath, 'utf8'));
const maps = JSON.parse(fs.readFileSync(mapsPath, 'utf8'));
const MAP_SLUG = maps.m11?.slug || 'v11-moto-432kmh-loop-tron';
fs.mkdirSync(OUT_DIR, { recursive: true });

function startRec(filename, seconds, borderless = true) {
  const out = path.join(OUT_DIR, filename);
  const proc = spawn('bash', [REC_SH, out, String(seconds)], {
    env: {
      ...process.env,
      DISPLAY: VDISP,
      FPS: '30',
      AUDIO: '0',
      GRAB_SIZE: '1280x720',
      GRAB_OFFSET: borderless ? '0,88' : '0,0',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  const done = new Promise(resolve => proc.on('close', code => resolve({ code, out })));
  return { proc, done, out };
}

async function waitLoaded(page) {
  await page.waitForFunction(() => {
    const txt = document.body.innerText || '';
    return !txt.includes('Descargando') && !txt.includes('Construyendo') && !txt.includes('Preparando') && !txt.includes('Cargando');
  }, { timeout: 40000 }).catch(() => {});
  await page.waitForTimeout(4200);
}

async function smoothDragLook(page, dxTotal, dyTotal, steps = 18, stepMs = 30) {
  const cx = 640, cy = 360;
  await page.mouse.move(cx, cy);
  await page.mouse.down({ button: 'right' });
  for (let i = 1; i <= steps; i++) {
    await page.mouse.move(cx + (dxTotal * i) / steps, cy + (dyTotal * i) / steps);
    await page.waitForTimeout(stepMs);
  }
  await page.mouse.up({ button: 'right' });
}

async function launchSandboxChrome(borderless) {
  const winH = borderless ? 808 : 720;
  const args = [
    `--window-size=1280,${winH}`,
    '--window-position=0,0',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-dev-shm-usage',
    '--autoplay-policy=no-user-gesture-required',
    '--use-gl=angle',
    '--use-angle=gl-egl',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
  ];
  const b = await chromium.launch({ executablePath: CHROME_BIN, headless: false, args });
  const ctx = await b.newContext({ viewport: borderless ? { width: 1280, height: 720 } : null });
  const p = await ctx.newPage();
  await p.goto(`${WEB_URL}/`, { waitUntil: 'domcontentloaded' });
  await p.evaluate((a) => {
    localStorage.setItem('veta.auth', JSON.stringify(a));
    localStorage.setItem('playerName', a.user?.displayName || a.user?.username || 'Studio');
  }, auth);
  return { b, p };
}

async function mountCenterBike(page) {
  await page.mouse.click(640, 360);
  await page.waitForTimeout(300);
  await page.keyboard.press('f');
  await page.waitForTimeout(550);
  const ok = await page.evaluate(() => {
    const hud = document.getElementById('motorbike-hud');
    const txt = document.body.innerText || '';
    return (hud && hud.style.display !== 'none') || txt.includes('MOTORBIKE') || txt.includes('COMBUSTIBLE');
  });
  console.log('  [V11] Mount center bike:', ok);
  return ok;
}

async function main() {
  console.log(`=== GRABANDO V11 EN SANDBOX (${VDISP}) -> ${OUT_DIR} ===`);

  // Toma 1: Barra de Chrome visible (micro-disparador "en el navegador") + parrilla de salida
  {
    const { b, p } = await launchSandboxChrome(false);
    await p.goto(`${WEB_URL}/play/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    const rec1 = startRec('01_chrome_vista_y_79kmh.mkv', 20, false);
    await p.waitForTimeout(1600);
    await p.mouse.click(640, 360);
    await p.keyboard.down('a'); await p.keyboard.down('w');
    await p.waitForTimeout(480);
    await p.keyboard.up('a'); await p.keyboard.up('w');
    await p.keyboard.press('f'); await p.waitForTimeout(500);
    await p.keyboard.down('w'); await p.waitForTimeout(11000);
    await smoothDragLook(p, 140, -15, 16, 30);
    await p.waitForTimeout(3500);
    await p.keyboard.up('w');
    console.log('V11 TOMA 1 DONE:', (await rec1.done).code);
    await b.close();
  }

  // Tomas 2-5: 1280x720 sin bordes (GRAB_OFFSET=0,88)
  {
    const { b, p } = await launchSandboxChrome(true);

    // Toma 2: Aceleración extrema hacia loop vertical + líneas de velocidad + choque/explosión
    await p.goto(`${WEB_URL}/play/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    await mountCenterBike(p);
    const rec2 = startRec('02_moto_432kmh_loop_y_tron.mkv', 32, true);
    await p.waitForTimeout(500);
    await p.keyboard.down('w');
    await p.waitForTimeout(1400);
    await p.keyboard.down('a'); await p.waitForTimeout(160); await p.keyboard.up('a');
    await p.waitForTimeout(12000);
    await p.keyboard.down('d'); await p.waitForTimeout(1800); await p.keyboard.up('d');
    await p.waitForTimeout(7000);
    await p.keyboard.down('a'); await p.waitForTimeout(900); await p.keyboard.up('a');
    await p.keyboard.down('d'); await p.waitForTimeout(1100); await p.keyboard.up('d');
    await p.waitForTimeout(6500);
    await p.keyboard.up('w');
    console.log('V11 TOMA 2 DONE:', (await rec2.done).code);

    // Toma 3: Trucos aéreos (+PTS HUD), estelas/Muro Tron y 2 asientos (tecla R + giro 85°)
    await p.goto(`${WEB_URL}/play/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    await mountCenterBike(p);
    const rec3 = startRec('03_tron_wall_trucos_y_2_asientos.mkv', 28, true);
    await p.keyboard.down('w'); await p.waitForTimeout(2400);
    for (let k = 0; k < 3; k++) {
      await p.keyboard.down(k % 2 === 0 ? 'a' : 'd');
      await p.waitForTimeout(650);
      await p.keyboard.press('Space');
      await p.waitForTimeout(1150);
      await p.keyboard.up(k % 2 === 0 ? 'a' : 'd');
      await p.waitForTimeout(1300);
    }
    await p.keyboard.up('w'); await p.waitForTimeout(200);
    await p.keyboard.press('r'); await p.waitForTimeout(700);
    await smoothDragLook(p, 260, -10, 18, 30); await p.waitForTimeout(1400);
    await smoothDragLook(p, -440, 8, 22, 30); await p.waitForTimeout(1400);
    await p.keyboard.press('r'); await p.waitForTimeout(450);
    await p.keyboard.down('w'); await p.waitForTimeout(2600);
    await p.keyboard.press('Space'); await p.waitForTimeout(3500);
    await p.keyboard.up('w');
    console.log('V11 TOMA 3 DONE:', (await rec3.done).code);

    // Toma 4: Rescate aéreo CircuitRecovery (lakitu.glb 118 KB)
    await p.goto(`${WEB_URL}/play/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    await mountCenterBike(p);
    const rec4 = startRec('04_rescate_lakitu_118kb.mkv', 24, true);
    await p.keyboard.down('w'); await p.waitForTimeout(1600);
    await p.keyboard.down('d'); await p.waitForTimeout(1150); await p.keyboard.up('d');
    await p.waitForTimeout(2400); await p.keyboard.up('w');
    await p.waitForTimeout(10500);
    await p.keyboard.down('w'); await p.waitForTimeout(5500); await p.keyboard.up('w');
    console.log('V11 TOMA 4 DONE:', (await rec4.done).code);

    // Toma 5: Parrilla de 3 motos + calles urbanas (sin colocar bloques -> slot 9 vacío)
    await p.goto(`${WEB_URL}/editor/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    await p.keyboard.press('9'); await p.waitForTimeout(300);
    const rec5 = startRec('05_aerea_loop_peralte_y_cierre.mkv', 28, true);
    await p.waitForTimeout(2500);
    await smoothDragLook(p, 160, -10, 20, 35);
    await p.keyboard.down('d'); await p.waitForTimeout(4500); await p.keyboard.up('d');
    await smoothDragLook(p, -260, 10, 24, 35);
    await p.keyboard.down('w'); await p.waitForTimeout(5000); await p.keyboard.up('w');
    await smoothDragLook(p, 220, -10, 20, 35);
    await p.waitForTimeout(4000);
    console.log('V11 TOMA 5 DONE:', (await rec5.done).code);

    await b.close();
  }
  console.log('=== TODAS LAS TOMAS DE V11 COMPLETADAS ===');
}

main().catch(e => { console.error(e); process.exit(1); });
