"""Merge downloaded MEL 2020 photogrammetric b3dm tiles into one mesh in Lambert-93,
cropped to a radius around the belfry axis. Heights are converted ellipsoidal -> IGN69
via pyproj (RAF grid) when available, else left ellipsoidal (reported).
Usage: python -I mel_b3dm_to_mesh.py <tiles_dir> <out_dir>
"""
import sys, json, struct, io
from pathlib import Path
import numpy as np
import trimesh
from pyproj import Transformer, network

tiles, out = Path(sys.argv[1]), Path(sys.argv[2])
AX, AY = 704944.36, 7059295.28
R = 30.0
network.set_network_enabled(True)
ecef2geo = Transformer.from_crs("EPSG:4978", "EPSG:4979", always_xy=True)
geo2l93 = Transformer.from_crs("EPSG:4979", "EPSG:2154+5720", always_xy=True)  # L93 + IGN69 (needs geoid grid)
geo2l93_ell = Transformer.from_crs("EPSG:4326", "EPSG:2154", always_xy=True)


def read_b3dm(p):
    b = p.read_bytes()
    magic, ver, blen, ftj, ftb, btj, btb = struct.unpack("<4sIIIIII", b[:28])
    assert magic == b"b3dm"
    ft = json.loads(b[28:28 + ftj]) if ftj else {}
    glb = b[28 + ftj + ftb + btj + btb: blen]
    return ft, glb


Y_UP_TO_Z_UP = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
verts_all, faces_all, cols_all, off = [], [], [], 0
mode = "yup"  # tileset asset.gltfUpAxis == "Y" (3D Tiles 1.0 default): rotate Y-up -> Z-up before adding RTC_CENTER
for p in sorted(tiles.glob("*.b3dm")):
    ft, glb = read_b3dm(p)
    rtc = np.array(ft.get("RTC_CENTER", [0, 0, 0]), float)
    scene = trimesh.load(io.BytesIO(glb), file_type="glb", force="scene")
    for name, geom in scene.geometry.items():
        T = scene.graph.get(scene.graph.nodes_geometry[0])[0] if scene.graph.nodes_geometry else np.eye(4)
        v = trimesh.transformations.transform_points(geom.vertices, T)
        if mode is None:  # decide axis convention once: which gives a plausible ECEF radius near Lille
            cand = {"yup": v @ Y_UP_TO_Z_UP.T + rtc, "raw": v + rtc}
            def err(e):
                lon, lat, h = ecef2geo.transform(*e[:50].T)
                return abs(np.median(lon) - 3.07) + abs(np.median(lat) - 50.63) + abs(np.median(h) - 80) / 1000
            mode = min(cand, key=lambda k: err(cand[k]))
            print("axis convention:", mode)
        e = (v @ Y_UP_TO_Z_UP.T if mode == "yup" else v) + rtc
        lon, lat, h = ecef2geo.transform(e[:, 0], e[:, 1], e[:, 2])
        X, Y, Z = geo2l93.transform(lon, lat, h)
        if not np.isfinite(Z).all():
            X, Y = geo2l93_ell.transform(lon, lat); Z = h
        V = np.column_stack([X, Y, Z])
        # vertex colours from texture if present
        try:
            col = geom.visual.to_color().vertex_colors[:, :3]
        except Exception:
            col = np.full((len(V), 3), 180, np.uint8)
        verts_all.append(V); faces_all.append(np.asarray(geom.faces) + off); cols_all.append(col); off += len(V)

V = np.vstack(verts_all); F = np.vstack(faces_all); C = np.vstack(cols_all)
cen = V[F].mean(axis=1)
keep = np.hypot(cen[:, 0] - AX, cen[:, 1] - AY) <= R
m = trimesh.Trimesh(vertices=V - [AX, AY, 0], faces=F[keep], vertex_colors=C, process=True)
m.remove_unreferenced_vertices()
m.export(out / "beffroi_mel2020_mesh_local.ply")
m.export(out / "beffroi_mel2020_mesh_local.obj")
r = np.hypot(m.vertices[:, 0], m.vertices[:, 1])
info = {"n_tiles": len(list(tiles.glob('*.b3dm'))), "faces": int(len(m.faces)), "vertices": int(len(m.vertices)),
        "origin_l93": [AX, AY], "z_datum": "IGN69 if grid available (check z_top vs LiDAR 127.16)",
        "z_top_within_3m_of_axis": float(m.vertices[r < 3, 2].max()), "z_min": float(m.vertices[:, 2].min())}
json.dump(info, open(out / "mesh_info.json", "w"), indent=1)
print(json.dumps(info, indent=1))
