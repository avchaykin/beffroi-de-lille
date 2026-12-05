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


# ================================================================= BASE (0 - 26.5 m)
def base_parts():
    brick, conc, glass, iron = [], [], [], []
    H = 6.2  # half width of brick body; corner piers bring it to 6.75 (mesh)
    brick.append(B(0, 0, 0, 2 * H, 2 * H, BASE_TOP))
    conc.append(B(0, 0, 0, 2 * H + 0.3, 2 * H + 0.3, 1.2))            # plinth
    # corner piers with bell-capped pinnacles (1928 elevation; mesh: pinnacles end ~23.5 m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            conc.append(B(sx * 6.2, sy * 6.2, 0, 1.1, 1.1, BASE_TOP))
            conc.append(CYL(sx * 6.2, sy * 6.2, BASE_TOP, 0.45, 0.35))
            conc.append(bd.Pos(sx * 6.2 * M, sy * 6.2 * M, (BASE_TOP + 0.35) * M) * bd.Cone(0.42 * M, 0.06 * M, 0.85 * M, align=(C, C, MIN)))
    # facade of each face, from the 1928 elevation (+Y face drawn, rotated 4x).
    # x measured from the tower axis; z above ground.
    f_conc, f_glass, f_iron = [], [], []
    y = H
    for x in (-2.85, 2.85):                                           # central bay pilasters
        f_conc.append(B(x, y + 0.15, 1.2, 0.5, 0.3, BASE_TOP - 1.2))
    for x in (-2.45, 2.45):
        f_conc.append(B(x, y + 0.08, 1.2, 0.3, 0.16, 17.2 - 1.2))
    # portal: five lights with capitals and upper lights
    for i in range(5):
        x = -2.0 + 1.0 * i
        f_glass.append(B(x, y + 0.03, 0.9, 0.55, 0.08, 4.4))
        f_conc.append(B(x, y + 0.1, 5.3, 0.7, 0.2, 0.6))
        f_glass.append(B(x, y + 0.03, 6.0, 0.55, 0.08, 2.4))
    for x in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        f_conc.append(B(x, y + 0.08, 0.6, 0.25, 0.16, 8.2))
    f_conc.append(B(0, y + 0.08, 8.8, 5.0, 0.16, 0.2))
    # rosette balcony 9.0 - 10.2
    f_conc.append(B(0, y + 0.3, 9.0, 4.8, 0.6, 1.2))
    for i in range(5):
        disc = bd.Pos((-1.9 + 0.95 * i) * M, (y + 0.62) * M, 9.6 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.35 * M, 0.08 * M)
        f_conc.append(disc)
    # great window 10.2 - 13.4 with two mullions
    f_conc.append(B(0, y + 0.08, 10.2, 3.2, 0.16, 3.3))
    f_glass.append(B(0, y + 0.18, 10.3, 2.8, 0.06, 2.9))
    for x in (-0.55, 0.55):
        f_conc.append(B(x, y + 0.22, 10.3, 0.14, 0.08, 2.9))
    # octagonal plaque with carved side panels, small square panel above
    f_conc.append(B(0, y + 0.08, 13.4, 1.9, 0.16, 2.3))
    f_conc.append(bd.Pos(0, (y + 0.24) * M, 14.5 * M) * bd.Rot(90, 0, 0) * bd.extrude(oct_reg(0.6), 0.12 * M))
    for x in (-1.3, 1.3):
        f_conc.append(B(x, y + 0.1, 13.5, 0.45, 0.2, 2.0))
    f_conc.append(B(0, y + 0.08, 15.9, 2.6, 0.16, 0.8))
    # chequered band 17.2 - 18.2
    f_conc.append(B(0, y + 0.06, 17.2, 5.0, 0.12, 1.0))
    for i in range(8):
        for j in range(3):
            if (i + j) % 2 == 0:
                f_glass.append(B(-2.1 + 0.6 * i, y + 0.13, 17.3 + 0.3 * j, 0.45, 0.04, 0.22))
    # central balcony 19.8 - 21.0
    f_conc.append(B(0, y + 0.35, 19.8, 4.6, 0.7, 0.2))
    f_conc.append(B(0, y + 0.66, 20.85, 4.6, 0.08, 0.15))
    for i in range(10):
        f_conc.append(CYL(-2.05 + 0.455 * i, y + 0.6, 20.0, 0.08, 0.85))
    # side bays: lower window with medallion, upper window with carved panel, slit
    for sx in (-1, 1):
        x = sx * 4.3
        f_conc.append(B(x, y + 0.08, 1.0, 1.6, 0.16, 7.3))
        f_glass.append(B(x, y + 0.18, 1.3, 0.9, 0.06, 4.1))
        f_glass.append(B(x, y + 0.18, 6.6, 0.9, 0.06, 1.3))
        f_conc.append(bd.Pos(x * M, (y + 0.3) * M, 6.0 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.45 * M, 0.14 * M))
        f_conc.append(B(x, y + 0.08, 10.1, 0.95, 0.16, 3.7))
        f_glass.append(B(x, y + 0.18, 10.3, 0.65, 0.06, 2.3))
        f_conc.append(B(x, y + 0.2, 12.7, 0.65, 0.08, 0.9))
        f_glass.append(B(x, y + 0.03, 16.0, 0.2, 0.06, 1.0))
        # bracket band, pierced balustrade, loggia openings
        f_conc.append(B(x, y + 0.2, 17.4, 2.4, 0.4, 0.9))
        f_conc.append(B(x, y + 0.3, 18.3, 2.4, 0.2, 1.1))
        for dx in (-0.55, 0.55):
            f_glass.append(B(x + dx, y + 0.03, 19.6, 0.75, 0.06, 2.7))
    conc += rot4(f_conc)
    glass += rot4(f_glass)
    conc.append(B(0, 0, 22.3, 2 * H + 0.3, 2 * H + 0.3, BASE_TOP - 22.3))     # top band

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
SHAFT_IRON = []


def shaft_parts():
    SHAFT_IRON.clear()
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
        # pier collars every ~3.15 m (1928 elevation)
        zc = 30.3
        while zc < z1 - 0.3:
            if zc > z0 + 0.2:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        conc.append(B(sx * (h - P / 2), sy * (h - P / 2), zc, P + 0.1, P + 0.1, 0.3))
            zc += 3.15
        f_conc, f_glass, f_gb, f_iron = [], [], [], []
        yb = h - R
        bay = (h - P + 0.85 + 0.15) / 2                          # outer bay centre
        for x in (-0.85, 0.85):                                 # two mullion pilasters
            f_conc.append(B(x, yb + R / 2, z0, 0.3, R, dz))
        for f in FLOORS:
            if z0 - 0.01 <= f < z1:
                f_conc.append(B(0, yb + 0.06, f - 0.2, 2 * (h - P) + 0.2, 0.12, 0.4))   # floor band
        # per floor: small window + taller window in each of the three bays,
        # glass-block strip ("paves de verre dans la rainure centrale") above
        for zf in (36.47, 45.47, 54.47):
            if not (z0 - 0.01 <= zf < z1):
                continue
            for x in (-bay, 0.0, bay):
                for zw, hw in ((zf + 0.45, 0.6), (zf + 1.5, 0.9)):
                    f_conc.append(B(x, yb + 0.04, zw - 0.12, 0.62, 0.08, hw + 0.24))
                    f_glass.append(B(x, yb + 0.07, zw, 0.4, 0.06, hw))
            top = min(zf + 9.0, 58.6) - 0.4
            f_gb.append(B(0, yb + 0.03, zf + 2.7, 0.55, 0.06, top - (zf + 2.7)))
        if i == 0:
            # foot of the shaft: central door with iron balcony, side windows
            f_conc.append(B(0, yb + 0.04, 28.3, 1.2, 0.08, 2.7))
            f_glass.append(B(0, yb + 0.07, 28.4, 0.9, 0.06, 2.4))
            for x in (-bay, bay):
                f_conc.append(B(x, yb + 0.04, 28.9, 0.62, 0.08, 1.5))
                f_glass.append(B(x, yb + 0.07, 29.0, 0.4, 0.06, 1.25))
            f_conc.append(B(0, yb + 0.35, 28.15, 1.9, 0.7, 0.2))
            f_iron.append(B(0, yb + 0.68, 28.35, 1.9, 0.04, 0.9))
        if z1 >= 60.5:
            # top band: three framed small windows (59 - 60.8)
            for x in (-bay, 0.0, bay):
                f_conc.append(B(x, yb + 0.06, 59.0, 0.95, 0.12, 1.8))
                f_glass.append(B(x, yb + 0.13, 59.4, 0.4, 0.06, 0.9))
            f_conc.append(B(0, yb + 0.06, 58.6, 2 * (h - P) + 0.2, 0.12, 0.35))
        conc += rot4(f_conc)
        glass += rot4(f_glass)
        gblock += rot4(f_gb)
        SHAFT_IRON.extend(rot4(f_iron))
    # clocks on the four faces (1928 elevation: centre 33.2 m, dial r 2.1 m)
    h = SHAFT[0][2] - R
    f_clock = []
    cz = 33.2
    for rr, t in ((2.05, 0.07), (1.2, 0.05)):
        f_clock.append(bd.Pos(0, (h + 0.06) * M, cz * M) * bd.Rot(90, 0, 0) * bd.Torus(rr * M, t * M))
    for k in range(12):
        a = math.radians(30 * k)
        f_clock.append(bd.Pos(1.68 * math.sin(a) * M, (h + 0.08) * M, (cz + 1.68 * math.cos(a)) * M) * bd.Sphere((0.16 if k % 3 == 0 else 0.11) * M))
    f_clock.append(bd.Pos(0, (h + 0.1) * M, cz * M) * bd.Rot(0, -40, 0) * bd.Pos(0, 0, 0.5 * M) * bd.Box(0.14 * M, 0.06 * M, 1.1 * M))
    f_clock.append(bd.Pos(0, (h + 0.14) * M, cz * M) * bd.Rot(0, 95, 0) * bd.Pos(0, 0, 0.75 * M) * bd.Box(0.1 * M, 0.06 * M, 1.6 * M))
    clock += rot4(f_clock)
    # corbel 61.0 - 63.2: flare, then fluted frieze
    f0 = bd.Pos(0, 0, 60.5 * M) * octo_face(3.94, 0.4)
    f1 = bd.Pos(0, 0, 61.9 * M) * octo_face(4.75, 0.55)
    conc.append(bd.loft([f0, f1], ruled=True))
    conc.append(ext(octo_face(4.72, 0.55), 61.9, CROWN0))
    fr = []
    for j in range(17):
        fr.append(B(-3.2 + 0.4 * j, 4.74, 61.95, 0.16, 0.14, 62.5 - 61.95))
    for j in range(8):   # zigzag (chevron) band 62.5 - 63.2
        fr.append(bd.Pos((-2.8 + 0.8 * j) * M, 4.86 * M, 62.85 * M) * bd.Rot(0, 45, 0) * bd.Box(0.35 * M, 0.06 * M, 0.35 * M))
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
    for x in (-2.2, -0.75, 0.75, 2.2):                                   # pilasters (1928)
        f_c.append(B(x, h - 0.05, CROWN0, 0.32, 0.18, 68.3 - CROWN0))
    f_c.append(B(0, h - 0.04, CROWN0, 2 * tc, 0.12, 0.9))                 # base band 63.2-64.1
    for x in (-1.5, 0.0, 1.5, -3.9, 3.9):
        f_g.append(B(x, h - 0.08 - (0.25 if abs(x) > 3 else 0), 64.9, 0.5, 0.06, 2.4))
        f_c.append(B(x, h - 0.04 - (0.25 if abs(x) > 3 else 0), 64.7, 0.7, 0.1, 0.2))
    # band, window row (lift landing ~69 m), balcony slab
    conc.append(bd.Pos(0, 0, 68.3 * M) * bd.extrude(rrect(h, r), 0.6 * M))
    conc.append(bd.Pos(0, 0, 68.9 * M) * bd.extrude(rrect(h - 0.08, r - 0.08), (71.3 - 68.9) * M))
    for x in (-1.1, 0.0, 1.1):                                           # 69.6 - 71.1 (1928)
        f_c.append(B(x, h - 0.02, 69.45, 1.0, 0.08, 1.8))
        f_g.append(B(x, h, 69.6, 0.85, 0.06, 1.5))
    for x in (-2.75, 2.75):
        f_c.append(B(x, h - 0.02, 69.45, 0.8, 0.08, 1.8))
        f_g.append(B(x, h, 69.6, 0.6, 0.06, 1.5))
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
    """Lydéric and Phinaert at the west corner (-X/+Y): in the 1928 elevation of the main
    (SW, -X) facade a sculpted group stands on a fluted column, 0-4.1 m, figure to ~6.4 m.
    Simplified stand-ins (column + figure envelope), not sculpted figures."""
    out = []
    for px, py in ((-7.2, 5.6), (-5.6, 7.2)):          # one beside each face of the W corner
        out.append(CYL(px, py, 0, 0.5, 0.35))
        out.append(CYL(px, py, 0.35, 0.4, 3.45))
        for k in range(10):                             # flutes
            a = math.radians(36 * k)
            out.append(CYL(px + 0.4 * math.cos(a), py + 0.4 * math.sin(a), 0.35, 0.05, 3.45))
        out.append(CYL(px, py, 3.8, 0.55, 0.3))         # capital
        out.append(CYL(px, py, 4.1, 0.35, 1.7))         # figure envelope
        out.append(bd.Pos(px * M, py * M, 6.05 * M) * bd.Sphere(0.25 * M))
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
        group(b_iron + p_iron + list(SHAFT_IRON), "ironwork", IRON),
        group(giants(), "giants_placeholder", "#6d6a63"),
    ]
    return bd.Compound(children=parts, label="beffroi")


if __name__ == "__main__":
    beffroi()
