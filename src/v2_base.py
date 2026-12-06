"""Beffroi de Lille v2: BASE (0 - 27.1 m, terrace railings to 28.5): portal facades, corner piers with
pinnacles, side-bay corner loggias (open belvederes with a fluted column), gallery stage with corner
turrets, stair recesses and the level-I terrace.

Survey and sources: research/v2/base.md (item numbers in comments refer to its inventory).
Envelope (fitted to the MEL 2020 mesh): brick body d = 6.6, corner piers d = 6.75, side bays top
22.05, central bay 23.75, gallery: upper central bay d 5.72, open stair flights rising inward (d 5.0 at
24.6 -> 4.05 at 27.2), buttresses 5.55 -> 4.8, turrets on the diagonals at 3.44, terrace floor 27.47
(drawing level I) with its edge at d 4.8 beside the balconies.
An adjoining building against the NE face (mesh) is drawn as a plain context block (group
base_adjoining_building).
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

H = 6.2                    # template face plane (face details are drawn against it, then shifted)
HB = 6.6                   # brick body face plane, side bays (mesh 2020: 6.55-6.7 at z 5-19, all faces)
DD = HB - H                # outward shift of the face template (side bays, pilasters, portal, rosette band)
CB = 5.7                   # recessed central bay plane 10.45-23.7 (mesh: 5.65-5.72 brick, 5.1-5.45 great window)
DDC = CB - H               # shift of the central composition (great window .. triple window)
CB_H = 2.2                 # half width of the central recess (inner pilaster fascia 2.17)
PIER = 6.75                # corner pier front
SIDE_TOP = 22.05           # side bays / base roof (mesh: face ends 21.9-22.05; photo lintel top ~22.1)
CORE = 4.33                # gallery core (= first shaft stage half width)
UPPER = 5.72               # gallery upper central bay front (mesh 2020: 5.70-5.77 at |h| < 0.6, z 24-26.3)
TERR = 27.47               # level I terrace floor
TURRET = 3.44              # turret shaft centre (x = y); mesh shaft front u 5.42-5.47 on the diagonals (R 0.58)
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
PIER_CORE = 6.67           # pier core front, behind the rolls (rolls to 6.91; mesh 6.85-6.95)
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
    conc.append(B(6.3, 6.3, 0, 1.3, 1.3, 1.8))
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
    # 20/21. lintel cornice corbelled out under the rosette balcony slab (mesh 2020, |h| < 2.8:
    #        built d 7.0 at 8.25-8.5, 7.25 at 8.5-8.75, 7.4-7.45 at 8.75-9.25)
    conc.append(fb(-2.9, 2.9, 6.1, 6.65, 8.5, 8.68))
    conc.append(fb(-2.9, 2.9, 6.1, 6.85, 8.68, 8.85))
    conc.append(fb(-2.9, 2.9, 6.1, 7.05, 8.85, 9.15))
    # ---- 21-22. rosette balcony: parapet stands on the slab, 0.3 further out than drawn on the template
    #      (mesh 2020: parapet front 7.2-7.3, coping 7.2-7.4 across |h| < 2.8)
    _r0 = len(conc)
    #      parapet to 10.25, coping 10.25-10.47 (mesh: coping front 7.3-7.4 up to ~10.47)
    conc.append(fb(-2.45, 2.45, 5.8, 6.1, 9.15, 10.25))
    conc.append(fb(-2.45, 2.45, 6.1, 6.55, 9.15, 10.25))
    for hc in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        conc.append(fb(hc - 0.06, hc + 0.06, 6.1, 6.63, 9.15, 10.25))
    conc.append(fb(-2.9, 2.9, 5.8, 6.66, 10.25, 10.47))                 # coping
    for hc in (-2.0, -1.0, 0.0, 1.0, 2.0):
        conc.append(fb(hc - 0.425, hc + 0.425, 6.5, 6.58, 9.2, 10.05))     # square panel
        conc.append(dring(hc, 9.62, 0.25, 0.31, 6.55, 6.64))             # roundel rim
        conc.append(dcyl(hc, 9.62, 0.25, 6.55, 6.6))
        conc.append(dbar(hc, 9.64, 0.36, 0.05, 0, 6.58, 6.66))           # fleur-de-lis
        conc.append(dcyl(hc, 9.82, 0.04, 6.58, 6.66))
        for s in (-1, 1):
            conc.append(dbar(hc + s * 0.08, 9.62, 0.2, 0.05, s * 35, 6.58, 6.65))
        conc.append(dbar(hc, 9.55, 0.03, 0.22, 0, 6.58, 6.66))
    conc[_r0:] = [move(x, dd=0.3) for x in conc[_r0:]]
    # ---- central composition 10.3-22 (items 23-37): drawn on the template plane, then moved back to the
    #      recessed central bay plane CB (see the end of this function)
    _L = (brick, conc, glass, iron, pipes, cuts, join)
    _m0 = [len(x) for x in _L]
    # ---- 23-25. great window with mullions and transom; 32. surround with shaped head
    # openings of the composition (photo 3): great window, 3 octagon slits, 2 side lattice lights,
    # 3 frieze grille compartments
    SLITS = [(-0.58, -0.36), (-0.13, 0.09), (0.29, 0.51)]
    SIDE = [(-1.55, -1.15), (1.15, 1.55)]
    FRIEZE = [(-1.55, -1.15), (-0.75, 0.75), (1.15, 1.55)]
    holes = [fb(-1.6, 1.6, 6.1, 6.4, 10.45, 13.8)]
    holes += [fb(a, b, 6.1, 6.45, 14.4, 15.35) for a, b in SLITS]
    holes += [fb(a, b, 6.1, 6.45, 14.05, 15.55) for a, b in SIDE]
    holes += [fb(a, b, 6.1, 6.45, 15.95, 16.4) for a, b in FRIEZE]
    hole_c = bd.Compound(holes)
    cuts.append(fb(-1.6, 1.6, 5.95, 6.5, 10.45, 13.8))
    cuts += [fb(a, b, 6.12, 6.5, 14.4, 15.35) for a, b in SLITS]
    cuts += [fb(a, b, 6.1, 6.5, 14.05, 15.55) for a, b in SIDE]
    cuts += [fb(a, b, 6.1, 6.5, 15.95, 16.4) for a, b in FRIEZE]
    conc.append(fb(-1.8, 1.8, 6.2, 6.24, 10.45, 16.75) - hole_c)
    glass.append(fb(-1.6, 1.6, 5.95, 5.99, 10.45, 13.8))
    conc.append(fb(-1.6, 1.6, 5.95, 6.25, 10.45, 10.57))                # sill (photo: glass from ~10.6)
    for hc in (-0.95, 0.95):
        conc.append(fb(hc - 0.1, hc + 0.1, 5.95, 6.15, 10.45, 13.8))
    conc.append(fb(-0.03, 0.03, 5.95, 6.08, 10.45, 13.8))
    conc.append(fb(-1.6, 1.6, 5.95, 6.12, 12.45, 12.55))
    conc += sym(fb, 1.8, 1.95, 6.2, 6.3, 10.45, 16.75)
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
    _m1 = [len(x) for x in _L]

    # ================================================================ side bays (both sides), axis h 4.26
    for s in (1, -1):
        def sb(h0, h1, *a):
            return fb(h0, h1, *a) if s > 0 else fb(-h1, -h0, *a)

        def sh(h):
            return s * h
        def liners(h0, h1, d0, d1, z0, z1, t=0.03):
            """14. stone linings on the 4 reveal faces of an opening h0..h1 x z0..z1, depth d0..d1."""
            return [sb(h0, h0 + t, d0, d1, z0, z1), sb(h1 - t, h1, d0, d1, z0, z1),
                    sb(h0, h1, d0, d1, z0, z0 + t), sb(h0, h1, d0, d1, z1 - t, z1)]
        door = door_left and s < 0
        if door:
            # ---- 39-40. ground doorway with console head (drawing: opening h 3.35..5.55; photo 3: dark
            #      opening h 3.9..5.4; SW face W bay only). Deep porch to built d 4.85 up to 3.6 (mesh
            #      2020: 4.8-5.7 at z 0.5-3.5), shallow transom light above; the outer edge meets the giants'
            #      notch (h 5.34), so there is no outer jamb
            cuts.append(sb(3.45, 5.3, 5.9, 6.5, 0.0, 4.9))
            cuts.append(sb(3.45, 5.3, 4.4, 6.5, 0.0, 3.6))                 # porch
            glass.append(sb(3.6, 5.15, 4.42, 4.46, 0.0, 3.45))              # door at the back of the porch
            glass.append(sb(3.45, 5.3, 5.9, 5.94, 3.6, 4.9))                # transom light
            conc += [sb(3.45, 3.6, 4.4, 5.9, 0.0, 3.6), sb(5.15, 5.3, 4.4, 5.9, 0.0, 3.6),   # reveal returns
                     sb(3.45, 5.3, 4.4, 5.9, 3.45, 3.6),                     # porch soffit
                     sb(3.45, 5.3, 4.4, 6.05, 0.0, 0.05), sb(3.45, 5.3, 5.9, 6.05, 0.0, 0.17)]  # floor, threshold
            conc += liners(3.45, 5.3, 5.9, 6.2, 0.0, 4.9)
            conc += [sb(3.3, 3.45, 6.1, 6.3, 0.2, 2.0), sb(3.3, 3.45, 6.1, 6.38, 0.0, 0.2)]
            conc.append(sb(3.3, 3.45, 6.1, 6.32, 0.0, 4.9))                 # inner jamb
            for hc in (3.45, 5.3):                                        # console heads
                sg = 1 if hc < 4 else -1
                pts = [(hc, 4.45), (hc, 4.9), (hc + sg * 0.25, 4.9), (hc + sg * 0.25, 4.8),
                       (hc + sg * 0.1, 4.68), (hc + sg * 0.07, 4.45)]
                conc.append(prof_hz([(sh(a), z) for a, z in pts], 5.9, 6.3))
            conc.append(sb(3.3, 5.34, 6.1, 6.36, 4.9, 5.25))               # door lintel
            conc.append(sb(3.0, 3.45, 6.1, 6.42, 1.95, 2.25))              # plinth ledge stops at the door
            frame_z0 = 5.25
        else:
            # ---- 39'. built state (photo 3, S bay): plinth across the bay, narrow glazed slit
            conc += [sb(3.3, 5.55, 6.1, 6.3, 0.2, 2.0), sb(3.3, 5.55, 6.1, 6.38, 0.0, 0.2)]
            conc.append(sb(3.0, 5.6, 6.1, 6.42, 1.95, 2.25))              # ledge on the plinth
            # 21. the lower bay 2.25-6.3 is a stone-lined recess 0.4 deep (mesh 2020: 6.15-6.2 built, all
            #     faces; photo 3: sunlit return on the pilaster at h ~3.0-3.1); its contents shift in by 0.4
            cuts.append(sb(3.05, 5.45, 5.8, 6.5, 2.25, 6.3))
            conc.append(sb(3.05, 5.45, 5.78, 5.81, 2.25, 6.3) - sb(3.98, 4.47, 5.7, 5.9, 2.6, 4.9))   # stone back
            conc += [sb(3.05, 3.08, 5.8, 6.2, 2.25, 6.3), sb(5.42, 5.45, 5.8, 6.2, 2.25, 6.3),
                     sb(3.05, 5.45, 5.8, 6.2, 6.27, 6.3)]
            cuts.append(sb(3.98, 4.47, 5.5, 6.5, 2.6, 4.9))
            glass.append(sb(3.98, 4.47, 5.52, 5.55, 2.6, 4.9))
            conc += liners(3.98, 4.47, 5.5, 5.81, 2.6, 4.9)
            for zz in (3.35, 4.1):                                        # dark grille bars
                iron.append(sb(3.98, 4.47, 5.55, 5.59, zz, zz + 0.03))
            iron.append(sb(4.21, 4.24, 5.55, 5.59, 2.6, 4.9))
            conc.append(sb(3.9, 4.55, 5.81, 5.96, 5.0, 5.25))              # lintel
            conc.append(sb(3.5, 5.0, 5.81, 5.9, 2.25, 6.3) - sb(3.98, 4.47, 5.7, 6.0, 2.6, 4.9))   # frame
            frame_z0 = 6.3
        # ---- 41-43. stone frame panel: ribbed panel, band, small white-framed window
        frame = sb(3.5, 5.0, 6.2, 6.3, frame_z0, 7.6) - sb(3.92, 4.6, 6.1, 6.4, 6.7, 7.4)
        conc.append(frame)
        if door:
            # 41-42. drawing (bay hidden by trees in every photo): ringed medallion between two
            #        3-slot fluted plaques over the doorway lintel
            hc = sh(4.26)
            for r, d1 in ((0.5, 6.35), (0.375, 6.4), (0.25, 6.45)):        # stepped concentric rings
                conc.append(dcyl(hc, 5.77, r, 6.25, d1))
            conc.append(dring(hc, 5.77, 0.44, 0.5, 6.3, 6.39))
            for a, b in ((3.58, 3.76), (4.76, 4.94)):
                pl = sb(a, b, 6.25, 6.4, 5.4, 6.12)
                for k in range(3):
                    x0 = a + (k + 0.5) * (b - a) / 3
                    pl = pl - sb(x0 - 0.018, x0 + 0.018, 6.36, 6.45, 5.46, 6.06)
                conc.append(pl)
        else:
            # 41'. built state (photo 3, S bay): fluted panel under the small window, no medallion
            rib = sb(3.92, 4.6, 5.81, 5.96, 5.4, 6.2)
            for k in range(5):
                x0 = 3.92 + (k + 0.5) * 0.68 / 5
                rib = rib - sb(x0 - 0.025, x0 + 0.025, 5.92, 6.0, 5.45, 6.15)
            conc.append(rib)
        # 41'. sunk stone panels flanking the frame, full bay width (photo 3: grey stone 2.4-5.5)
        for a, b in ((3.05, 3.5), (5.0, 5.45)):
            if door:
                cuts.append(sb(a, b, 6.15, 6.5, 5.25, 5.55))
                conc.append(sb(a, b, 6.15, 6.25, 5.25, 5.55))
                conc.append(sb(a, b, 6.25, 6.3, 5.25, 5.55) - sb(a + 0.04, b - 0.04, 6.2, 6.35, 5.29, 5.51))
            else:                                                         # on the recess back
                conc.append(sb(a, b, 5.81, 5.87, 2.25, 5.55) - sb(a + 0.04, b - 0.04, 5.75, 5.9, 2.29, 5.51))
        conc.append(sb(3.05, 5.45, 6.2, 6.38, 6.3, 6.65))                 # band across the bay
        cuts.append(sb(3.92, 4.6, 5.95, 6.5, 6.7, 7.4))                   # 43. small window
        conc += liners(3.92, 4.6, 5.95, 6.2, 6.7, 7.4)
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
        conc.append(sb(2.95, 5.75, 6.0, 6.25, 18.0, SIDE_TOP) - op[0] - op[1] - gap)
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
        # ---- 50. loggia: continuous posts ending flat just above the lintel (photo 3: top ~22.2, no
        #      rounded head), jambs, lintel 21.7-22.05 (mesh: face ends 21.9-22.05)
        conc.append(sb(4.09, 4.48, 6.0, 6.42, 18.0, SIDE_TOP + 0.12))
        conc.append(sb(2.95, 3.18, 6.0, 6.42, 18.0, SIDE_TOP))
        conc.append(sb(5.6, 5.75, 6.0, 6.42, 18.0, SIDE_TOP))
        conc.append(sb(3.05, 5.6, 6.0, 6.25, 21.7, SIDE_TOP))             # lintel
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
        #      photo 3 (S corner): pipe at d ~5.4, rainwater head 23.45-23.95; the pipe then climbs the
        #      buttress batter (gallery_face)
        for hc in (3.2,):
            pipes.append(CYL(-5.05, -sh(hc), 20.04, 0.055, 23.45 - 20.04))
            pipes.append(B(-5.05, -sh(hc), 23.45, 0.3, 0.3, 0.45))
            pipes.append(B(-5.05, -sh(hc), 23.9, 0.36, 0.36, 0.08))
    # template -> built planes: central composition to CB, everything else out to the body plane HB
    for lst, a, b in zip(_L, _m0, _m1):
        lst[:] = [move(x, dd=(DDC if a <= i < b else DD)) for i, x in enumerate(lst)]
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
    brick, conc, glass, iron, pipes = [], [], [], [], []
    # 52. lower central bay, 53. cornice ears, 54. upper narrow bay with stone edge pilasters
    #     one continuous slit 22.95-24.8 (photo 3); niche back at the upper-bay plane d 5.4 (mesh 5.34-5.54)
    #     lower bay continues the recessed central bay plane CB (mesh 5.67-5.76 at 22.2-23.25, |h| < 2.8);
    #     photo 3 (rev/p_gal): brick across h -2.3..+2.35 up to 23.75, then the ear slab 23.75-24.05 with a
    #     chamfered underside (no corbel course), ears h 0.6..3.1; edge pilasters h 0.6..1.05 above
    slit = fb(-0.125, 0.125, UPPER - 0.3, 6.3, 22.95, 24.68) + dcyl(0.0, 24.68, 0.125, UPPER - 0.3, UPPER + 0.1)
    brick.append(fb(-2.3, 2.3, CORE, CB, SIDE_TOP, 23.72) - slit)
    brick.append(fb(-1.04, 1.04, CORE, UPPER, 23.72, 27.1) - slit)
    conc += sym(fb, 0.62, 1.05, 5.3, UPPER + 0.06, 24.05, 27.1)
    # ears and pilasters end on the 45° gallery chamfer |x|+|y| <= 8.6 (mesh)
    cham = ext(octo_face(7.0, 5.4), SIDE_TOP - 0.1, 24.2)
    ear = [(5.0, 23.72), (5.78, 23.72), (5.88, 23.82), (5.88, 24.05), (5.0, 24.05)]   # 0.1 chamfer below
    conc += [prof_dz(ear, *hh) & cham for hh in ((0.62, 3.1), (-3.1, -0.62))]
    conc += [x & cham for x in sym(fb, 2.3, 2.95, CORE, 5.8, SIDE_TOP, 23.72)]  # pilasters carried up to the ears
    # 55. slit window with its own narrow round head (no hood), small sill
    glass.append(fb(-0.125, 0.125, UPPER - 0.22, UPPER - 0.19, 22.95, 24.68))
    glass.append(dhead(0.0, 24.68, 0.125, UPPER - 0.22, UPPER - 0.19))
    conc.append(fb(-0.3, 0.3, CB - 0.1, CB + 0.12, 22.8, 22.95))
    # 56. pendant console: plain top block (photo 3: h -0.17..+0.2, z 26.5-27.0), narrow shaft, arrow-head tip
    conc.append(fb(-0.18, 0.18, UPPER, UPPER + 0.15, 26.5, 27.0))
    conc.append(fb(-0.1, 0.1, UPPER, UPPER + 0.12, 25.3, 26.5))
    conc.append(prof_hz([(-0.2, 25.45), (0.2, 25.45), (0.0, 24.85)], UPPER, UPPER + 0.12))
    conc += sym(fb, 0.1, 0.2, UPPER, UPPER + 0.12, 25.35, 25.5)
    # 57'. one flat stone band under v2_shaft's foot balcony slab (photos 3/4: h -0.7..+0.75, brick and
    #      the console head below it; the mesh's gradual growth 26.4-26.8 is overhang smear)
    conc.append(fb(-0.75, 0.75, UPPER, UPPER + 0.2, 26.9, 27.05))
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
    # 59. side recesses: stone sill course + ledge, then an open flight of 6 steps rising toward the core
    #     (mesh 2020, all faces at h +-1.75: d ~4.9 at 24.6 receding to ~4.0 at 27.2; photo 3: dark voids
    #     with lit riser lines every ~0.43 m); concrete recess back at d 3.95; open to the terrace above
    for s in (1, -1):
        hs = sorted((s * 1.05, s * 2.45))
        conc.append(fb(*hs, CORE, 5.05, 24.05, 24.4))
        conc.append(fb(*hs, CORE, 5.15, 24.4, 24.6))
        hf = sorted((s * 1.07, s * 2.43))
        for i in range(6):
            conc.append(fb(*hf, RECESS, 5.0 - 0.19 * i, 24.6, 24.6 + 0.433 * (i + 1)))
        conc.append(fb(*hs, RECESS - 0.05, RECESS, 24.6, 27.1))
        conc.append(fb(*sorted((s * 1.03, s * 1.07)), RECESS, 5.15, 24.4, 27.1))   # stone side of the recess
    # 63. battered buttresses flanking the turrets (mesh at h +-2.8: 5.15 at 24.3, 4.85 at 26.0), tall cubic
    #     capital blocks 26.1-27.25 (photo 3: slight overhang); start at h 2.43 so they mask the recess cut
    for s in (1, -1):
        conc.append(prof_dz([(CORE - 0.05, SIDE_TOP), (5.55, SIDE_TOP), (5.17, 24.3), (4.8, 26.1),
                             (CORE - 0.05, 26.1)], *sorted((s * 2.43, s * 3.05))))
        conc.append(fb(*sorted((s * 2.43, s * 3.1)), CORE, 4.92, 26.1, 27.25))
        # 66'. copper downpipe from the rainwater head (23.45-23.95) up the buttress batter (photo 3)
        pipes.append(rod((-5.42, -s * 3.15, 23.95), (-4.86, -s * 2.95, 26.1), 0.05))
    return brick, conc, glass, iron, pipes


def corner_mass():
    """17. stone corner mass behind the trumpets, between the pilaster stubs (mesh 2020: chamfer face
    |x|+|y| ~8.55 at 22.4-22.8, receding to ~7.6 at 23.85 where it meets the core under the turret);
    the central lower bays (|h| < 2.3) are cut out."""
    def oc(sq, s_):
        return octo_face(sq, 2 * sq - s_)
    low = ext(oc(5.75, 8.55), SIDE_TOP, 22.8)
    top = bd.loft([bd.Pos(0, 0, 22.8 * M) * oc(5.75, 8.55), bd.Pos(0, 0, 23.85 * M) * oc(5.75, 7.64)])
    holes = rot4([fb(-2.3, 2.3, 0.0, 7.0, SIDE_TOP - 0.1, 24.0)])
    return [(low + top) - bd.Compound(holes)]


def turret():
    """1, 60-62. corner (+,+): loggia fluted column, foot drum, oblique funnel (tangent on the inner side),
    12-flute shaft, fluted cushion collar."""
    out = [bd.Pos(LCOL * M, LCOL * M, 0) * pext(star(0.95, 0.88, 12), 19.95, SIDE_TOP)]
    # 61. 'trumpet' (photo 3 zoom, S corner, 330 px/m): vertical foot drum to 22.7 (lit top edge), then an
    #     oblique cone to 23.77 where the shaft starts (base h 3.20-5.17, top h 3.38-4.20)
    out.append(CYL(4.0, 4.0, SIDE_TOP, 0.95, 22.7 - SIDE_TOP))         # foot drum
    out.append(bd.loft([bd.Pos(4.0 * M, 4.0 * M, 22.7 * M) * bd.Circle(0.92 * M),
                        bd.Pos(3.45 * M, 3.45 * M, 23.75 * M) * bd.Circle(0.6 * M)]))
    out.append(CYL(TURRET, TURRET, 23.75, 0.62, 0.1))                 # neck ring at the cone top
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

    # 1. brick body: square d HB to the side-bay roof 22.2, central bay recessed to CB from 10.3 up
    #    (mesh 2020, SW and NW faces, NE/SE above 21.5: d 5.65-5.72 at |h| < 2, against 6.6 side bays)
    body = B(0, 0, 0, 2 * HB, 2 * HB, SIDE_TOP)
    recess = fb(-CB_H, CB_H, CB, HB + 0.1, 10.45, SIDE_TOP + 0.05)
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
        all_cuts += [rot * s for s in cu] + [rot * recess]
        # stone reveals of the recess (the pilasters' inner returns), CB .. pilaster back
        conc += [rot * x for x in sym(fb, CB_H - 0.01, CB_H + 0.1, CB - 0.02, HB - 0.01, 10.45, SIDE_TOP)]
        conc.append(rot * fb(-CB_H, CB_H, CB - 0.02, HB + 0.3, 10.43, 10.48))   # stone sill of the recess
    brick.insert(0, body - bd.Compound(all_cuts))
    conc.append(B(0, 0, SIDE_TOP, 2 * HB, 2 * HB, 0.03) - bd.Compound(rot4([recess])))   # roof skin

    # SW door bay: stone facing on the sliver between the widened doorway (h -5.3) and the giants' notch
    conc.append(fb(-5.338, -5.3, HB - 0.01, HB + 0.04, 0.0, 6.45))

    # corner piers, pinnacles (5-8), loggia columns and turrets (1, 60-62)
    conc += rot4(corner_parts())
    conc += rot4(turret())

    # gallery stage (52-65): core with chamfered corners under the turrets, per-face template
    #    chamfer leg 1.3 (u 5.2): the mesh reads ~5.4 flush beside the turret (v 0.5-1.0), but photo 3 shows
    #    the shaft standing clear of the wall with a shadowed flank, so it keeps ~0.25 of relief here
    core = ext(octo_face(CORE, 1.3), SIDE_TOP, 27.1)
    rec = []
    for k in range(4):
        for s in (1, -1):
            rec.append(bd.Rot(0, 0, 90 * k) * fb(*sorted((s * 1.05, s * 2.45)), RECESS, CORE + 0.1, 24.6, 27.2))
    brick.append(core - bd.Compound(rec))                             # 59. stair recesses back to d 3.95
    # 63'. stone facing on the core chamfers behind the turrets (photo 3: grey wall between shaft and buttress)
    conc.append(ext(octo_face(CORE - 0.02, 1.24), SIDE_TOP, 27.1))
    gb, gc, gg, gi, gp = gallery_face()
    brick += rot4(gb)
    conc += rot4(gc)
    glass += rot4(gg)
    iron += rot4(gi)
    pipes += rot4(gp)
    conc += corner_mass()
    # 64. level I terrace slab (top 27.47): edge at d 4.8 over the buttresses and corners (mesh 4.45-4.8;
    #     |x|+|y| <= 8.0 clears the turret collars), d 5.4 behind the foot balcony (|h| < 1.05), open over
    #     the stairwells right to the front
    slab = ext(octo_face(4.8, 1.6), 27.1, TERR) + rot4([fb(-1.05, 1.05, 4.0, 5.4, 27.1, TERR)])
    wells = []
    for k in range(4):
        for s in (1, -1):
            wells.append(bd.Rot(0, 0, 90 * k) * fb(*sorted((s * 1.05, s * 2.45)), RECESS - 0.1, 6.0, 27.0, 27.6))
    conc.append(slab - bd.Compound(wells))

    # 67. floodlights (SW and NW), only when this zone owns the balcony
    if BALCONY:
        iron += floodlights()
        iron += [bd.Rot(0, 0, -90) * s for s in floodlights()]
    return brick, conc, glass, iron, pipes, join


ADJOINING = "#9c9286"       # context volume, not part of the belfry
SHOW_ADJOINING = False       # True adds the NE adjoining building as a plain context block


def adjoining():
    """8/69. adjoining building against the NE face (+X): mesh 2020 plan slices z 3-21.5 show a volume
    x 6.6..11.3, y -7..+3.3 with its roof at ~21.8-22.0, hiding the NE face below it (h < 3.3). Plain
    context block, envelope only (its facades are unknown)."""
    return [B(8.95, -1.85, 0, 4.7, 10.3, 21.85)]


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


def notch_lining():
    """5. stone facing of the giants' notch walls (photo 3: grey stone all round the column, no brick):
    thin skins on the notch walls x = -5.40 / y = 5.40 (z < 5.35) and x = -5.40 / y = 5.92 above (to 6.45),
    added after the notch cut so they are not removed by it."""
    far = HB + 0.1
    return [B((-5.42 - 5.39) / 2, (5.39 + far) / 2, 0.0, 0.03, far - 5.39, 5.35),
            B((-far - 5.39) / 2, (5.39 + 5.42) / 2, 0.0, far - 5.39, 0.03, 5.35),
            B((-5.42 - 5.39) / 2, (5.91 + far) / 2, 5.35, 0.03, far - 5.91, 6.45 - 5.35),
            B((-far - 5.39) / 2, (5.91 + 5.94) / 2, 5.35, far - 5.39, 0.03, 6.45 - 5.35),
            B((-far - 5.39) / 2, (5.39 + 5.94) / 2, 5.33, far - 5.39, 0.55, 0.03)]   # soffit of the strip


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b, c, g, i, p, j = base_parts()
    if GIANTS_NOTCH:
        b, c, g, i, p, j = (_notch(x) for x in (b, c, g, i, p, j))
        c = c + notch_lining()
    return [('base_brick', BRICK, b), ('base_stone', CONCRETE, c), ('base_glass', GLASS, g),
            ('base_iron', IRON, i), ('base_downpipes', VERDIGRIS, p), ('base_joinery', CLOCK, j),
            ('base_adjoining_building', ADJOINING, adjoining() if SHOW_ADJOINING else [])]


@model
def beffroi_v2_base():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_base")


if __name__ == "__main__":
    beffroi_v2_base()
