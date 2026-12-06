"""Layer check of a print STL (overlapping shells allowed, as slicers union them).
Slices every LAYER mm, chains the section segments into closed loops, fills and unions them,
keeps what a 0.4 mm nozzle can lay down, and reports islands that start in mid-air
(no overlap with the layer below), i.e. need support. Enclosed voids read as filled, which can
only hide a floating island, never invent one.  Usage: print_check.py file.stl [more.stl ...]"""
import sys
from collections import defaultdict
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

LAYER, NOZZLE = 0.2, 0.4


def loops(seg):
    key = lambda p: (round(p[0], 4), round(p[1], 4))
    ends = defaultdict(list)
    for i, (a, b) in enumerate(seg):
        ends[key(a)].append(i); ends[key(b)].append(i)
    used = np.zeros(len(seg), bool)
    out = []
    for i in range(len(seg)):
        if used[i]:
            continue
        used[i] = True
        pts = [key(seg[i][0]), key(seg[i][1])]
        while True:
            nxt = [j for j in ends[pts[-1]] if not used[j]]
            if not nxt:
                break
            j = nxt[0]; used[j] = True
            a, b = key(seg[j][0]), key(seg[j][1])
            pts.append(b if a == pts[-1] else a)
        if len(pts) >= 4:
            out.append(pts)
    return out


def check(path):
    m = trimesh.load(path)
    z = np.arange(LAYER / 2, m.bounds[1][2], LAYER)
    prev, floating = None, []
    for zi in z:
        seg = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, zi])[:, :, :2]
        polys = [Polygon(l).buffer(0) for l in loops(seg)]
        layer = unary_union([p for p in polys if p.area > 1e-4])
        printable = layer.buffer(-NOZZLE / 2).buffer(NOZZLE / 2)
        if prev is not None and not printable.is_empty:
            for g in getattr(printable, 'geoms', [printable]):
                if g.area > 0.05 and not g.intersects(prev.buffer(0.05)):
                    floating.append((zi, g.area, g.centroid.x, g.centroid.y))
        prev = printable
    print(f"{path}: {len(z)} layers, {len(floating)} islands start in mid-air "
          f"(total {sum(f[1] for f in floating):.1f} mm2)")
    for f in sorted(floating, key=lambda f: -f[1])[:12]:
        print("   z %6.1f mm  area %6.2f mm2  at (%.1f, %.1f)" % f)


for p in sys.argv[1:]:
    check(p)
