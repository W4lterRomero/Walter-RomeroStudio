#!/usr/bin/env python3
"""
Walter Romero Studio — Conversor Real de Catastros / NYC Open Data / OSM -> Mapa Shooter Viper.io

Convierte huellas reales de edificios y calles de cualquier ciudad o pueblo real del mundo
en un mapa jugable de Viper.io 100% compatible con CityStreetNetwork + bloques OBB rotados
optimizados para correr a 60 FPS en Chrome (< 1.9 MiB JSON, <= 400 bloques de edificios).

Cero dependencias externas (100% Python 3 stdlib).

Ejemplos de uso:
  # 1. Pueblo blanco real de España (Frigiliana, Málaga) -> JSON + subir a Viper.io local
  python3 scripts/linux/catastro_to_viper.py --preset pueblo-frigiliana --publish

  # 2. Plaza Mayor de Madrid -> JSON + subir a Viper.io local
  python3 scripts/linux/catastro_to_viper.py --preset madrid-plaza-mayor --publish

  # 3. Times Square, Nueva York -> JSON + subir a Viper.io local
  python3 scripts/linux/catastro_to_viper.py --preset nyc-times-square --publish

  # 4. Cualquier pueblo o ciudad por coordenadas
  python3 scripts/linux/catastro_to_viper.py --lat 40.4071 --lon -1.4437 --radius 155 --name "Albarracin Shooter" --style spain

  # 5. Desde GeoJSON descargado manualmente (NYC Open Data / Catastro INSPIRE convertido a GeoJSON)
  python3 scripts/linux/catastro_to_viper.py --geojson mi_pueblo.geojson --name "Mi Pueblo Catastro" --style spain --publish
"""
import argparse
import json
import math
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
]

PRESETS = {
    "nyc-times-square": {
        "lat": 40.7580,
        "lon": -73.9855,
        "radius": 185,
        "style": "nyc",
        "slug": "catastro-nyc-times-square-shooter",
        "name": "NYC Times Square Real (Catastro/OSM Shooter)",
    },
    "madrid-plaza-mayor": {
        "lat": 40.4155,
        "lon": -3.7074,
        "radius": 155,
        "style": "spain",
        "slug": "catastro-madrid-plaza-mayor-shooter",
        "name": "Madrid Plaza Mayor Real (Catastro/OSM Shooter)",
    },
    "pueblo-frigiliana": {
        "lat": 36.7916,
        "lon": -3.8950,
        "radius": 145,
        "style": "spain_white",
        "slug": "catastro-frigiliana-espana-shooter",
        "name": "Frigiliana España Real (Pueblo Blanco Shooter)",
    },
    "pueblo-albarracin": {
        "lat": 40.4071,
        "lon": -1.4437,
        "radius": 150,
        "style": "spain",
        "slug": "catastro-albarracin-espana-shooter",
        "name": "Albarracín España Real (Pueblo Medieval Shooter)",
    },
}

TEX = {
    "concrete": "/assets/textures/obj/concrete.png",
    "brick": "/assets/textures/obj/brick.png",
    "iron": "/assets/textures/obj/hierro.png",
    "wood": "/assets/textures/obj/wood.png",
}

HIGHWAY_WIDTH = {
    "primary": 13.0,
    "secondary": 10.5,
    "tertiary": 9.0,
    "unclassified": 7.5,
    "residential": 7.0,
    "living_street": 6.0,
    "pedestrian": 6.5,
    "service": 5.0,
}


def uid() -> str:
    return str(uuid.uuid4())


def tile_cfg(tile_size: float = 4.0) -> dict:
    return {
        "fitMode": "tile",
        "offsetX": 0,
        "offsetY": 0,
        "repeatX": 1,
        "repeatY": 1,
        "rotation": 0,
        "tileSize": tile_size,
        "patternVariation": False,
    }


def make_box(name, x, y, z, sx, sy, sz, color, rot_y=0.0, tex=None, tile=4.0, opacity=1.0, obj_type="wall", logic=None):
    o = {
        "uuid": uid(),
        "customName": name,
        "type": obj_type,
        "pos": {"x": round(x, 3), "y": round(y, 3), "z": round(z, 3)},
        "rot": {"x": 0.0, "y": round(rot_y, 4), "z": 0.0},
        "originalScale": {"x": round(sx, 3), "y": round(sy, 3), "z": round(sz, 3)},
        "color": color,
        "opacity": opacity,
        "texturePath": tex,
        "textureAssetId": None,
        "textureSettings": tile_cfg(tile) if tex else None,
    }
    if logic is not None:
        o["logicProperties"] = logic
    return o


# ---------------- GEOMETRY (PURE PYTHON STDLIB) ----------------

def latlon_to_xz(lat: float, lon: float, lat0: float, lon0: float) -> tuple[float, float]:
    """Local tangent metric projection in meters (Three.js XZ: +X East, -Z North)."""
    meters_per_deg_lat = 111320.0
    meters_per_deg_lon = 111320.0 * math.cos(math.radians(lat0))
    x = (lon - lon0) * meters_per_deg_lon
    z = -(lat - lat0) * meters_per_deg_lat
    return (x, z)


def convex_hull(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    pts = sorted(set((round(p[0], 4), round(p[1], 4)) for p in pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def polygon_area(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3:
        return 0.0
    area = 0.0
    for i in range(len(pts)):
        x1, z1 = pts[i]
        x2, z2 = pts[(i + 1) % len(pts)]
        area += x1 * z2 - x2 * z1
    return abs(area) * 0.5


def min_area_obb(pts: list[tuple[float, float]]) -> tuple[float, float, float, float, float]:
    """Exact minimum-area oriented bounding box (cx, cz, width, depth, yaw_rad) via hull edges."""
    hull = convex_hull(pts)
    if len(hull) < 3:
        xs = [p[0] for p in pts]
        zs = [p[1] for p in pts]
        return ((min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2, max(2.0, max(xs) - min(xs)), max(2.0, max(zs) - min(zs)), 0.0)

    best = None
    n = len(hull)
    for i in range(n):
        x1, z1 = hull[i]
        x2, z2 = hull[(i + 1) % n]
        dx, dz = x2 - x1, z2 - z1
        L = math.hypot(dx, dz)
        if L < 1e-6:
            continue
        ux, uz = dx / L, dz / L
        vx, vz = -uz, ux
        us = [p[0] * ux + p[1] * uz for p in hull]
        vs = [p[0] * vx + p[1] * vz for p in hull]
        min_u, max_u = min(us), max(us)
        min_v, max_v = min(vs), max(vs)
        w = max_u - min_u
        d = max_v - min_v
        area = w * d
        if best is None or area < best[0]:
            cu = (min_u + max_u) * 0.5
            cv = (min_v + max_v) * 0.5
            cx = cu * ux + cv * vx
            cz = cu * uz + cv * vz
            # Three.js Y-rotation maps local +X=(1,0,0) to (cos(yaw), 0, -sin(yaw))
            yaw = math.atan2(-uz, ux)
            best = (area, cx, cz, max(2.0, w), max(2.0, d), yaw)
    _, cx, cz, w, d, yaw = best
    return (cx, cz, w, d, yaw)


def simplify_polyline(pts: list[tuple[float, float]], tol: float = 1.6) -> list[tuple[float, float]]:
    if len(pts) <= 2:
        return pts
    ax, az = pts[0]
    bx, bz = pts[-1]
    dx, dz = bx - ax, bz - az
    denom = math.hypot(dx, dz)
    max_d = -1.0
    max_i = 0
    for i in range(1, len(pts) - 1):
        px, pz = pts[i]
        if denom < 1e-6:
            dist = math.hypot(px - ax, pz - az)
        else:
            dist = abs(dz * px - dx * pz + bx * az - bz * ax) / denom
        if dist > max_d:
            max_d = dist
            max_i = i
    if max_d > tol:
        left = simplify_polyline(pts[: max_i + 1], tol)
        right = simplify_polyline(pts[max_i:], tol)
        return left[:-1] + right
    return [pts[0], pts[-1]]


def split_city_network(raw_streets: list[dict], roundabouts: list[dict], cell_size=36, default_w=8.0, default_sw=1.6) -> dict:
    """Port exacto del divisor de intersecciones de CityStreetNetwork.ts."""
    EPS = 1e-5
    streets = [s for s in raw_streets if math.hypot(s["b"]["x"] - s["a"]["x"], s["b"]["z"] - s["a"]["z"]) > 1.5]
    cuts = [[0.0, 1.0] for _ in streets]

    def cross2(x, z, u, v):
        return x * v - z * u

    def add_cut(arr, t):
        if EPS < t < 1.0 - EPS:
            arr.append(t)

    for i in range(len(streets)):
        a = streets[i]
        dx, dz = a["b"]["x"] - a["a"]["x"], a["b"]["z"] - a["a"]["z"]
        for j in range(i + 1, len(streets)):
            b = streets[j]
            ex, ez = b["b"]["x"] - b["a"]["x"], b["b"]["z"] - b["a"]["z"]
            x, z = b["a"]["x"] - a["a"]["x"], b["a"]["z"] - a["a"]["z"]
            den = cross2(dx, dz, ex, ez)
            if abs(den) > EPS:
                t = cross2(x, z, ex, ez) / den
                u = cross2(x, z, dx, dz) / den
                if -EPS <= t <= 1.0 + EPS and -EPS <= u <= 1.0 + EPS:
                    add_cut(cuts[i], t)
                    add_cut(cuts[j], u)

    uniq = {}
    for i, s in enumerate(streets):
        ts = sorted(cuts[i])
        for k in range(1, len(ts)):
            t0, t1 = ts[k - 1], ts[k]
            pa = {
                "x": round(s["a"]["x"] + (s["b"]["x"] - s["a"]["x"]) * t0, 2),
                "z": round(s["a"]["z"] + (s["b"]["z"] - s["a"]["z"]) * t0, 2),
            }
            pb = {
                "x": round(s["a"]["x"] + (s["b"]["x"] - s["a"]["x"]) * t1, 2),
                "z": round(s["a"]["z"] + (s["b"]["z"] - s["a"]["z"]) * t1, 2),
            }
            if math.hypot(pb["x"] - pa["x"], pb["z"] - pa["z"]) < 1.2:
                continue
            ka = f"{round(pa['x']*10)},{round(pa['z']*10)}"
            kb = f"{round(pb['x']*10)},{round(pb['z']*10)}"
            key = "/".join(sorted([ka, kb]))
            if key not in uniq:
                uniq[key] = {"a": pa, "b": pb, "width": s["width"], "sidewalk": s["sidewalk"]}

    return {
        "cellSize": cell_size,
        "width": default_w,
        "sidewalk": default_sw,
        "automaticMarkings": True,
        "streets": list(uniq.values()),
        "roundabouts": roundabouts,
    }


# ---------------- DATA FETCHING (OSM OVERPASS / GEOJSON) ----------------

def parse_height_meters(tags: dict, style: str, area: float) -> float:
    for k in ("height", "building:height", "heightroof"):
        v = tags.get(k)
        if v is not None:
            try:
                s = str(v).lower().replace("m", "").strip()
                val = float(s.split()[0])
                if k == "heightroof":  # NYC Open Data uses feet
                    val *= 0.3048
                if 2.5 <= val <= 450.0:
                    return val
            except ValueError:
                pass
    for k in ("building:levels", "numberOfFloorsAboveGround", "levels"):
        v = tags.get(k)
        if v is not None:
            try:
                lv = float(str(v).strip().split()[0])
                if 1 <= lv <= 110:
                    return lv * (3.6 if style == "nyc" else 3.2)
            except ValueError:
                pass
    if style == "nyc":
        return 34.0 if area > 450 else 18.0
    if style == "spain_white":
        return 7.5 if area > 120 else 5.5
    return 13.5 if area > 250 else 9.5


def fetch_overpass(lat: float, lon: float, radius: float) -> tuple[list[dict], list[dict]]:
    dlat = radius / 111320.0
    dlon = radius / (111320.0 * math.cos(math.radians(lat)))
    s, w, n, e = lat - dlat, lon - dlon, lat + dlat, lon + dlon
    query = f"""
[out:json][timeout:35];
(
  way["building"]({s:.6f},{w:.6f},{n:.6f},{e:.6f});
  way["highway"~"^(primary|secondary|tertiary|unclassified|residential|living_street|pedestrian)$"]({s:.6f},{w:.6f},{n:.6f},{e:.6f});
);
out body;
>;
out skel qt;
"""
    raw = None
    last_err = None
    for ep in OVERPASS_ENDPOINTS:
        try:
            req = urllib.request.Request(
                ep,
                data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
                headers={"User-Agent": "WalterRomeroStudio-ViperCatastro/1.0"},
            )
            with urllib.request.urlopen(req, timeout=40) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                print(f"✅ Datos OSM descargados desde {ep}")
                break
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            print(f"⚠️  Endpoint {ep} falló ({exc}), probando respaldo...")
    if raw is None:
        raise RuntimeError(f"No se pudo consultar Overpass API: {last_err}")

    nodes = {el["id"]: (el["lat"], el["lon"]) for el in raw["elements"] if el["type"] == "node"}
    buildings, streets = [], []
    for el in raw["elements"]:
        if el["type"] != "way" or "nodes" not in el:
            continue
        tags = el.get("tags", {})
        coords = [latlon_to_xz(nodes[nid][0], nodes[nid][1], lat, lon) for nid in el["nodes"] if nid in nodes]
        if len(coords) < 2:
            continue
        if "building" in tags and len(coords) >= 3:
            buildings.append({"coords": coords, "tags": tags})
        elif "highway" in tags:
            streets.append({"coords": coords, "tags": tags})
    return buildings, streets


def load_geojson(path: Path) -> tuple[list[dict], list[dict], float, float]:
    gj = json.loads(path.read_text(encoding="utf-8"))
    feats = gj.get("features", [])
    all_ll = []

    def collect(geom):
        gtype = geom.get("type")
        c = geom.get("coordinates", [])
        if gtype == "Polygon" and c:
            all_ll.extend(c[0])
        elif gtype == "MultiPolygon" and c:
            for poly in c:
                if poly:
                    all_ll.extend(poly[0])
        elif gtype == "LineString":
            all_ll.extend(c)

    for f in feats:
        if f.get("geometry"):
            collect(f["geometry"])
    if not all_ll:
        raise ValueError("El archivo GeoJSON no contiene geometrías válidas.")
    lon0 = sum(p[0] for p in all_ll) / len(all_ll)
    lat0 = sum(p[1] for p in all_ll) / len(all_ll)

    buildings, streets = [], []
    for f in feats:
        geom = f.get("geometry") or {}
        props = f.get("properties") or {}
        gtype = geom.get("type")
        c = geom.get("coordinates", [])
        if gtype == "Polygon" and c:
            pts = [latlon_to_xz(p[1], p[0], lat0, lon0) for p in c[0]]
            buildings.append({"coords": pts, "tags": props})
        elif gtype == "MultiPolygon" and c:
            for poly in c:
                if poly:
                    pts = [latlon_to_xz(p[1], p[0], lat0, lon0) for p in poly[0]]
                    buildings.append({"coords": pts, "tags": props})
        elif gtype == "LineString" and len(c) >= 2:
            pts = [latlon_to_xz(p[1], p[0], lat0, lon0) for p in c]
            streets.append({"coords": pts, "tags": props})
    return buildings, streets, lat0, lon0


# ---------------- VIPER.IO MAP BUILDER ----------------

def pick_building_palette(style: str, idx: int, height: float) -> tuple[int, str, float]:
    if style == "nyc":
        if height >= 48:
            return ([0x25384d, 0x1e293b, 0x334155][idx % 3], TEX["iron"], 6.0)
        return ([0x9b5d47, 0x64748b, 0xb89f84, 0x475569][idx % 4], TEX["brick"] if idx % 2 == 0 else TEX["concrete"], 5.0)
    if style == "spain_white":
        return ([0xf4f1ea, 0xebe6dc, 0xf8f6f2, 0xe8dfd1][idx % 4], TEX["concrete"], 4.0)
    return ([0xd9b991, 0xc7926b, 0xe5d3b3, 0xb5674b][idx % 4], TEX["brick"] if idx % 3 == 0 else TEX["concrete"], 4.5)


def build_viper_city_map(buildings_raw, streets_raw, *, map_name: str, style: str, radius: float, max_buildings: int = 320, max_streets: int = 90) -> dict:
    objects = []

    # 1. CityStreetNetwork (1 solo objeto road_track)
    raw_segments = []
    roundabouts = []
    for st in streets_raw:
        tags = st["tags"]
        hw = tags.get("highway", "residential")
        w = HIGHWAY_WIDTH.get(hw, 7.0)
        sw = 2.2 if style == "nyc" else 1.4
        pts = [(p[0], p[1]) for p in st["coords"] if abs(p[0]) <= radius * 1.15 and abs(p[1]) <= radius * 1.15]
        if len(pts) < 2:
            continue
        if tags.get("junction") == "roundabout" and len(pts) >= 4:
            cx = sum(p[0] for p in pts) / len(pts)
            cz = sum(p[1] for p in pts) / len(pts)
            rad = sum(math.hypot(p[0] - cx, p[1] - cz) for p in pts) / len(pts)
            if 6.0 <= rad <= 45.0:
                roundabouts.append({"center": {"x": round(cx, 2), "z": round(cz, 2)}, "radius": round(rad, 2), "width": w, "sidewalk": sw})
                continue
        simp = simplify_polyline(pts, tol=2.2)
        for i in range(len(simp) - 1):
            a, b = simp[i], simp[i + 1]
            if math.hypot(b[0] - a[0], b[1] - a[1]) >= 3.5:
                raw_segments.append({"a": {"x": a[0], "z": a[1]}, "b": {"x": b[0], "z": b[1]}, "width": w, "sidewalk": sw})

    # Prioritize segments closest to center if > max_streets to keep CityStreetGeometry fast in Chrome
    raw_segments.sort(key=lambda s: math.hypot((s["a"]["x"] + s["b"]["x"]) * 0.5, (s["a"]["z"] + s["b"]["z"]) * 0.5))
    raw_segments = raw_segments[:max_streets]
    city_net = split_city_network(raw_segments, roundabouts, cell_size=36, default_w=10.0 if style == "nyc" else 7.5, default_sw=2.0 if style == "nyc" else 1.4)
    if len(city_net["streets"]) > 110:
        city_net["streets"] = city_net["streets"][:110]

    objects.append({
        "uuid": uid(),
        "type": "road_track",
        "customName": f"Red Vial Real ({len(city_net['streets'])} tramos · Catastro/OSM)",
        "pos": {"x": 0, "y": 0.06, "z": 0},
        "rot": {"x": 0, "y": 0, "z": 0},
        "originalScale": {"x": 1, "y": 1, "z": 1},
        "color": "#383e47" if style == "nyc" else "#4a4e54",
        "logicProperties": {
            "isRoadTrack": True,
            "roadSettings": {
                "name": map_name,
                "city": city_net,
                "width": city_net["width"],
                "closed": False,
                "elevation": 0.06,
                "curbHeight": 0.16,
                "resolution": 2,
                "tension": 0.5,
                "banking": 0,
                "asphaltColor": "#383e47" if style == "nyc" else "#4a4e54",
                "whiteLineColor": "#f8fafc",
                "whiteLineWidth": 0.035,
                "whiteLineInset": 0.06,
                "hasCenterLine": True,
                "points": [{"x": 0, "y": 0, "z": 0}, {"x": 10, "y": 0, "z": 0}],
                "heightPoints": [{"distanceNorm": 0, "height": 0}, {"distanceNorm": 1, "height": 0}],
                "worldPosition": {"x": 0, "y": 0.06, "z": 0},
                "worldRotation": {"x": 0, "y": 0, "z": 0},
            },
        },
    })

    # 2. Real Building Footprints -> Rotated OBB blocks (sorted by proximity + area, capped for 60 FPS)
    parsed_b = []
    for b in buildings_raw:
        pts = b["coords"]
        if len(pts) < 3:
            continue
        area = polygon_area(pts)
        if area < 16.0:
            continue
        cx, cz, w, d, yaw = min_area_obb(pts)
        dist_c = math.hypot(cx, cz)
        if dist_c > radius * 1.05:
            continue
        h = parse_height_meters(b["tags"], style, area)
        parsed_b.append((dist_c - min(40.0, area * 0.02), cx, cz, w, d, h, yaw, b["tags"]))

    parsed_b.sort(key=lambda item: item[0])
    chosen = parsed_b[:max_buildings]
    occupied_rects = []
    rooftop_ladders = 0

    for idx, (_, cx, cz, w, d, h, yaw, tags) in enumerate(chosen):
        bname = tags.get("name") or f"edificio_{idx:03d}"
        col, tex, tsz = pick_building_palette(style, idx, h)
        occupied_rects.append((cx, cz, max(w, d) * 0.58))

        if style == "nyc" and h >= 55.0 and len(objects) < max_buildings + 60:
            # Stepped Manhattan tower (podium + setback shaft)
            pod_h = min(14.0, h * 0.24)
            objects.append(make_box(f"{bname}_podio", cx, pod_h / 2, cz, w, pod_h, d, 0x64748b, rot_y=yaw, tex=TEX["concrete"], tile=5.0))
            shaft_h = h - pod_h
            objects.append(make_box(bname, cx, pod_h + shaft_h / 2, cz, w * 0.80, shaft_h, d * 0.80, col, rot_y=yaw, tex=tex, tile=6.0))
        else:
            objects.append(make_box(bname, cx, h / 2, cz, w, h, d, col, rot_y=yaw, tex=tex, tile=tsz))
            # Add terracotta cap on Spanish buildings
            if style in ("spain", "spain_white") and idx % 3 == 0 and len(objects) < max_buildings + 55:
                objects.append(make_box(f"{bname}_tejado", cx, h + 0.35, cz, w + 0.35, 0.7, d + 0.35, 0xa84a32, rot_y=yaw, tex=TEX["brick"], tile=2.5))

        # Add rooftop ladders on 8 well-placed mid-height buildings for vertical shooter combat
        if rooftop_ladders < 8 and 6.0 <= h <= 22.0 and math.hypot(cx, cz) < radius * 0.72 and idx % 7 == 0:
            lx = cx + math.cos(yaw) * (w * 0.5 + 0.35)
            lz = cz - math.sin(yaw) * (w * 0.5 + 0.35)
            objects.append(make_box(f"escalera_azotea_{rooftop_ladders}", lx, h / 2, lz, 0.4, h, 1.4, 0xf59e0b, rot_y=yaw, obj_type="ladder", tex=TEX["iron"], tile=2.0))
            rooftop_ladders += 1

    # 3. Validated Shooter Spawn Points (placed along street nodes clear of buildings)
    def is_free(x, z, pad=2.5):
        return all(math.hypot(x - bx, z - bz) > br + pad for bx, bz, br in occupied_rects)

    spawns = []
    candidates = [(0.0, 0.0)]
    for s in city_net["streets"]:
        candidates.append((s["a"]["x"], s["a"]["z"]))
        candidates.append(((s["a"]["x"] + s["b"]["x"]) * 0.5, (s["a"]["z"] + s["b"]["z"]) * 0.5))
    for cx, cz in candidates:
        if len(spawns) >= 10:
            break
        if math.hypot(cx, cz) < radius * 0.82 and is_free(cx, cz, pad=1.8):
            if all(math.hypot(cx - sx, cz - sz) > 22.0 for sx, sz in spawns):
                spawns.append((cx, cz))
                objects.append({
                    "uuid": uid(),
                    "type": "spawn_point",
                    "customName": f"Spawn Shooter {len(spawns)}",
                    "pos": {"x": round(cx, 2), "y": 1.2, "z": round(cz, 2)},
                    "rot": {"x": 0, "y": 0, "z": 0},
                    "originalScale": {"x": 2, "y": 2, "z": 2},
                    "color": 0x38bdf8 if len(spawns) % 2 == 1 else 0xf59e0b,
                    "opacity": 1,
                })
                # Place tactical street cover nearby
                objects.append(make_box(f"cobertura_{len(spawns)}", cx + 4.2, 0.65, cz + 2.0, 2.8, 1.3, 0.7, 0x475569, tex=TEX["concrete"], tile=2.0))

    if not spawns:
        objects.append({
            "uuid": uid(), "type": "spawn_point", "customName": "Spawn Central",
            "pos": {"x": 0, "y": 18.0, "z": 0}, "rot": {"x": 0, "y": 0, "z": 0},
            "originalScale": {"x": 2, "y": 2, "z": 2}, "color": 0x38bdf8, "opacity": 1,
        })

    map_dim = int(math.ceil(radius * 2.5 / 50.0) * 50)
    is_nyc = style == "nyc"
    data = {
        "version": "1.0",
        "mapSize": map_dim,
        "objects": objects,
        "gameConfig": {"sequences": [], "triggers": []},
        "environmentConfig": {
            "skyType": "skybox:/assets/skybox/Cubemap/Cubemap_Sky_08-512x512.png",
            "skyboxRotation": 0.25,
            "mapSizeX": map_dim,
            "mapSizeZ": map_dim,
            "fallDeath": False,
            "fallDeathY": -40,
            "invisibleWalls": True,
            "environmentIntensity": 1.12,
            "backgroundIntensity": 1.05,
            "groundTexturePath": TEX["concrete"],
            "groundTextureSettings": tile_cfg(6.0),
            "cameraLayers": [
                {"effect": "bloom", "enabled": True, "strength": 0.35 if is_nyc else 0.26},
                {"effect": "vignette", "enabled": True, "strength": 0.20},
            ],
            "groundGroups": [{
                "id": "default",
                "name": "Pavimento Urbano",
                "color": "#334155" if is_nyc else "#9e9282",
                "color3D": "#334155" if is_nyc else "#9e9282",
                "texturePath": TEX["concrete"],
                "textureAssetId": None,
                "textureSettings": tile_cfg(6.0),
            }],
            "landscape3d": {
                "kind": "neon_city" if is_nyc else "mountains",
                "mode": "horizon",
                "seed": 4041,
                "radius": max(520, map_dim),
                "innerRadius": int(radius * 1.15),
                "height": 2.0 if is_nyc else 1.4,
                "density": 1.15,
                "color": "#1e293b" if is_nyc else "#6b7c5c",
                "accent": "#38bdf8" if is_nyc else "#e5b54a",
                "glow": 1.0 if is_nyc else 0.35,
                "detail": "high",
                "offsetY": -4,
            },
            "dayNightProfiles": [{
                "id": "catastro_golden_hour",
                "name": "Hora Dorada Urbana",
                "timeline": [{
                    "id": "sunset_tactical",
                    "icon": "☀️",
                    "time": 17.2 if is_nyc else 16.5,
                    "label": "Atardecer Urbano",
                    "skyType": "skybox:/assets/skybox/Cubemap/Cubemap_Sky_08-512x512.png",
                    "fogColor": "#cbd5e1" if is_nyc else "#e8dcc8",
                    "fogNear": 140,
                    "fogFar": 520,
                    "sunColor": "#ffcf96" if is_nyc else "#fff0d4",
                    "sunIntensity": 1.8,
                    "sunElevation": 22 if is_nyc else 32,
                    "sunAzimuth": 140,
                    "ambientColor": "#8ab4f8",
                    "ambientIntensity": 0.88,
                    "enableSunLight": True,
                    "enableAmbientLight": True,
                    "shadowQuality": "medium",
                }],
            }],
            "activeDayNightProfileId": "catastro_golden_hour",
        },
    }
    return data, {
        "buildings_total": len(buildings_raw),
        "buildings_used": len(chosen),
        "streets_used": len(city_net["streets"]),
        "roundabouts": len(city_net["roundabouts"]),
        "spawns": len(spawns),
        "ladders": rooftop_ladders,
        "objects_total": len(objects),
    }


def publish_to_viper(slug: str, name: str, description: str, data: dict):
    api = os.environ.get("VIPER_API_URL", "http://127.0.0.1:8085/api").rstrip("/")
    user = os.environ.get("VIPER_STUDIO_USER", "viper_studio_local")
    email = os.environ.get("VIPER_STUDIO_EMAIL", "studio@viper.local")
    pwd = os.environ.get("VIPER_STUDIO_PASS", "ViperStudioLocal123!")

    def post_json(url, payload, token=None, method="POST"):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            try:
                return e.code, json.loads(body)
            except Exception:
                return e.code, {"error": body}

    st, auth = post_json(f"{api}/auth/login", {"identifier": email, "email": email, "username": user, "password": pwd})
    if st >= 400:
        st, auth = post_json(f"{api}/auth/register", {"username": user, "displayName": "Viper Studio", "email": email, "password": pwd})
    token = (auth.get("session") or {}).get("token") or auth.get("token")
    if not token:
        raise RuntimeError(f"No se pudo autenticar en {api}: {st} {auth}")

    st, res = post_json(f"{api}/maps", {"slug": slug, "name": name, "description": description, "data": data, "isPublished": True}, token=token)
    if st == 409 or (st >= 400 and "slug" in str(res).lower()):
        # Add short suffix if slug already exists
        slug = f"{slug}-{uuid.uuid4().hex[:4]}"
        st, res = post_json(f"{api}/maps", {"slug": slug, "name": name, "description": description, "data": data, "isPublished": True}, token=token)
    if st >= 400:
        raise RuntimeError(f"Error publicando mapa ({st}): {res}")
    map_id = res.get("id")
    if map_id:
        post_json(f"{api}/maps/{map_id}", {"isPublished": True}, token=token, method="PUT")
    web = os.environ.get("VIPER_WEB_URL", "http://127.0.0.1:4178").rstrip("/")
    print(f"🚀 PUBLICADO EN VIPER.IO: {web}/?map={res.get('slug', slug)} (id={map_id})")


def main():
    ap = argparse.ArgumentParser(description="Conversor Catastro/OSM/GeoJSON -> Mapa Shooter Viper.io")
    ap.add_argument("--preset", choices=sorted(PRESETS.keys()), help="Zona real preconfigurada (NYC o España)")
    ap.add_argument("--lat", type=float, help="Latitud central (WGS84)")
    ap.add_argument("--lon", type=float, help="Longitud central (WGS84)")
    ap.add_argument("--radius", type=float, default=160.0, help="Radio en metros (recomendado 130-220 m para 60 FPS)")
    ap.add_argument("--geojson", type=str, help="Archivo GeoJSON local (NYC Open Data / Catastro INSPIRE)")
    ap.add_argument("--style", choices=["nyc", "spain", "spain_white"], default="spain")
    ap.add_argument("--name", type=str, help="Nombre visible del mapa")
    ap.add_argument("--slug", type=str, help="Slug del mapa")
    ap.add_argument("--max-buildings", type=int, default=300, help="Tope de edificios (default 300 para 60 FPS)")
    ap.add_argument("--out", type=str, help="Ruta de salida JSON (default .work/<slug>.json)")
    ap.add_argument("--publish", action="store_true", help="Publicar directo en Viper.io local via API")
    args = ap.parse_args()

    if args.preset:
        p = PRESETS[args.preset]
        lat, lon, radius, style = p["lat"], p["lon"], args.radius if args.radius != 160.0 else p["radius"], p["style"]
        name = args.name or p["name"]
        slug = args.slug or p["slug"]
        buildings, streets = fetch_overpass(lat, lon, radius)
    elif args.geojson:
        buildings, streets, lat, lon = load_geojson(Path(args.geojson))
        radius, style = args.radius, args.style
        name = args.name or f"Mapa Catastro ({Path(args.geojson).stem})"
        slug = args.slug or f"catastro-{Path(args.geojson).stem.lower()}"
    elif args.lat is not None and args.lon is not None:
        lat, lon, radius, style = args.lat, args.lon, args.radius, args.style
        name = args.name or f"Ciudad Real ({lat:.4f}, {lon:.4f})"
        slug = args.slug or f"catastro-{abs(int(lat*100))}-{abs(int(lon*100))}"
        buildings, streets = fetch_overpass(lat, lon, radius)
    else:
        ap.error("Debes pasar --preset, --geojson o --lat/--lon.")

    data, stats = build_viper_city_map(buildings, streets, map_name=name, style=style, radius=radius, max_buildings=args.max_buildings)
    payload_bytes = len(json.dumps(data, ensure_ascii=False).encode("utf-8"))
    if payload_bytes > 1_950_000:
        raise RuntimeError(f"JSON excede límite seguro ({payload_bytes} bytes > 1.95 MB). Reduce --radius o --max-buildings.")

    studio_dir = Path(__file__).resolve().parents[2]
    work_dir = Path(os.environ.get("WORK_DIR", studio_dir / ".work"))
    work_dir.mkdir(parents=True, exist_ok=True)
    out_path = Path(args.out) if args.out else work_dir / f"{slug}.json"
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"✅ Mapa generado: {out_path} ({payload_bytes / 1024:.1f} KB — tope Viper.io 2048 KB)")
    print(f"   Edificios: {stats['buildings_used']}/{stats['buildings_total']} | Calles CityStreetNetwork: {stats['streets_used']} | Rotondas: {stats['roundabouts']} | Spawns: {stats['spawns']} | Escaleras azotea: {stats['ladders']} | Total objetos: {stats['objects_total']}")

    if args.publish:
        desc = f"Recreación 1:1 con datos reales ({lat:.4f}, {lon:.4f}, radio {int(radius)}m): {stats['buildings_used']} edificios OBB + {stats['streets_used']} tramos CityStreetNetwork + combate vertical."
        publish_to_viper(slug, name, desc, data)


if __name__ == "__main__":
    main()
