---
name: viper-creator-store
description: Cómo buscar, reutilizar, insertar y registrar piezas en el Creator Store interno de Viper.io antes de construir objetos o presets desde cero.
---

# Viper Creator Store — Buscar → Insertar → Crear

## Regla de oro
**Busca primero, inventa después.** Antes de armar un objeto, skybox, landscape, cámara o VFX a mano, consulta el Creator Store interno.

## Flujo
1. **Buscar (vía MCP o CLI):**
   - MCP: `store_search(query, category?, kind?)`
   - CLI: `node C:\Users\Usuario\Desktop\Proyectos\viper-internal-tools\creator-store\cli.mjs search "tron"`
   - Categorías: `construccion`, `shaders`, `logica`, `vehiculos`, `props_procedurales`, `entornos`, `skyboxes`, `vfx`, `camaras`, `emotes`, `modelos_3d`, `plantillas_mapa`, `pantallas_motion`, `shaderbrew`, `death_lab`.
2. **Revisar peso y compatibilidad:**
   - Evita modelos marcados con `⚠️ PESADO (>5 MB)` (`torreta.glb` 33 MB, `cesarM.glb` 13 MB, `hierro.png` 8 MB) salvo que se optimicen primero.
3. **Insertar directo al mapa JSON:**
   - MCP: `store_insert_into_map(mapPath, itemId, { pos, rot, scale, logicProperties })`
   - CLI: `node ...\creator-store\cli.mjs insert mapa.json shader:shader_beacon 10 1 0`
4. **Si no existe → crearlo y registrarlo:**
   - Compón el objeto/config con primitivas reales (`wall`, `pillar`, `ramp`, `shader_*`) o un nuevo preset JSON y guárdalo con `store_register_custom` para que quede en `creator-store/custom/` y reaparezca en futuras búsquedas.
   - Si falta una categoría completa (audio/SFX, edificios modulares, texturas PBR), consulta `cli.mjs gaps` (prioriza CC0: **Kenney.nl**, **Quaternius**, **ambientCG**, **Freesound CC0**).
