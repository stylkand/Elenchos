"""Municipality borders for the map, from OpenStreetMap (ODbL).

One Overpass query fetches every municipality (admin_level 7 in Greece) in the Attica area. OSM stores each
border as a set of line segments ("ways"), so we join them into closed rings, then simplify and match each
shape to a Diavgeia municipality by name.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

from .diavgeia import norm

USER_AGENT = "elenchos/0.1 (municipal finance monitor; open source)"
ATTICA_BBOX = (35.9, 22.8, 38.45, 24.3)  # south, west, north, east (includes the islands down to Kythira)

QUERY = """[out:json][timeout:180];
relation["boundary"="administrative"]["admin_level"="7"]({s},{w},{n},{e});
out geom;"""


def fetch_attica(overpass_url: str, opener=urllib.request.urlopen, attempts: int = 4) -> list[dict]:
    """Return GeoJSON-like features {'properties': {'name'}, 'geometry': MultiPolygon} for Attica's area."""
    s, w, n, e = ATTICA_BBOX
    data = urllib.parse.urlencode({"data": QUERY.format(s=s, w=w, n=n, e=e)}).encode()
    wait = 15
    for i in range(1, attempts + 1):
        req = urllib.request.Request(overpass_url, data=data, headers={"User-Agent": USER_AGENT})
        try:
            with opener(req, timeout=300) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 502, 503, 504) or i == attempts:
                raise RuntimeError(f"Overpass HTTP {exc.code}") from None
        except (urllib.error.URLError, TimeoutError) as exc:
            if i == attempts:
                raise RuntimeError(f"Overpass unreachable ({exc})") from None
        print(f"    Overpass busy, retry {i}/{attempts - 1} in {wait}s", flush=True)
        time.sleep(wait)
        wait *= 2
    return parse_relations(payload)


def parse_relations(payload: dict) -> list[dict]:
    features = []
    for el in payload.get("elements", []):
        if el.get("type") != "relation":
            continue
        tags = el.get("tags") or {}
        name = tags.get("name:el") or tags.get("name")
        outer, inner = [], []
        for m in el.get("members", []):
            if m.get("type") != "way" or not m.get("geometry"):
                continue
            line = [[p["lon"], p["lat"]] for p in m["geometry"]]
            (inner if m.get("role") == "inner" else outer).append(line)
        geom = build_multipolygon(join_rings(outer), join_rings(inner))
        if name and geom:
            features.append({"properties": {"name": name}, "geometry": geom})
    return features


def join_rings(lines: list[list[list[float]]]) -> list[list[list[float]]]:
    """Join line segments end to end (either direction) into closed rings. Unclosable leftovers are dropped."""
    todo = [l for l in lines if len(l) >= 2]
    rings = []
    while todo:
        ring = list(todo.pop(0))
        while ring[0] != ring[-1]:
            for i, l in enumerate(todo):
                if l[0] == ring[-1]:
                    ring += l[1:]
                elif l[-1] == ring[-1]:
                    ring += l[::-1][1:]
                else:
                    continue
                todo.pop(i)
                break
            else:
                break  # no segment continues this ring
        if ring[0] == ring[-1] and len(ring) >= 4:
            rings.append(ring)
    return rings


def _inside(pt, ring) -> bool:
    x, y = pt
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def build_multipolygon(outers, inners) -> dict | None:
    if not outers:
        return None
    polys = [[o] for o in outers]
    for h in inners:  # a hole belongs to the outer ring that contains it
        for p in polys:
            if _inside(h[0], p[0]):
                p.append(h)
                break
    return {"type": "MultiPolygon", "coordinates": polys}


# ---------------------------------------------------------------- matching

def shape_name(value: str) -> str:
    """'Δήμος Αθηναίων' -> 'αθηναιων'."""
    n = norm(value)
    return n[len("δημοσ "):].strip() if n.startswith("δημοσ ") else n


def match(features: list[dict], targets: list[dict]) -> tuple[dict[str, dict], list[str]]:
    """Diavgeia org uid -> feature, trying each target's aliases in order (exact, then contains)."""
    by_name: dict[str, list[dict]] = {}
    for f in features:
        by_name.setdefault(shape_name(f["properties"]["name"]), []).append(f)
    result, missing = {}, []
    for t in targets:
        found = None
        for alias in t.get("aliases") or []:
            if len(by_name.get(alias, [])) == 1:
                found = by_name[alias][0]
                break
        if not found:
            for alias in t.get("aliases") or []:
                hits = [f for n, fs in by_name.items() for f in fs if len(alias) >= 5 and (alias in n or n in alias)]
                if len(hits) == 1:
                    found = hits[0]
                    break
        if found:
            result[t["uid"]] = found
        else:
            missing.append(t["label"])
    return result, missing


# ---------------------------------------------------------------- simplification

def _perp(p, a, b) -> float:
    (x, y), (x1, y1), (x2, y2) = p, a, b
    dx, dy = x2 - x1, y2 - y1
    if dx == dy == 0:
        return ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
    return abs(dy * x - dx * y + x2 * y1 - y2 * x1) / (dx * dx + dy * dy) ** 0.5


def simplify_ring(ring, tol: float):
    """Douglas-Peucker (iterative) on a closed ring, coordinates rounded to ~1 m."""
    pts = [[round(p[0], 5), round(p[1], 5)] for p in ring]
    if len(pts) <= 5:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        best, idx = 0.0, None
        for k in range(i + 1, j):
            d = _perp(pts[k], pts[i], pts[j])
            if d > best:
                best, idx = d, k
        if idx is not None and best > tol:
            keep[idx] = True
            stack += [(i, idx), (idx, j)]
    return [p for p, k in zip(pts, keep) if k]


def simplify_geometry(geom: dict, tol: float = 0.0003) -> dict | None:
    """Simplify to about 30 m so the page stays light; drops rings that collapse."""
    out = []
    for poly in geom.get("coordinates", []):
        rings = [r for r in (simplify_ring(r, tol) for r in poly) if len(r) >= 4]
        if rings:
            out.append(rings)
    return {"type": "MultiPolygon", "coordinates": out} if out else None
