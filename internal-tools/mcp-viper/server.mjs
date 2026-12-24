import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import readline from 'node:readline';
import { execFileSync } from 'node:child_process';
import { createEmptyMapData, validateMapData, loadMapFile, saveMapFile } from './map-utils.mjs';
import { searchStore, getStoreItem, insertStoreItemIntoMap, registerCustomItem } from '../creator-store/store-lib.mjs';

const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const API_URL = (process.env.VIPER_API_URL || 'http://127.0.0.1:8085/api').replace(/\/+$/, '');
const VIPER_ROOT = process.env.VIPER_ROOT || 'C:\\Users\\Usuario\\Desktop\\Proyectos\\THREE-game-integration';
const SESSION_FILE = path.join(HERE, '.session.json');

let authToken = process.env.VIPER_TOKEN || loadSavedToken();

function loadSavedToken() {
  try {
    const s = JSON.parse(fs.readFileSync(SESSION_FILE, 'utf8'));
    return s?.token || null;
  } catch { return null; }
}
function saveToken(token, user) {
  authToken = token;
  try { fs.writeFileSync(SESSION_FILE, JSON.stringify({ token, user, savedAt: new Date().toISOString() }, null, 2), 'utf8'); } catch {}
}

async function apiFetch(endpoint, { method = 'GET', body = null, auth = false } = {}) {
  const headers = { 'Accept': 'application/json' };
  if (body !== null) headers['Content-Type'] = 'application/json';
  if (auth || authToken) {
    if (auth && !authToken) throw new Error('No hay sesión activa. Usa viper_auth_register o viper_auth_login primero.');
    if (authToken) headers['Authorization'] = `Bearer ${authToken}`;
  }
  const res = await fetch(`${API_URL}${endpoint}`, {
    method,
    headers,
    body: body !== null ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let json;
  try { json = text ? JSON.parse(text) : {}; } catch { json = { raw: text }; }
  if (!res.ok) throw new Error(`HTTP ${res.status} en ${method} ${endpoint}: ${JSON.stringify(json)}`);
  return json;
}

const TOOLS = [
  {
    name: 'viper_health',
    description: 'Verifica si el servidor API de Viper.io está en línea (GET /api/health).',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'viper_auth_register',
    description: 'Crea una cuenta nueva en Viper.io y guarda el token Bearer en sesión local.',
    inputSchema: {
      type: 'object',
      required: ['email', 'username', 'password'],
      properties: {
        email: { type: 'string' },
        username: { type: 'string', description: '3-24 chars [a-zA-Z0-9_]' },
        password: { type: 'string', description: '6-128 chars' },
      },
    },
  },
  {
    name: 'viper_auth_login',
    description: 'Inicia sesión en Viper.io y guarda el token Bearer en sesión local.',
    inputSchema: {
      type: 'object',
      required: ['password'],
      properties: {
        email: { type: 'string' },
        username: { type: 'string' },
        password: { type: 'string' },
      },
    },
  },
  {
    name: 'viper_maps_list',
    description: 'Lista mapas en Viper.io (scope: public | mine | all).',
    inputSchema: {
      type: 'object',
      properties: { scope: { type: 'string', enum: ['public', 'mine', 'all'], default: 'all' } },
    },
  },
  {
    name: 'viper_maps_get',
    description: 'Obtiene un mapa completo (incluyendo currentVersion.data) por id o slug.',
    inputSchema: { type: 'object', required: ['idOrSlug'], properties: { idOrSlug: { type: 'string' } } },
  },
  {
    name: 'viper_maps_create',
    description: 'Crea un mapa en Viper.io (valida localmente primero). Acepta data inline o mapPath en disco.',
    inputSchema: {
      type: 'object',
      required: ['name'],
      properties: {
        name: { type: 'string' },
        description: { type: 'string' },
        isPublished: { type: 'boolean', default: false },
        coverAssetId: { type: 'string' },
        notes: { type: 'string' },
        data: { type: 'object' },
        mapPath: { type: 'string', description: 'Ruta a un .json local del mapa' },
      },
    },
  },
  {
    name: 'viper_maps_update',
    description: 'Actualiza metadatos, publicación y/o crea nueva versión de data en un mapa.',
    inputSchema: {
      type: 'object',
      required: ['idOrSlug'],
      properties: {
        idOrSlug: { type: 'string' },
        name: { type: 'string' },
        description: { type: 'string' },
        isPublished: { type: 'boolean' },
        coverAssetId: { type: 'string' },
        notes: { type: 'string' },
        data: { type: 'object' },
        mapPath: { type: 'string' },
      },
    },
  },
  {
    name: 'viper_maps_publish',
    description: 'Publica o despublica un mapa (PUT isPublished: true|false).',
    inputSchema: {
      type: 'object',
      required: ['idOrSlug', 'isPublished'],
      properties: { idOrSlug: { type: 'string' }, isPublished: { type: 'boolean' } },
    },
  },
  {
    name: 'viper_maps_delete',
    description: 'Elimina un mapa propio por id o slug.',
    inputSchema: { type: 'object', required: ['idOrSlug'], properties: { idOrSlug: { type: 'string' } } },
  },
  {
    name: 'viper_assets_list',
    description: 'Lista assets en el servidor (scope: public|mine|all, kind opcional).',
    inputSchema: {
      type: 'object',
      properties: {
        scope: { type: 'string', enum: ['public', 'mine', 'all'], default: 'public' },
        kind: { type: 'string' },
      },
    },
  },
  {
    name: 'viper_prefabs_list',
    description: 'Lista prefabs guardados en el servidor Viper.io.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'viper_emote_library_list',
    description: 'Lista la librería de emotes del servidor.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'viper_screen_presets_list',
    description: 'Lista presets de pantallas / Viper Motion del servidor.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'viper_map_new',
    description: 'Crea un archivo JSON de mapa local válido (funciona offline) con spawn_point, skybox y landscape opcional.',
    inputSchema: {
      type: 'object',
      required: ['mapPath'],
      properties: {
        mapPath: { type: 'string' },
        mapSizeX: { type: 'number', default: 120 },
        mapSizeZ: { type: 'number', default: 120 },
        fallDeathY: { type: 'number', default: -20 },
        skyType: { type: 'string' },
        landscapeKind: { type: 'string', enum: ['mountains', 'neon_city', 'floating_islands', 'canyon', 'dead_forest', 'arena_ring'] },
      },
    },
  },
  {
    name: 'viper_map_add_object',
    description: 'Añade un objeto validado a un mapa JSON local (genera UUID automático).',
    inputSchema: {
      type: 'object',
      required: ['mapPath', 'type', 'pos'],
      properties: {
        mapPath: { type: 'string' },
        uuid: { type: 'string' },
        type: { type: 'string' },
        customName: { type: 'string' },
        pos: { type: 'object', required: ['x', 'y', 'z'], properties: { x: { type: 'number' }, y: { type: 'number' }, z: { type: 'number' } } },
        rot: { type: 'object', properties: { x: { type: 'number' }, y: { type: 'number' }, z: { type: 'number' } } },
        originalScale: { type: 'object' },
        color: { type: 'number' },
        opacity: { type: 'number' },
        invisible: { type: 'boolean' },
        logicProperties: { type: 'object' },
        parentId: { type: 'string' },
      },
    },
  },
  {
    name: 'viper_map_set_environment',
    description: 'Configura skybox, landscape3d, solarVisualTimeline, dayNightTimeline, dimensiones o fallDeathY en un mapa local.',
    inputSchema: {
      type: 'object',
      required: ['mapPath', 'patch'],
      properties: { mapPath: { type: 'string' }, patch: { type: 'object' } },
    },
  },
  {
    name: 'viper_map_set_camera_profile',
    description: 'Agrega o actualiza un perfil de cámara en gameConfig.cameraProfiles[] (máx 32).',
    inputSchema: {
      type: 'object',
      required: ['mapPath', 'profile'],
      properties: { mapPath: { type: 'string' }, profile: { type: 'object' } },
    },
  },
  {
    name: 'viper_map_add_sequence',
    description: 'Agrega un bloque a gameConfig.sequences[] (start_signal, time_wait, camera_profile, kill_player, checkpoint, end_game, loop_game).',
    inputSchema: {
      type: 'object',
      required: ['mapPath', 'block'],
      properties: { mapPath: { type: 'string' }, block: { type: 'object' } },
    },
  },
  {
    name: 'viper_map_validate',
    description: 'Valida un mapa JSON (inline o mapPath) contra las reglas reales de Viper.io (2 MB, UUIDs, refs rotas, landscape, cámaras).',
    inputSchema: {
      type: 'object',
      properties: { mapPath: { type: 'string' }, data: { type: 'object' } },
    },
  },
  {
    name: 'viper_context_query',
    description: 'Consulta el catálogo oficial de capacidades del motor usando scripts/viper-context.mjs.',
    inputSchema: {
      type: 'object',
      required: ['query'],
      properties: { query: { type: 'string' } },
    },
  },
  {
    name: 'store_search',
    description: 'Busca en el Creator Store interno (objetos, shaders, props procedurales, skyboxes, landscapes, cámaras, emotes, VFX, plantillas, modelos, custom).',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string' },
        category: { type: 'string' },
        kind: { type: 'string' },
        source: { type: 'string', enum: ['builtin', 'custom'] },
        limit: { type: 'number', default: 20 },
      },
    },
  },
  {
    name: 'store_get',
    description: 'Obtiene el detalle completo de un ítem del Creator Store por id.',
    inputSchema: { type: 'object', required: ['id'], properties: { id: { type: 'string' } } },
  },
  {
    name: 'store_insert_into_map',
    description: 'Inserta un ítem del Creator Store (objeto, skybox, landscape o perfil de cámara) directo en un mapa JSON local.',
    inputSchema: {
      type: 'object',
      required: ['mapPath', 'itemId'],
      properties: { mapPath: { type: 'string' }, itemId: { type: 'string' }, options: { type: 'object' } },
    },
  },
  {
    name: 'store_register_custom',
    description: 'Registra una nueva pieza o preset reutilizable en creator-store/custom/ y reindexa el catálogo.',
    inputSchema: {
      type: 'object',
      required: ['item'],
      properties: { item: { type: 'object' } },
    },
  },
];

async function callTool(name, args = {}) {
  switch (name) {
    case 'viper_health':
      return apiFetch('/health');
    case 'viper_auth_register': {
      const r = await apiFetch('/auth/register', { method: 'POST', body: args });
      if (r.session?.token) saveToken(r.session.token, r.user);
      return { ok: true, user: r.user, expiresAt: r.session?.expiresAt, tokenSavedTo: SESSION_FILE };
    }
    case 'viper_auth_login': {
      const r = await apiFetch('/auth/login', { method: 'POST', body: args });
      if (r.session?.token) saveToken(r.session.token, r.user);
      return { ok: true, user: r.user, expiresAt: r.session?.expiresAt, tokenSavedTo: SESSION_FILE };
    }
    case 'viper_maps_list':
      return apiFetch(`/maps?scope=${encodeURIComponent(args.scope || 'all')}`);
    case 'viper_maps_get':
      return apiFetch(`/maps/${encodeURIComponent(args.idOrSlug)}`);
    case 'viper_maps_create': {
      const data = args.data || (args.mapPath ? loadMapFile(args.mapPath) : createEmptyMapData());
      const v = validateMapData(data);
      if (!v.valid) throw new Error(`Validación local falló: ${v.errors.join(' | ')}`);
      const payload = {
        name: args.name,
        description: args.description ?? null,
        isPublished: Boolean(args.isPublished),
        coverAssetId: args.coverAssetId ?? null,
        notes: args.notes || 'Creado vía MCP Viper.io',
        data,
      };
      const r = await apiFetch('/maps', { method: 'POST', body: payload, auth: true });
      return { ...r, localValidation: v };
    }
    case 'viper_maps_update': {
      const payload = {};
      for (const k of ['name', 'description', 'isPublished', 'coverAssetId', 'notes']) {
        if (args[k] !== undefined) payload[k] = args[k];
      }
      if (args.data || args.mapPath) {
        const data = args.data || loadMapFile(args.mapPath);
        const v = validateMapData(data);
        if (!v.valid) throw new Error(`Validación local falló: ${v.errors.join(' | ')}`);
        payload.data = data;
      }
      return apiFetch(`/maps/${encodeURIComponent(args.idOrSlug)}`, { method: 'PUT', body: payload, auth: true });
    }
    case 'viper_maps_publish':
      return apiFetch(`/maps/${encodeURIComponent(args.idOrSlug)}`, { method: 'PUT', body: { isPublished: Boolean(args.isPublished) }, auth: true });
    case 'viper_maps_delete':
      return apiFetch(`/maps/${encodeURIComponent(args.idOrSlug)}`, { method: 'DELETE', auth: true });
    case 'viper_assets_list': {
      const qs = new URLSearchParams({ scope: args.scope || 'public' });
      if (args.kind) qs.set('kind', args.kind);
      return apiFetch(`/assets?${qs.toString()}`);
    }
    case 'viper_prefabs_list':
      return apiFetch('/prefabs');
    case 'viper_emote_library_list':
      return apiFetch('/emote-library');
    case 'viper_screen_presets_list':
      return apiFetch('/screen-presets');
    case 'viper_map_new': {
      const data = createEmptyMapData(args);
      saveMapFile(args.mapPath, data);
      return { saved: args.mapPath, validation: validateMapData(data) };
    }
    case 'viper_map_add_object': {
      const map = loadMapFile(args.mapPath);
      map.objects = Array.isArray(map.objects) ? map.objects : [];
      const obj = {
        uuid: args.uuid || crypto.randomUUID(),
        type: args.type,
        color: args.color ?? 0xffffff,
        originalScale: args.originalScale || { x: 2, y: 2, z: 2 },
        pos: args.pos,
        rot: args.rot || { x: 0, y: 0, z: 0 },
        opacity: args.opacity ?? 1,
        invisible: Boolean(args.invisible),
        customName: args.customName || args.type,
        logicProperties: args.logicProperties ?? null,
        parentId: args.parentId ?? null,
        order: map.objects.length,
      };
      map.objects.push(obj);
      saveMapFile(args.mapPath, map);
      return { added: obj, validation: validateMapData(map) };
    }
    case 'viper_map_set_environment': {
      const map = loadMapFile(args.mapPath);
      map.environmentConfig = { ...(map.environmentConfig || {}), ...args.patch };
      saveMapFile(args.mapPath, map);
      return { environmentConfig: map.environmentConfig, validation: validateMapData(map) };
    }
    case 'viper_map_set_camera_profile': {
      const map = loadMapFile(args.mapPath);
      map.gameConfig = map.gameConfig || {};
      map.gameConfig.cameraProfiles = Array.isArray(map.gameConfig.cameraProfiles) ? map.gameConfig.cameraProfiles : [];
      const p = args.profile;
      const idx = map.gameConfig.cameraProfiles.findIndex((x) => x.id === p.id);
      if (idx >= 0) map.gameConfig.cameraProfiles[idx] = p;
      else map.gameConfig.cameraProfiles.push(p);
      saveMapFile(args.mapPath, map);
      return { cameraProfiles: map.gameConfig.cameraProfiles, validation: validateMapData(map) };
    }
    case 'viper_map_add_sequence': {
      const map = loadMapFile(args.mapPath);
      map.gameConfig = map.gameConfig || {};
      map.gameConfig.sequences = Array.isArray(map.gameConfig.sequences) ? map.gameConfig.sequences : [];
      map.gameConfig.sequences.push(args.block);
      saveMapFile(args.mapPath, map);
      return { sequenceCount: map.gameConfig.sequences.length, validation: validateMapData(map) };
    }
    case 'viper_map_validate': {
      const data = args.data || loadMapFile(args.mapPath);
      return validateMapData(data);
    }
    case 'viper_context_query': {
      const script = path.join(VIPER_ROOT, 'scripts', 'viper-context.mjs');
      const out = execFileSync('node', [script, 'query', args.query], { cwd: VIPER_ROOT, encoding: 'utf8', maxBuffer: 4 * 1024 * 1024 });
      try { return JSON.parse(out); } catch { return { raw: out }; }
    }
    case 'store_search':
      return searchStore(args);
    case 'store_get':
      return getStoreItem(args.id);
    case 'store_insert_into_map':
      return insertStoreItemIntoMap(args.mapPath, args.itemId, args.options || {});
    case 'store_register_custom':
      return registerCustomItem(args.item);
    default:
      throw new Error(`Tool desconocida: ${name}`);
  }
}

function send(msg) {
  process.stdout.write(JSON.stringify(msg) + '\n');
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', async (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let req;
  try { req = JSON.parse(trimmed); } catch { return; }
  const { id, method, params } = req;

  if (method === 'initialize') {
    return send({
      jsonrpc: '2.0',
      id,
      result: {
        protocolVersion: params?.protocolVersion || '2024-11-05',
        capabilities: { tools: {} },
        serverInfo: { name: 'viper-io-internal-mcp', version: '1.0.0' },
      },
    });
  }
  if (method === 'notifications/initialized' || method === 'notifications/cancelled') {
    return;
  }
  if (method === 'ping') {
    return send({ jsonrpc: '2.0', id, result: {} });
  }
  if (method === 'tools/list') {
    return send({ jsonrpc: '2.0', id, result: { tools: TOOLS } });
  }
  if (method === 'tools/call') {
    try {
      const data = await callTool(params?.name, params?.arguments || {});
      return send({
        jsonrpc: '2.0',
        id,
        result: {
          content: [{ type: 'text', text: JSON.stringify(data, null, 2) }],
          isError: false,
        },
      });
    } catch (err) {
      return send({
        jsonrpc: '2.0',
        id,
        result: {
          content: [{ type: 'text', text: `ERROR: ${err.message}` }],
          isError: true,
        },
      });
    }
  }
  if (id !== undefined) {
    send({ jsonrpc: '2.0', id, error: { code: -32601, message: `Method not found: ${method}` } });
  }
});
