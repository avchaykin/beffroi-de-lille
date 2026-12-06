"""Beffroi de Lille v2: BASE (0 - 27.1 m, terrace railings to 28.5): portal facades, corner piers with
pinnacles, side-bay corner loggias (open belvederes with a fluted column), gallery stage with corner
turrets, stair recesses and the level-I terrace.

Survey and sources: research/v2/base.md (item numbers in comments refer to its inventory).
Envelope (fitted to the MEL 2020 mesh): brick body d = 6.2, corner piers d = 6.75, side bays top
22.2, central bay 23.75, gallery: upper central bay d 5.4, stair fronts d ~5.35, buttresses
5.25 -> 4.84, terrace floor 27.47 (drawing level I; mesh edge 27.4-27.6).
The foot balcony of each face (slab, end posts, railing, lamp bar) is drawn by v2_shaft
(BALCONY = False here, so it is not drawn twice).

Face frame: facade details are built once on the SW (main, -X) face in face-local coordinates
(h = offset to the viewer's right, d = distance from the axis, z = height): X = -d, Y = -h, then
copied to the 4 faces with rot4. Corner details (piers, pinnacles, loggia columns, turrets) are
built on the (+,+) corner and copied with rot4. The SW face differs only by the ground doorway of
its W (giants, h < 0) side bay; the other side bays have the built narrow window (photo 3).
The central bay 17-22 m follows the BUILT state (photo: plain brick + triple window); the 1928
design (chequer band + balustrade loggia + posts) can be switched on with DESIGN_1928.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_base.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, C, MIN, BRICK, CONCRETE, GLASS, IRON, CLOCK, B, CYL, octo_face, oct_reg, rod, ext, rot4, groups,
)

DESIGN_1928 = False        # True: 1928 chequer band + balustrade loggia on the NE and SE faces
BALCONY = False            # items 57/58: the foot balcony is owned by v2_shaft (slab, posts, railing, lamps)

H = 6.2                    # brick body face plane
PIER = 6.75                # corner pier front
SIDE_TOP = 22.2            # side bays / base roof
CORE = 4.33                # gallery core (= first shaft stage half width)
UPPER = 5.4                # gallery upper central bay front (mesh 5.40-5.47)
TERR = 27.47               # level I terrace floor
TURRET = 3.6               # turret shaft centre (x = y) on the diagonals (level-I plan: ring centres ~3.6)
RECESS = 3.95              # stair-recess back wall (plan I tread lines to v 3.98; mesh 3.5-4.1)
LCOL = 4.15                # loggia column / turret drum centre (photo 3: projected centre h 4.1-4.17)
VERDIGRIS = "#6f9e8f"      # copper downpipes (photo 3: clearly green, distinct material)


# ---------------------------------------------------------------- face-local helpers (SW face)
def fb(h0, h1, d0, d1, z0, z1):
    """Box in face-local coordinates of the SW face."""
    return B(-(d0 + d1) / 2, -(h0 + h1) / 2, z0, d1 - d0, h1 - h0, z1 - z0)


def sym(fn, h0, h1, *a, **k):
    """Item at h0..h1 and its mirror at -h1..-h0."""
    return [fn(h0, h1, *a, **k), fn(-h1, -h0, *a, **k)]


def _poly(pts):
    clean = []
    for u, v in pts:
        if not clean or abs(u - clean[-1][0]) + abs(v - clean[-1][1]) > 1e-6:
            clean.append((u, v))
    if abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) < 1e-6:
        clean.pop()
    return bd.make_face(bd.Polyline(*[(u * M, v * M) for u, v in clean], close=True))


def prof_hz(pts, d0, d1):
    """Elevation profile [(h, z)] extruded through d0..d1."""
    f = _poly([(-h, z) for h, z in pts])
    s = bd.extrude(f, (d1 - d0) * M, dir=(0, 0, 1))
    return s.moved(bd.Plane(origin=(-d1 * M, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location)


def prof_dz(pts, h0, h1):
    """Side profile [(d, z)] extruded across h0..h1."""
    f = _poly([(-d, z) for d, z in pts])
    s = bd.extrude(f, (h1 - h0) * M, dir=(0, 0, 1))
    return s.moved(bd.Plane(origin=(0, -h0 * M, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)).location)


def prof_plan(pts, z0, z1):
    """Plan profile [(h, d)] extruded z0..z1."""
    f = _poly([(-d, -h) for h, d in pts])
    return bd.Pos(0, 0, z0 * M) * bd.extrude(f, (z1 - z0) * M, dir=(0, 0, 1))


def dcyl(h, z, r, d0, d1):
    """Cylinder with its axis along the face normal (roundels, studs)."""
    return bd.Pos(-d1 * M, -h * M, z * M) * bd.Rot(0, 90, 0) * bd.Cylinder(r * M, (d1 - d0) * M, align=(C, C, MIN))


def dring(h, z, r0, r1, d0, d1):
    return dcyl(h, z, r1, d0, d1) - dcyl(h, z, r0, d0 - 0.01, d1 + 0.01)


def dhead(h, z, r, d0, d1):
    """Semicircular head (upper half disc) on the face, centre (h, z), axis along the normal."""
    return dcyl(h, z, r, d0, d1) & fb(h - r - 0.01, h + r + 0.01, d0 - 0.01, d1 + 0.01, z, z + r + 0.01)


def dbar(h, z, length, width, ang, d0, d1):
    """Thin bar on the face, centred (h, z), tilted by ang degrees in the face plane."""
    return bd.Pos(-(d0 + d1) / 2 * M, -h * M, z * M) * bd.Rot(ang, 0, 0) * bd.Box((d1 - d0) * M, width * M, length * M)


def move(shape, dh=0.0, dz=0.0, dd=0.0):
    return bd.Pos(-dd * M, -dh * M, dz * M) * shape


def star(r_out, r_in, n):
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n
        r = r_out if i % 2 == 0 else r_in
        pts.append((r * math.cos(a), r * math.sin(a)))
    return _poly(pts)


def pext(face, z0, z1):
    return bd.Pos(0, 0, z0 * M) * bd.extrude(face, (z1 - z0) * M, dir=(0, 0, 1))


# ---------------------------------------------------------------- iron railings
_LOOP = None


def _loop():
    """Tall stadium (rounded-end) loop, 0.3 x 0.6, in the XZ plane (photos 3/4: railing panels)."""
    global _LOOP
    if _LOOP is None:
        f = bd.RectangleRounded(0.3 * M, 0.6 * M, 0.149 * M) - bd.RectangleRounded(0.26 * M, 0.56 * M, 0.129 * M)
        _LOOP = bd.Rot(90, 0, 0) * bd.extrude(f, 0.01 * M, both=True)
    return _LOOP


def railing_path(pts_hd, z0, height=1.0, pitch=0.38):
    """Art-deco iron railing along a face-local path [(h, d)]: rails, posts, one stadium loop per bay."""
    out = []
    xy = [(-d, -h) for h, d in pts_hd]
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        for zz, r in ((z0 + 0.08, 0.018), (z0 + 0.25, 0.012), (z0 + height - 0.03, 0.03)):
            out.append(rod((x0, y0, zz), (x1, y1, zz), r))
    segs = []
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L > 1e-6:
            segs.append((x0, y0, x1, y1, L))
    total = sum(s[4] for s in segs)
    n = max(1, round(total / pitch))
    step = total / n

    def at(s):
        for x0, y0, x1, y1, L in segs:
            if s <= L + 1e-9:
                t = s / L
                return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.degrees(math.atan2(y1 - y0, x1 - x0))
            s -= L
        x0, y0, x1, y1, L = segs[-1]
        return x1, y1, math.degrees(math.atan2(y1 - y0, x1 - x0))

    for i in range(n + 1):
        x, y, _ = at(i * step)
        out.append(CYL(x, y, z0, 0.022, height))
    zc = z0 + 0.6 * height
    for i in range(n):
        x, y, a = at((i + 0.5) * step)
        out.append(bd.Pos(x * M, y * M, zc * M) * bd.Rot(0, 0, a) * _loop())
    return out


# ================================================================= corner pier + pinnacle (+,+)
PIER_CORE = 6.55           # pier core front, behind the rolls
ROLLS = ((5.865, 22.68), (6.115, 22.60), (6.365, 22.47), (6.615, 22.08))   # (h centre, top) innermost highest
ROLL_R = 0.125
PIN = 6.15                 # pinnacle axis (x = y); photo 3: shaft h 5.68..6.5


def corner_parts():
    conc = []
    # 5. pier: core block + 4 half-round rolls per face, each with a semicircular (domed) top
    #    rolls start at 1.85 with a rounded foot on the dark socle (photo 3, S pier: foot at 1.75-1.9)
    conc.append(B((5.74 + PIER_CORE) / 2, (5.74 + PIER_CORE) / 2, 1.8, PIER_CORE - 5.74, PIER_CORE - 5.74, 22.45 - 1.8))
    for hc, top in ROLLS:
        zt = top - ROLL_R
        for (x, y) in ((PIER_CORE + 0.05, hc), (hc, PIER_CORE + 0.05)):
            conc.append(CYL(x, y, 1.85, ROLL_R, zt - 1.85))
            conc.append(bd.Pos(x * M, y * M, zt * M) * bd.Sphere(ROLL_R * M))
            conc.append(bd.Pos(x * M, y * M, 1.85 * M) * bd.Sphere(ROLL_R * M))
    # 6. socle 0-1.8 continuing the facade plinth under the pier
    conc.append(B(6.25, 6.25, 0, 1.25, 1.25, 1.8))
    # 8. pinnacle: plain shaft, lobed cap drum with hanging lappets, low dome (top 23.75)
    cx = cy = PIN
    conc.append(CYL(cx, cy, 22.45, 0.41, 0.45))
    conc.append(CYL(cx, cy, 22.9, 0.5, 0.7))
    conc.append(bd.Pos(cx * M, cy * M, 23.6 * M) * bd.scale(bd.Sphere(0.32 * M), (1, 1, 0.47)))
    lobe = _poly([(-0.17, 0.0), (0.17, 0.0), (0.17, -0.55), (0.0, -0.73), (-0.17, -0.55)])
    lobe = bd.extrude(lobe, 0.1 * M, dir=(0, 0, 1))
    for k in range(4):                                   # draped lappets hanging from the cap to 22.87
        a = 45 + 90 * k
        conc.append(bd.Pos(cx * M, cy * M, 23.6 * M) * bd.Rot(0, 0, a) * bd.Pos(0.46 * M, 0, 0)
                    * lobe.moved(bd.Plane(origin=(0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)).location))
    return conc


# ================================================================= SW-face template (copied 4x)
def face_parts(face1928=False, door_left=False):
    brick, conc, glass, iron, pipes, cuts, join = [], [], [], [], [], [], []

    # ---- 2-3. plinth, sill ledge, basement light
    conc.append(fb(-3.0, 3.0, 6.1, 6.3, 0.2, 2.0))
    conc += sym(fb, 3.0, 3.3, 6.1, 6.3, 0.2, 2.0)
    conc.append(fb(-3.3, 3.3, 6.1, 6.38, 0.0, 0.2))
    conc += sym(fb, 5.55, 5.75, 6.1, 6.38, 0.0, 2.0)
    conc.append(fb(-2.5, 2.5, 6.1, 6.42, 1.95, 2.05))
    conc.append(fb(-0.775, 0.775, 6.3, 6.4, 0.0, 0.6) - fb(-0.525, 0.525, 6.2, 6.5, -0.1, 0.35))
    glass.append(fb(-0.525, 0.525, 6.15, 6.22, 0.0, 0.35))
    # ---- 10-11. central bay pilasters: 3 stepped fasciae (photo: h 2.17..3.0), stepped rounded heads
    #     outer fascia = flat back + full-height half-round roll (photo 3: sunlit cylindrical highlight)
    for (a, b, d, top) in ((2.17, 2.42, 6.34, 22.3), (2.42, 2.7, 6.42, 22.45), (2.7, 3.0, 6.5, 22.6)):
        for s in (1, -1):
            h0, h1 = (a, b) if s > 0 else (-b, -a)
            conc.append(fb(h0, h1, 6.0, d if b < 2.9 else 6.35, 0.2, top - (b - a) / 2))
            conc.append(bd.Pos(-(6.0 + d) / 2 * M, -(h0 + h1) / 2 * M, (top - (b - a) / 2) * M)
                        * bd.Rot(0, 90, 0) * bd.Cylinder((b - a) / 2 * M, (d - 6.0) * M))
        if b > 2.9:
            for s in (1, -1):
                conc.append(CYL(-6.35, -s * 2.85, 2.25, 0.15, 22.45 - 2.25))
    # ---- 12-20. five-light portal (drawing: glass 3.0-4.95, fluted capital 5.25-5.95)
    cuts.append(fb(-2.17, 2.17, 5.9, 6.4, 2.05, 8.85))
    conc.append(fb(-2.17, 2.17, 5.85, 5.92, 2.05, 8.85))                # recess back (stone)
    conc.append(fb(-2.5, 2.5, 6.0, 6.32, 8.75, 8.85) - fb(-2.17, 2.17, 5.9, 6.4, 8.6, 8.9))
    bay = fb(-0.35, 0.35, 5.9, 6.15, 2.05, 5.25)
    lancet = bd.loft([bd.Pos(-6.16 * M, 0, 3.65 * M) * bd.Rot(0, 90, 0) * bd.Rectangle(3.1 * M, 0.62 * M),
                      bd.Pos(-5.89 * M, 0, 3.975 * M) * bd.Rot(0, 90, 0) * bd.Rectangle(1.95 * M, 0.25 * M)])
    bay = bay - lancet                                                # 14. splayed lancet reveal
    cap = fb(-0.35, 0.35, 5.9, 6.22, 5.25, 5.95)
    for x in (-0.24, -0.08, 0.08, 0.24):                                 # 15. fluted capital
        cap = cap - fb(x - 0.04, x + 0.04, 6.17, 6.3, 5.33, 5.87)
    band = fb(-0.35, 0.35, 5.9, 6.15, 5.95, 6.45)
    for zg in (6.03, 6.14, 6.25, 6.36):                                  # 16. grooved fascia
        band = band - fb(-0.36, 0.36, 6.12, 6.2, zg - 0.025, zg + 0.025)
    upper = fb(-0.35, 0.35, 5.9, 6.05, 6.45, 8.6) - fb(-0.27, 0.27, 5.95, 6.1, 6.6, 8.55)
    for i, hc in enumerate((-2.0, -1.0, 0.0, 1.0, 2.0)):
        conc += [move(bay, hc), move(cap, hc), move(band, hc), fb(hc - 0.35, hc + 0.35, 5.9, 6.15, 8.6, 8.85)]
        glass.append(fb(hc - 0.125, hc + 0.125, 5.9, 5.93, 3.0, 4.95))
        if abs(hc) < 1.5:                                                # 17. upper lights
            conc.append(move(upper, hc))
            glass.append(fb(hc - 0.27, hc + 0.27, 5.93, 5.96, 6.6, 8.5))
        else:                                                            # 18. brick panels
            brick.append(fb(hc - 0.35, hc + 0.35, 5.9, 6.1, 6.45, 8.6))
    for hc in (-1.5, -0.5, 0.5, 1.5):                                    # 13. mullion posts
        conc.append(fb(hc - 0.15, hc + 0.15, 5.9, 6.1, 2.05, 8.85))
        conc.append(fb(hc - 0.075, hc + 0.075, 6.0, 6.25, 2.05, 8.75))
    conc.append(fb(-2.9, 2.9, 6.1, 6.65, 8.85, 9.05))                    # 20. lintel cornice
    # ---- 21-22. rosette balcony
    conc.append(fb(-2.9, 2.9, 6.1, 6.75, 9.05, 9.15))
    conc.append(fb(-2.45, 2.45, 6.1, 6.55, 9.15, 10.1))
    for hc in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        conc.append(fb(hc - 0.06, hc + 0.06, 6.1, 6.63, 9.15, 10.1))
    conc.append(fb(-2.9, 2.9, 6.1, 6.85, 10.1, 10.3))
    for hc in (-2.0, -1.0, 0.0, 1.0, 2.0):
        conc.append(fb(hc - 0.425, hc + 0.425, 6.5, 6.58, 9.2, 10.05))     # square panel
        conc.append(dring(hc, 9.62, 0.25, 0.31, 6.55, 6.64))             # roundel rim
        conc.append(dcyl(hc, 9.62, 0.25, 6.55, 6.6))
        conc.append(dbar(hc, 9.64, 0.36, 0.05, 0, 6.58, 6.66))           # fleur-de-lis
        conc.append(dcyl(hc, 9.82, 0.04, 6.58, 6.66))
        for s in (-1, 1):
            conc.append(dbar(hc + s * 0.08, 9.62, 0.2, 0.05, s * 35, 6.58, 6.65))
        conc.append(dbar(hc, 9.55, 0.03, 0.22, 0, 6.58, 6.66))
    # ---- 23-25. great window with mullions and transom; 32. surround with shaped head
    # openings of the composition (photo 3): great window, 3 octagon slits, 2 side lattice lights,
    # 3 frieze grille compartments
    SLITS = [(-0.58, -0.36), (-0.13, 0.09), (0.29, 0.51)]
    SIDE = [(-1.55, -1.15), (1.15, 1.55)]
    FRIEZE = [(-1.55, -1.15), (-0.75, 0.75), (1.15, 1.55)]
    holes = [fb(-1.6, 1.6, 6.1, 6.4, 10.3, 13.8)]
    holes += [fb(a, b, 6.1, 6.45, 14.4, 15.35) for a, b in SLITS]
    holes += [fb(a, b, 6.1, 6.45, 14.05, 15.55) for a, b in SIDE]
    holes += [fb(a, b, 6.1, 6.45, 15.95, 16.4) for a, b in FRIEZE]
    hole_c = bd.Compound(holes)
    cuts.append(fb(-1.6, 1.6, 5.95, 6.5, 10.3, 13.8))
    cuts += [fb(a, b, 6.12, 6.5, 14.4, 15.35) for a, b in SLITS]
    cuts += [fb(a, b, 6.1, 6.5, 14.05, 15.55) for a, b in SIDE]
    cuts += [fb(a, b, 6.1, 6.5, 15.95, 16.4) for a, b in FRIEZE]
    conc.append(fb(-1.8, 1.8, 6.2, 6.24, 10.3, 16.75) - hole_c)
    glass.append(fb(-1.6, 1.6, 5.95, 5.99, 10.3, 13.8))
    conc.append(fb(-1.6, 1.6, 5.95, 6.25, 10.3, 10.42))                 # sill
    for hc in (-0.95, 0.95):
        conc.append(fb(hc - 0.1, hc + 0.1, 5.95, 6.15, 10.3, 13.8))
    conc.append(fb(-0.03, 0.03, 5.95, 6.08, 10.3, 13.8))
    conc.append(fb(-1.6, 1.6, 5.95, 6.12, 12.45, 12.55))
    conc += sym(fb, 1.8, 1.95, 6.2, 6.3, 10.3, 16.75)
    conc.append(fb(-1.95, 1.95, 6.2, 6.3, 16.75, 16.9))
    conc.append(fb(-1.6, 1.6, 6.2, 6.32, 16.9, 17.0))
    conc += sym(fb, 1.6, 1.95, 6.2, 6.3, 16.6, 16.75)                     # stepped corners
    # ---- 26. scroll-ended lintel
    conc.append(fb(-1.15, 1.15, 6.2, 6.33, 13.8, 14.1))
    for hc in (-1.15, 1.15):
        conc.append(dring(hc, 13.98, 0.05, 0.13, 6.2, 6.36))
        conc.append(dcyl(hc, 13.98, 0.05, 6.2, 6.33))
    # ---- 27-28. plaque with crossettes; octagon medallion holding 3 glazed slits, 2 light bars, 4 studs
    conc.append(fb(-1.0, 1.0, 6.24, 6.3, 14.1, 15.95) - hole_c)
    conc.append(fb(-1.05, 1.05, 6.24, 6.31, 15.4, 15.6) - hole_c)
    oct_o = bd.Pos(-6.38 * M, 0, 14.85 * M) * bd.Rot(0, 90, 0) * bd.extrude(oct_reg(0.72), 0.08 * M, dir=(0, 0, 1))
    oct_i = bd.Pos(-6.4 * M, 0, 14.85 * M) * bd.Rot(0, 90, 0) * bd.extrude(oct_reg(0.62), 0.12 * M, dir=(0, 0, 1))
    conc.append(oct_o - oct_i)
    for a, b in ((-0.36, -0.13), (0.09, 0.29)):                         # light bars between the slits
        conc.append(fb(a, b, 6.3, 6.36, 14.3, 15.45))
    for a, b in SLITS:
        glass.append(fb(a, b, 6.16, 6.19, 14.4, 15.35))
    for hc, zc in ((-0.45, 14.35), (0.45, 14.35), (-0.45, 15.35), (0.45, 15.35)):
        conc.append(dcyl(hc, zc, 0.04, 6.3, 6.37))
    # ---- 29. side panels: tall glazed lights with an iron lattice
    for a, b in SIDE:
        hc = (a + b) / 2
        glass.append(fb(a, b, 6.12, 6.15, 14.05, 15.55))
        for zc in (14.3, 14.8, 15.3):
            for ang in (40, -40):
                iron.append(dbar(hc, zc, 0.6, 0.02, ang, 6.15, 6.18) & fb(a, b, 6.1, 6.2, 14.05, 15.55))
        iron.append(fb(a, b, 6.15, 6.18, 14.79, 14.81))
    # ---- 30-31. frieze: three sunk openwork grille compartments between stone blocks
    for a, b in FRIEZE:
        glass.append(fb(a, b, 6.1, 6.12, 15.95, 16.4))
        n = max(2, round((b - a) / 0.09))
        for i in range(1, n):
            x = a + (b - a) * i / n
            iron.append(fb(x - 0.01, x + 0.01, 6.12, 6.16, 15.95, 16.4))
        iron.append(fb(a, b, 6.12, 6.16, 16.165, 16.185))
    for a, b in ((-1.15, -0.75), (0.75, 1.15)):
        conc.append(fb(a, b, 6.24, 6.3, 15.85, 16.45))
    if face1928:
        # ---- 33. string course (1928 design only; the built face shows plain brick here)
        conc.append(fb(-2.3, 2.3, 6.1, 6.3, 17.1, 17.25))
        # ---- 34. chequer band (1928): 3 panels between posts at h +-1.0, sunk alternate squares
        conc += sym(fb, 0.925, 1.075, 6.1, 6.3, 17.0, 24.3)              # 38. posts
        for (a, b) in ((-2.15, -1.075), (-0.925, 0.925), (1.075, 2.15)):
            conc.append(fb(a, b, 6.15, 6.24, 17.25, 18.3))
            n = max(1, round((b - a) / 0.2))
            w = (b - a) / n
            for i in range(n):
                for j in range(5):
                    if (i + j) % 2 == 0:
                        cuts.append(fb(a + i * w, a + (i + 1) * w, 6.2, 6.3, 17.3 + 0.2 * j, 17.48 + 0.2 * j))
        # ---- 35. balustrade loggia (1928)
        cuts.append(fb(-2.15, 2.1, 5.9, 6.5, 19.8, 20.85))
        conc.append(fb(-2.15, 2.1, 5.9, 6.45, 19.6, 19.8))
        conc.append(fb(-2.15, 2.1, 5.9, 6.45, 20.85, 21.0))
        for i in range(9):
            hc = -1.95 + i * 0.48
            conc.append(CYL(-6.3, -hc, 19.8, 0.06, 1.05))
            conc.append(bd.Pos(-6.3 * M, -hc * M, 20.3 * M) * bd.scale(bd.Sphere(0.09 * M), (1, 1, 1.8)))
        for i in range(6):
            conc.append(fb(-2.0 + i * 0.8 - 0.08, -2.0 + i * 0.8 + 0.08, 6.1, 6.5, 19.45, 19.6))
    else:
        # ---- 36-37. built triple window with sills, transoms, shouldered lintel
        for (a, b, zt) in ((-1.3, -0.8, 21.3), (-0.35, 0.45, 21.4), (0.8, 1.3, 21.3)):
            cuts.append(fb(a, b, 6.0, 6.5, 20.0, zt))
            glass.append(fb(a, b, 6.02, 6.06, 20.0, zt))
            conc.append(fb(a - 0.06, b + 0.06, 6.0, 6.3, 19.85, 20.0))
            # white joinery: 0.1 jambs and head, transom; no central mullion (photo 3)
            join.append(fb(a, b, 6.0, 6.12, 20.85, 20.93))
            join += [fb(a, a + 0.1, 6.0, 6.12, 20.0, zt), fb(b - 0.1, b, 6.0, 6.12, 20.0, zt),
                     fb(a, b, 6.0, 6.12, zt - 0.1, zt)]
        conc.append(fb(-1.45, 1.5, 6.15, 6.3, 21.35, 21.55))
        conc.append(fb(-0.75, 0.8, 6.15, 6.3, 21.55, 21.75))

    # ================================================================ side bays (both sides), axis h 4.26
    for s in (1, -1):
        def sb(h0, h1, *a):
            return fb(h0, h1, *a) if s > 0 else fb(-h1, -h0, *a)

        def sh(h):
            return s * h
        door = door_left and s < 0
        if door:
            # ---- 39-40. ground doorway with console head (drawing d_sideL; SW face W bay only)
            cuts.append(sb(3.6, 4.9, 5.9, 6.5, 0.0, 4.9))
            glass.append(sb(3.6, 4.9, 5.9, 5.94, 0.0, 4.9))
            conc.append(sb(3.6, 4.9, 5.9, 6.05, 0.0, 0.17))                 # threshold
            conc += [sb(3.3, 3.6, 6.1, 6.3, 0.2, 2.0), sb(4.9, 5.55, 6.1, 6.3, 0.2, 2.0),
                     sb(3.3, 3.6, 6.1, 6.38, 0.0, 0.2), sb(4.9, 5.55, 6.1, 6.38, 0.0, 0.2)]
            conc += [sb(3.45, 3.6, 6.1, 6.32, 0.0, 4.9), sb(4.9, 5.05, 6.1, 6.32, 0.0, 4.9)]
            for hc in (3.6, 4.9):                                         # console heads
                sg = 1 if hc < 4 else -1
                pts = [(hc, 4.45), (hc, 4.9), (hc + sg * 0.25, 4.9), (hc + sg * 0.25, 4.8),
                       (hc + sg * 0.1, 4.68), (hc + sg * 0.07, 4.45)]
                conc.append(prof_hz([(sh(a), z) for a, z in pts], 5.9, 6.3))
            conc.append(sb(3.45, 5.05, 6.1, 6.36, 4.9, 5.25))              # door lintel
            frame_z0 = 5.25
        else:
            # ---- 39'. built state (photo 3, S bay): plinth across the bay, narrow glazed slit
            conc += [sb(3.3, 5.55, 6.1, 6.3, 0.2, 2.0), sb(3.3, 5.55, 6.1, 6.38, 0.0, 0.2)]
            cuts.append(sb(3.98, 4.47, 5.95, 6.5, 2.6, 4.9))
            glass.append(sb(3.98, 4.47, 5.97, 6.0, 2.6, 4.9))
            for zz in (3.35, 4.1):                                        # dark grille bars
                iron.append(sb(3.98, 4.47, 6.0, 6.04, zz, zz + 0.03))
            iron.append(sb(4.21, 4.24, 6.0, 6.04, 2.6, 4.9))
            conc.append(sb(3.9, 4.55, 6.2, 6.36, 5.0, 5.25))               # lintel
            frame_z0 = 2.25
        conc.append(sb(3.0, 5.6, 6.1, 6.42, 1.95, 2.25))                  # ledge on the plinth
        # ---- 41-43. stone frame panel: ribbed panel, band, small white-framed window
        frame = sb(3.5, 5.0, 6.2, 6.3, frame_z0, 7.6) - sb(3.92, 4.6, 6.1, 6.4, 6.7, 7.4)
        if not door:
            frame = frame - sb(3.98, 4.47, 6.1, 6.4, 2.6, 4.9)
        conc.append(frame)
        rib = sb(3.92, 4.6, 6.2, 6.36, 5.4, 6.2)
        for k in range(5):
            x0 = 3.92 + (k + 0.5) * 0.68 / 5
            rib = rib - sb(x0 - 0.025, x0 + 0.025, 6.32, 6.4, 5.45, 6.15)
        conc.append(rib)
        # 41'. sunk stone panels flanking the frame, full bay width (photo 3: grey stone 2.4-5.5)
        pz0 = 5.25 if door else frame_z0
        for a, b in ((3.05, 3.5), (5.0, 5.45)):
            cuts.append(sb(a, b, 6.15, 6.5, pz0, 5.55))
            conc.append(sb(a, b, 6.15, 6.25, pz0, 5.55))
            conc.append(sb(a, b, 6.25, 6.3, pz0, 5.55) - sb(a + 0.04, b - 0.04, 6.2, 6.35, pz0 + 0.04, 5.51))
        conc.append(sb(3.05, 5.45, 6.2, 6.38, 6.3, 6.65))                 # band across the bay
        cuts.append(sb(3.92, 4.6, 5.95, 6.5, 6.7, 7.4))                   # 43. small window
        glass.append(sb(3.98, 4.54, 6.02, 6.05, 6.76, 7.34))
        join.append(sb(3.92, 4.6, 6.0, 6.1, 6.7, 7.4) - sb(3.98, 4.54, 5.9, 6.2, 6.76, 7.34))
        conc.append(sb(5.4, 5.55, 6.1, 6.36, 2.25, 8.55))                 # outer jamb against the pier
        # ---- 44. deep two-tier cornice
        conc.append(sb(2.85, 5.6, 6.1, 6.45, 8.55, 9.15))
        conc.append(sb(2.85, 5.6, 6.1, 6.55, 9.15, 9.5))
        # ---- 45. upper window (photo: frame 10.5-14.0, glass 10.75-12.65), relief panel above
        #      built: glazed to 13.73, upper light over a transom (12.67-12.83), white sash with a bar at 12.0
        cuts.append(sb(3.95, 4.58, 5.95, 6.5, 10.75, 13.73))
        conc.append(sb(3.62, 4.7, 6.2, 6.3, 10.5, 14.0) - sb(3.95, 4.58, 6.0, 6.4, 10.75, 13.73))
        glass.append(sb(3.95, 4.58, 5.97, 6.01, 10.75, 13.73))
        conc.append(sb(3.44, 5.0, 6.1, 6.42, 10.35, 10.5))
        join.append(sb(3.95, 4.58, 6.0, 6.1, 12.67, 12.83))
        join.append(sb(3.95, 4.58, 6.0, 6.08, 11.97, 12.03))
        join.append(sb(3.95, 4.58, 6.0, 6.1, 10.75, 12.67) - sb(4.03, 4.5, 5.9, 6.2, 10.83, 12.67))
        # ---- 46. vertical slit with cap/base blocks
        #      glass 15.95-16.95, then a shallow sunk channel up to the stone facing at 18.0
        cuts.append(sb(4.13, 4.4, 5.95, 6.5, 15.95, 16.95))
        glass.append(sb(4.13, 4.4, 5.97, 6.0, 15.95, 16.95))
        conc.append(sb(4.08, 4.45, 6.1, 6.3, 15.8, 15.95))
        cuts.append(sb(4.15, 4.38, 6.1, 6.5, 16.95, 18.0))
        # ---- 47. stone facing from 18.0 (brick below), fan corbels, small blocks, pendant drops
        op = [sb(3.18, 4.09, 5.0, 6.5, 20.0, 21.75), sb(4.48, 5.6, 5.0, 6.5, 20.0, 21.75)]
        gap = sb(3.18, 5.6, 5.7, 6.5, 18.8, 19.05)
        conc.append(sb(2.95, 5.75, 6.0, 6.25, 18.0, 22.2) - op[0] - op[1] - gap)
        conc.append(sb(3.05, 5.6, 6.0, 6.45, 18.45, 18.8))                # projecting slab
        for hc in (3.635, 5.04):
            for (w, z0, z1, d) in ((0.2, 17.95, 18.12, 6.32), (0.35, 18.12, 18.29, 6.38), (0.5, 18.29, 18.45, 6.44)):
                conc.append(sb(hc - w / 2, hc + w / 2, 6.1, d, z0, z1))
        conc.append(sb(2.95, 3.15, 6.1, 6.4, 17.0, 17.2))
        for k in range(4):                                                # 48. chevron drops under the jamb
            zt = 18.0 - k * 0.2
            pts = [(sh(2.97), zt), (sh(3.17), zt), (sh(3.07), zt - 0.17)]
            conc.append(prof_hz(pts, 6.2, 6.33))
        # ---- 49. mask blocks (stylised faces) under each opening, behind the posts
        conc.append(move(mask_block(0.455), sh(3.635)))
        conc.append(move(mask_block(0.56), sh(5.04)))
        # ---- 50. loggia: continuous posts with rounded heads, jambs, lintel; openings into the corner
        conc.append(sb(4.09, 4.48, 6.0, 6.42, 18.0, 22.25))
        conc.append(dhead(sh(4.285), 22.25, 0.195, 6.0, 6.42))
        conc.append(sb(2.95, 3.18, 6.0, 6.42, 18.0, 22.2))
        conc.append(sb(5.6, 5.75, 6.0, 6.42, 18.0, 22.2))
        conc.append(sb(3.05, 5.6, 6.0, 6.25, 21.75, 22.1))                # lintel
        cuts.append(sb(3.05, 5.6, 3.4, 6.5, 20.0, 21.75))                 # loggia void back to the pier
        cuts.append(gap)
        conc += [sb(3.05, 5.6, 3.4, 6.0, 21.69, 21.75),                   # concrete ceiling, floor, back, side
                 sb(3.05, 5.6, 3.4, 6.0, 20.0, 20.04),
                 sb(3.05, 3.4, 3.4, 3.45, 20.0, 21.75),
                 sb(3.05, 3.1, 3.4, 6.0, 20.0, 21.75),
                 sb(5.56, 5.6, 5.56, 6.0, 20.0, 21.75),
                 sb(3.18, 5.6, 5.7, 5.74, 18.8, 19.05)]
        # ---- 66. verdigris downpipes inside the loggia, with rainwater heads
        #      symmetric: one per loggia beside the buttress flank (h 3.2); the neighbour face's pipe
        #      projects to h ~5.3 from this face (photo 3: 4 pipes seen on the SW face)
        for hc in (3.2,):
            pipes.append(CYL(-5.3, -sh(hc), 20.04, 0.055, 23.3 - 20.04))
            pipes.append(B(-5.3, -sh(hc), 23.3, 0.3, 0.3, 0.45))
            pipes.append(B(-5.3, -sh(hc), 23.75, 0.36, 0.36, 0.08))
    return brick, conc, glass, iron, pipes, cuts, join


def mask_block(hw):
    """49. mask block (stylised face), centred at h = 0, half width hw, z 19.05-20.0, rounded front to d 6.3:
    two rows of square holes (19.75-19.9, 19.2-19.35) at h +-0.3, central slot 19.5-19.6, grooves at the foot."""
    r = 0.12
    pts = [(-hw, 5.95), (hw, 5.95), (hw, 6.3 - r)]
    for a in range(0, 91, 15):
        pts.append((hw - r + r * math.cos(math.radians(a)), 6.3 - r + r * math.sin(math.radians(a))))
    for a in range(90, 181, 15):
        pts.append((-hw + r + r * math.cos(math.radians(a)), 6.3 - r + r * math.sin(math.radians(a))))
    blk = prof_plan(pts, 19.05, 20.0)
    holes = []
    for hc in (-0.3, 0.3):
        for z0 in (19.75, 19.2):
            holes.append(fb(hc - 0.075, hc + 0.075, 6.15, 6.4, z0, z0 + 0.15))
    holes.append(fb(-0.15, 0.15, 6.15, 6.4, 19.5, 19.6))
    for hc in (-0.16, -0.08, 0.0, 0.08, 0.16):
        holes.append(fb(hc - 0.015, hc + 0.015, 6.25, 6.4, 19.07, 19.2))
        holes.append(fb(hc - 0.015, hc + 0.015, 6.25, 6.4, 19.82, 19.98))
    return blk - bd.Compound(holes)


# ================================================================= gallery stage (SW template)
def gallery_face():
    brick, conc, glass, iron = [], [], [], []
    # 52. lower central bay, 53. cornice ears, 54. upper narrow bay with stone edge pilasters
    #     one continuous slit 22.95-24.8 (photo 3); niche back at the upper-bay plane d 5.4 (mesh 5.34-5.54)
    slit = fb(-0.125, 0.125, 5.25, 6.3, 22.95, 24.68) + dcyl(0.0, 24.68, 0.125, 5.25, 5.7)
    brick.append(fb(-2.17, 2.17, CORE, H, SIDE_TOP, 23.75) - fb(-0.65, 0.65, UPPER, 6.3, 23.1, 24.7) - slit)
    brick.append(fb(-1.05, 1.05, CORE, UPPER, 23.75, 27.1) - slit)
    conc += sym(fb, 0.8, 1.05, 5.3, UPPER + 0.07, 24.1, 27.1)
    # ears, ear-end blocks and pilasters end on the 45° gallery chamfer |x|+|y| <= 8.3 (mesh)
    cham = ext(octo_face(7.0, 5.7), SIDE_TOP - 0.1, 24.2)
    conc += [x & cham for x in sym(fb, 0.8, 2.95, 5.0, 6.45, 23.8, 24.1)]
    conc += [x & cham for x in sym(fb, 2.17, 2.95, 5.0, 6.3, 23.6, 23.8)]
    conc += [x & cham for x in sym(fb, 2.17, 2.95, CORE, 6.25, SIDE_TOP, 23.6)]   # pilasters carried up to the ears
    # 55. slit window with its own narrow round head (no hood), small sill
    glass.append(fb(-0.125, 0.125, 5.27, 5.3, 22.95, 24.68))
    glass.append(dhead(0.0, 24.68, 0.125, 5.27, 5.3))
    conc.append(fb(-0.3, 0.3, 5.9, 6.3, 22.8, 22.95))
    # 56. pendant console: plain top block, narrow shaft, arrow-head tip with side ears on the slit head
    conc.append(fb(-0.21, 0.21, UPPER, UPPER + 0.15, 26.3, 26.9))
    conc.append(fb(-0.1, 0.1, UPPER, UPPER + 0.12, 25.3, 26.3))
    conc.append(prof_hz([(-0.2, 25.45), (0.2, 25.45), (0.0, 24.85)], UPPER, UPPER + 0.12))
    conc += sym(fb, 0.1, 0.2, UPPER, UPPER + 0.12, 25.35, 25.5)
    # 57/58. balcony: drawn by v2_shaft (see BALCONY)
    if BALCONY:
        def rr(h, d0, d1, r):
            return bd.Pos(-(d0 + d1) / 2 * M, 0, 0) * bd.RectangleRounded((d1 - d0) * M, 2 * h * M, r * M)
        conc.append(pext(rr(0.95, 4.6, 5.85, 0.35), 26.9, 27.2))
        conc.append(pext(rr(1.1, 4.5, 6.0, 0.45), 27.2, TERR))
        path = [(-1.05, UPPER)]
        for a in range(180, 89, -15):
            path.append((-0.6 + 0.4 * math.cos(math.radians(a)), 5.55 + 0.4 * math.sin(math.radians(a))))
        for a in range(90, -1, -15):
            path.append((0.6 + 0.4 * math.cos(math.radians(a)), 5.55 + 0.4 * math.sin(math.radians(a))))
        path.append((1.05, UPPER))
        iron += railing_path(path, TERR, height=1.15)
    # 59. side recesses: stone sill + block, full-width stepped flight rising toward the core,
    #     concrete recess back at d 3.95 (plan I, mesh); 65. no terrace railing/coping over the recess (photos, mesh)
    # flight treads run across the full recess width (plan: treads parallel to the face); it descends from
    # the terrace coping at the front (d 5.35, z 27.2) to the core (d 4.4, z 24.6): seen from the street as
    # stepped soffit blocks (photo 3: lines every ~0.43 m), front high (mesh: d ~5.4 up to 27.3)
    rise = (27.2 - 24.6) / 6
    for s in (1, -1):
        hs = sorted((s * 1.05, s * 2.45))
        conc.append(fb(*hs, CORE, 5.45, 24.0, 24.4))
        conc.append(fb(*hs, CORE, 5.55, 24.4, 24.6))
        hf = sorted((s * 1.1, s * 2.45))
        for i in range(6):
            zt = 27.2 - i * rise
            d1 = 5.35 - 0.19 * i
            d0 = RECESS if i == 5 else d1 - 0.19
            conc.append(fb(*hf, d0, d1, max(24.6, zt - 0.62), zt))
        conc.append(fb(*sorted((s * 1.05, s * 2.45)), RECESS - 0.05, RECESS, 24.6, 27.1))
        conc.append(fb(*sorted((s * 1.03, s * 1.07)), RECESS, 5.3, 24.4, 27.1))   # stone side of the recess
    # 63. battered buttresses flanking the turrets, tall cubic capital blocks
    for s in (1, -1):
        conc.append(prof_dz([(CORE - 0.05, SIDE_TOP), (5.2, SIDE_TOP), (4.5, 26.5), (CORE - 0.05, 26.5)],
                            *sorted((s * 2.45, s * 3.05))))
        conc.append(fb(*sorted((s * 2.45, s * 3.1)), CORE, 4.95, 26.5, 27.25))
    return brick, conc, glass, iron


def turret():
    """1, 60-62. corner (+,+): loggia fluted column, drum, oblique funnel skirt (tangent on the inner side),
    12-flute shaft, fluted cushion collar."""
    out = [bd.Pos(LCOL * M, LCOL * M, 0) * pext(star(0.95, 0.88, 12), 19.95, 22.15)]
    cham = ext(octo_face(7.0, 5.7), 22.0, 24.0)                        # trimmed to the gallery chamfer x+y <= 8.3
    out.append(CYL(LCOL, LCOL, 22.15, 0.98, 0.35) & cham)
    out.append(bd.loft([bd.Pos(LCOL * M, LCOL * M, 22.5 * M) * bd.Circle(0.98 * M),
                        bd.Pos(TURRET * M, TURRET * M, 23.85 * M) * bd.Circle(0.58 * M)]) & cham)
    out.append(bd.Pos(TURRET * M, TURRET * M, 0) * pext(star(0.58, 0.51, 12), 23.85, 26.6))
    # two-tier rounded cushion collar, ~10% wider than the shaft, mid groove, 12 vertical grooves (photos 3/4)
    prof = [(0.0, 26.6), (0.58, 26.6), (0.62, 26.65), (0.64, 26.75), (0.63, 26.83), (0.61, 26.9),
            (0.63, 26.97), (0.64, 27.05), (0.62, 27.15), (0.58, 27.2), (0.0, 27.2)]
    sk = bd.make_face(bd.Polyline(*[(r * M, 0, z * M) for r, z in prof], close=True))
    col = bd.revolve(sk, bd.Axis.Z, 360)
    grooves = [bd.Rot(0, 0, 15 + 30 * k) * bd.Pos(0.645 * M, 0, 26.62 * M)
               * bd.Box(0.06 * M, 0.04 * M, 0.56 * M, align=(C, C, MIN)) for k in range(12)]
    col = col - bd.Compound(grooves)
    out.append(bd.Pos(TURRET * M, TURRET * M, 0) * col)
    out.append(CYL(TURRET, TURRET, 27.2, 0.62, 0.05))
    return out


def floodlights():
    """67. floodlights hanging from an iron bar across the balcony railing top (used only with BALCONY)."""
    out = [rod((-5.75, 1.75, 28.8), (-5.75, -1.85, 28.8), 0.02)]
    for hc in (-1.6, 1.6):
        out.append(rod((-5.75, -hc, 28.55), (-5.75, -hc, 28.8), 0.015))
        out.append(B(-5.8, -hc, 28.3, 0.2, 0.28, 0.25))
    return out


# ================================================================= assembly
def base_parts():
    brick, conc, glass, iron, pipes, join = [], [], [], [], [], []

    # 1. brick body: square d 6.2 to the side-bay roof 22.2
    body = B(0, 0, 0, 2 * H, 2 * H, SIDE_TOP)
    std = face_parts(False)
    faces = [face_parts(False, door_left=True)]
    for k in range(1, 4):
        # k = 1: SE (-Y), k = 2: NE (+X), k = 3: NW (+Y)
        alt = DESIGN_1928 and k in (1, 2)
        faces.append(face_parts(True) if alt else std)
    all_cuts = []
    for k in range(4):
        rot = bd.Rot(0, 0, 90 * k)
        b, c, g, i, p, cu, j = faces[k]
        join += [rot * s for s in j]
        brick += [rot * s for s in b]
        conc += [rot * s for s in c]
        glass += [rot * s for s in g]
        iron += [rot * s for s in i]
        pipes += [rot * s for s in p]
        all_cuts += [rot * s for s in cu]
    brick.insert(0, body - bd.Compound(all_cuts))
    conc.append(B(0, 0, SIDE_TOP, 2 * H, 2 * H, 0.03))                 # stone roof skin of the side bays

    # corner piers, pinnacles (5-8), loggia columns and turrets (1, 60-62)
    conc += rot4(corner_parts())
    conc += rot4(turret())

    # gallery stage (52-65): core with chamfered corners under the turrets, per-face template
    core = ext(octo_face(CORE, 1.36), SIDE_TOP, 27.1)
    rec = []
    for k in range(4):
        for s in (1, -1):
            rec.append(bd.Rot(0, 0, 90 * k) * fb(*sorted((s * 1.05, s * 2.45)), RECESS, CORE + 0.1, 24.6, 27.2))
    brick.append(core - bd.Compound(rec))                             # 59. stair recesses back to d 3.95
    gb, gc, gg, gi = gallery_face()
    brick += rot4(gb)
    conc += rot4(gc)
    glass += rot4(gg)
    iron += rot4(gi)
    # 64. level I terrace slab (top 27.47) over buttresses and corners, open over the stairwells
    slab = ext(octo_face(5.4, 2.9), 27.1, TERR)
    wells = []
    for k in range(4):
        for s in (1, -1):
            wells.append(bd.Rot(0, 0, 90 * k) * fb(*sorted((s * 1.05, s * 2.45)), RECESS - 0.1, 5.25, 27.0, 27.6))
    conc.append(slab - bd.Compound(wells))

    # 67. floodlights (SW and NW), only when this zone owns the balcony
    if BALCONY:
        iron += floodlights()
        iron += [bd.Rot(0, 0, -90) * s for s in floodlights()]
    return brick, conc, glass, iron, pipes, join


GIANTS_NOTCH = True        # W corner re-entrant notch for the giants column (v2_giants.interface_cuts, photo 3)


def _notch(shapes):
    """Subtract the giants interface cuts (W corner, x < -5.34, y > 5.34, z < 6.45) from the shapes
    whose bounding box reaches into that corner; shapes wholly inside are dropped."""
    from v2_giants import interface_cuts
    cuts = bd.Compound(interface_cuts())
    out = []
    for s in shapes:
        bb = s.bounding_box()
        if bb.min.X < -5.34 * M and bb.max.Y > 5.34 * M and bb.min.Z < 6.45 * M:
            r = s - cuts
            if r is not None and r.solids():
                out.append(r)
        else:
            out.append(s)
    return out


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b, c, g, i, p, j = base_parts()
    if GIANTS_NOTCH:
        b, c, g, i, p, j = (_notch(x) for x in (b, c, g, i, p, j))
    return [('base_brick', BRICK, b), ('base_stone', CONCRETE, c), ('base_glass', GLASS, g),
            ('base_iron', IRON, i), ('base_downpipes', VERDIGRIS, p), ('base_joinery', CLOCK, j)]


@model
def beffroi_v2_base():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_base")


if __name__ == "__main__":
    beffroi_v2_base()
