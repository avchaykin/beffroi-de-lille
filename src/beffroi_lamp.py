"""Beffroi de Lille, simple version (v1, src/beffroi.py) as a hollow light-up print (Bambu Lab P2S, PLA).

  height 390 mm (1:265.1), base 51 mm; two grey pieces, each under 250 mm print height:
    L  lower  0 - 61.90 m (top of the corbel flare), 233.5 mm + a 6 mm square ring on top
    U  upper  61.90 - 103.4 m (frieze, crown, spire, lantern), 156.5 mm; its socket takes the ring
  brick panels  1.0 mm flat plates glued into the brick areas: the grey body is the brick body shrunk by
                1.0 mm, so a panel brings the surface back to the model's. Spire panels are the bulging
                facets unfolded flat (kinks of 2-6 degrees): they bend onto the facet when glued.
  windows       plugs in translucent filament from the window face through the wall into the hollow core,
                0.5 mm into the cavity, so a light inside shows through every window.
  hollow        2.0 mm walls behind the panels; open at the bottom (LED / tea light / USB light from
                below; cable notch under the E corner); inside, every narrowing is a 45-degree taper so it
                prints without support; a 4 mm bore lights the lantern room at 93-95 m.
  base plate    a separate grey rounded-corner square under the tower: a ring on it locates the tower's open
                bottom, a groove takes the cable from the E-corner notch out to the plate corner.
  lighthouse    the grey spire ends at the gallery top (96.6 m) with a socket for a 5 mm LED (rim 5.8 mm seated
                3 mm down, a 5.2 mm hole on into the lantern room, wires down the bore and the hollow to the base);
                the beacon cage, cap and mast above are one clear cover whose spigot plugs into the socket and
                holds the LED rim.
Simplified for print: no door balconies under the clocks, no 0.2 m wide base slits at 16-17 m, the shaft's small
window + window pairs are one long window each; iron railings are solid 0.8 mm grey fences, cover cage rods 0.9 mm, mast 1.6 -> 1.0 mm,
windows narrower than 1.2 mm widened to 1.2 mm (spire slits), the chequered glazed tiles of the
base band are grey, the clock dials are solid grey discs.
"""
import math

import build123d as bd
from cad import model
from cad.build123d import memo

import beffroi as V
from beffroi import M, B, CYL, ext, octo_face, oct_reg, rot4, rot8, rod

HEIGHT = 390.0                                  # printed mm, ground to mast top
S = HEIGHT / (V.ROD_TOP * M)                     # printed mm per model mm


def mm(x):
    return x / S                                 # printed mm -> model mm


Tm, Wm = mm(1.0) / M, mm(2.0) / M                # panel thickness, wall (metres)
T = mm(1.0)
FIT = mm(0.10)                                   # panel clearance per side
FIT_W = mm(0.08)                                 # window plug clearance per side
OV = mm(0.5)                                     # plug reaches into the cavity
MINW = mm(1.2)                                   # narrowest window plug
SPLIT = 61.9                                     # m
RING_H, RING_T, RING_FIT = mm(6.0), mm(1.6), mm(0.15)
BED, MARGIN, GAP = 250.0, 8.0, 3.0                # printed mm: every plate fits a 25 x 25 cm bed
GREY, BRICKC, GLOW, CLEAR = '#8A8B87', '#8C3B27', '#F1E3B0', '#CFE6EE'
TOP_Z = 96.6                                     # m, grey spire top: the lighthouse socket
LED_RIM_D, LED_RIM_H, LED_HOLE = 5.8, 1.0, 5.2   # printed mm: 5 mm LED rim, rim height, hole below it
SEAT_D, SEAT_DEPTH, SEAT_FIT = 7.6, 3.0, 0.1     # printed mm: socket for the cover spigot, depth, fit per side
COVER_IN = 5.4                                   # printed mm: inside of the cover (LED dome 5.0, rim 5.8 held)
BASE_T, BASE_R, BASE_MARGIN = 5.0, 8.0, 8.0      # printed mm: base plate thickness, corner radius, margin round the tower
BASE_LIP, BASE_LIP_T, BASE_FIT = 2.0, 1.6, 0.2   # printed mm: locating ring inside the tower's open bottom
GROOVE_W, GROOVE_D = 6.0, 3.0                    # printed mm: cable groove from the E-corner notch to the plate corner
STATS = {}
BACK = 0.5 * M                                   # how far a relief is pushed back into the wall

K = 2 - math.sqrt(2)                             # oct_reg chamfer leg / flat distance
SPIRE_R = [(z, r) for z, r in V.SPIRE_SECTIONS]


# ------------------------------------------------------------------ geometry helpers
def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def poly_pts(h, c):
    """Square half width h (m) with 45-degree chamfer leg c, CCW, in model mm."""
    h, c = h * M, c * M
    if c <= 1e-6:
        return [(h, -h), (h, h), (-h, h), (-h, -h)]
    return [(h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c), (-h + c, -h), (h - c, -h)]


def prism(pts, z0, z1):
    return bd.Pos(0, 0, z0 * M) * bd.extrude(bd.make_face(bd.Polyline(*pts, close=True)), (z1 - z0) * M)


def fuse(shapes):
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        return None
    if len(shapes) == 1:
        return shapes[0]
    return shapes[0].fuse(*shapes[1:]).clean()


def solids_of(x):
    if x is None:
        return []
    return list(x.solids())


def bb_hit(a, b, tol=1.0):
    return (a.min.X - tol < b.max.X and a.max.X + tol > b.min.X and a.min.Y - tol < b.max.Y
            and a.max.Y + tol > b.min.Y and a.min.Z - tol < b.max.Z and a.max.Z + tol > b.min.Z)


def facing(s):
    """('x'|'y', +1|-1) for a part on one facade, None for central or corner parts."""
    bb = s.bounding_box()
    c = bb.center()
    ax, ay = abs(c.X), abs(c.Y)
    if max(ax, ay) < 2.0 * M:
        return None
    if min(ax, ay) > 0.7 * max(ax, ay):            # near a corner: the thin axis says which facade
        if bb.size.X < 0.5 * bb.size.Y:
            return ('x', 1 if c.X > 0 else -1)
        if bb.size.Y < 0.5 * bb.size.X:
            return ('y', 1 if c.Y > 0 else -1)
        return None
    return ('x', 1 if c.X > 0 else -1) if ax > ay else ('y', 1 if c.Y > 0 else -1)


COMPASS = {('x', 1): 'NE', ('y', 1): 'NW', ('x', -1): 'SW', ('y', -1): 'SE'}


def compass_deg(deg):
    """Outward normal angle in the model frame (0 = +X = NE) -> compass name."""
    names = ['NE', 'N', 'NW', 'W', 'SW', 'S', 'SE', 'E']
    return names[int(round((deg % 360) / 45.0)) % 8]


# ------------------------------------------------------------------ the hollow core
# (z, flat half width, chamfer leg) in metres; ruled lofts between consecutive stations.
_W = Tm + Wm
LOWER_ST = [(-1.0, 6.2 - _W, 0), (21.0, 6.2 - _W, 0),
            (22.5, 5.8 - _W, 1.9 - 0.8284 * _W), (24.8, 5.8 - _W, 1.9 - 0.8284 * _W),
            (26.5, 4.11 - _W, 0), (36.55, 4.11 - _W, 0), (36.8, 3.90 - _W, 0),
            (45.55, 3.90 - _W, 0), (45.8, 3.72 - _W, 0), (SPLIT + 0.01, 3.72 - _W, 0)]
CROWN_C = (4.85 - Wm, 0.45)
_sp = [(z, r - _W, (r - _W) * K) for z, r in SPIRE_R]
_r872 = _sp[3][1] + (_sp[4][1] - _sp[3][1]) * (87.2 - 85.6) / (88.2 - 85.6)
BORE = 0.52
LANT = 1.62 - Wm
SOCKET_TOP = SPLIT + RING_H / M + 0.03
UPPER_ST = ([(SOCKET_TOP, CROWN_C[0], CROWN_C[1]), (69.67, CROWN_C[0], CROWN_C[1]),
             (71.17, 3.5 - Wm, 0), (75.6, 3.5 - Wm, 0)] + _sp[:4]
            + [(87.2, _r872, _r872 * K), (88.15, BORE, BORE * K), (93.5, BORE, BORE * K),
               (93.5, LANT, LANT * K), (95.2, LANT, LANT * K), (96.25, 0.05, 0.05 * K)])
RING_OUT = (3.72 - _W) + RING_T / M                     # m, ring outer half width
SOCKET = RING_OUT + RING_FIT / M


def cavity_of(stations):
    out = []
    for (z0, h0, c0), (z1, h1, c1) in zip(stations, stations[1:]):
        if z1 - z0 < 1e-6:
            continue
        f0 = bd.Pos(0, 0, z0 * M) * bd.make_face(bd.Polyline(*poly_pts(h0, c0), close=True))
        f1 = bd.Pos(0, 0, z1 * M) * bd.make_face(bd.Polyline(*poly_pts(h1, c1), close=True))
        if len(poly_pts(h0, c0)) != len(poly_pts(h1, c1)):        # square <-> octagon: give the square 8 points
            if c0 <= 1e-6:
                f0 = bd.Pos(0, 0, z0 * M) * bd.make_face(bd.Polyline(*poly_pts(h0, 1e-4), close=True))
            else:
                f1 = bd.Pos(0, 0, z1 * M) * bd.make_face(bd.Polyline(*poly_pts(h1, 1e-4), close=True))
        out.append(bd.loft([f0, f1], ruled=True))
    return out


def cav_half(z):
    """Flat half width (m) of the cavity at height z (min where two stations share a height)."""
    st = LOWER_ST if z < SPLIT else [(SPLIT, SOCKET, 0), (SOCKET_TOP, SOCKET, 0)] + UPPER_ST
    best = None
    for (z0, h0, _), (z1, h1, _) in zip(st, st[1:]):
        if z0 - 1e-9 <= z <= z1 + 1e-9:
            h = h0 if z1 - z0 < 1e-9 else h0 + (h1 - h0) * (z - z0) / (z1 - z0)
            best = h if best is None else min(best, h)
    return best if best is not None else 0.0


# ------------------------------------------------------------------ grey parts from v1, made printable
def thicken_inward(s, t=mm(0.8)):
    f = facing(s)
    bb = s.bounding_box()
    x0, x1, y0, y1 = bb.min.X, bb.max.X, bb.min.Y, bb.max.Y
    if f is None:
        return s
    ax, sg = f
    if ax == 'x':
        if x1 - x0 < t:
            x0, x1 = (x1 - t, x1) if sg > 0 else (x0, x0 + t)
    elif y1 - y0 < t:
        y0, y1 = (y1 - t, y1) if sg > 0 else (y0, y0 + t)
    return box(x0, x1, y0, y1, bb.min.Z, bb.max.Z)


def spire_grey():
    """v1 spire rebuilt: ruled facets (planar, for flat panels), core shrunk by the panel, ribs reaching the core,
    printable lantern cage and mast."""
    out = [ext(oct_reg(2.55), V.CROWN1 - 0.6, V.SPIRE0 + 0.4)]
    out.append(bd.loft([bd.Pos(0, 0, z * M) * oct_reg(r - Tm) for z, r in SPIRE_R], ruled=True))
    for k in range(8):
        a = 22.5 + 45 * k
        secs = []
        for z, rf in SPIRE_R:
            rc = rf / math.cos(math.radians(22.5)) + 0.02
            secs.append(bd.Pos(0, 0, z * M) * bd.Rot(0, 0, a) * bd.Pos((rc - 0.15) * M, 0) * bd.Rectangle(0.66 * M, 0.3 * M))
        out.append(bd.loft(secs, ruled=True))
    S1 = V.SPIRE1
    out.append(ext(oct_reg(2.4), S1, S1 + 0.35))
    out.append(ext(oct_reg(1.9), S1 + 0.35, 90.3))
    out.append(ext(oct_reg(2.3), S1 + 0.35, S1 + 1.35) - ext(oct_reg(2.1), S1 + 0.3, S1 + 1.4))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        rr = 2.3 / math.cos(math.radians(22.5)) - 0.12
        out.append(CYL(rr * math.cos(a), rr * math.sin(a), S1 + 0.35, 0.13, 1.6))
        out.append(bd.Pos(rr * math.cos(a) * M, rr * math.sin(a) * M, (S1 + 1.95) * M) * bd.Cone(0.16 * M, 0, 0.4 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    out.append(ext(oct_reg(1.6), 90.3, 90.6))
    out.append(ext(oct_reg(1.05), 90.6, 92.8))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        out.append(CYL(1.35 * math.cos(a), 1.35 * math.sin(a), 90.6, 0.12, 2.2))
    out.append(ext(oct_reg(1.75), 92.8, 93.3))
    out.append(ext(oct_reg(1.62), 93.3, 95.6) - rot8([B(0, 1.62, 93.7, 0.75, 0.4, 1.5)]))
    out.append(ext(oct_reg(1.9), 95.6, 96.2))
    out.append(ext(oct_reg(1.4), 96.2, 96.6))
    return out


def lighthouse_socket():
    """Cut from the grey top: the spigot seat (SEAT_D x SEAT_DEPTH) and the LED hole on into the lantern room."""
    zt = TOP_Z * M
    seat = bd.Pos(0, 0, zt - mm(SEAT_DEPTH)) * bd.Cylinder(mm(SEAT_D) / 2, mm(SEAT_DEPTH) + 0.2 * M,
                                                          align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    hole = bd.Pos(0, 0, 94.9 * M) * bd.Cylinder(mm(LED_HOLE) / 2, zt - 94.9 * M,
                                                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return fuse([seat, hole])


def lighthouse_cover():
    """Clear cover: v1's beacon cage, cap and mast as one piece, hollow for the LED dome; a spigot below the
    flange fits the seat and stops on the LED rim."""
    zt, zf = TOP_Z * M, (TOP_Z + 0.3) * M
    sp_len = mm(SEAT_DEPTH - LED_RIM_H - 0.1)
    out = [bd.Pos(0, 0, zt - sp_len) * bd.Cylinder(mm(SEAT_D / 2 - SEAT_FIT), sp_len + 1,
                                                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)),
           ext(oct_reg(1.15), TOP_Z, TOP_Z + 0.3),
           CYL(0, 0, TOP_Z + 0.3, 0.98, 99.5 - TOP_Z - 0.3),
           bd.Pos(0, 0, 99.5 * M) * bd.Cone(0.98 * M, 0.30 * M, 0.95 * M,
                                           align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))]
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ca, sa = math.cos(a), math.sin(a)
        p0, p1, p2 = (0.98 * ca, 0.98 * sa, TOP_Z + 0.25), (0.98 * ca, 0.98 * sa, 99.5), (0.28 * ca, 0.28 * sa, 100.45)
        out += [rod(p0, p1, 0.12), rod(p1, p2, 0.12)]
        out.append(bd.Pos(*(v * M for v in p1)) * bd.Sphere(0.12 * M))
    out.append(bd.Pos(0, 0, 99.5 * M) * bd.Torus(0.98 * M, 0.11 * M))
    out.append(bd.Pos(0, 0, 97.8 * M) * bd.Torus(0.98 * M, 0.11 * M))
    out.append(CYL(0, 0, 100.38, 0.36, 0.15))
    out.append(bd.Pos(0, 0, 100.52 * M) * bd.Cone(0.21 * M, 0.13 * M, (V.ROD_TOP - 100.52) * M,
                                               align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)))
    inner = bd.Pos(0, 0, zt - sp_len - 1) * bd.Cylinder(mm(COVER_IN) / 2, 99.3 * M - (zt - sp_len - 1),
                                                         align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return fuse(out) - inner


def _zr(s, z0, z1, tol=0.01):
    bb = s.bounding_box()
    return abs(bb.min.Z / M - z0) < tol and abs(bb.max.Z / M - z1) < tol


def _rez(s, z0, z1):
    """Axis-aligned box s with its z range replaced (metres)."""
    bb = s.bounding_box()
    return box(bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, z0 * M, z1 * M)


def base_parts():
    """v1 base without the 0.2 m slits at 16-17 m (too small to read in print)."""
    b_brick, b_conc, b_glass, b_iron = V.base_parts()
    STATS['base_slits_removed'] = sum(_zr(g, 16.0, 17.0) for g in b_glass)
    return b_brick, b_conc, [g for g in b_glass if not _zr(g, 16.0, 17.0)], b_iron


def shaft_parts():
    """v1 shaft simplified for print: no door balconies under the clocks (slab and iron rail), and each bay's
    small window + window above it (per floor) become one long window in one frame."""
    s_brick, s_conc, s_glass, s_gb, s_clock = V.shaft_parts()
    V.SHAFT_IRON.clear()                                            # the balcony rails
    conc = [c for c in s_conc if not _zr(c, 28.15, 28.35)]          # the balcony slabs
    STATS['balcony_slabs_removed'] = len(s_conc) - len(conc)
    glass, merged = list(s_glass), 0
    for zf in V.FLOORS:
        glass = [g for g in glass if not _zr(g, zf + 0.45, zf + 1.05)]
        glass = [_rez(g, zf + 0.45, zf + 2.4) if _zr(g, zf + 1.5, zf + 2.4) else g for g in glass]
        n = len(conc)
        conc = [c for c in conc if not _zr(c, zf + 0.33, zf + 1.17)]
        merged += n - len(conc)
        conc = [_rez(c, zf + 0.33, zf + 2.52) if _zr(c, zf + 1.38, zf + 2.52) else c for c in conc]
    STATS['shaft_window_pairs_merged'] = merged
    return s_brick, conc, glass, s_gb, s_clock


def base_plate(lower):
    """Rounded-corner square under the tower (top at z 0), centred on the axis and clear of the giants by
    BASE_MARGIN; a locating ring fits inside the open bottom; a cable groove runs under the E-corner notch."""
    bb = lower.bounding_box()
    ext_ = max(abs(bb.min.X), abs(bb.max.X), abs(bb.min.Y), abs(bb.max.Y)) * S
    half = mm(math.ceil(ext_ + BASE_MARGIN))
    plate = bd.Pos(0, 0, -mm(BASE_T)) * bd.extrude(bd.RectangleRounded(2 * half, 2 * half, mm(BASE_R)), mm(BASE_T))
    plate = bd.chamfer(plate.edges().group_by(bd.Axis.Z)[-1], mm(0.8))
    co = (6.2 - _W) * M - mm(BASE_FIT)
    ci = co - mm(BASE_LIP_T)
    ring = box(-co, co, -co, co, -1, mm(BASE_LIP)) - box(-ci, ci, -ci, ci, -10, mm(BASE_LIP) + 10)
    groove = bd.Pos(0, 0, -mm(GROOVE_D)) * bd.Rot(0, 0, -45) * bd.Pos(half * 1.5, 0) * \
        bd.Box(2 * half, mm(GROOVE_W), mm(GROOVE_D + BASE_LIP) + 1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return fuse([plate, ring]) - groove


def window_specs():
    """Every window as (facing, front, tangential range, z range) in model mm; plus the glass that turns grey."""
    b_brick, b_conc, b_glass, b_iron = base_parts()
    s_brick, s_conc, s_glass, s_gb, s_clock = shaft_parts()
    c_glazed, c_conc, c_glass = V.crown_parts()
    grey_glass, specs = [], []
    for g in b_glass + s_glass + s_gb + c_glass:
        bb = g.bounding_box()
        if 17.1 * M < bb.min.Z and bb.max.Z < 18.4 * M:          # chequered glazed tiles: grey
            grey_glass.append(g)
            continue
        f = facing(g)
        ax, sg = f
        if ax == 'x':
            front = bb.max.X if sg > 0 else -bb.min.X
            t0, t1 = bb.min.Y, bb.max.Y
        else:
            front = bb.max.Y if sg > 0 else -bb.min.Y
            t0, t1 = bb.min.X, bb.max.X
        specs.append([f, front, [t0, t1], [bb.min.Z, bb.max.Z]])
    for k in range(8):                                             # spire slits and lantern room windows
        for front, hw, z0, z1 in ((2.45 * M, 0.175 * M, 80.2 * M, 85.8 * M), (1.495 * M, 0.375 * M, 93.7 * M, 95.2 * M)):
            specs.append([('r', 45 * k), front, [-hw, hw], [z0, z1]])
    for sp in specs:                                               # widen what would not print
        for rng in (sp[2], sp[3]):
            if rng[1] - rng[0] < MINW:
                c = (rng[0] + rng[1]) / 2
                rng[0], rng[1] = c - MINW / 2, c + MINW / 2
    parts = dict(b_brick=b_brick, b_conc=b_conc, b_iron=b_iron, s_conc=s_conc, s_clock=s_clock,
                 c_glazed=c_glazed, c_conc=c_conc, grey_glass=grey_glass)
    return specs, parts


def oriented(f, u0, u1, t0, t1, z0, z1):
    """Box between outward distances u0..u1 on facing f, tangential t0..t1, heights z0..z1 (model mm)."""
    ax, sg = f
    if ax == 'r':                                                  # +Y frame rotated by sg degrees
        return bd.Rot(0, 0, sg) * box(t0, t1, u0, u1, z0, z1)
    if ax == 'x':
        return box(u0, u1, t0, t1, z0, z1) if sg > 0 else box(-u1, -u0, t0, t1, z0, z1)
    return box(t0, t1, u0, u1, z0, z1) if sg > 0 else box(t0, t1, -u1, -u0, z0, z1)


def window_geometry(spec):
    f, front, (t0, t1), (z0, z1) = spec
    zs = [z0 + (z1 - z0) * i / 12 for i in range(13)]
    inner = min(cav_half(z / M) for z in zs) * M - OV
    inner = min(inner, front - mm(1.5))
    plug = oriented(f, inner, front, t0, t1, z0, z1)
    hole = oriented(f, inner - 1.0, front + mm(3), t0 - FIT_W, t1 + FIT_W, z0 - FIT_W, z1 + FIT_W)
    front_box = oriented(f, front - 0.5, front + mm(3), t0, t1, z0, z1)
    return plug, hole, front_box


# ------------------------------------------------------------------ brick panels
ZONES = [('base', 6.2, 0.0, 0.0, 22.6), ('gallery', 5.8, 1.9, 22.6, 26.5),
         ('shaft', 4.11, 0.0, 27.1, 36.8), ('shaft', 3.90, 0.0, 36.8, 45.8), ('shaft', 3.72, 0.0, 45.8, 60.5)]


def facet_slabs():
    """(zone, compass, outward angle, slab) for every planar brick facet, mitred at the corners."""
    out = []
    for name, h, c, z0, z1 in ZONES:
        pts = poly_pts(h, c)
        shell = prism(pts, z0, z1) - prism(poly_pts(h - Tm, max(c - 0.8284 * Tm, 0)), z0 - 0.01, z1 + 0.01)
        for i in range(len(pts)):
            (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % len(pts)]
            wedge = prism([(0, 0), (3 * xa, 3 * ya), (3 * xb, 3 * yb)], z0 - 0.1, z1 + 0.1)
            ang = math.degrees(math.atan2(yb - ya, xb - xa)) - 90.0       # outward normal of a CCW edge
            out.append((name, compass_deg(ang), ang, shell & wedge))
    return out


def shadow_of(s):
    """Where a grey part sits on the brick: its box pushed inward through the panel layer (None if central)."""
    f = facing(s)
    bb = s.bounding_box()
    x0, x1, y0, y1 = bb.min.X, bb.max.X, bb.min.Y, bb.max.Y
    d = T + BACK
    if f is not None:
        ax, sg = f
        if ax == 'x':
            x0, x1 = (x0 - d, x1) if sg > 0 else (x0, x1 + d)
        else:
            y0, y1 = (y0 - d, y1) if sg > 0 else (y0, y1 + d)
    return (x0, x1, y0, y1, bb.min.Z, bb.max.Z)


def back_ext(s):
    """v1 hangs some thin reliefs a few cm in front of the wall (window frames of one shaft stage over the
    next, crown frames, chevrons, medallions): give each thin relief a back block into the wall."""
    f = facing(s)
    if f is None:
        return None
    bb = s.bounding_box()
    ax, sg = f
    depth = bb.size.X if ax == 'x' else bb.size.Y
    if depth > 0.3 * M:
        return None
    k = 1.0 if s.volume > 0.9 * bb.size.X * bb.size.Y * bb.size.Z else 0.6
    t0, t1 = (bb.min.Y, bb.max.Y) if ax == 'x' else (bb.min.X, bb.max.X)
    tc, th = (t0 + t1) / 2, (t1 - t0) * k / 2
    zc, zh = bb.center().Z, bb.size.Z * k / 2
    inner = (bb.min.X if sg > 0 else -bb.max.X) if ax == 'x' else (bb.min.Y if sg > 0 else -bb.max.Y)
    return oriented(f, inner - BACK, inner + 0.01 * M, tc - th, tc + th, zc - zh, zc + zh)


def clock_shadows():
    h = V.SHAFT[0][2] - 0.22
    out = []
    for k in range(4):
        out.append(bd.Rot(0, 0, 90 * k) * bd.Pos(0, (h + 0.1) * M - (T + 0.3 * M) / 2, 33.2 * M)
                   * bd.Rot(90, 0, 0) * bd.Cylinder(2.13 * M, T + 0.3 * M))
    return out


def spire_panel_3d():
    """Brick panel of the +Y spire facet (3D, as glued) and its unfolded flat twin (outer face on z = 0)."""
    outer = bd.loft([bd.Pos(0, 0, z * M) * oct_reg(r) for z, r in SPIRE_R], ruled=True)
    inner = bd.loft([bd.Pos(0, 0, z * M) * oct_reg(r - Tm) for z, r in SPIRE_R], ruled=True)
    tn = math.tan(math.radians(22.5))
    wedge = prism([(0, 0), (-10 * tn * M, 10 * M), (10 * tn * M, 10 * M)], 76.0, 90.0)
    ribs = []
    for a in (67.5, 112.5):
        secs = []
        for z, rf in SPIRE_R:
            rc = rf / math.cos(math.radians(22.5)) + 0.02
            secs.append(bd.Pos(0, 0, z * M) * bd.Rot(0, 0, a) * bd.Pos((rc - 0.15) * M, 0)
                        * bd.Rectangle(0.66 * M + 2 * FIT, 0.3 * M + 2 * FIT))
        ribs.append(bd.loft(secs, ruled=True))
    slit = box(-0.175 * M - FIT, 0.175 * M + FIT, 1.0 * M, 3.5 * M, 80.2 * M - FIT, 85.8 * M + FIT)
    p3 = ((outer - inner) & wedge & box(-5 * M, 5 * M, -5 * M, 5 * M, (V.SPIRE0 + 0.4) * M + FIT, V.SPIRE1 * M - FIT)) - ribs - slit
    flat, s = [], 0.0
    for (z0, r0), (z1, r1) in zip(SPIRE_R, SPIRE_R[1:]):
        piece = p3 & box(-5 * M, 5 * M, 0, 5 * M, z0 * M, z1 * M)
        th = math.degrees(math.atan2((r1 - r0) * M, (z1 - z0) * M))
        flat.append(bd.Pos(0, 0, s) * bd.Rot(th, 0, 0) * bd.Pos(0, -r0 * M, -z0 * M) * piece)
        s += math.hypot((r1 - r0) * M, (z1 - z0) * M)
    flat = fuse(flat)
    flat = bd.Rot(-90, 0, 0) * flat                                  # outer face down
    bb = flat.bounding_box()
    return p3, bd.Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * flat


def flat_pose(p, ang):
    """A planar panel with outward normal angle ang: turn it face down (outer face at z = 0)."""
    q = bd.Rot(0, 0, 90 - ang) * p                                  # normal -> +Y
    q = bd.Rot(-90, 0, 0) * q                                       # +Y outer face -> lowest z
    bb = q.bounding_box()
    return bd.Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * q


def window_pose(w, f):
    ax, sg = f
    rz = {('x', 1): 90, ('x', -1): -90, ('y', 1): 0, ('y', -1): 180}.get(f, -sg if ax == 'r' else 0)
    q = bd.Rot(90, 0, 0) * (bd.Rot(0, 0, rz) * w)                   # outward -> +Z, front face up
    bb = q.bounding_box()
    return bd.Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * q


# ------------------------------------------------------------------ build
def build():
    specs, P = window_specs()
    # grey parts on the brick zones get shadows; everything grey is collected in `grey`
    face_parts = []
    for s in P['b_conc'] + P['s_conc'] + P['grey_glass']:
        face_parts += solids_of(s)
    iron = [thicken_inward(s) for s in V.SHAFT_IRON]
    rail = ext(octo_face(6.15, 1.95) - octo_face(6.15 - mm(0.8) / M, 1.95 - 0.8284 * mm(0.8) / M), V.TERRACE + 0.55, V.TERRACE + 1.6)
    face_parts += iron
    shadows = [shadow_of(s) for s in face_parts]

    # windows. Grey in front of a glass pane: a band across the whole pane (the base plinth before the portal
    # lights) trims the window; a pane buried in the glazed crown body (v1's corner windows) is dropped; other
    # bars (the great window's mullions) become part of the window piece.
    all_grey_src = []
    for key in ('b_conc', 's_conc', 'c_conc', 'c_glazed', 's_clock'):
        for x in P[key]:
            all_grey_src += solids_of(x)
    glazed = [x for g in P['c_glazed'] for x in solids_of(g)]
    win, holes = [], []
    for sp in specs:
        f, front, (t0, t1), (z0, z1) = sp
        if f[0] != 'r':
            tc, zc = (t0 + t1) / 2, (z0 + z1) / 2
            u = front + 0.03 * M
            pt = {('x', 1): (u, tc), ('x', -1): (-u, tc), ('y', 1): (tc, u), ('y', -1): (tc, -u)}[f]
            if any(g.is_inside(bd.Vector(pt[0], pt[1], zc)) for g in glazed):
                STATS['buried_windows_dropped'] = STATS.get('buried_windows_dropped', 0) + 1
                continue
        for _ in range(3):
            plug, hole, fb = window_geometry(sp)
            fbb = fb.bounding_box()
            extra = [x & fb for x in all_grey_src if bb_hit(fbb, x.bounding_box(), 0)]
            extra = [e for x in extra for e in solids_of(x) if e.volume > mm(0.3) ** 3]
            band = None
            for e in extra:
                eb = e.bounding_box()
                tw = (eb.size.Y if sp[0][0] == 'x' else eb.size.X)
                if tw > 0.95 * (sp[2][1] - sp[2][0]) and sp[0][0] != 'r':
                    band = eb
            if band is None:
                break
            if band.min.Z <= sp[3][0] + 1:
                sp[3][0] = band.max.Z
            else:
                sp[3][1] = band.min.Z
            STATS['windows_trimmed'] = STATS.get('windows_trimmed', 0) + 1
        if extra:
            plug = fuse([plug] + extra)
            STATS['windows_with_bars'] = STATS.get('windows_with_bars', 0) + 1
        win.append((sp, plug))
        holes.append(hole)

    # brick panels
    slabs = facet_slabs()
    clk = clock_shadows()
    panels, grey_fill = [], []
    for zone, comp, ang, slab in slabs:
        sbb = slab.bounding_box()
        cut_fit, cut = [], []
        for x0, x1, y0, y1, z0, z1 in shadows:
            if bb_hit(sbb, _bb(x0, x1, y0, y1, z0, z1)):
                cut_fit.append(box(x0 - FIT, x1 + FIT, y0 - FIT, y1 + FIT, z0 - FIT, z1 + FIT))
                cut.append(box(x0, x1, y0, y1, z0, z1))
        if zone == 'shaft' and sbb.min.Z < 35.5 * M < sbb.max.Z:
            cut_fit += _grow_clock(clk)
            cut += clk
        cut_fit += [h for h in holes if bb_hit(sbb, h.bounding_box())]
        raw = slab - fuse(cut_fit) if cut_fit else slab
        if cut:
            fill = slab & fuse(cut)
            grey_fill += solids_of(fill)
        n = 0
        for p in solids_of(raw):
            bb = p.bounding_box()
            area = p.volume / T
            span = max(bb.size.X, bb.size.Y, bb.size.Z)
            if area < mm(1) ** 2 * 4 or area / span < mm(1.0):
                grey_fill.append(p)
                STATS['panels_to_grey'] = STATS.get('panels_to_grey', 0) + 1
                continue
            n += 1
            panels.append((f'{zone} {comp}', p, flat_pose(p, ang)))
    sp3, sflat = spire_panel_3d()
    for k in range(8):
        comp = compass_deg(90 + 45 * k)
        panels.append((f'spire {comp}', bd.Rot(0, 0, 45 * k) * sp3, sflat))

    # grey body
    cores = [prism(poly_pts(h - Tm, max(c - 0.8284 * Tm, 0)), 26.9 if abs(z0 - 27.1) < 1e-6 else z0, z1)
             for _, h, c, z0, z1 in ZONES]        # v1 leaves 27.05-27.1 m open between terrace and shaft
    grey = []
    for key in ('b_conc', 's_conc', 's_clock', 'c_glazed', 'c_conc', 'grey_glass'):
        for s in P[key]:
            grey += solids_of(s)
    backs = [b for b in (back_ext(x) for x in grey) if b is not None]
    STATS['relief_backs'] = len(backs)
    grey += iron + [rail] + cores + grey_fill + spire_grey() + clk + backs
    for g in V.giants():
        for x in solids_of(g):
            bb = x.bounding_box()
            if bb.min.Z > 5.7 * M:                   # v1's heads only touch the figure: sink them 0.1 m
                x = bd.Pos(0, 0, -0.1 * M) * x
            grey.append(x)
    body = fuse(grey)
    cav = fuse(cavity_of(LOWER_ST) + cavity_of(UPPER_ST))
    notch = bd.Pos(6.0 * M, -6.0 * M, -0.1 * M) * bd.Rot(0, 0, -45) * bd.Box(4.0 * M, mm(8.0), mm(5.0) + 0.1 * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    body = body - cav - fuse(holes) - notch - lighthouse_socket()
    big = 20 * M
    lower = body & box(-big, big, -big, big, -big, SPLIT * M)
    upper = body & box(-big, big, -big, big, SPLIT * M, 200 * M)
    ri = (3.72 - _W) * M
    ring = box(-RING_OUT * M, RING_OUT * M, -RING_OUT * M, RING_OUT * M, SPLIT * M - 1, SPLIT * M + RING_H) \
        - box(-ri, ri, -ri, ri, SPLIT * M - 10, SPLIT * M + RING_H + 10)
    lower = fuse([lower, ring])
    so = SOCKET * M
    upper = upper - box(-so, so, -so, so, SPLIT * M - 10, SOCKET_TOP * M)
    STATS.update(windows=len(win), panels=len(panels), lower_solids=len(solids_of(lower)),
                 upper_solids=len(solids_of(upper)))
    return dict(lower=lower, upper=upper, panels=panels, windows=win, cover=lighthouse_cover(), base=base_plate(lower))


def _bb(x0, x1, y0, y1, z0, z1):
    class _B:
        pass
    b = _B()
    b.min, b.max = bd.Vector(x0, y0, z0), bd.Vector(x1, y1, z1)
    return b


def _grow_clock(clk):
    h = V.SHAFT[0][2] - 0.22
    out = []
    for k in range(4):
        out.append(bd.Rot(0, 0, 90 * k) * bd.Pos(0, (h + 0.1) * M - (T + 0.3 * M) / 2, 33.2 * M)
                   * bd.Rot(90, 0, 0) * bd.Cylinder(2.13 * M + FIT, T + 0.3 * M + 2 * FIT))
    return out


def window_group(sp, plug):
    f = sp[0]
    z = plug.bounding_box().center().Z / M
    zone = 'base' if z < 26.6 else 'shaft' if z < SPLIT else 'crown' if z < 77 else 'spire'
    comp = compass_deg(90 + f[1]) if f[0] == 'r' else COMPASS[f]
    return f'window {zone} {comp}'


@memo
def lamp_parts():
    """The whole lamp, built once per run and shared by every lamp model (the portal builds them in one run).
    Shapes only, keyed 'kind|index|name' so the names travel with them."""
    L = build()
    parts = {'lower': L['lower'], 'upper': L['upper'], 'cover': L['cover'], 'base': L['base']}
    for i, (name, p3, flat) in enumerate(L['panels']):
        parts[f'panel|{i:03d}|{name}'] = p3
        parts[f'panelflat|{i:03d}|{name}'] = flat
    for i, (sp, plug) in enumerate(L['windows']):
        g = window_group(sp, plug)
        parts[f'window|{i:03d}|{g}'] = plug
        parts[f'windowflat|{i:03d}|{g}'] = window_pose(plug, sp[0])
    return parts


def lamp():
    """{'lower', 'upper', 'panels': [(name, 3D, flat)], 'windows': [(group, plug, posed)]} in model mm."""
    P = lamp_parts()
    out = {'lower': P['lower'], 'upper': P['upper'], 'cover': P['cover'], 'base': P['base'], 'panels': [], 'windows': []}
    for key in sorted(P):
        if '|' not in key:
            continue
        kind, idx, name = key.split('|')
        if kind == 'panel':
            out['panels'].append((name, P[key], P[f'panelflat|{idx}|{name}']))
        elif kind == 'window':
            out['windows'].append((name, P[key], P[f'windowflat|{idx}|{name}']))
    return out


# ------------------------------------------------------------------ printed scale, plates
def scaled(s):
    c0 = s.bounding_box().center()
    r = bd.scale(s, S)
    c1 = r.bounding_box().center()
    return bd.Pos(c0.X * S - c1.X, c0.Y * S - c1.Y, c0.Z * S - c1.Z) * r


def on_bed(s):
    bb = s.bounding_box()
    return bd.Pos(-bb.min.X, -bb.min.Y, -bb.min.Z) * s


def shelf(items, width):
    """items: (name, shape at origin) -> placed list and (w, h) of the block; rows of `width` mm."""
    items = sorted(items, key=lambda it: -it[1].bounding_box().size.Y)
    x = y = row_h = 0.0
    placed, wmax = [], 0.0
    for name, s in items:
        bb = s.bounding_box()
        if x > 0 and x + bb.size.X > width:
            x, y, row_h = 0.0, y + row_h + GAP, 0.0
        placed.append((name, bd.Pos(x, y, 0) * s))
        x += bb.size.X + GAP
        wmax = max(wmax, x - GAP)
        row_h = max(row_h, bb.size.Y)
    return placed, (wmax, y + row_h)


def pack_plates(groups, title):
    """groups: (name, [shapes at origin]) -> plates [(title i, [(name, [shapes])])] on BED; tries several
    block widths and keeps the layout with the fewest plates."""
    best = None
    for bw in (60.0, 75.0, 90.0, 110.0, 140.0, 236.0):
        r = _pack(groups, title, bw)
        if best is None or len(r) < len(best):
            best = r
    return best


def _skyline(sizes, width):
    """Bottom-left skyline packing of rectangles (w, h) into a strip `width` wide -> positions, or None if any is too wide."""
    sky = [(0.0, width, 0.0)]                     # segments (x0, x1, y)
    pos = [None] * len(sizes)
    for i in sorted(range(len(sizes)), key=lambda k: (-sizes[k][1], -sizes[k][0])):
        w, h = sizes[i]
        if w > width:
            return None
        best = None
        for x0, _, _ in sky:
            if x0 + w > width + 1e-6:
                continue
            y = max(sy for sx0, sx1, sy in sky if sx1 > x0 + 1e-6 and sx0 < x0 + w - 1e-6)
            if best is None or (y, x0) < best:
                best = (y, x0)
        y, x = best
        pos[i] = (x, y)
        new, top = [], y + h
        for sx0, sx1, sy in sky:
            if sx1 <= x + 1e-6 or sx0 >= x + w - 1e-6:
                new.append((sx0, sx1, sy))
                continue
            if sx0 < x:
                new.append((sx0, x, sy))
            if sx1 > x + w:
                new.append((x + w, sx1, sy))
        new.append((x, x + w, top))
        sky = sorted(new)
    return pos


def _pack(groups, title, bw):
    blocks = []
    for name, shapes in groups:
        placed, (w, h) = shelf([(name, s) for s in shapes], bw)
        blocks.append((name, [p for _, p in placed], w, h))
    usable = BED - 2 * MARGIN
    plates, rest = [], blocks
    while rest:
        sizes = [(w + GAP + 1, h + GAP + 1) for _, _, w, h in rest]
        pos = _skyline(sizes, usable + GAP + 1)
        if pos is None:
            return [None] * 99
        cur, later = [], []
        for (name, shapes, w, h), (x, y) in zip(rest, pos):
            if y + h > usable + 1e-6:
                later.append((name, shapes, w, h))
            else:
                cur.append((name, [bd.Pos(MARGIN + x, MARGIN + y, 0) * s for s in shapes]))
        if not cur:
            return [None] * 99
        plates.append(cur)
        rest = later
    return [(f'{title} {i + 1}', objs) for i, objs in enumerate(plates)]


_PLATES = None


def lamp_plates():
    global _PLATES
    if _PLATES is None:
        _PLATES = _lamp_plates()
    return _PLATES


def _lamp_plates():
    L = lamp()
    lo, up, ba = on_bed(scaled(L['lower'])), on_bed(scaled(L['upper'])), on_bed(scaled(L['base']))
    ub, bb = up.bounding_box(), ba.bounding_box()
    # corners, > 100 mm apart: tree supports of neighbouring tall pieces collided in earlier kits; the flat base
    # plate in a third corner
    grey = [('lamp lower 0-61.9 m', [bd.Pos(MARGIN, MARGIN, 0) * lo]),
            ('lamp upper 61.9-96.6 m', [bd.Pos(BED - MARGIN - ub.size.X, BED - MARGIN - ub.size.Y, 0) * up]),
            ('lamp base plate', [bd.Pos(MARGIN, BED - MARGIN - bb.size.Y, 0) * ba])]
    pg = {}
    for name, _, flat in L['panels']:
        pg.setdefault(name, []).append(on_bed(scaled(flat)))
    wg = {}
    for g, _, posed in L['windows']:
        wg.setdefault(g, []).append(on_bed(scaled(posed)))
    plates = [('grey structure', GREY, grey)]
    plates += [(t, BRICKC, o) for t, o in pack_plates(sorted(pg.items()), 'brick panels')]
    plates += [(t, GLOW, o) for t, o in pack_plates(sorted(wg.items()), 'windows')]
    plates.append(('lighthouse cover', CLEAR, [('lighthouse cover', [centred(scaled(L['cover']))])]))
    for title, _, objs in plates:                 # every plate fits the 25 x 25 cm bed (and its height)
        for name, ss in objs:
            for x in ss:
                b = x.bounding_box()
                assert b.min.X >= -1e-6 and b.min.Y >= -1e-6 and b.max.X <= BED + 1e-6 and b.max.Y <= BED + 1e-6 \
                    and b.max.Z <= BED + 1e-6, f'{title} / {name} leaves the {BED:.0f} mm bed: {b}'
    return plates


def centred(s):
    """On the bed, centred on a BED x BED plate."""
    s = on_bed(s)
    b = s.bounding_box()
    return bd.Pos((BED - b.size.X) / 2, (BED - b.size.Y) / 2, 0) * s


def _group(shapes, label, color):
    sol = []
    for s in shapes:
        sol += solids_of(s)
    g = bd.Compound(sol)
    g.label, g.color = label, color
    return g


@model
def beffroi_lamp_assembled():
    L = lamp()
    return bd.Compound(children=[
        _group([scaled(L['lower'])], 'grey_lower', GREY),
        _group([scaled(L['upper'])], 'grey_upper', GREY),
        _group([scaled(p) for _, p, _ in L['panels']], 'brick_panels', BRICKC),
        _group([scaled(w) for _, w, _ in L['windows']], 'windows', GLOW),
        _group([scaled(L['cover'])], 'lighthouse_cover', CLEAR),
        _group([scaled(L['base'])], 'base_plate', GREY),
    ], label='beffroi_lamp')


def _plate_part(prefix):
    for title, colour, objs in lamp_plates():
        if title.startswith(prefix):
            return _group([s for _, ss in objs for s in ss], title, colour)
    return None


@model
def beffroi_lamp_lower():
    """Printable: grey lower piece standing on the bed (P2S 256 mm plate), 239.5 mm tall."""
    L = lamp()
    return _group([centred(scaled(L['lower']))], 'lamp lower 0-61.9 m', GREY)


@model
def beffroi_lamp_upper():
    """Printable: grey upper piece standing on its cut face, 130.9 mm tall."""
    L = lamp()
    return _group([centred(scaled(L['upper']))], 'lamp upper 61.9-96.6 m', GREY)


@model
def beffroi_lamp_base():
    """Printable: grey base plate, flat on the bed."""
    L = lamp()
    return _group([centred(scaled(L['base']))], 'lamp base plate', GREY)


@model
def beffroi_lamp_panels():
    """Printable: every brick panel face down on one plate, grouped per facade."""
    return _plate_part('brick panels')


@model
def beffroi_lamp_windows():
    """Printable: every window plug standing on its inner end (front face up), grouped per facade."""
    return _plate_part('windows')


@model
def beffroi_lamp_cover():
    """Printable: the clear lighthouse cover standing on its spigot, 27.5 mm tall."""
    L = lamp()
    return _group([centred(scaled(L['cover']))], 'lighthouse cover', CLEAR)


@model
def beffroi_lamp_plates():
    kids = []
    stride = BED * 1.2
    for i, (title, colour, objs) in enumerate(lamp_plates()):
        ox = i * stride
        kids.append(_group([bd.Pos(ox, 0, -0.6) * bd.Box(BED, BED, 0.6, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.MIN))],
                           f'bed {i + 1}', '#d8d8d8'))
        kids.append(_group([bd.Pos(ox, 0, 0) * s for _, ss in objs for s in ss], title, colour))
    return bd.Compound(children=kids, label='beffroi_lamp_plates')


@model
def beffroi_lamp_section():
    """The assembled lamp cut through its axis (the half at +Y): walls, cavity, bore, joint."""
    L = lamp()
    half = box(-30, 30, 0, 30, -1, 400)
    return bd.Compound(children=[
        _group([scaled(L['lower']) & half], 'grey_lower', GREY),
        _group([scaled(L['upper']) & half], 'grey_upper', GREY),
        _group([x for _, p, _ in L['panels'] for x in solids_of(scaled(p) & half)], 'brick_panels', BRICKC),
        _group([x for _, w, _ in L['windows'] for x in solids_of(scaled(w) & half)], 'windows', GLOW),
        _group(solids_of(scaled(L['cover']) & half), 'lighthouse_cover', CLEAR),
        _group(solids_of(scaled(L['base']) & half), 'base_plate', GREY),
    ], label='beffroi_lamp_section')


if __name__ == '__main__':
    beffroi_lamp_assembled()
    beffroi_lamp_section()
    beffroi_lamp_plates()
    beffroi_lamp_lower()
    beffroi_lamp_upper()
    beffroi_lamp_panels()
    beffroi_lamp_windows()
    beffroi_lamp_cover()
    beffroi_lamp_base()
