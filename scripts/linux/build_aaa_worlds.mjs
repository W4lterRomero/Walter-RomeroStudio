#!/usr/bin/env node
/**
 * Walter Romero Studio — Generador Portable de Mundos AAA para Viper.io
 *
 * Crea o actualiza en tu instancia local de Viper.io dos mundos completos de demostración:
 *  1) V11: "V11 Costa Metrópolis 432km/h" (1200×1200 m)
 *     - Red urbana nativa (CityStreetNetwork) con 3 rotondas con césped 3D y fuentes de cáusticas,
 *       avenidas, intersecciones, pasos de cebra y aceras.
 *     - Autopista elevada con viaductos de doble pilar (bent), túnel abovedado (arch),
 *       barreras de acero, loop vertical de 40 m, peralte de 85°, corte de salto,
 *       rascacielos multicapa, tribunas, pórticos, 3 motos y rescate Lakitu 118 KB.
 *  2) V10: "V10 Complejo Balístico Horizon" (800×800 m)
 *     - Campus táctico con 2 rotondas, avenidas, canales de agua (shader_pool),
 *       jardines de césped 3D, galería de rebotes con deflectores angulados,
 *       holograma 3D, escudo de energía, haces de luz volumétricos, pasarelas rocket-jump
 *       y torre de francotirador a 145 m con diana gigante para mira x16.
 *
 * Variables de entorno opcionales:
 *   VIPER_API_URL      (default: http://127.0.0.1:8085/api)
 *   WORK_DIR           (default: <repo>/.work)
 *   VIPER_STUDIO_USER  (default: viper_studio_local)
 *   VIPER_STUDIO_EMAIL (default: studio@viper.local)
 *   VIPER_STUDIO_PASS  (default: ViperStudioLocal123!)
 */
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const STUDIO_DIR = path.resolve(__dirname, '../..');
const WORK_DIR = path.resolve(process.env.WORK_DIR || path.join(STUDIO_DIR, '.work'));
fs.mkdirSync(WORK_DIR, { recursive: true });

const API_URL = (process.env.VIPER_API_URL || 'http://127.0.0.1:8085/api').replace(/\/$/, '');
const STUDIO_USER = process.env.VIPER_STUDIO_USER || 'viper_studio_local';
const STUDIO_EMAIL = process.env.VIPER_STUDIO_EMAIL || 'studio@viper.local';
const STUDIO_PASS = process.env.VIPER_STUDIO_PASS || 'ViperStudioLocal123!';

const uid = () => crypto.randomUUID();

async function ensureAuth() {
  const authFile = path.join(WORK_DIR, 'studio_auth.json');
  // 1. Try login first
  let res = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ identifier: STUDIO_EMAIL, email: STUDIO_EMAIL, username: STUDIO_USER, password: STUDIO_PASS }),
  });
  let data = await res.json().catch(() => ({}));
  if (!res.ok) {
    // 2. Register local dev studio account if it does not exist yet
    res = await fetch(`${API_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: STUDIO_USER,
        displayName: 'Viper Studio',
        email: STUDIO_EMAIL,
        password: STUDIO_PASS,
      }),
    });
    data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(`No se pudo iniciar sesión ni registrar cuenta local en ${API_URL}: ${res.status} ${JSON.stringify(data)}`);
    }
  }
  const token = data.session?.token || data.token;
  if (!token) throw new Error(`Respuesta de auth sin token: ${JSON.stringify(data)}`);
  fs.writeFileSync(authFile, JSON.stringify(data, null, 2), 'utf8');
  console.log(`✅ Sesión local lista en ${authFile} (usuario: ${data.user?.username || STUDIO_USER})`);
  return { auth: data, token };
}

// --- Port exacto del divisor de calles, intersecciones y rotondas de CityStreetNetwork.ts ---
const EPS = 1e-6;
const dist2 = (a, b) => Math.hypot(b.x - a.x, b.z - a.z);
const cross2 = (x, z, u, v) => x * v - z * u;
const ptKey = (p) => `${Math.round(p.x * 1e5)},${Math.round(p.z * 1e5)}`;
const frac2 = (s, p) => {
  const x = s.b.x - s.a.x, z = s.b.z - s.a.z;
  return ((p.x - s.a.x) * x + (p.z - s.a.z) * z) / (x * x + z * z);
};
const at2 = (s, t) => ({ x: s.a.x + (s.b.x - s.a.x) * t, z: s.a.z + (s.b.z - s.a.z) * t });
const addCut = (cuts, t) => { if (t > EPS && t < 1 - EPS) cuts.push(t); };

function buildCleanCityNetwork({ cellSize = 40, width = 11, sidewalk = 2.2, rawStreets = [], roundabouts = [] }) {
  const rings = roundabouts.map(r => ({
    center: r.center, radius: r.radius, width: r.width ?? width, sidewalk: r.sidewalk ?? sidewalk,
  }));
  const streets = rawStreets
    .filter(s => dist2(s.a, s.b) > 0.5)
    .map(s => ({ a: s.a, b: s.b, width: s.width ?? width, sidewalk: s.sidewalk ?? sidewalk }));

  const cuts = streets.map(() => [0, 1]);
  for (let i = 0; i < streets.length; i++) {
    const a = streets[i];
    for (let j = i + 1; j < streets.length; j++) {
      const b = streets[j];
      const dx = a.b.x - a.a.x, dz = a.b.z - a.a.z;
      const ex = b.b.x - b.a.x, ez = b.b.z - b.a.z;
      const x = b.a.x - a.a.x, z = b.a.z - a.a.z;
      const den = cross2(dx, dz, ex, ez);
      if (Math.abs(den) < EPS) {
        if (Math.abs(cross2(x, z, dx, dz)) < EPS) {
          for (const p of [b.a, b.b]) addCut(cuts[i], frac2(a, p));
          for (const p of [a.a, a.b]) addCut(cuts[j], frac2(b, p));
        }
      } else {
        const t = cross2(x, z, ex, ez) / den;
        const u = cross2(x, z, dx, dz) / den;
        if (t >= -EPS && t <= 1 + EPS && u >= -EPS && u <= 1 + EPS) {
          addCut(cuts[i], t);
          addCut(cuts[j], u);
        }
      }
    }
    for (const ring of rings) {
      const dx = a.b.x - a.a.x, dz = a.b.z - a.a.z;
      const fx = a.a.x - ring.center.x, fz = a.a.z - ring.center.z;
      const sq = dx * dx + dz * dz;
      const dot = fx * dx + fz * dz;
      const disc = dot * dot - sq * (fx * fx + fz * fz - ring.radius ** 2);
      if (disc >= 0) {
        const rt = Math.sqrt(disc);
        addCut(cuts[i], (-dot - rt) / sq);
        addCut(cuts[i], (-dot + rt) / sq);
      }
    }
  }

  const uniq = new Map();
  streets.forEach((s, i) => {
    const ts = cuts[i].sort((p, q) => p - q);
    for (let j = 1; j < ts.length; j++) {
      const a = at2(s, ts[j - 1]), b = at2(s, ts[j]);
      if (dist2(a, b) < 0.25) continue;
      const mid = at2(s, (ts[j - 1] + ts[j]) / 2);
      if (rings.some(r => dist2(mid, r.center) < r.radius - EPS)) continue;
      const id = [ptKey(a), ptKey(b)].sort().join('/');
      if (!uniq.has(id)) uniq.set(id, { a, b, width: s.width, sidewalk: s.sidewalk });
    }
  });

  return { cellSize, width, sidewalk, automaticMarkings: true, streets: [...uniq.values()], roundabouts: rings };
}

const TEX = {
  concrete: '/assets/textures/obj/concrete.png',
  brick: '/assets/textures/obj/brick.png',
  iron: '/assets/textures/obj/hierro.png',
  wood: '/assets/textures/obj/wood.png',
};

const tileCfg = (tileSize = 4) => ({
  fitMode: 'tile', offsetX: 0, offsetY: 0, repeatX: 1, repeatY: 1, rotation: 0, tileSize, patternVariation: false,
});

function box(name, x, y, z, sx, sy, sz, color, { rot = { x: 0, y: 0, z: 0 }, tex = null, tile = 4, opacity = 1, type = 'wall', logic = null } = {}) {
  const o = {
    uuid: uid(), customName: name, type, pos: { x, y, z }, rot,
    originalScale: { x: sx, y: sy, z: sz }, color, opacity,
    texturePath: tex, textureAssetId: null, textureSettings: tex ? tileCfg(tile) : null,
  };
  if (logic) o.logicProperties = logic;
  return o;
}

function cyl(name, x, y, z, r, h, color, { tex = null, tile = 4, opacity = 1, rot = { x: 0, y: 0, z: 0 } } = {}) {
  return {
    uuid: uid(), customName: name, type: 'cylinder', pos: { x, y, z }, rot,
    originalScale: { x: r * 2, y: h, z: r * 2, radius: r }, color, opacity,
    texturePath: tex, textureAssetId: null, textureSettings: tex ? tileCfg(tile) : null,
  };
}

const ramp = (name, x, y, z, sx, sy, sz, color, rotY = 0, tex = TEX.concrete) =>
  box(name, x, y, z, sx, sy, sz, color, { type: 'ramp', rot: { x: 0, y: rotY, z: 0 }, tex, tile: 3 });

const stairs = (name, x, y, z, sx, sy, sz, color, rotY = 0, tex = TEX.iron) =>
  box(name, x, y, z, sx, sy, sz, color, { type: 'stairs', rot: { x: 0, y: rotY, z: 0 }, tex, tile: 2 });

function grass(name, x, y, z, sx, sz, { colorA = '#48b832', colorB = '#1d7524', blades = 16, spacing = 0.85, hMin = 0.28, hMax = 0.65 } = {}) {
  return box(name, x, y, z, sx, 0.25, sz, 0x2e7d32, {
    type: 'grass',
    logic: {
      colorA, colorB, windSpeed: 0.9, windSize: 2.2, windDisplacement: 0.32,
      upBias: 1.6, bladesPerPoint: blades, clusterRadius: 0.45,
      heightMin: hMin, heightMax: hMax, widthMin: 0.08, widthMax: 0.16,
      baseDarkness: 0.55, colorSamples: 4, pointSpacing: spacing,
    },
  });
}

function shaderProp(type, name, x, y, z, sx, sy, sz, color, logic = {}) {
  return {
    uuid: uid(), customName: name, type, pos: { x, y, z }, rot: { x: 0, y: 0, z: 0 },
    originalScale: { x: sx, y: sy, z: sz }, color, opacity: 1,
    logicProperties: { shaderStrength: 1.25, shaderSpeed: 1.0, ...logic },
  };
}

function skyscraper(objs, name, x, z, w, d, h, { style = 'glass', accent = 0x38bdf8, rotY = 0 } = {}) {
  const podiumH = Math.min(8, h * 0.18);
  const coreTex = style === 'brick' ? TEX.brick : style === 'steel' ? TEX.iron : TEX.concrete;
  const coreColor = style === 'brick' ? 0xb5674b : style === 'steel' ? 0x3b4859 : 0xcbd5e1;
  const glassColor = style === 'warm' ? 0x1e3a5f : style === 'gold' ? 0x2a3b4c : 0x172c47;
  const rot = { x: 0, y: rotY, z: 0 };

  objs.push(box(`${name}_podium`, x, podiumH / 2, z, w + 2.4, podiumH, d + 2.4, 0x94a3b8, { tex: TEX.concrete, tile: 5, rot }));
  const mainH = h - podiumH;
  objs.push(box(`${name}_core`, x, podiumH + mainH / 2, z, w * 0.88, mainH, d * 0.88, coreColor, { tex: coreTex, tile: 6, rot }));
  objs.push(box(`${name}_glass`, x, podiumH + mainH * 0.52, z, w * 0.96, mainH * 0.84, d * 0.96, glassColor, { opacity: 0.44, rot }));
  const crownH = Math.max(4, h * 0.14);
  objs.push(box(`${name}_crown`, x, h + crownH / 2, z, w * 0.62, crownH, d * 0.62, 0x334155, { tex: TEX.iron, tile: 4, rot }));
  objs.push(box(`${name}_trim`, x, h + crownH + 0.45, z, w * 0.66, 0.9, d * 0.66, accent, { rot }));
  if (h >= 42) objs.push(cyl(`${name}_spire`, x, h + crownH + 7, z, 0.35, 13, 0xe2e8f0, { tex: TEX.iron, tile: 2 }));
}

function tree(objs, x, z, scale = 1.0) {
  const trunkH = 3.2 * scale;
  objs.push(cyl('tree_trunk', x, trunkH / 2, z, 0.32 * scale, trunkH, 0x7c5338, { tex: TEX.wood, tile: 2 }));
  objs.push({
    uuid: uid(), customName: 'tree_canopy_low', type: 'sphere',
    pos: { x, y: trunkH + 1.3 * scale, z }, rot: { x: 0, y: 0, z: 0 },
    originalScale: { x: 3.4 * scale, y: 2.5 * scale, z: 3.4 * scale, radius: 1.7 * scale },
    color: 0x2d6a3e, opacity: 1,
  });
  objs.push({
    uuid: uid(), customName: 'tree_canopy_top', type: 'sphere',
    pos: { x: x + 0.35 * scale, y: trunkH + 2.6 * scale, z: z - 0.25 * scale }, rot: { x: 0, y: 0, z: 0 },
    originalScale: { x: 2.3 * scale, y: 1.9 * scale, z: 2.3 * scale, radius: 1.15 * scale },
    color: 0x4ca64c, opacity: 1,
  });
}

function streetLamp(objs, x, z, sideDir = 1) {
  objs.push(cyl('lamp_pole', x, 4.2, z, 0.14, 8.4, 0x475569, { tex: TEX.iron, tile: 2 }));
  objs.push(box('lamp_head', x + sideDir * 0.9, 8.35, z, 2.0, 0.22, 0.45, 0xfff3c4, {}));
}

function roundaboutCenterpiece(objs, name, cx, cz, innerR, accent = 0x38bdf8) {
  const lawnSpan = Math.max(8, innerR * 1.15);
  objs.push(grass(`${name}_lawn`, cx, 0.16, cz, lawnSpan, lawnSpan, { blades: 14, spacing: 1.0 }));
  objs.push(cyl(`${name}_curb`, cx, 0.22, cz, innerR * 0.72, 0.45, 0xd6d3d1, { tex: TEX.concrete, tile: 3 }));
  objs.push(shaderProp('shader_pool', `${name}_fountain`, cx, 1.0, cz, 8.5, 1.8, 8.5, 0x38bdf8, {
    shaderStrength: 1.4, shaderSpeed: 1.2, waveScale: 1.5, dispersion: 0.25,
  }));
  objs.push(box(`${name}_pylon_a`, cx - 3.6, 8.5, cz, 1.4, 17, 1.4, 0xe2e8f0, { tex: TEX.concrete, tile: 3 }));
  objs.push(box(`${name}_pylon_b`, cx + 3.6, 8.5, cz, 1.4, 17, 1.4, 0xe2e8f0, { tex: TEX.concrete, tile: 3 }));
  objs.push(box(`${name}_bridge`, cx, 16.5, cz, 9.2, 1.4, 1.8, accent, {}));
  for (const [dx, dz] of [[innerR * 0.55, 0], [-innerR * 0.55, 0], [0, innerR * 0.55], [0, -innerR * 0.55]]) {
    tree(objs, cx + dx, cz + dz, 0.95);
  }
}

function startGantry(objs, x, z, accent = 0x38bdf8) {
  objs.push(box('gantry_col_L', x - 9.2, 5.5, z, 1.6, 11, 2.2, 0x334155, { tex: TEX.iron, tile: 2 }));
  objs.push(box('gantry_col_R', x + 9.2, 5.5, z, 1.6, 11, 2.2, 0x334155, { tex: TEX.iron, tile: 2 }));
  objs.push(box('gantry_beam', x, 10.6, z, 20.6, 2.1, 2.6, 0x1e293b, { tex: TEX.iron, tile: 3 }));
  objs.push(box('gantry_neon_top', x, 11.8, z, 19.6, 0.35, 2.8, accent, {}));
  objs.push(box('gantry_neon_bot', x, 9.45, z, 18.0, 0.28, 2.7, 0xf59e0b, {}));
}

function grandstand(objs, name, x, z, lengthZ, facingX = 1) {
  for (let i = 0; i < 4; i++) {
    const stepX = x - facingX * (i * 2.2);
    const stepH = 1.4 + i * 1.4;
    objs.push(box(`${name}_tier_${i}`, stepX, stepH / 2, z, 2.2, stepH, lengthZ, i % 2 === 0 ? 0x64748b : 0x475569, {
      tex: TEX.concrete, tile: 4,
    }));
  }
  objs.push(box(`${name}_back`, x - facingX * 8.2, 5.2, z, 0.8, 10.4, lengthZ, 0x334155, { tex: TEX.iron, tile: 3 }));
  objs.push(box(`${name}_roof`, x - facingX * 3.8, 10.6, z, 10.2, 0.55, lengthZ + 1.2, 0xe2e8f0, { tex: TEX.iron, tile: 4 }));
  objs.push(box(`${name}_trim`, x + facingX * 1.2, 10.35, z, 0.45, 0.65, lengthZ + 1.2, 0x38bdf8, {}));
}

function buildV11() {
  const objects = [];
  objects.push({
    uuid: uid(), type: 'spawn_point', customName: 'Spawn Parrilla Salida',
    pos: { x: 0, y: 0.35, z: 0 }, rot: { x: 0, y: 0, z: 0 },
    originalScale: { x: 2, y: 0.1, z: 2 }, color: 0x00ff88, invisible: true,
    logicProperties: { team: 1, capacity: 8, order: 1, invisible: true },
  });

  const cityNetwork = buildCleanCityNetwork({
    cellSize: 48, width: 11, sidewalk: 2.4,
    roundabouts: [
      { center: { x: -95, z: 75 },  radius: 25, width: 11, sidewalk: 2.6 },
      { center: { x: 115, z: 165 }, radius: 24, width: 11, sidewalk: 2.6 },
      { center: { x: 120, z: -95 }, radius: 24, width: 11, sidewalk: 2.6 },
    ],
    rawStreets: [
      { a: { x: -240, z: 75 },  b: { x: -28, z: 75 },  width: 12 },
      { a: { x: 28, z: 75 },    b: { x: 260, z: 75 },  width: 12 },
      { a: { x: -240, z: 165 }, b: { x: -28, z: 165 }, width: 11 },
      { a: { x: 28, z: 165 },   b: { x: 260, z: 165 }, width: 11 },
      { a: { x: -240, z: -95 }, b: { x: -28, z: -95 }, width: 11 },
      { a: { x: 28, z: -95 },   b: { x: 260, z: -95 }, width: 11 },
      { a: { x: -220, z: -10 }, b: { x: -28, z: -10 }, width: 10 },
      { a: { x: 28, z: -10 },   b: { x: 240, z: -10 }, width: 10 },
      { a: { x: -220, z: 250 }, b: { x: 240, z: 250 }, width: 10 },
      { a: { x: -95, z: -180 }, b: { x: -95, z: 260 }, width: 12 },
      { a: { x: -190, z: -140 }, b: { x: -190, z: 250 }, width: 10 },
      { a: { x: -28, z: -150 }, b: { x: -28, z: 250 }, width: 10 },
      { a: { x: 28, z: -150 },  b: { x: 28, z: 250 },  width: 10 },
      { a: { x: 115, z: -180 }, b: { x: 115, z: 260 }, width: 11 },
      { a: { x: 215, z: -160 }, b: { x: 215, z: 250 }, width: 10 },
      { a: { x: -190, z: -10 }, b: { x: -95, z: 75 },  width: 10 },
      { a: { x: 115, z: 165 },  b: { x: 215, z: 75 },  width: 10 },
      { a: { x: 120, z: -95 },  b: { x: 215, z: -10 }, width: 10 },
    ],
  });

  objects.push({
    uuid: uid(), type: 'road_track', customName: 'Red Urbana Metrópolis (3 Rotondas + Intersecciones)',
    pos: { x: 0, y: 0.06, z: 0 }, rot: { x: 0, y: 0, z: 0 }, originalScale: { x: 1, y: 1, z: 1 }, color: '#3f454e',
    logicProperties: {
      isRoadTrack: true,
      roadSettings: {
        name: 'Red Urbana Metrópolis', city: cityNetwork, width: 11, closed: false, elevation: 0.06,
        curbHeight: 0.2, resolution: 2, tension: 0.5, banking: 0, asphaltColor: '#3f454e',
        whiteLineColor: '#f8fafc', whiteLineWidth: 0.035, whiteLineInset: 0.06, hasCenterLine: true,
        points: [{ x: 0, y: 0, z: 0 }, { x: 10, y: 0, z: 0 }],
        heightPoints: [{ distanceNorm: 0, height: 0 }, { distanceNorm: 1, height: 0 }],
        worldPosition: { x: 0, y: 0.06, z: 0 }, worldRotation: { x: 0, y: 0, z: 0 },
      },
    },
  });

  const expresswayUuid = uid();
  const circuitId = 'c1100000-4320-4000-9000-v11circuit01';
  const gpPoints = [
    { x: 0, y: 0, z: -155 }, { x: 0, y: 0, z: -30 }, { x: 0, y: 0, z: 120 }, { x: 0, y: 0, z: 255 },
    { x: 80, y: 0, z: 315 }, { x: 200, y: 0, z: 310 }, { x: 280, y: 0, z: 225 }, { x: 285, y: 0, z: 85 },
    { x: 250, y: 0, z: -40 }, { x: 275, y: 0, z: -165 }, { x: 200, y: 0, z: -245 }, { x: 80, y: 0, z: -235 },
  ];
  const minX = Math.min(...gpPoints.map(p => p.x)), maxX = Math.max(...gpPoints.map(p => p.x));
  const minZ = Math.min(...gpPoints.map(p => p.z)), maxZ = Math.max(...gpPoints.map(p => p.z));
  const avgX = (minX + maxX) / 2, avgZ = (minZ + maxZ) / 2;

  objects.push({
    uuid: expresswayUuid, type: 'road_track', customName: 'Autopista del Cielo V11',
    pos: { x: avgX, y: 0.24, z: avgZ }, rot: { x: 0, y: 0, z: 0 }, originalScale: { x: 1, y: 1, z: 1 }, color: '#1b2330',
    logicProperties: {
      isRoadTrack: true,
      roadSettings: {
        name: 'Autopista del Cielo V11', width: 15, closed: true, autoCloseLoop: false, resolution: 1.8, tension: 0.5,
        elevation: 0.24, banking: 0, curbHeight: 0.22, asphaltColor: '#1b2330',
        whiteLineColor: '#38bdf8', whiteLineWidth: 0.055, whiteLineInset: 0.05,
        hasCenterLine: true, centerLineColor: '#f8fafc', centerLineWidth: 0.48, centerLineDashLength: 14, centerLineGapLength: 12,
        hasFinishLine: true, finishLineWidth: 2.6, finishLineDistanceNorm: 0.105,
        worldPosition: { x: avgX, y: 0.24, z: avgZ }, worldRotation: { x: 0, y: 0, z: 0 },
        points: gpPoints,
        heightPoints: [
          { distanceNorm: 0.00, height: 0.0 }, { distanceNorm: 0.08, height: 0.0 }, { distanceNorm: 0.16, height: 0.0 },
          { distanceNorm: 0.24, height: 0.0 }, { distanceNorm: 0.30, height: 4.5 }, { distanceNorm: 0.38, height: 14.0 },
          { distanceNorm: 0.52, height: 22.0 }, { distanceNorm: 0.66, height: 18.0 }, { distanceNorm: 0.78, height: 8.0 },
          { distanceNorm: 0.88, height: 1.5 }, { distanceNorm: 0.94, height: 0.0 }, { distanceNorm: 1.00, height: 0.0 },
        ],
        structures: {
          support: 'bent', approach: 'bent', deck: 'bent', tunnel: 'none', barriers: true, spacing: 22,
          supportSurface: 'concrete', tunnelSurface: 'concrete', barrierSurface: 'steel',
          sections: [
            { id: 'sec_start', start: 0.04, end: 0.28, support: 'none', barriers: false },
            { id: 'sec_tunnel', start: 0.77, end: 0.87, tunnel: 'arch', support: 'wall', barriers: true },
          ],
        },
        loops: [{ id: uid(), u: 0.185, radius: 40, entry: 34, exit: 34, gap: 2.0, rise: 0, side: 1, assist: true }],
        banks: [{ id: uid(), start: 0.36, end: 0.49, angle: 85, hold: 0.42, lift: true, assist: true }],
        jumps: [{ id: uid(), start: 0.62, end: 0.642, launch: { run: 14, rise: 4.2, angle: 22 }, landing: { run: 14, rise: 1.4, angle: -10 } }],
        checkpoints: { enabled: true, count: 10, manual: [], margin: 1.5 },
      },
    },
  });

  objects.push({
    uuid: uid(), type: 'checkpoint_collision', customName: 'Checkpoint Salida + Rescate Lakitu 118KB',
    pos: { x: 0, y: 1.6, z: 16 }, rot: { x: 0, y: 0, z: 0 },
    originalScale: { x: 14.5, y: 4.5, z: 2.2 }, color: 0x38bdf8, opacity: 0.06,
    logicProperties: {
      circuitId, circuitName: 'Autopista del Cielo V11', roadId: expresswayUuid,
      isCheckpoint: true, checkpointEnabled: true, checkpointOrder: 1, requiredForLap: true, recoveryPoint: true,
      recovery: {
        enabled: true, helper: true, scale: 1.65, vehicle: 'carry', warning: 1.2,
        distance: 10, delay: 0.8, drop: 3, lift: 7.5, duration: 4.2, cooldown: 2, offset: 2, repair: true,
      },
    },
  });

  for (const sideX of [-24, 24]) {
    objects.push({
      uuid: uid(), type: 'interactive_collision', customName: `Zona Rescate Lakitu ${sideX > 0 ? 'Der' : 'Izq'}`,
      pos: { x: sideX, y: 4, z: 58 }, rot: { x: 0, y: 0, z: 0 },
      originalScale: { x: 18, y: 14, z: 110 }, color: 0x38bdf8, invisible: true,
      logicProperties: { isTraversable: true, invisible: true, recoveryCircuitId: circuitId, recoveryVehicle: 'carry' },
    });
  }

  // 3 Motorbikes on grid (facing +Z via rot.y = Math.PI since MotorbikePhysics FORWARD = (0,0,-1))
  objects.push({
    uuid: uid(), type: 'motorbike', customName: 'Superbike 432km/h · Muro Tron Cian',
    pos: { x: 0, y: 0.92, z: 1.6 }, rot: { x: 0, y: Math.PI, z: 0 },
    originalScale: { x: 0.85, y: 1.25, z: 2.4 }, color: 0xffffff,
    logicProperties: {
      vehicleKind: 'motorbike', maxSpeed: 120, acceleration: 40, braking: 42, reverseSpeed: 10, turnSpeed: 115,
      jumpForce: 14, jumpCooldown: 0.35, jetpackMaxSpeedBonus: 30, jetpackAccelerationBonus: 36,
      consumableUse: 300, maxConsumableUse: 300, durabilityEnabled: true, durability: 1200, maxDurability: 1200,
      explosionDamageEnabled: true, explosionDamage: 250, explosionRadius: 45,
      autoStabilize: true, landingAssistEnabled: true, twoSeatsEnabled: true,
      scoreSystemEnabled: true, showStuntHUD: true, comboMultiplierEnabled: true,
      speedEffectEnabled: true, speedEffectThreshold: 80, speedEffectMax: 210, speedEffectLines: 220,
      speedEffectFovBonus: 26, speedEffectOpacity: 92, speedEffectColor: '#38bdf8',
      speedTrailsEnabled: true, speedTrailsDynamic: true, speedTrailsColor: '#00e5ff',
      speedTrailsCount: 10, speedTrailsLength: 7.5, speedTrailsWidth: 6,
      tronWallEnabled: true, tronWallColor: '#00e5ff', tronWallHeight: 4.4, tronWallDuration: 22,
      tronWallSinkDuration: 1.5, tronWallMinSpeed: 15, tronWallCollision: true, tronWallAnimMode: 'grow',
      tronWallDamageEnabled: true, tronWallInstantKill: true, tronWallDamagePlayers: true, tronWallDamageVehicles: true,
    },
  });
  objects.push({
    uuid: uid(), type: 'motorbike', customName: 'Moto Estándar 79km/h',
    pos: { x: -4.2, y: 0.92, z: 2.8 }, rot: { x: 0, y: Math.PI, z: 0 },
    originalScale: { x: 0.85, y: 1.25, z: 2.4 }, color: 0xffffff,
    logicProperties: { vehicleKind: 'motorbike', maxSpeed: 22, acceleration: 9, twoSeatsEnabled: true, tronWallEnabled: false, speedEffectEnabled: true },
  });
  objects.push({
    uuid: uid(), type: 'motorbike', customName: 'Superbike 432km/h · Muro Tron Ámbar',
    pos: { x: 4.2, y: 0.92, z: 2.8 }, rot: { x: 0, y: Math.PI, z: 0 },
    originalScale: { x: 0.85, y: 1.25, z: 2.4 }, color: 0xffffff,
    logicProperties: {
      vehicleKind: 'motorbike', maxSpeed: 120, acceleration: 40, braking: 42, turnSpeed: 115, jumpForce: 14,
      autoStabilize: true, landingAssistEnabled: true, twoSeatsEnabled: true,
      scoreSystemEnabled: true, showStuntHUD: true, comboMultiplierEnabled: true,
      speedEffectEnabled: true, speedEffectThreshold: 90, speedEffectMax: 240, speedEffectLines: 220,
      speedEffectFovBonus: 26, speedEffectColor: '#f97316', speedTrailsEnabled: true, speedTrailsColor: '#f97316',
      speedTrailsCount: 10, speedTrailsLength: 7.5, tronWallEnabled: true, tronWallColor: '#f97316',
      tronWallHeight: 4.4, tronWallDuration: 22, tronWallCollision: true, tronWallInstantKill: true,
    },
  });

  startGantry(objects, 0, 16, 0x38bdf8);
  startGantry(objects, 0, 74, 0xf59e0b);
  grandstand(objects, 'tribuna_oeste', -17, 36, 46, 1);
  grandstand(objects, 'tribuna_este',   17, 36, 46, -1);
  for (const zLamp of [-45, -18, 42, 62, 92, 145, 185]) {
    streetLamp(objects, -10.5, zLamp, 1);
    streetLamp(objects,  10.5, zLamp, -1);
  }

  roundaboutCenterpiece(objects, 'rotonda_central', -95, 75, 22, 0x38bdf8);
  roundaboutCenterpiece(objects, 'rotonda_norte',   115, 165, 21, 0xf59e0b);
  roundaboutCenterpiece(objects, 'rotonda_costa',   120, -95, 21, 0x00e5ff);

  skyscraper(objects, 'torre_skyline_w1', -46,  42, 22, 22, 64, { style: 'glass', accent: 0x38bdf8 });
  skyscraper(objects, 'torre_skyline_w2', -50, 118, 24, 20, 78, { style: 'steel', accent: 0x00e5ff });
  skyscraper(objects, 'torre_skyline_w3', -48, 205, 22, 24, 54, { style: 'warm',  accent: 0xf59e0b });
  skyscraper(objects, 'torre_brick_w4',   -52, -48, 20, 22, 34, { style: 'brick', accent: 0xf59e0b });
  skyscraper(objects, 'torre_west_r1',   -142,  25, 24, 24, 58, { style: 'glass', accent: 0x38bdf8 });
  skyscraper(objects, 'torre_west_r2',   -145, 122, 26, 22, 70, { style: 'steel', accent: 0xf59e0b });
  skyscraper(objects, 'torre_west_r3',   -145, -52, 22, 20, 42, { style: 'brick', accent: 0x38bdf8 });
  skyscraper(objects, 'torre_skyline_e1',  48,  34, 22, 22, 72, { style: 'steel', accent: 0xf59e0b });
  skyscraper(objects, 'torre_skyline_e2',  52, 118, 26, 22, 86, { style: 'glass', accent: 0x00e5ff });
  skyscraper(objects, 'torre_skyline_e3',  54, 210, 22, 24, 62, { style: 'warm',  accent: 0x38bdf8 });
  skyscraper(objects, 'torre_brick_e4',    52, -48, 22, 20, 38, { style: 'brick', accent: 0xf59e0b });
  skyscraper(objects, 'torre_east_mid',   168,  35, 24, 24, 66, { style: 'glass', accent: 0x38bdf8 });
  skyscraper(objects, 'torre_east_north', 172, 120, 26, 24, 76, { style: 'steel', accent: 0x00e5ff });
  skyscraper(objects, 'torre_east_south', 172, -48, 22, 22, 48, { style: 'warm',  accent: 0xf59e0b });

  objects.push(grass('parque_central_cesped', 58, 0.14, 165, 36, 34, { blades: 14, spacing: 1.1 }));
  objects.push(shaderProp('shader_pool', 'laguna_marina', 168, 0.95, 195, 34, 2.0, 26, 0x22d3ee, {
    shaderStrength: 1.45, shaderSpeed: 1.1, waveScale: 1.2, dispersion: 0.3,
  }));
  objects.push(shaderProp('shader_light_shaft', 'haz_boulevard_1', -26, 26, 95, 18, 42, 18, 0xffd699, { shaderStrength: 1.2 }));
  objects.push(shaderProp('shader_light_shaft', 'haz_boulevard_2',  28, 30, 150, 20, 46, 20, 0x7dd3fc, { shaderStrength: 1.15 }));

  for (const [tx, tz] of [
    [-24, 8], [-24, 88], [-24, 150], [24, 8], [24, 88], [24, 150],
    [45, 155], [70, 155], [45, 178], [70, 178], [-46, 162], [-66, 162], [65, -82], [85, -82],
  ]) tree(objects, tx, tz, 1.15);

  return {
    version: '1.0', mapSize: 1200, objects, gameConfig: { sequences: [], triggers: [] },
    environmentConfig: {
      skyType: 'skybox:/assets/skybox/Cubemap/Cubemap_Sky_18-512x512.png', skyboxRotation: 0.35,
      mapSizeX: 1200, mapSizeZ: 1200, fallDeath: false, fallDeathY: -60, invisibleWalls: false,
      environmentIntensity: 1.15, backgroundIntensity: 1.05,
      groundTexturePath: TEX.concrete, groundTextureSettings: tileCfg(10),
      cameraLayers: [{ effect: 'bloom', enabled: true, strength: 0.34 }, { effect: 'vignette', enabled: true, strength: 0.22 }],
      groundGroups: [{ id: 'default', name: 'Pavimento Urbano', color: '#293241', color3D: '#293241', texturePath: TEX.concrete, textureAssetId: null, textureSettings: tileCfg(10) }],
      landscape3d: { kind: 'neon_city', mode: 'horizon', seed: 4321, radius: 860, innerRadius: 520, height: 2.1, density: 1.35, color: '#1b2434', accent: '#f59e0b', glow: 1.35, detail: 'high', offsetY: -8 },
      dayNightProfiles: [{
        id: 'v11_golden_sunset', name: 'Atardecer Metrópolis 432km/h',
        timeline: [{
          id: 'sunset', icon: '🌇', time: 17.6, label: 'Hora Dorada',
          skyType: 'skybox:/assets/skybox/Cubemap/Cubemap_Sky_18-512x512.png',
          fogColor: '#1e293b', fogNear: 260, fogFar: 950, sunColor: '#ffd4a3', sunIntensity: 1.75,
          sunElevation: 22, sunAzimuth: 145, ambientColor: '#93c5fd', ambientIntensity: 0.9,
          enableSunLight: true, enableAmbientLight: true, shadowQuality: 'medium',
        }],
      }],
      activeDayNightProfileId: 'v11_golden_sunset',
    },
  };
}

function buildV10() {
  const objects = [];
  objects.push({
    uuid: uid(), type: 'spawn_point', customName: 'Spawn Galería Balística',
    pos: { x: 0, y: 0.4, z: 0 }, rot: { x: 0, y: 0, z: 0 },
    originalScale: { x: 2, y: 0.1, z: 2 }, color: 0x00ff88, invisible: true,
    logicProperties: { team: 1, capacity: 8, order: 1, invisible: true },
  });

  const campusCity = buildCleanCityNetwork({
    cellSize: 40, width: 10, sidewalk: 2.0,
    roundabouts: [
      { center: { x: 0, z: -68 }, radius: 19, width: 10, sidewalk: 2.2 },
      { center: { x: 96, z: 26 }, radius: 17, width: 10, sidewalk: 2.0 },
    ],
    rawStreets: [
      { a: { x: -160, z: -68 }, b: { x: 180, z: -68 }, width: 11 },
      { a: { x: -160, z: 26 },  b: { x: -40, z: 26 },  width: 10 },
      { a: { x: 40, z: 26 },    b: { x: 180, z: 26 },  width: 10 },
      { a: { x: -160, z: 112 }, b: { x: 180, z: 112 }, width: 10 },
      { a: { x: -92, z: -140 }, b: { x: -92, z: 170 }, width: 10 },
      { a: { x: 96, z: -140 },  b: { x: 96, z: 170 },  width: 10 },
      { a: { x: 0, z: -140 },   b: { x: 0, z: -68 },   width: 11 },
    ],
  });

  objects.push({
    uuid: uid(), type: 'road_track', customName: 'Vialidad Campus Balístico (2 Rotondas + Avenidas)',
    pos: { x: 0, y: 0.06, z: 0 }, rot: { x: 0, y: 0, z: 0 }, originalScale: { x: 1, y: 1, z: 1 }, color: '#3f454e',
    logicProperties: {
      isRoadTrack: true,
      roadSettings: {
        name: 'Vialidad Campus Balístico', city: campusCity, width: 10, closed: false, elevation: 0.06,
        curbHeight: 0.2, resolution: 2, tension: 0.5, banking: 0, asphaltColor: '#3f454e',
        whiteLineColor: '#f8fafc', whiteLineWidth: 0.035, whiteLineInset: 0.06, hasCenterLine: true,
        points: [{ x: 0, y: 0, z: 0 }, { x: 10, y: 0, z: 0 }],
        heightPoints: [{ distanceNorm: 0, height: 0 }, { distanceNorm: 1, height: 0 }],
        worldPosition: { x: 0, y: 0.06, z: 0 }, worldRotation: { x: 0, y: 0, z: 0 },
      },
    },
  });

  objects.push(box('arena_deck', 0, 0.12, 16, 56, 0.24, 64, 0x475569, { tex: TEX.concrete, tile: 4 }));
  objects.push(box('arena_lane_strip_L', -8, 0.26, 16, 0.4, 0.06, 56, 0x38bdf8, {}));
  objects.push(box('arena_lane_strip_R',  8, 0.26, 16, 0.4, 0.06, 56, 0x38bdf8, {}));

  for (const side of [-1, 1]) {
    const wx = side * 26;
    objects.push(box(`bay_wall_low_${side}`, wx, 3.0, 14, 1.8, 6.0, 56, 0xe2e8f0, { tex: TEX.concrete, tile: 4 }));
    objects.push(box(`bay_trim_${side}`, wx - side * 0.95, 3.0, 14, 0.2, 0.45, 54, side < 0 ? 0x38bdf8 : 0xf59e0b, {}));
    objects.push(box(`bay_glass_${side}`, wx, 8.2, 14, 0.6, 4.4, 52, 0x1e3a5f, { opacity: 0.36 }));
    for (const cz of [-10, 2, 14, 26, 38]) {
      objects.push(box(`bay_col_${side}_${cz}`, wx - side * 0.4, 7.0, cz, 1.6, 14, 1.6, 0x334155, { tex: TEX.iron, tile: 2 }));
    }
    objects.push(box(`catwalk_mid_${side}`, side * 20.5, 6.2, 14, 9.0, 0.55, 42, 0x64748b, { tex: TEX.iron, tile: 3 }));
    objects.push(box(`catwalk_rail_${side}`, side * 16.2, 6.9, 14, 0.3, 1.0, 42, side < 0 ? 0x38bdf8 : 0xf59e0b, {}));
    objects.push(box(`catwalk_high_${side}`, side * 18.0, 12.2, 24, 8.0, 0.55, 16, 0x94a3b8, { tex: TEX.iron, tile: 3 }));
    objects.push(stairs(`stairs_${side}`, side * 19.0, 3.1, -9, 4.2, 6.0, 8.5, 0x475569, 0, TEX.iron));
    objects.push(ramp(`ramp_${side}`, side * 18.5, 9.2, 10, 4.2, 5.8, 10.0, 0x94a3b8, 0, TEX.concrete));
  }

  for (const rz of [-10, 2, 14, 26, 38]) {
    objects.push(box(`roof_truss_${rz}`, 0, 14.2, rz, 54, 1.0, 1.3, 0x1e293b, { tex: TEX.iron, tile: 3 }));
    objects.push(box(`roof_led_${rz}`, 0, 13.6, rz, 48, 0.2, 0.35, 0x38bdf8, {}));
  }

  objects.push(box('back_wall_L', -16, 4.5, -14, 20, 9.0, 1.5, 0xdbe2ea, { tex: TEX.concrete, tile: 4 }));
  objects.push(box('back_wall_R',  16, 4.5, -14, 20, 9.0, 1.5, 0xdbe2ea, { tex: TEX.concrete, tile: 4 }));
  objects.push(box('back_lintel',   0, 11.5, -14, 52, 5.0, 1.5, 0x334155, { tex: TEX.iron, tile: 3 }));

  const baffles = [
    { x: -11.5, z: 15, rotY:  0.42, color: 0xf1f5f9, accent: 0x38bdf8 },
    { x:  11.5, z: 19, rotY: -0.42, color: 0xf1f5f9, accent: 0xf59e0b },
    { x: -12.0, z: 31, rotY: -0.38, color: 0xe2e8f0, accent: 0x38bdf8 },
    { x:  12.0, z: 33, rotY:  0.38, color: 0xe2e8f0, accent: 0xf59e0b },
  ];
  for (const [i, bf] of baffles.entries()) {
    objects.push(box(`ricochet_baffle_${i}`, bf.x, 3.0, bf.z, 8.5, 5.8, 1.0, bf.color, { rot: { x: 0, y: bf.rotY, z: 0 }, tex: TEX.concrete, tile: 3 }));
    objects.push(box(`ricochet_trim_${i}`, bf.x, 5.95, bf.z, 8.7, 0.35, 1.15, bf.accent, { rot: { x: 0, y: bf.rotY, z: 0 } }));
  }

  objects.push(box('target_wall_L', -10.5, 2.8, 44, 7.5, 5.4, 1.4, 0x334155, { tex: TEX.iron, tile: 2 }));
  objects.push(box('target_bullseye_L', -10.5, 3.1, 43.2, 3.6, 3.6, 0.25, 0xef4444, {}));
  objects.push(box('target_wall_R',  10.5, 2.8, 44, 7.5, 5.4, 1.4, 0x334155, { tex: TEX.iron, tile: 2 }));
  objects.push(box('target_bullseye_R',  10.5, 3.1, 43.2, 3.6, 3.6, 0.25, 0xf59e0b, {}));

  objects.push(shaderProp('shader_light_shaft', 'haz_galeria_1', -7, 9, 14, 12, 18, 12, 0xffe4b5, { shaderStrength: 1.1 }));
  objects.push(shaderProp('shader_light_shaft', 'haz_galeria_2',  8, 9, 28, 12, 18, 12, 0x7dd3fc, { shaderStrength: 1.05 }));
  objects.push(shaderProp('shader_hologram', 'holo_tactico_L', -14, 1.8, 6, 2.4, 3.0, 2.4, 0x38bdf8, { shaderStrength: 1.4 }));
  objects.push(shaderProp('shader_shield',   'escudo_tactico_R', 14, 2.2, 6, 3.2, 3.2, 3.2, 0x60a5fa, { shaderStrength: 1.3 }));
  objects.push(shaderProp('shader_pool', 'canal_enfriamiento_L', -34, 0.9, 16, 12, 2.0, 40, 0x38bdf8, { shaderStrength: 1.3, waveScale: 1.4 }));
  objects.push(shaderProp('shader_pool', 'canal_enfriamiento_R',  34, 0.9, 16, 12, 2.0, 40, 0x38bdf8, { shaderStrength: 1.3, waveScale: 1.4 }));

  skyscraper(objects, 'torre_francotirador_145m', 0, 148, 20, 20, 56, { style: 'steel', accent: 0xef4444 });
  objects.push(box('sniper_target_outer', 0, 9.5, 137.0, 14.0, 14.0, 0.8, 0xf8fafc, {}));
  objects.push(box('sniper_target_mid',   0, 9.5, 136.4,  9.5,  9.5, 0.5, 0xef4444, {}));
  objects.push(box('sniper_target_core',  0, 9.5, 135.8,  4.2,  4.2, 0.5, 0xfbbf24, {}));
  objects.push(shaderProp('shader_beacon', 'baliza_torre_sniper', 0, 18.5, 137.5, 2.5, 3.2, 2.5, 0xef4444, { shaderStrength: 1.8 }));

  roundaboutCenterpiece(objects, 'rotonda_entrada_v10',   0, -68, 16, 0x38bdf8);
  roundaboutCenterpiece(objects, 'rotonda_logistica_v10', 96,  26, 14, 0xf59e0b);

  skyscraper(objects, 'campus_hq_NW', -64,  76, 24, 22, 58, { style: 'glass', accent: 0x38bdf8 });
  skyscraper(objects, 'campus_hq_NE',  64,  76, 24, 22, 64, { style: 'steel', accent: 0xf59e0b });
  skyscraper(objects, 'campus_lab_W', -64, -22, 22, 24, 34, { style: 'brick', accent: 0x38bdf8 });
  skyscraper(objects, 'campus_lab_E',  64, -22, 22, 24, 38, { style: 'brick', accent: 0xf59e0b });
  skyscraper(objects, 'campus_sky_NW', -126, 140, 26, 26, 76, { style: 'glass', accent: 0x00e5ff });
  skyscraper(objects, 'campus_sky_NE',  128, 142, 26, 26, 82, { style: 'steel', accent: 0x38bdf8 });
  skyscraper(objects, 'campus_sky_SW', -126, -110, 24, 22, 48, { style: 'warm',  accent: 0xf59e0b });
  skyscraper(objects, 'campus_sky_SE',  130, -108, 24, 22, 52, { style: 'glass', accent: 0x38bdf8 });

  objects.push(grass('jardin_oeste', -48, 0.14, 62, 26, 28, { blades: 14, spacing: 1.0 }));
  objects.push(grass('jardin_este',   48, 0.14, 62, 26, 28, { blades: 14, spacing: 1.0 }));
  for (const [tx, tz] of [[-46, 54], [-54, 70], [46, 54], [54, 70], [-38, -28], [38, -28], [-38, -46], [38, -46], [-22, 82], [22, 82]]) {
    tree(objects, tx, tz, 1.05);
  }

  return {
    version: '1.0', mapSize: 800, objects, gameConfig: { sequences: [], triggers: [] },
    environmentConfig: {
      skyType: 'skybox:/assets/skybox/Cubemap/Cubemap_Sky_08-512x512.png', skyboxRotation: 0.2,
      mapSizeX: 800, mapSizeZ: 800, fallDeath: false, fallDeathY: -50, invisibleWalls: false,
      environmentIntensity: 1.15, backgroundIntensity: 1.05,
      groundTexturePath: TEX.concrete, groundTextureSettings: tileCfg(8),
      cameraLayers: [{ effect: 'bloom', enabled: true, strength: 0.30 }, { effect: 'vignette', enabled: true, strength: 0.18 }],
      groundGroups: [{ id: 'default', name: 'Plaza Concreto Campus', color: '#343e4d', color3D: '#343e4d', texturePath: TEX.concrete, textureAssetId: null, textureSettings: tileCfg(8) }],
      landscape3d: { kind: 'neon_city', mode: 'horizon', seed: 1010, radius: 680, innerRadius: 340, height: 1.85, density: 1.2, color: '#1e293b', accent: '#38bdf8', glow: 1.1, detail: 'high', offsetY: -6 },
      dayNightProfiles: [{
        id: 'v10_tactical_daylight', name: 'Sol Arquitectónico Horizon',
        timeline: [{
          id: 'afternoon', icon: '☀️', time: 15.8, label: 'Tarde Clara',
          skyType: 'skybox:/assets/skybox/Cubemap/Cubemap_Sky_08-512x512.png',
          fogColor: '#cbd5e1', fogNear: 240, fogFar: 820, sunColor: '#fff3dc', sunIntensity: 1.75,
          sunElevation: 42, sunAzimuth: 135, ambientColor: '#a8c8f5', ambientIntensity: 0.92,
          enableSunLight: true, enableAmbientLight: true, shadowQuality: 'medium',
        }],
      }],
      activeDayNightProfileId: 'v10_tactical_daylight',
    },
  };
}

async function upsertMap(token, existingId, { slug, name, description, data }) {
  if (existingId) {
    const res = await fetch(`${API_URL}/maps/${existingId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ name, description, data, isPublished: true }),
    });
    if (res.ok) {
      const json = await res.json();
      console.log(`✅ ACTUALIZADO ${name} (${json.slug || slug}): ${data.objects.length} objetos`);
      return { id: json.id || existingId, slug: json.slug || slug };
    }
  }
  const res = await fetch(`${API_URL}/maps`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify({ slug, name, description, data, isPublished: true }),
  });
  const json = await res.json();
  if (!res.ok) throw new Error(`Error creando mapa ${name}: ${res.status} ${JSON.stringify(json)}`);
  await fetch(`${API_URL}/maps/${json.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    body: JSON.stringify({ isPublished: true }),
  });
  console.log(`✅ CREADO Y PUBLICADO ${name} (${json.slug}): ${data.objects.length} objetos`);
  return { id: json.id, slug: json.slug };
}

async function main() {
  const { token } = await ensureAuth();
  const mapsFile = path.join(WORK_DIR, 'studio_maps.json');
  const prev = fs.existsSync(mapsFile) ? JSON.parse(fs.readFileSync(mapsFile, 'utf8')) : {};

  const m10 = await upsertMap(token, prev.m10?.id, {
    slug: 'v10-armas-100-rebotes',
    name: 'V10 Complejo Balístico Horizon',
    description: 'Campus Balístico 800x800 con rotondas, galería de rebotes, pasarelas rocket-jump, shaders volumétricos y torre francotirador a 145m',
    data: buildV10(),
  });
  const m11 = await upsertMap(token, prev.m11?.id, {
    slug: 'v11-moto-432kmh-loop-tron',
    name: 'V11 Costa Metrópolis 432km/h',
    description: 'Metrópolis 1200x1200 con 3 rotondas, intersecciones, autopista elevada con viaductos, túnel, loop 40m, peralte 85°, salto, Muro Tron y Lakitu 118KB',
    data: buildV11(),
  });

  fs.writeFileSync(mapsFile, JSON.stringify({ m10, m11 }, null, 2), 'utf8');
  console.log(`✅ IDs y slugs guardados en ${mapsFile}`);
}

main().catch(e => { console.error(e); process.exit(1); });
