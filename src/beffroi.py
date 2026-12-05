"""Beffroi de l'Hôtel de Ville de Lille (Émile Dubuisson, 1924-1932).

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
CONCRETE = "#9c968a"
GLAZED = "#3b3c55"   # blue-violet glazed brick of the crown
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
CLOCK_Z = 32.6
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


# ================================================================= BASE (0 - 26.5 m)
def base_parts():
    brick, conc, glass, iron = [], [], [], []
    H = 6.2  # half width of brick body; corner piers bring it to 6.75 (mesh)
    brick.append(B(0, 0, 0, 2 * H, 2 * H, BASE_TOP))
    conc.append(B(0, 0, 0, 2 * H + 0.3, 2 * H + 0.3, 1.2))            # plinth
    # corner piers with capped pinnacles
    for sx in (-1, 1):
        for sy in (-1, 1):
            conc.append(B(sx * 6.2, sy * 6.2, 0, 1.1, 1.1, BASE_TOP + 0.2))
            conc.append(CYL(sx * 6.2, sy * 6.2, BASE_TOP + 0.2, 0.42, 0.5))
            conc.append(bd.Pos(sx * 6.2 * M, sy * 6.2 * M, (BASE_TOP + 0.7) * M) * bd.Sphere(0.42 * M))
    # facade of each face (+Y face, rotated 4x)
    f_conc, f_glass, f_brick = [], [], []
    y = H
    for x in (-1.85, 1.85):                                           # bay pilasters
        f_conc.append(B(x, y + 0.15, 1.2, 0.55, 0.3, BASE_TOP - 1.2))
    for x in (-4.4, 4.4):
        f_conc.append(B(x, y + 0.1, 1.2, 0.4, 0.2, BASE_TOP - 1.2))
    # central bay: tall 4-light ground window, rosette band, great window, octagon plaque
    f_conc.append(B(0, y + 0.08, 1.2, 3.3, 0.16, 0.4))
    for i in range(4):
        f_glass.append(B(-1.2 + 0.8 * i, y + 0.03, 1.8, 0.55, 0.08, 5.8))
        f_conc.append(B(-1.2 + 0.8 * i, y + 0.12, 7.6, 0.6, 0.2, 0.3))
    f_conc.append(B(0, y + 0.2, 8.0, 3.4, 0.4, 0.9))                  # rosette band
    for i in range(5):
        disc = bd.Pos(-1.3 * M + 0.65 * M * i, (y + 0.42) * M, 8.45 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.26 * M, 0.08 * M)
        f_conc.append(disc)
    f_conc.append(B(0, y + 0.1, 9.0, 3.0, 0.2, 7.2))                  # great window frame
    f_glass.append(B(0, y + 0.22, 9.4, 2.4, 0.08, 4.8))
    for x in (-0.6, 0.0, 0.6):
        f_conc.append(B(x, y + 0.26, 9.4, 0.12, 0.08, 4.8))
    oct_plaque = bd.Pos(0, (y + 0.25) * M, 15.2 * M) * bd.Rot(90, 0, 0) * bd.extrude(oct_reg(0.65), 0.15 * M)
    f_conc.append(oct_plaque)
    # side bays: window with medallion, upper narrow window
    for sx in (-1, 1):
        x = sx * 3.1
        f_conc.append(B(x, y + 0.08, 2.0, 1.4, 0.16, 6.6))
        f_glass.append(B(x, y + 0.18, 2.4, 1.0, 0.06, 5.8))
        med = bd.Pos(x * M, (y + 0.3) * M, 5.3 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.42 * M, 0.14 * M)
        f_conc.append(med)
        f_conc.append(B(x, y + 0.08, 10.4, 1.0, 0.16, 4.2))
        f_glass.append(B(x, y + 0.18, 10.7, 0.6, 0.06, 3.6))
        f_conc.append(B(x, y + 0.08, 16.2, 0.8, 0.16, 2.6))
        f_glass.append(B(x, y + 0.18, 16.5, 0.45, 0.06, 2.0))
    # checker band and cornice under the gallery
    f_conc.append(B(0, y + 0.1, 19.4, 2 * H, 0.2, 0.35))
    for i in range(14):
        f_conc.append(B(-5.85 + 0.9 * i, y + 0.22, 19.95, 0.45, 0.1, 0.45))
        f_conc.append(B(-5.4 + 0.9 * i, y + 0.22, 20.4, 0.45, 0.1, 0.45))
    brick += rot4(f_brick)
    conc += rot4(f_conc)
    glass += rot4(f_glass)
    conc.append(B(0, 0, 21.2, 2 * H + 0.5, 2 * H + 0.5, 0.5))                 # cornice
    conc.append(B(0, 0, 21.7, 2 * H + 0.2, 2 * H + 0.2, BASE_TOP - 21.7))

    # gallery stage between base and shaft (22.6 - 26.5): chamfered square
    g = ext(octo_face(5.8, 1.9), BASE_TOP, TERRACE)
    brick.append(g)
    for k in range(4):
        for x in (-2.4, 0.0, 2.4):
            conc.append(bd.Rot(0, 0, 90 * k) * B(x, 5.85, 23.3, 1.3, 0.14, 2.4))
            glass.append(bd.Rot(0, 0, 90 * k) * B(x, 5.93, 23.6, 0.9, 0.05, 1.9))
    # level I terrace slab + iron railing
    conc.append(ext(octo_face(6.25, 2.0), TERRACE, TERRACE + 0.55))
    iron += railing(6.15, 1.95, TERRACE + 0.55, 1.05)
    return brick, conc, glass, iron


# ================================================================= SHAFT (27.1 - 61 m)
def shaft_parts():
    brick, conc, glass, gblock, clock = [], [], [], [], []
    P = 1.5      # corner pier cluster size
    R = 0.22     # recess of brick panel behind the pier face
    for i, (z0, z1, h) in enumerate(SHAFT):
        dz = z1 - z0
        brick.append(B(0, 0, z0, 2 * (h - R), 2 * (h - R), dz))
        for sx in (-1, 1):
            for sy in (-1, 1):
                pier = B(sx * (h - P / 2), sy * (h - P / 2), z0, P, P, dz)
                notch = B(sx * (h - 0.2), sy * (h - 0.2), z0 - 0.01, 0.42, 0.42, dz + 0.02)
                conc.append(pier - notch)
                # flutes: half-round colonnettes on the two outer faces of each pier
                for t in (0.45, 1.05):
                    conc.append(CYL(sx * (h - t), sy * (h - 0.12), z0, 0.12, dz))
                    conc.append(CYL(sx * (h - 0.12), sy * (h - t), z0, 0.12, dz))
        # weathering at the top of the pier cluster set-back
        f_conc, f_glass, f_gb = [], [], []
        yb = h - R
        for x in (-0.78, 0.78):                                 # two mullion pilasters
            f_conc.append(B(x, yb + R / 2, z0, 0.3, R, dz))
        lv = [f for f in FLOORS if z0 < f < z1 + 0.01] + ([z0] if i == 0 else [])
        for f in FLOORS + [TERRACE + 1.1]:
            if z0 - 0.01 <= f < z1:
                f_conc.append(B(0, yb + 0.06, f - 0.2, 2 * yb - 2 * P + 0.4, 0.12, 0.4))   # floor band
        # windows in the outer bays at three heights per floor, glass-block strip in the centre
        starts = [z for z in (28.6, 36.8, 45.8, 54.8) if z0 - 0.01 <= z < z1]
        for zs in starts:
            for zw in (zs + 1.2, zs + 4.2):
                if i == 0 and zw > 30.0 and zw < 35.5:
                    continue  # clock zone
                for x in (-1.55, 1.55):
                    f_conc.append(B(x, yb + 0.04, zw, 0.72, 0.08, 2.0))
                    f_glass.append(B(x, yb + 0.07, zw + 0.15, 0.5, 0.06, 1.15))
            if i > 0:
                f_gb.append(B(0, yb + 0.03, zs + 0.6, 0.55, 0.06, 7.6))
        if i == 0:
            # door/window pair below the clock and windows at level I
            for x in (-1.55, 0.0, 1.55):
                f_conc.append(B(x, yb + 0.04, 27.7, 0.72 if x else 1.0, 0.08, 2.2))
                f_glass.append(B(x, yb + 0.07, 27.85, 0.5 if x else 0.75, 0.06, 1.9))
        if z1 >= 60.5:
            # top band: three small square windows, then top cornice
            for x in (-1.55, 0.0, 1.55):
                f_conc.append(B(x, yb + 0.04, 58.9, 0.8, 0.08, 0.9))
                f_glass.append(B(x, yb + 0.07, 59.05, 0.55, 0.06, 0.6))
            f_conc.append(B(0, yb + 0.06, 57.8, 2 * yb - 2 * P + 0.4, 0.12, 0.35))
        brick += []
        conc += rot4(f_conc)
        glass += rot4(f_glass)
        gblock += rot4(f_gb)
    # clocks on the four faces
    h = SHAFT[0][2] - R
    f_clock = []
    ring = bd.Pos(0, (h + 0.06) * M, CLOCK_Z * M) * bd.Rot(90, 0, 0) * bd.Torus(1.75 * M, 0.06 * M)
    f_clock.append(ring)
    for k in range(12):
        a = math.radians(30 * k)
        L = 0.55 if k % 3 == 0 else 0.35
        mk = bd.Pos(0, (h + 0.06) * M, CLOCK_Z * M) * bd.Rot(0, -30 * k, 0) * bd.Pos(0, 0, 1.35 * M) * bd.Box(0.12 * M, 0.08 * M, L * M)
        f_clock.append(mk)
    f_clock.append(bd.Pos(0, (h + 0.1) * M, CLOCK_Z * M) * bd.Rot(0, -40, 0) * bd.Pos(0, 0, 0.45 * M) * bd.Box(0.14 * M, 0.06 * M, 1.0 * M))
    f_clock.append(bd.Pos(0, (h + 0.14) * M, CLOCK_Z * M) * bd.Rot(0, 95, 0) * bd.Pos(0, 0, 0.6 * M) * bd.Box(0.1 * M, 0.06 * M, 1.4 * M))
    clock += rot4(f_clock)
    # corbel 61.0 - 63.2: flare, then fluted frieze
    f0 = bd.Pos(0, 0, 60.5 * M) * octo_face(3.94, 0.4)
    f1 = bd.Pos(0, 0, 61.9 * M) * octo_face(4.75, 0.55)
    conc.append(bd.loft([f0, f1], ruled=True))
    conc.append(ext(octo_face(4.72, 0.55), 61.9, CROWN0))
    fr = []
    for j in range(17):
        fr.append(B(-3.2 + 0.4 * j, 4.74, 61.95, 0.16, 0.14, CROWN0 - 61.95 - 0.05))
    conc += rot4(fr)
    return brick, conc, glass, gblock, clock


# ================================================================= CROWN (63.2 - 77.6 m)
def crown_parts():
    glazed, conc, glass = [], [], []
    h, r = CROWN_H, CROWN_R
    tc = h - r  # turret centre offset

    # lower zone: glazed brick with 3 tall windows per face
    glazed.append(bd.Pos(0, 0, CROWN0 * M) * bd.extrude(rrect(h - 0.1, r - 0.1), (68.3 - CROWN0) * M))
    f_c, f_g = [], []
    for x in (-2.95, -1.0, 1.0, 2.95):
        f_c.append(B(x, h - 0.05, CROWN0, 0.32, 0.18, 68.3 - CROWN0))
    for x in (-1.98, 0.0, 1.98):
        f_g.append(B(x, h - 0.08, 64.0, 0.5, 0.06, 3.8))
        f_c.append(B(x, h - 0.04, 67.8, 0.7, 0.1, 0.25))
    # band, window row (lift landing ~69 m), balcony slab
    conc.append(bd.Pos(0, 0, 68.3 * M) * bd.extrude(rrect(h, r), 0.6 * M))
    conc.append(bd.Pos(0, 0, 68.9 * M) * bd.extrude(rrect(h - 0.08, r - 0.08), (71.3 - 68.9) * M))
    for x in (-2.6, -1.3, 0.0, 1.3, 2.6):
        f_c.append(B(x, h - 0.02, 69.2, 1.0, 0.08, 1.9))
        f_g.append(B(x, h, 69.35, 0.8, 0.06, 1.6))
    conc.append(bd.Pos(0, 0, 71.3 * M) * bd.extrude(rrect(h + 0.22, r + 0.22), 0.4 * M))
    # parapet with diamond pattern (73 m terrace)
    conc.append(bd.Pos(0, 0, 71.7 * M) * bd.extrude(rrect(h, r) - rrect(h - 0.25, r - 0.25), 1.2 * M))
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
        dia = bd.Pos(x * M, (h + 0.02) * M, 72.3 * M) * bd.Rot(0, 45, 0) * bd.Box(0.5 * M, 0.12 * M, 0.5 * M)
        f_c.append(dia)
    # open loggia: inner core + fins rising to crenellated top
    conc.append(B(0, 0, 71.7, 7.0, 7.0, CROWN1 - 71.7))
    for x in (-2.55, -1.3, 0.0, 1.3, 2.55):
        f_c.append(B(x, h - 0.3, 72.9, 0.32, 0.6, CROWN1 + 0.6 - 72.9))
    f_c.append(B(0, h - 0.3, CROWN1 - 0.6, 2 * tc, 0.6, 0.6))           # top beam
    for x in (-1.95, -0.65, 0.65, 1.95):                                # merlons
        f_c.append(B(x, h - 0.3, CROWN1, 0.5, 0.6, 0.55))
    conc.append(B(0, 0, CROWN1 - 1.0, 2 * tc + 0.6, 2 * tc + 0.6, 0.35))  # roof slab
    # corner turrets with arched openings
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = CYL(sx * tc, sy * tc, 72.9, r, CROWN1 + 0.3 - 72.9)
            cuts = []
            for ang in (0, 90):
                op = bd.Pos(sx * tc * M, sy * tc * M, 73.4 * M) * bd.Rot(0, 0, ang) * (
                    bd.Box(2.0 * r * M + 10, 0.7 * M, 2.4 * M, align=(C, C, MIN))
                    + bd.Pos(0, 0, 2.4 * M) * bd.Rot(0, 90, 0) * bd.Cylinder(0.35 * M, 2.0 * r * M + 10))
                cuts.append(op)
            t = t - cuts
            conc.append(t)
            conc.append(CYL(sx * tc, sy * tc, CROWN1 + 0.3, r + 0.08, 0.25))
            for k in range(6):
                a = math.radians(60 * k + 15)
                conc.append(B(sx * tc + 1.1 * math.cos(a), sy * tc + 1.1 * math.sin(a), CROWN1 + 0.55, 0.35, 0.35, 0.5))
    glazed += []
    conc += rot4(f_c)
    glass += rot4(f_g)
    return glazed, conc, glass


# ================================================================= SPIRE (77.6 - 103.4 m)
SPIRE_SECTIONS = [(77.1, 2.25), (79.5, 2.42), (82.6, 2.55), (85.6, 2.40), (88.2, 2.15)]


def spire_parts():
    brick, conc, glass, iron = [], [], [], []
    conc.append(ext(oct_reg(2.55), CROWN1 - 0.6, SPIRE0 + 0.4))         # plinth
    secs = [bd.Pos(0, 0, z * M) * oct_reg(rf) for z, rf in SPIRE_SECTIONS]
    body = bd.loft(secs)
    # long slit windows recessed into the bulge
    slits = rot8([B(0, 2.75, 80.2, 0.22, 0.8, 5.6)])
    body = body - slits
    brick.append(body)
    glass += rot8([B(0, 2.42, 80.2, 0.2, 0.06, 5.6)])
    # corner ribs following the bulge
    for k in range(8):
        a = 22.5 + 45 * k
        ribs = []
        for z, rf in SPIRE_SECTIONS:
            rc = rf / math.cos(math.radians(22.5)) + 0.02
            ribs.append(bd.Pos(0, 0, z * M) * bd.Rot(0, 0, a) * bd.Pos(rc * M, 0, 0) * bd.Rectangle(0.36 * M, 0.3 * M))
        conc.append(bd.loft(ribs))
    # balcony at ~89 m
    conc.append(ext(oct_reg(2.4), SPIRE1, SPIRE1 + 0.35))
    conc.append(ext(oct_reg(1.9), SPIRE1 + 0.35, 90.3))
    bal = ext(oct_reg(2.3), SPIRE1 + 0.35, SPIRE1 + 1.35) - ext(oct_reg(2.15), SPIRE1 + 0.3, SPIRE1 + 1.4)
    conc.append(bal)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        rr = 2.3 / math.cos(math.radians(22.5)) - 0.12
        conc.append(CYL(rr * math.cos(a), rr * math.sin(a), SPIRE1 + 0.35, 0.13, 1.6))
        conc.append(bd.Pos(rr * math.cos(a) * M, rr * math.sin(a) * M, (SPIRE1 + 1.95) * M) * bd.Cone(0.16 * M, 0, 0.4 * M, align=(C, C, MIN)))
    # neck with colonnettes 90.3 - 92.8
    conc.append(ext(oct_reg(1.6), 90.3, 90.6))
    conc.append(ext(oct_reg(1.05), 90.6, 92.8))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        conc.append(CYL(1.35 * math.cos(a), 1.35 * math.sin(a), 90.6, 0.12, 2.2))
    # lantern room 92.8 - 96.6
    conc.append(ext(oct_reg(1.75), 92.8, 93.3))
    room = ext(oct_reg(1.62), 93.3, 95.6)
    room = room - rot8([B(0, 1.62, 93.7, 0.75, 0.4, 1.5)])
    brick.append(room)
    glass += rot8([B(0, 1.47, 93.7, 0.75, 0.05, 1.5)])
    conc.append(ext(oct_reg(1.9), 95.6, 96.2))
    conc.append(ext(oct_reg(1.4), 96.2, 96.6))
    # iron cage with beacon 96.6 - 100.4, then mast
    iron.append(ext(oct_reg(1.0), 96.6, 96.7))
    glass.append(CYL(0, 0, 96.7, 0.42, 1.3))
    iron.append(CYL(0, 0, 98.0, 0.48, 0.15))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ca, sa = math.cos(a), math.sin(a)
        p0 = (0.95 * ca, 0.95 * sa, 96.7)
        p1 = (1.0 * ca, 1.0 * sa, 99.5)
        p2 = (0.3 * ca, 0.3 * sa, 100.5)
        iron += [rod(p0, p1, 0.035), rod(p1, p2, 0.035)]
    ring = bd.Pos(0, 0, 99.5 * M) * bd.Torus(1.0 * M, 0.04 * M)
    iron.append(ring)
    iron.append(bd.Pos(0, 0, 97.8 * M) * bd.Torus(0.95 * M, 0.03 * M))
    iron.append(CYL(0, 0, 100.4, 0.33, 0.12))
    iron.append(bd.Pos(0, 0, 100.52 * M) * bd.Cone(0.08 * M, 0.015 * M, (ROD_TOP - 100.52) * M, align=(C, C, MIN)))
    return brick, conc, glass, iron


# ================================================================= GIANTS (placeholders)
def giants():
    """Lydéric and Phinaert on the west corner (corner -X/+Y in this frame).
    Simplified stand-ins (pedestal + figure envelope), not sculpted figures."""
    out = []
    cx, cy = -6.75, 6.75
    for d in (-1, 1):
        # one figure on each face adjoining the west corner
        px, py = (cx + 0.2, cy - 1.9) if d < 0 else (cx + 1.9, cy - 0.2)
        nx, ny = (-0.55, 0) if d < 0 else (0, 0.55)
        out.append(B(px + nx, py + ny, 0, 1.0, 1.0, 2.4))                  # pedestal
        out.append(CYL(px + nx, py + ny, 2.4, 0.42, 2.6))                  # body
        out.append(bd.Pos((px + nx) * M, (py + ny) * M, 5.25 * M) * bd.Sphere(0.25 * M))
    return out


@model
def beffroi():
    b_brick, b_conc, b_glass, b_iron = base_parts()
    s_brick, s_conc, s_glass, s_gb, s_clock = shaft_parts()
    c_glazed, c_conc, c_glass = crown_parts()
    p_brick, p_conc, p_glass, p_iron = spire_parts()
    parts = [
        group(b_brick, "base_brick", BRICK),
        group(b_conc, "base_stone", CONCRETE),
        group(b_glass, "base_glass", GLASS),
        group(s_brick, "shaft_brick", BRICK),
        group(s_conc, "shaft_concrete", CONCRETE),
        group(s_glass, "shaft_windows", GLASS),
        group(s_gb, "shaft_glass_blocks", GLASSBLOCK),
        group(s_clock, "clock_dials", CLOCK),
        group(c_glazed, "crown_glazed_brick", GLAZED),
        group(c_conc, "crown_concrete", CONCRETE),
        group(c_glass, "crown_windows", GLASS),
        group(p_brick, "spire_brick", BRICK),
        group(p_conc, "spire_concrete", CONCRETE),
        group(p_glass, "spire_glass", GLASS),
        group(b_iron + p_iron, "ironwork", IRON),
        group(giants(), "giants_placeholder", "#6d6a63"),
    ]
    return bd.Compound(children=parts, label="beffroi")


if __name__ == "__main__":
    beffroi()
