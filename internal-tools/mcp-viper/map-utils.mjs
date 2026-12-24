import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

export const MAX_MAP_BYTES = 2 * 1024 * 1024;
export const VALID_OBJECT_TYPES = new Set([
  'wall', 'pillar', 'ramp', 'stairs', 'ladder', 'sphere', 'cylinder', 'cone',
  'circle', 'spiked_floor', 'tube', 'camera_prop', 'grass', 'road_track',
  'shader_beacon', 'shader_hologram', 'shader_shield', 'shader_fire', 'shader_dissolve', 'shader_pool',
  'spawn_point', 'movement_controller', 'damage_controller', 'interaction_button', 'gravity_sphere',
  'logic_camera', 'camera_panel', 'logic_light', 'interactive_collision', 'checkpoint_collision',
  'target', 'impulse_jump', 'impulse_lateral', 'impulse_neon', 'gravity_pad', 'fuel_zone',
  'farming_zone', 'motorbike',
]);
export const VALID_LANDSCAPES = new Set([
  'mountains', 'neon_city', 'floating_islands', 'canyon', 'dead_forest', 'arena_ring',
]);
export const VALID_CAMERA_STYLES = new Set(['third-person', 'first-person', 'fixed', 'top-down']);
export const VALID_SEQUENCE_TYPES = new Set([
  'start_signal', 'emit_signal', 'camera_profile', 'time_wait',
  'kill_player', 'trap_kill', 'checkpoint', 'set_checkpoint', 'end_game', 'loop_game',
]);

export function createEmptyMapData({
  mapSizeX = 120,
  mapSizeZ = 120,
  fallDeathY = -20,
  skyType = 'skybox:/assets/skybox/Cubemap/Cubemap_Sky_04-512x512.png',
  landscapeKind = null,
} = {}) {
  const spawnUuid = crypto.randomUUID();
  const environmentConfig = {
    mapSizeX,
    mapSizeZ,
    invisibleWalls: false,
    fallDeath: true,
    fallDeathY,
    skyType,
  };
  if (landscapeKind && VALID_LANDSCAPES.has(landscapeKind)) {
    environmentConfig.landscape3d = {
      kind: landscapeKind,
      seed: 7,
      mode: 'horizon',
      radius: 420,
      innerRadius: 170,
      height: 1.6,
      density: 1,
      color: '',
      accent: '',
      glow: 1,
      detail: 'medium',
      offsetY: -0.5,
    };
  }
  return {
    gameVersion: '1.0',
    timestamp: Date.now(),
    objects: [
      {
        uuid: spawnUuid,
        type: 'spawn_point',
        color: 0x22c55e,
        originalScale: { x: 2, y: 0.1, z: 2, shapeType: 'circle' },
        pos: { x: 0, y: 0.05, z: 0 },
        rot: { x: 0, y: 0, z: 0 },
        customName: 'Inicio',
        logicProperties: { team: 1, capacity: 1, order: 1 },
        parentId: null,
        order: 0,
      },
    ],
    hierarchy: [],
    gameConfig: {
      sequences: [],
      experienceModes: [],
      activeExperienceModeId: 'default',
      screens: {},
      cameraProfiles: [],
    },
    environmentConfig,
    playerConfig: { roles: [], assignments: {} },
  };
}

export function validateMapData(data) {
  const errors = [];
  const warnings = [];

  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    return { valid: false, errors: ['El mapa debe ser un objeto JSON no-array.'], warnings, sizeBytes: 0, objectCount: 0 };
  }

  const raw = JSON.stringify(data);
  const sizeBytes = Buffer.byteLength(raw, 'utf8');
  if (sizeBytes > MAX_MAP_BYTES) {
    errors.push(`Tamaño excede el límite de 2 MB (${sizeBytes} bytes).`);
  } else if (sizeBytes > 120 * 1024) {
    warnings.push(`Mapa grande (${(sizeBytes / 1024).toFixed(1)} KB). Ideal procedural: < 80 KB.`);
  }

  if (!Array.isArray(data.objects)) {
    errors.push('Falta objects[] (debe ser un array).');
  } else {
    const uuids = new Set();
    let spawnCount = 0;
    const refsToCheck = [];

    for (let i = 0; i < data.objects.length; i++) {
      const o = data.objects[i];
      if (!o || typeof o !== 'object') {
        errors.push(`objects[${i}] no es un objeto.`);
        continue;
      }
      if (!VALID_OBJECT_TYPES.has(o.type)) {
        warnings.push(`objects[${i}] usa type no reconocido en catálogo base: "${o.type}".`);
      }
      if (o.type === 'spawn_point') spawnCount++;
      if (!o.uuid) warnings.push(`objects[${i}] (${o.type}) no tiene uuid.`);
      else if (uuids.has(o.uuid)) errors.push(`UUID duplicado: ${o.uuid}`);
      else uuids.add(o.uuid);

      for (const k of ['pos', 'rot', 'originalScale']) {
        if (!o[k] || typeof o[k].x !== 'number' || typeof o[k].y !== 'number' || typeof o[k].z !== 'number') {
          errors.push(`objects[${i}] (${o.type}) tiene "${k}" inválido (requiere {x,y,z} numéricos).`);
        }
      }
      const lp = o.logicProperties;
      if (lp && typeof lp === 'object') {
        if (typeof lp.targetUuid === 'string' && lp.targetUuid) {
          refsToCheck.push({ from: o.uuid || `#${i}`, field: 'targetUuid', target: lp.targetUuid });
        }
      }
    }

    if (spawnCount === 0) warnings.push('El mapa no tiene ningún spawn_point.');
    for (const r of refsToCheck) {
      if (!uuids.has(r.target)) {
        errors.push(`Referencia rota: ${r.from}.${r.field} -> ${r.target} no existe en objects[].`);
      }
    }

    const profiles = data.gameConfig?.cameraProfiles;
    if (Array.isArray(profiles)) {
      if (profiles.length > 32) errors.push(`cameraProfiles excede el máximo de 32 (${profiles.length}).`);
      for (const p of profiles) {
        if (p.style && !VALID_CAMERA_STYLES.has(p.style)) {
          errors.push(`cameraProfile "${p.id}" tiene style inválido: "${p.style}".`);
        }
        if (p.anchorCameraId && !uuids.has(p.anchorCameraId)) {
          errors.push(`cameraProfile "${p.id}" referencia anchorCameraId inexistente: ${p.anchorCameraId}.`);
        }
      }
    }

    // --- QA Visual, Iluminación, Paleta y Encuadre ---
    const getLum = (c) => {
      if (typeof c === 'number') {
        const r = ((c >> 16) & 255) / 255, g = ((c >> 8) & 255) / 255, b = (c & 255) / 255;
        return 0.2126 * r + 0.7152 * g + 0.0722 * b;
      }
      if (typeof c === 'string' && /^#[0-9a-f]{6}$/i.test(c)) {
        const n = parseInt(c.slice(1), 16);
        return getLum(n);
      }
      return 0.5;
    };

    const structObjs = data.objects.filter((o) => ['wall', 'pillar', 'ramp', 'stairs', 'sphere', 'cylinder', 'cone', 'circle'].includes(o.type));
    const colorCounts = new Map();
    let darkCount = 0;
    let minZ = Infinity, maxZ = -Infinity, minX = Infinity, maxX = -Infinity;
    let lightCount = 0, roadCount = 0;
    const spawns = [];

    for (const o of data.objects) {
      if (o.type === 'logic_light') lightCount++;
      if (o.type === 'road_track') roadCount++;
      if (o.type === 'spawn_point' && o.pos) spawns.push(o.pos);
      if (o.pos) {
        minZ = Math.min(minZ, o.pos.z); maxZ = Math.max(maxZ, o.pos.z);
        minX = Math.min(minX, o.pos.x); maxX = Math.max(maxX, o.pos.x);
      }
    }
    for (const o of structObjs) {
      const key = typeof o.color === 'number' ? `#${o.color.toString(16).padStart(6, '0')}` : String(o.color ?? 'default');
      colorCounts.set(key, (colorCounts.get(key) || 0) + 1);
      if (getLum(o.color) < 0.14) darkCount++;
    }

    // 1) Monocolor check (evita mapas de un solo color plano)
    if (structObjs.length >= 6) {
      let topColor = '', topCount = 0;
      for (const [col, cnt] of colorCounts.entries()) {
        if (cnt > topCount) { topColor = col; topCount = cnt; }
      }
      if (topCount / structObjs.length > 0.65) {
        warnings.push(`Paleta monocolor: ${Math.round((topCount / structObjs.length) * 100)}% de las estructuras usan "${topColor}". Aplica regla 60-30-10 (base legible, secundario de arquitectura y acento de contraste).`);
      }
      if (colorCounts.size < 2) {
        warnings.push('Solo se detectó 1 color en las estructuras. Agrega al menos 2-3 colores con función clara (base, estructura, acento/peligro).');
      }
    }

    // 2) Dark-on-dark / iluminación insuficiente
    const span = Number.isFinite(maxZ - minZ) ? Math.max(maxZ - minZ, maxX - minX) : 0;
    const hasTimeline = Array.isArray(data.environmentConfig?.dayNightTimeline) && data.environmentConfig.dayNightTimeline.length > 0;
    if (structObjs.length >= 4 && darkCount / structObjs.length > 0.6 && !hasTimeline && lightCount < Math.max(3, Math.floor(span / 25))) {
      warnings.push(`Riesgo de mapa oscuro ("negro sobre negro"): ${darkCount}/${structObjs.length} estructuras son muy oscuras, no hay dayNightTimeline y solo hay ${lightCount} logic_light para ${Math.round(span)}m. Sube el contraste/luz o agrega dayNightTimeline.`);
    }
    if (span >= 80 && lightCount < Math.floor(span / 35) && !hasTimeline) {
      warnings.push(`Iluminación escasa: solo ${lightCount} logic_light para ${Math.round(span)}m sin dayNightTimeline. Recomendado: ≥1 luz cada ~25-35m o luz global equilibrada.`);
    }

    // 3) Encuadre / línea de visión del spawn (detecta losas elevadas tapando el arranque)
    for (const sp of spawns) {
      for (const o of structObjs) {
        if (!o.pos || !o.originalScale) continue;
        const dx = Math.abs(o.pos.x - sp.x);
        const dz = sp.z - o.pos.z;
        const isLarge = o.originalScale.x >= 8 || o.originalScale.z >= 8;
        const above = o.pos.y > sp.y + 1.5 && o.pos.y < sp.y + 12;
        if (isLarge && dx < o.originalScale.x * 0.6 && dz > 0 && dz < 22 && above) {
          warnings.push(`Posible bloqueo visual frente al spawn (${sp.x},${sp.y},${sp.z}): "${o.customName || o.type}" elevado en y=${o.pos.y} puede tapar el cielo/pista al iniciar.`);
          break;
        }
      }
    }

    // 4) Consejo de arquitectura para vehículos
    const hasVehicle = data.objects.some((o) => o.type === 'motorbike');
    if (hasVehicle && roadCount === 0 && span >= 90) {
      warnings.push('Mapa de vehículos largo sin road_track: considera usar splines road_track (peralte, pilares, barreras y curvas) en vez de losas "wall" sueltas.');
    }
  }

  const land = data.environmentConfig?.landscape3d;
  if (land && land.kind && !VALID_LANDSCAPES.has(land.kind)) {
    errors.push(`landscape3d.kind inválido: "${land.kind}". Válidos: ${[...VALID_LANDSCAPES].join(', ')}.`);
  }

  const seqs = data.gameConfig?.sequences;
  if (Array.isArray(seqs)) {
    seqs.forEach((s, i) => {
      if (!VALID_SEQUENCE_TYPES.has(s?.type)) {
        warnings.push(`gameConfig.sequences[${i}] usa type desconocido: "${s?.type}".`);
      }
    });
  }

  return {
    valid: errors.length === 0,
    sizeBytes,
    sizeKB: Number((sizeBytes / 1024).toFixed(2)),
    objectCount: Array.isArray(data.objects) ? data.objects.length : 0,
    errors,
    warnings,
  };
}

export function loadMapFile(mapPath) {
  return JSON.parse(fs.readFileSync(mapPath, 'utf8'));
}
export function saveMapFile(mapPath, data) {
  fs.mkdirSync(path.dirname(path.resolve(mapPath)), { recursive: true });
  data.timestamp = Date.now();
  fs.writeFileSync(mapPath, JSON.stringify(data, null, 2), 'utf8');
  return data;
}
