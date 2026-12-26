#!/usr/bin/env node
/**
 * Walter Romero Studio — Grabador Portable en Sandbox Xvfb para Video 10 ("Complejo Balístico Horizon")
 *
 * Ejecutar SIEMPRE dentro de Xvfb (NUNCA toca la pantalla real :0.0 del usuario):
 *   xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v10_sandbox.mjs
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
  process.env.OUT_DIR || path.join(process.env.VIDEOS_DIR || path.join(os.homedir(), 'VIDEOSVIPERIO'), '10_Armas_Que_No_Deberian_Existir/grabaciones')
);
const REC_SH = path.join(STUDIO_DIR, '.agents/skills/grabar-viper-io/scripts/grabar_pantalla.sh');

const VDISP = process.env.DISPLAY;
if (!VDISP || VDISP === ':0' || VDISP === ':0.0') {
  console.error('BLOQUEADO: no se permite grabar sobre el escritorio activo:', VDISP);
  console.error('Usa: xvfb-run -a -s "-screen 0 1280x808x24" node scripts/linux/record_v10_sandbox.mjs');
  process.exit(1);
}

function findChrome() {
  if (process.env.CHROME_BIN && fs.existsSync(process.env.CHROME_BIN)) return process.env.CHROME_BIN;
  for (const cand of ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser']) {
    if (fs.existsSync(cand)) return cand;
  }
  return execSync('which google-chrome google-chrome-stable chromium chromium-browser 2>/dev/null | head -n 1', { encoding: 'utf8' }).trim();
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
const MAP_SLUG = maps.m10?.slug || 'v10-armas-100-rebotes';
fs.mkdirSync(OUT_DIR, { recursive: true });

function startRec(filename, seconds, borderless = true) {
  const out = path.join(OUT_DIR, filename);
  const proc = spawn('bash', [REC_SH, out, String(seconds)], {
    env: {
      ...process.env, DISPLAY: VDISP, FPS: '30', AUDIO: '0',
      GRAB_SIZE: '1280x720', GRAB_OFFSET: borderless ? '0,88' : '0,0',
    },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  return new Promise(resolve => proc.on('close', code => resolve({ code, out })));
}

async function waitLoaded(page) {
  await page.waitForFunction(() => {
    const txt = document.body.innerText || '';
    return !txt.includes('Descargando') && !txt.includes('Construyendo') && !txt.includes('Preparando') && !txt.includes('Cargando');
  }, { timeout: 40000 }).catch(() => {});
  await page.waitForTimeout(4200);
}

async function smoothDragLook(page, dxTotal, dyTotal, steps = 16, stepMs = 28) {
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
  const b = await chromium.launch({
    executablePath: CHROME_BIN, headless: false,
    args: [
      `--window-size=1280,${winH}`, '--window-position=0,0', '--no-first-run', '--no-default-browser-check',
      '--disable-dev-shm-usage', '--autoplay-policy=no-user-gesture-required',
      '--use-gl=angle', '--use-angle=gl-egl', '--enable-webgl', '--ignore-gpu-blocklist',
    ],
  });
  const ctx = await b.newContext({ viewport: borderless ? { width: 1280, height: 720 } : null });
  const p = await ctx.newPage();
  await p.goto(`${WEB_URL}/`, { waitUntil: 'domcontentloaded' });
  await p.evaluate((a) => {
    localStorage.setItem('veta.auth', JSON.stringify(a));
    localStorage.setItem('playerName', a.user?.displayName || a.user?.username || 'Studio');
  }, auth);
  return { b, p };
}

async function openWeaponAdvanced(page, weaponName) {
  await page.evaluate((wName) => {
    const s = Array.from(document.querySelectorAll('summary')).find(el => /Armas/i.test(el.textContent || ''));
    if (s && s.parentElement && !s.parentElement.open) s.click();
    const card = Array.from(document.querySelectorAll('div[draggable="true"]')).find(c => (c.textContent || '').trim() === wName);
    if (card) { card.scrollIntoView({ block: 'center' }); card.click(); }
  }, weaponName);
  await page.waitForTimeout(550);
  await page.getByRole('button', { name: 'Config. Avanzada' }).click();
  await page.waitForTimeout(700);
}

async function setAwcInput(page, { key, labelRx, value, isCheck }) {
  return page.evaluate(({ key, labelRx, value, isCheck }) => {
    const root = document.querySelector('#awc-properties-container') || document.body;
    let inp = key ? root.querySelector(`[data-key="${key}"]`) : null;
    if (!inp && labelRx) {
      const rx = new RegExp(labelRx, 'i');
      const els = Array.from(root.querySelectorAll('label, span, div')).filter(el => el.children.length === 0 && rx.test((el.textContent || '').trim()));
      for (const l of els) {
        const cand = l.parentElement?.querySelector('input, select') || l.parentElement?.parentElement?.querySelector('input, select');
        if (cand) { inp = cand; break; }
      }
    }
    if (!inp) return false;
    inp.scrollIntoView({ block: 'nearest' });
    if (isCheck) { if (inp.checked !== Boolean(value)) inp.click(); }
    else { inp.value = String(value); inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); }
    return true;
  }, { key, labelRx, value, isCheck });
}

async function equipAndCloseAwc(page, slotKey) {
  await page.locator('#awc-equip-btn').click(); await page.waitForTimeout(450);
  await page.locator('#awc-close-btn').click().catch(() => {}); await page.waitForTimeout(350);
  await page.keyboard.press('e'); await page.waitForTimeout(350);
  await page.keyboard.press(slotKey); await page.waitForTimeout(300);
  await page.locator('.inventory-slot').nth(Number(slotKey) - 1).click().catch(() => {});
  await page.waitForTimeout(350);
}

async function main() {
  console.log(`=== GRABANDO V10 EN SANDBOX (${VDISP}) -> ${OUT_DIR} ===`);

  // Toma 1: Barra de Chrome visible + 5 armas base + Propiedades del arma
  {
    const { b, p } = await launchSandboxChrome(false);
    await p.goto(`${WEB_URL}/editor/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    await p.mouse.click(640, 360);
    await p.keyboard.down('w'); await p.waitForTimeout(450); await p.keyboard.up('w');
    const done1 = startRec('01_chrome_y_5_armas.mkv', 20, false);
    await p.waitForTimeout(3800);
    await p.keyboard.press('e'); await p.waitForTimeout(1000);
    await p.evaluate(() => {
      const s = Array.from(document.querySelectorAll('summary')).find(el => /Armas/i.test(el.textContent || ''));
      if (s && s.parentElement && !s.parentElement.open) s.click();
    });
    await p.waitForTimeout(4200);
    await openWeaponAdvanced(p, 'Pistola');
    await p.waitForTimeout(5500);
    await p.locator('#awc-close-btn').click().catch(() => {});
    await p.keyboard.press('e');
    console.log('V10 TOMA 1 DONE:', (await done1).code);
    await b.close();
  }

  // Tomas 2-6: 1280x720 sin bordes (GRAB_OFFSET=0,88)
  {
    const { b, p } = await launchSandboxChrome(true);
    await p.goto(`${WEB_URL}/editor/${MAP_SLUG}`, { waitUntil: 'domcontentloaded' });
    await waitLoaded(p);
    await p.mouse.click(640, 360);
    await p.keyboard.down('w'); await p.waitForTimeout(450); await p.keyboard.up('w');

    // Toma 2: UI MuzzleEditor disparando 3D + Rebotes=100 + Bomba al impacto + EFECTOS
    await p.keyboard.press('e'); await p.waitForTimeout(500);
    await openWeaponAdvanced(p, 'Pistola');
    const done2 = startRec('02_muzzle_blast_y_100_rebotes_ui.mkv', 26, true);
    await p.locator('#awc-muzzle-tab').click().catch(() => {}); await p.waitForTimeout(1200);
    for (let k = 0; k < 4; k++) { await p.locator('#awc-muzzle-test').click().catch(() => {}); await p.waitForTimeout(900); }
    await p.locator('[data-tab="PROYECTIL"]').click(); await p.waitForTimeout(500);
    await setAwcInput(p, { key: 'rebote', value: true, isCheck: true }); await p.waitForTimeout(400);
    await setAwcInput(p, { labelRx: 'Rebotes antes de desaparecer|maxBounces', value: 100 });
    await setAwcInput(p, { labelRx: 'Velocidad del proyectil', value: 45 });
    await setAwcInput(p, { labelRx: 'Bomba al impacto', value: true, isCheck: true }); await p.waitForTimeout(400);
    await setAwcInput(p, { labelRx: 'Radio', value: 15 });
    await setAwcInput(p, { labelRx: 'Daño', value: 500 });
    await setAwcInput(p, { labelRx: 'Impactos', value: 8 });
    await p.waitForTimeout(3000);
    await p.locator('[data-tab="EFECTOS"]').click(); await p.waitForTimeout(500);
    await setAwcInput(p, { labelRx: 'Proyectil en vuelo', value: 'comet' });
    await setAwcInput(p, { labelRx: 'Salida del cañón', value: 'plasma' });
    await setAwcInput(p, { labelRx: 'Línea de trayectoria|Estela', value: true, isCheck: true });
    await p.waitForTimeout(5000);
    console.log('V10 TOMA 2 DONE:', (await done2).code);

    // Equipar Pistola 100 rebotes -> Slot 6 y grabar Toma 3
    await equipAndCloseAwc(p, '6');
    const done3 = startRec('03_pistola_100_rebotes_accion.mkv', 26, true);
    await p.waitForTimeout(500);
    for (let i = 0; i < 8; i++) {
      await p.mouse.click(640, 360); await p.waitForTimeout(240);
      await p.mouse.click(640, 360); await p.waitForTimeout(240);
      await p.mouse.click(640, 360); await p.waitForTimeout(260);
      await p.keyboard.down(i % 2 === 0 ? 'd' : 'a'); await p.waitForTimeout(420); await p.keyboard.up(i % 2 === 0 ? 'd' : 'a');
      await smoothDragLook(p, i % 2 === 0 ? 85 : -90, 0, 8, 22);
    }
    await p.waitForTimeout(3000);
    console.log('V10 TOMA 3 DONE:', (await done3).code);

    // Equipar Escopeta Rocket-Jump -> Slot 7 y grabar Toma 4
    await p.keyboard.press('e'); await p.waitForTimeout(450);
    await openWeaponAdvanced(p, 'Escopeta');
    await p.locator('[data-tab="PROYECTIL"]').click(); await p.waitForTimeout(350);
    await setAwcInput(p, { labelRx: 'Bomba al impacto', value: true, isCheck: true }); await p.waitForTimeout(250);
    await setAwcInput(p, { labelRx: 'Radio', value: 18 });
    await setAwcInput(p, { labelRx: 'Daño', value: 450 });
    await p.locator('[data-tab="MOVIMIENTO"]').click(); await p.waitForTimeout(350);
    await setAwcInput(p, { labelRx: 'Impulso.*arriba|Up', value: 18 });
    await setAwcInput(p, { labelRx: 'Impulso.*atrás|Back', value: 6 });
    await p.locator('[data-tab="EFECTOS"]').click(); await p.waitForTimeout(350);
    await setAwcInput(p, { labelRx: 'Proyectil en vuelo', value: 'solar' });
    await setAwcInput(p, { labelRx: 'Salida del cañón', value: 'burst' });
    await equipAndCloseAwc(p, '7');

    const done4 = startRec('04_escopeta_rocket_jump.mkv', 24, true);
    await p.waitForTimeout(500);
    for (let j = 0; j < 6; j++) {
      await p.keyboard.press('Space'); await p.waitForTimeout(160);
      await p.mouse.click(640, 360); await p.waitForTimeout(450);
      await p.mouse.click(640, 360);
      await p.keyboard.down(j % 2 === 0 ? 'w' : 'd'); await p.waitForTimeout(750); await p.keyboard.up(j % 2 === 0 ? 'w' : 'd');
      await smoothDragLook(p, j % 2 === 0 ? 75 : -85, 0, 8, 22);
      await p.waitForTimeout(900);
    }
    await p.waitForTimeout(2000);
    console.log('V10 TOMA 4 DONE:', (await done4).code);

    // Equipar Francotirador -> Slot 8 y grabar Toma 5 (mira + rueda emotes)
    await p.keyboard.press('e'); await p.waitForTimeout(450);
    await openWeaponAdvanced(p, 'Francotirador');
    await equipAndCloseAwc(p, '8');

    const done5 = startRec('05_sniper_x16_vfx_y_emote.mkv', 24, true);
    await p.waitForTimeout(1800);
    await p.mouse.down({ button: 'right' }); await p.waitForTimeout(3200);
    await p.mouse.click(640, 360); await p.waitForTimeout(2400);
    await p.mouse.click(640, 360); await p.waitForTimeout(2400);
    await p.mouse.up({ button: 'right' }); await p.waitForTimeout(1200);
    await p.keyboard.down('b'); await p.waitForTimeout(2600);
    await p.mouse.click(640, 290); await p.keyboard.up('b');
    await p.waitForTimeout(5500);
    console.log('V10 TOMA 5 DONE:', (await done5).code);

    // Toma 6: Recorrido exterior del Campus Balístico, torre 145m y césped 3D
    await p.keyboard.press('9'); await p.waitForTimeout(300);
    const done6 = startRec('06_aerea_campus_y_rotondas.mkv', 22, true);
    await p.keyboard.down('w'); await p.waitForTimeout(5500); await p.keyboard.up('w');
    await smoothDragLook(p, 200, 0, 18, 32);
    await p.keyboard.down('w'); await p.waitForTimeout(5500); await p.keyboard.up('w');
    await smoothDragLook(p, -160, 0, 16, 32);
    await p.keyboard.down('w'); await p.waitForTimeout(4500); await p.keyboard.up('w');
    console.log('V10 TOMA 6 DONE:', (await done6).code);

    await b.close();
  }
  console.log('=== TODAS LAS TOMAS DE V10 COMPLETADAS ===');
}

main().catch(e => { console.error(e); process.exit(1); });
