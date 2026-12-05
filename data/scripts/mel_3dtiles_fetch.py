"""Walk MEL 2020 photogrammetric 3D Tiles tileset and download the deepest-LOD
b3dm tiles whose bounding volume intersects a vertical column around the belfry.
Usage: python -I mel_3dtiles_fetch.py <out_dir>
"""
import json, sys, math, urllib.request, urllib.parse
from pathlib import Path
import numpy as np
from pyproj import Transformer

BASE = "https://webimaging.lillemetropole.fr/externe/maillage/2020_mel_5cm/"
ROOT = "Cesium_Global.json"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
LON, LAT = 3.0697635, 50.6306178
RADIUS = 25.0  # m, horizontal search radius around tower axis
to_ecef = Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)
# sample a column from ellipsoidal h=50 (ground ~ 22 m IGN69 + ~45 m geoid) to 180
col = np.array([to_ecef.transform(LON, LAT, h) for h in np.arange(50, 185, 5)])


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "geo-research-client"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def hits(bv):
    if "sphere" in bv:
        c = np.array(bv["sphere"][:3]); r = bv["sphere"][3]
        return np.min(np.linalg.norm(col - c, axis=1)) <= r + RADIUS
    if "box" in bv:
        b = np.array(bv["box"]); c = b[:3]; ax = b[3:].reshape(3, 3)
        for p in col:
            d = p - c; ok = True
            for a in ax:
                L = np.linalg.norm(a)
                if L == 0: continue
                if abs(d @ a / L) > L + RADIUS: ok = False; break
            if ok: return True
        return False
    return True


leaves = []
json_cache = {}


def walk(node, base_url, depth):
    if not hits(node["boundingVolume"]):
        return
    content = node.get("content", {}).get("uri") or node.get("content", {}).get("url")
    kids = node.get("children", [])
    if content and content.endswith(".json"):
        url = urllib.parse.urljoin(base_url, content)
        ts = json.loads(get(url))
        walk(ts["root"], url, depth + 1)
        return
    if kids:
        for k in kids:
            walk(k, base_url, depth + 1)
    elif content:
        leaves.append((urllib.parse.urljoin(base_url, content), node.get("geometricError"), depth))


root_url = BASE + ROOT
walk(json.loads(get(root_url))["root"], root_url, 0)
print(f"{len(leaves)} leaf tiles")
manifest = []
for url, ge, depth in leaves:
    rel = url[len(BASE):]
    dst = out / rel.replace("/", "__")
    if not dst.exists():
        dst.write_bytes(get(url))
    manifest.append({"url": url, "file": dst.name, "geometricError": ge, "depth": depth, "bytes": dst.stat().st_size})
    print(rel, ge, dst.stat().st_size)
json.dump(manifest, open(out / "manifest.json", "w"), indent=1)
