"""Extract belfry + Hôtel de Ville geometry from raw OSM API JSON into GeoJSON,
and compute footprint dimensions / orientation in Lambert-93 (EPSG:2154).
Usage: python -I osm_extract.py <map.json> <out_dir>
"""
import json, sys, math
from pathlib import Path
import numpy as np
from pyproj import Transformer
from shapely.geometry import Polygon, mapping, Point
from shapely.ops import polygonize, unary_union, linemerge

src, out = Path(sys.argv[1]), Path(sys.argv[2])
d = json.load(open(src))
nodes = {e["id"]: (e["lon"], e["lat"]) for e in d["elements"] if e["type"] == "node"}
ways = {e["id"]: e for e in d["elements"] if e["type"] == "way"}
rels = {e["id"]: e for e in d["elements"] if e["type"] == "relation"}
tr = Transformer.from_crs(4326, 2154, always_xy=True)
BELFRY_WAY = 40848253
TOWNHALL_REL = 252751


def way_coords(w):
    return [nodes[n] for n in w["nodes"] if n in nodes]


def rel_polygon(r):
    outers = [way_coords(ways[m["ref"]]) for m in r["members"]
              if m["type"] == "way" and m["ref"] in ways and m["role"] in ("outer", "")]
    inners = [way_coords(ways[m["ref"]]) for m in r["members"]
              if m["type"] == "way" and m["ref"] in ways and m["role"] == "inner"]
    from shapely.geometry import LineString
    o = unary_union(list(polygonize(linemerge([LineString(c) for c in outers if len(c) > 1]))))
    if inners:
        i = unary_union(list(polygonize(linemerge([LineString(c) for c in inners if len(c) > 1]))))
        o = o.difference(i)
    missing = [m["ref"] for m in r["members"] if m["type"] == "way" and m["ref"] not in ways]
    return o, missing


def to_l93(geom):
    from shapely.ops import transform
    return transform(lambda x, y, z=None: tr.transform(x, y), geom)


def mrr_info(poly_l93):
    """Minimum rotated rectangle: side lengths & bearings (deg from north, 0-180)."""
    r = poly_l93.minimum_rotated_rectangle
    c = list(r.exterior.coords)[:4]
    sides = []
    for i in range(2):
        (x0, y0), (x1, y1) = c[i], c[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        brg = (math.degrees(math.atan2(x1 - x0, y1 - y0)) + 360) % 180
        sides.append((L, brg))
    sides.sort(reverse=True)
    return {"long_side_m": round(sides[0][0], 2), "long_side_bearing_deg": round(sides[0][1], 1),
            "short_side_m": round(sides[1][0], 2), "short_side_bearing_deg": round(sides[1][1], 1),
            "area_m2": round(poly_l93.area, 1), "centroid_l93": [round(v, 2) for v in poly_l93.centroid.coords[0]]}


feats = []
summary = {}
bw = ways[BELFRY_WAY]
bpoly = Polygon(way_coords(bw))
bl93 = to_l93(bpoly)
info = mrr_info(bl93)
cen = bpoly.centroid
info["centroid_wgs84"] = [round(cen.x, 7), round(cen.y, 7)]
summary["belfry_way_40848253"] = info
feats.append({"type": "Feature", "geometry": mapping(bpoly),
              "properties": {"osm_id": f"way/{BELFRY_WAY}", **bw["tags"], **{"_" + k: v for k, v in info.items()}}})

th, missing = rel_polygon(rels[TOWNHALL_REL])
if not th.is_empty:
    thi = mrr_info(to_l93(th))
    summary["townhall_rel_252751"] = {**thi, "missing_member_ways": missing}
    feats.append({"type": "Feature", "geometry": mapping(th),
                  "properties": {"osm_id": f"relation/{TOWNHALL_REL}", **rels[TOWNHALL_REL]["tags"],
                                 "_missing_members": missing}})

# building:parts intersecting/near the belfry footprint (3D parts mapped for the tower)
near = bpoly.buffer(0.0003)
parts = []
for wid, w in ways.items():
    t = w.get("tags", {})
    if "building:part" not in t:
        continue
    c = way_coords(w)
    if len(c) < 4:
        continue
    p = Polygon(c)
    if p.is_valid and near.contains(p.centroid):
        pi = mrr_info(to_l93(p))
        parts.append((f"way/{wid}", t, p, pi))
for rid, r in rels.items():
    t = r.get("tags", {})
    if "building:part" not in t:
        continue
    p, miss = rel_polygon(r)
    if not p.is_empty and near.contains(p.centroid):
        parts.append((f"relation/{rid}", t, p, mrr_info(to_l93(p))))
summary["building_parts"] = []
for oid, t, p, pi in sorted(parts, key=lambda x: float(x[1].get("min_height", 0))):
    feats.append({"type": "Feature", "geometry": mapping(p), "properties": {"osm_id": oid, **t, **{"_" + k: v for k, v in pi.items()}}})
    summary["building_parts"].append({"id": oid, "min_height": t.get("min_height"), "height": t.get("height"),
                                       "part": t.get("building:part"), "material": t.get("building:material"),
                                       "roof": t.get("roof:shape"), **pi})

# IGN survey point on lightning rod
for e in d["elements"]:
    if e["type"] == "node" and e["id"] == 670183721:
        feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [e["lon"], e["lat"]]},
                      "properties": {"osm_id": "node/670183721", **e["tags"]}})
        x, y = tr.transform(e["lon"], e["lat"])
        summary["ign_survey_point_paratonnerre"] = {"lon": e["lon"], "lat": e["lat"], "l93": [round(x, 2), round(y, 2)],
                                                     "ele": e["tags"].get("ele")}

json.dump({"type": "FeatureCollection", "features": feats}, open(out / "beffroi_osm.geojson", "w"), ensure_ascii=False, indent=1)
json.dump(summary, open(out / "osm_summary.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False, indent=1))
