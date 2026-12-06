"""Beffroi de Lille, model v2: shared frame, levels, palette and helpers.

v2 is the detailed model (zone modules v2_*.py, assembled by beffroi_v2.py); v1 is src/beffroi.py.
Beffroi de l'Hôtel de Ville de Lille (Émile Dubuisson, 1924-1932).

Units: millimetres, Z up, Z=0 = ground at the tower foot (IGN69 23.73 m).
Frame: +X = compass bearing 47.5° (NE facade normal), +Y = bearing 317.5° (NW);
origin = tower axis (Lambert-93 X 704944.36, Y 7059295.28). Corners point N/E/S/W.

Sources (see research/sources.md, analysis/):
- massing (stage heights, widths): MEL 2020 photogrammetric mesh + LiDAR (±0.1-0.2 m)
- floor levels and plan composition: Dubuisson, "Beffroi. Plans de coupe et des niveaux",
  1928, Archives municipales de Lille 1M/1/178/034 (levels above ground:
  I 27.47, II 36.47, III 45.47, IV 54.47, VI 63.47, VII 68.27, VIII 72.47, IX 76.62,
  XI 86.92, XIII 93.32, XIV 95.92)
- facade detail: Wikimedia Commons photos (Beffroi Hôtel Ville Lille 3/4.jpg, ...)
Geometry is built in metres through helpers and placed in mm.
"""
import math

import build123d as bd
from cad import model

M = 1000.0
C, MIN = bd.Align.CENTER, bd.Align.MIN

# ---------------------------------------------------------------- palette
BRICK = "#8c3b27"
CONCRETE = "#80827e"   # weathered grey concrete (photos)
GLAZED = "#4a4752"   # muted slate-violet glazed brick of the crown (photos)
GLASS = "#33434d"
GLASSBLOCK = "#8fb3bf"
IRON = "#262626"
CLOCK = "#f2f2ee"

# ---------------------------------------------------------------- measured levels (m)
GROUND = 0.0
BASE_TOP = 22.6
TERRACE = 26.5            # level I terrace slab (floor 27.47)
SHAFT = [(27.1, 36.8, 4.33), (36.8, 45.8, 4.12), (45.8, 60.5, 3.94)]
FLOORS = [36.47, 45.47, 54.47]
CLOCK_Z = 33.2
CROWN0, CROWN1 = 63.2, 77.1
CROWN_H = 4.95            # half width of crown (mesh 4.95-5.0, drawing 10.35/2)
CROWN_R = 1.35            # corner turret radius
SPIRE0, SPIRE1 = 77.1, 88.2
ROD_TOP = 103.4


# ---------------------------------------------------------------- helpers (metres in, mm out)
def B(cx, cy, z0, sx, sy, sz):
    return bd.Pos(cx * M, cy * M, z0 * M) * bd.Box(sx * M, sy * M, sz * M, align=(C, C, MIN))


def CYL(cx, cy, z0, r, h):
    return bd.Pos(cx * M, cy * M, z0 * M) * bd.Cylinder(r * M, h * M, align=(C, C, MIN))


def rod(p0, p1, r):
    p0 = bd.Vector(*p0) * M
    p1 = bd.Vector(*p1) * M
    d = p1 - p0
    return bd.Solid.make_cylinder(r * M, d.length, bd.Plane(origin=p0, z_dir=d.normalized()))


def octo_face(h, c):
    """Square half-width h with 45° chamfers of leg c, as a face (metres)."""
    h, c = h * M, c * M
    pts = [(h, -h + c), (h, h - c), (h - c, h), (-h + c, h),
           (-h, h - c), (-h, -h + c), (-h + c, -h), (h - c, -h)]
    return bd.make_face(bd.Polyline(*pts, close=True))


def railing(h, c, z0, height, pitch=0.45):
    """Iron railing along an octo outline: top and bottom rails plus balusters."""
    out = []
    for zz, t in ((z0 + height - 0.05, 0.05), (z0 + 0.08, 0.04)):
        out.append(ext(octo_face(h, c), zz, zz + t) - ext(octo_face(h - 0.05, c - 0.02), zz - 0.01, zz + t + 0.01))
    pts = [(h, -h + c), (h, h - c), (h - c, h), (-h + c, h),
           (-h, h - c), (-h, -h + c), (-h + c, -h), (h - c, -h)]
    for i in range(8):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 8]
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / pitch))
        for j in range(n):
            t = (j + 0.5) / n
            out.append(CYL(x0 + (x1 - x0) * t - 0.025 * (1 if x0 > 0 else -1), y0 + (y1 - y0) * t, z0, 0.018, height))
    return out


def oct_reg(r_flat):
    """Regular octagon with flats facing ±X/±Y at distance r_flat."""
    c = r_flat * (2 - math.sqrt(2))  # chamfer leg for a regular octagon
    return octo_face(r_flat, c)


def ext(face, z0, z1):
    return bd.Pos(0, 0, z0 * M) * bd.extrude(face, (z1 - z0) * M)


def rrect(h, r):
    return bd.RectangleRounded(2 * h * M, 2 * h * M, r * M)


def rot4(shapes):
    out = []
    for k in range(4):
        out += [bd.Rot(0, 0, 90 * k) * s for s in shapes]
    return out


def rot8(shapes):
    out = []
    for k in range(8):
        out += [bd.Rot(0, 0, 45 * k) * s for s in shapes]
    return out


def group(shapes, label, color):
    solids = []
    for s in shapes:
        solids += list(s.solids())
    g = bd.Compound(solids)
    g.label = label
    g.color = color
    return g



def groups(spec):
    """[(label, color, shapes), ...] -> list of labelled Compounds, skipping empty groups."""
    return [group(s, l, c) for l, c, s in spec if s]

