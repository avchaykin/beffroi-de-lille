"""Beffroi de Lille v2: CROWN (63.2 - 77.7 m): glazed-brick zone, corner turrets
(the 61.0-63.2 corbel frieze, cornice, pier consoles and corner console belong to v2_shaft.py)
with curved balconies, window rows, ball friezes, diamond-point parapets, open loggia, crest.

Survey and sources: research/v2/crown.md (item numbers in comments refer to its inventory).
Plan: square with 45 deg chamfers (chamfer face at diag 5.45 = x + y = 7.71 m), big piers at
h = +-2.70 (front d 4.95), intermediate fins at h = +-0.88, 3 bays per face; corner turrets are
quarter-round balconies centred at (+-2.85, +-2.85).
Face frame: details are built for the +Y face (h = x, d = y) and copied with rot4; corner details
are built in a diagonal frame (lateral = x, diag = y) and turned by -45 deg onto the (+,+) corner.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_crown.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, C, MIN, CONCRETE, GLAZED, GLASS, IRON, CLOCK, B, CYL, octo_face, ext, rot4, groups,
)

SQ2 = math.sqrt(2.0)
DIAG = 5.45                  # chamfer face distance along the diagonal (63.2-67.4)
UDIAG = 5.60                 # upper chamfer wall 72.4-77.4 (mesh 5.55-5.75)
TC = 2.85                    # turret (corner) centre offset
PIER_H, PIER_W, PIER_D = 2.70, 0.75, 4.95
PI_IN = 2.325                # inner edge of the big pier main strip (face bays end here)
FIN_H, FIN_W = 0.88, 0.42
BAYS = [(-0.67, 0.67), (1.09, PI_IN), (-PI_IN, -1.09)]


# ---------------------------------------------------------------- local helpers
def oc(d, diag):
    """Square half width d with its 45 deg chamfer face at distance diag along the diagonal."""
    return octo_face(d, 2 * d - diag * SQ2)


def fb(h0, h1, d0, d1, z0, z1):
    """Box in the face frame: h (along face) h0..h1, depth d0..d1, height z0..z1 (metres)."""
    return B((h0 + h1) / 2, (d0 + d1) / 2, z0, h1 - h0, d1 - d0, z1 - z0)


def both(h0, h1, d0, d1, z0, z1):
    """fb mirrored about h = 0."""
    return [fb(h0, h1, d0, d1, z0, z1), fb(-h1, -h0, d0, d1, z0, z1)]


def to_diag(shapes):
    """Diagonal frame -> (+,+) corner (+Y turned onto the 45 deg direction)."""
    return [bd.Rot(0, 0, -45) * s for s in shapes]


def beam(p0, p1, w, t):
    """Rectangular beam between two points (metres), w along x, t across."""
    p0, p1 = bd.Vector(*p0) * M, bd.Vector(*p1) * M
    d = p1 - p0
    pl = bd.Plane(origin=(p0 + p1) * 0.5, x_dir=(1, 0, 0), z_dir=d.normalized())
    return bd.Location(pl) * bd.Box(w * M, t * M, d.length)


def sector(r0, r1, a0, a1, z0, z1, cx=TC, cy=TC):
    """Annular sector about (cx, cy), radii r0..r1, angles a0..a1 (deg), height z0..z1."""
    am = (a0 + a1) / 2

    def p(r, a):
        a = math.radians(a)
        return bd.Vector((cx + r * math.cos(a)) * M, (cy + r * math.sin(a)) * M, 0)

    edges = [bd.Line(p(r0, a0) if r0 > 0 else p(0, 0), p(r1, a0)),
             bd.ThreePointArc(p(r1, a0), p(r1, am), p(r1, a1))]
    if r0 > 0:
        edges += [bd.Line(p(r1, a1), p(r0, a1)), bd.ThreePointArc(p(r0, a1), p(r0, am), p(r0, a0))]
    else:
        edges += [bd.Line(p(r1, a1), p(0, 0))]
    return ext(bd.Face(bd.Wire(edges)), z0, z1)


def clip(s, lim=4.97):
    """Keep a turret element inside the big-pier fronts (no slab runs across the faces)."""
    return s & B(0, 0, 0, 2 * lim, 2 * lim, 200)


def pyramid(w=0.40, hgt=0.42, rise=0.08):
    """Diamond point (pyramidal lozenge), base in the XZ plane at y=0, apex towards +Y."""
    def rh(s, z):
        return bd.Pos(0, 0, z) * bd.make_face(bd.Polyline(
            (w * M * s / 2, 0), (0, hgt * M * s / 2), (-w * M * s / 2, 0), (0, -hgt * M * s / 2), close=True))
    p = bd.loft([rh(1.0, 0), rh(0.06, rise * M)])
    return bd.Rot(-90, 0, 0) * p          # +Z -> +Y, local y -> -z


def window_frame(w, z0, z1, d, transoms=(), mullions=(), bar=0.05, t=0.04):
    """White frame bars of a flat window in the face frame (glass at d, bars d..d+t)."""
    out = [fb(-w / 2, -w / 2 + bar, d, d + t, z0, z1), fb(w / 2 - bar, w / 2, d, d + t, z0, z1),
           fb(-w / 2, w / 2, d, d + t, z0, z0 + bar), fb(-w / 2, w / 2, d, d + t, z1 - bar, z1)]
    out += [fb(-w / 2, w / 2, d, d + t, zt - bar / 2, zt + bar / 2) for zt in transoms]
    out += [fb(xm - bar / 2, xm + bar / 2, d, d + t, z0, z1) for xm in mullions]
    return out


def shift(shapes, dx):
    return [bd.Pos(dx * M, 0, 0) * s for s in shapes]


# loggia roof: top falls from 76.40 at the face beam (d 4.2) to 76.00 at the core (d 2.75) (mesh)
def roof_top(d):
    return 76.40 - 0.40 * (4.2 - d) / 1.45


def sbeam(h0, h1, d0, d1, depth, top=roof_top):
    """Face-frame beam h0..h1 x d0..d1 whose top follows the (linear) sloped roof, depth below it."""
    pts = [(d0 * M, (top(d0) - depth) * M), (d1 * M, (top(d1) - depth) * M),
           (d1 * M, top(d1) * M), (d0 * M, top(d0) * M)]
    f = bd.Plane.YZ * bd.make_face(bd.Polyline(*pts, close=True))
    return bd.Pos(h0 * M, 0, 0) * bd.extrude(f, (h1 - h0) * M)


def sloped_roof():
    """Inverted hip roof slab 0.2 thick (valleys on the diagonals) inside the chamfered square."""
    q = sbeam(-6.0, 6.0, 1.5, 5.2, 0.2)
    wedge = ext(bd.make_face(bd.Polyline((0, 0), (8 * M, 8 * M), (-8 * M, 8 * M), close=True)), 74.0, 78.0)
    quarter = q & wedge
    pieces = rot4([quarter])
    roof = pieces[0].fuse(*pieces[1:])
    return roof & ext(oc(4.40, 5.32), 74.0, 78.0)


def face_panel(w, s=0.07, d_back=4.55, d_edge=4.68):
    """23: diamond-point parapet panel of a face bay (width w, centred on h = 0): circular segment in
    plan (bulging by s), arched top in elevation, 13-point lattice (3/2/3/2/1 tiers, half points at
    the fins) placed on the arc."""
    R = (w * w / 4 + s * s) / (2 * s)
    dfront = d_edge + s
    cd = dfront - R
    hw = w / 2
    plan = bd.make_face(bd.Wire([
        bd.Line((-hw * M, d_back * M), (hw * M, d_back * M)),
        bd.Line((hw * M, d_back * M), (hw * M, d_edge * M)),
        bd.ThreePointArc((hw * M, d_edge * M), (0, dfront * M), (-hw * M, d_edge * M)),
        bd.Line((-hw * M, d_edge * M), (-hw * M, d_back * M))]))
    slab = ext(plan, 72.45, 73.67)
    prof = bd.Polyline((-hw * M, 72.45 * M), (hw * M, 72.45 * M), (hw * M, 73.5 * M))
    arc = bd.ThreePointArc((hw * M, 73.5 * M), (0, 73.67 * M), (-hw * M, 73.5 * M))
    back = bd.Line((-hw * M, 73.5 * M), (-hw * M, 72.45 * M))
    pf = bd.Face(bd.Wire(prof.edges() + [arc, back]))
    prism = bd.Pos(0, 5.2 * M, 0) * bd.extrude(bd.Plane.XZ * pf, 0.8 * M)    # y 4.4..5.2
    pyr = pyramid(0.41, 0.46, 0.08)
    pts = []
    for j, z in enumerate((72.66, 72.89, 73.12, 73.35, 73.58)):
        if j == 4:
            xs = (0.0,)
        elif j % 2 == 0:
            xs = (-0.41, 0.0, 0.41)
        else:
            xs = (-0.615, -0.205, 0.205, 0.615)
        pts += [(x, z) for x in xs]
    lat = []
    for x, z in pts:
        th = x / R
        lat.append(bd.Pos(R * math.sin(th) * M, (cd + R * math.cos(th)) * M, z * M)
                   * bd.Rot(0, 0, -math.degrees(th)) * pyr)
    lattice = bd.Compound(children=lat) & prism
    return [slab & prism, lattice]


ARCH_Z, ARCH_R = 74.88, 0.675      # turret arch springing and radius (apex 75.555, mesh)


def bay_net(b0, b1, d=4.45, z0=73.5, z1=75.8, pitch=0.30, t=0.015):
    """Pigeon netting of a face bay as a sparse see-through grid of thin bars."""
    nx = max(1, int(round((b1 - b0) / pitch)))
    out = [fb(b0 + (i + 0.5) * (b1 - b0) / nx - t / 2, b0 + (i + 0.5) * (b1 - b0) / nx + t / 2,
              d, d + t, z0, z1) for i in range(nx)]
    nz = int(round((z1 - z0) / pitch))
    out += [fb(b0, b1, d, d + t, z0 + (k + 0.5) * (z1 - z0) / nz - t / 2,
               z0 + (k + 0.5) * (z1 - z0) / nz + t / 2) for k in range(nz)]
    return out


def arch_net(d, z0=73.58, pitch=0.30, t=0.015):
    """Netting in the turret arch (diagonal frame): grid clipped to the round-headed opening."""
    r = ARCH_R
    out = []
    for x in (-0.45, -0.15, 0.15, 0.45):
        out.append(fb(x - t / 2, x + t / 2, d, d + t, z0, ARCH_Z + math.sqrt(r * r - x * x)))
    z = z0 + 0.15
    while z < ARCH_Z + r - 0.05:
        hw = r if z <= ARCH_Z else math.sqrt(r * r - (z - ARCH_Z) ** 2)
        out.append(fb(-hw, hw, d, d + t, z - t / 2, z + t / 2))
        z += pitch
    return out


# ================================================================= CROWN
def crown_parts():
    glazed, conc, glass, frames, iron = [], [], [], [], []
    fc, fg, fw, fi = [], [], [], []      # face-frame concrete / glass / frames / iron (copied x4)
    dc, dg, dw, di = [], [], [], []      # diagonal-frame concrete / glass / frames / iron
    tcn, tg, tw = [], [], []             # (+,+) corner concrete / glass / frames in plan

    # 1-3 (flutes, cornice, pier scroll consoles) and the lower pendant console: built by v2_shaft.py
    # 4: pendant cross on each chamfer, upper part (photos Lille_3/4: stem continuing the window line,
    # arms ~0.85 m below the glazed brick; mesh allows ~0.05-0.1 relief). Its tail below 63.2 = shaft.
    dc.append(fb(-0.35, 0.35, DIAG - 0.1, DIAG + 0.04, 63.2, 64.55))       # stem
    dc.append(fb(-0.95, 0.95, DIAG - 0.1, DIAG + 0.04, 63.2, 63.4))        # arms (upper part of the bar,
    #                                                                        photo Lille_3: bar 62.8-63.4)

    # ------------------------------------------------ 5-6: base band, octagonal plan
    conc.append(ext(oc(4.49, 5.46), 63.2, 63.6))                            # lower fascia (mesh 4.47-4.51)
    conc.append(ext(oc(4.48, 5.45), 63.6, 64.5))                            # plain band

    # ------------------------------------------------ 7-8: big piers (face/turret junction)
    for s in (-1, 1):
        m0, m1 = sorted((s * PI_IN, s * (PIER_H + 0.125)))                  # main strip 0.50
        s0, s1 = sorted((s * (PIER_H + 0.125), s * (PIER_H + PIER_W / 2)))  # secondary strip 0.25
        pc_ = s * PIER_H
        fc.append(fb(m0, m1, 3.9, PIER_D, 63.2, 77.25))
        # Art Deco stepped head on the pier axis, narrowing in width and depth (mesh: 0.6 wide at
        # 77.3, 0.45 at 77.7, centred near h 2.72; top 77.68-77.76)
        fc.append(fb(pc_ - 0.30, pc_ + 0.30, 4.05, PIER_D - 0.06, 77.25, 77.50))
        fc.append(fb(pc_ - 0.22, pc_ + 0.22, 4.05, PIER_D - 0.12, 77.50, 77.72))
        fc.append(fb(s0, s1, 4.1, 4.62, 63.2, 67.4))                        # 8: frames the chamfer (lower)
        fc.append(fb(s0, s1, 4.1, 4.85, 67.4, 77.12))                       # upper
        fc.append(fb(s0, s1, 4.1, 4.75, 77.12, 77.24))                      # shoulder step

    # ------------------------------------------------ 9-14: glazed-brick zone 64.5-67.4
    gz = ext(oc(4.40, 5.40), 64.5, 67.4)
    cuts = []
    WX = (0.0, -1.72, 1.72)
    for x in WX:
        cuts.append(fb(x - 0.19, x + 0.19, 4.10, 4.6, 64.55, 67.41))
    cuts = rot4(cuts) + rot4(to_diag([fb(-0.19, 0.19, 4.95, 5.6, 64.55, 67.41)]))
    glazed.append(gz - cuts)

    def low_window(dw0, dsurf):
        """Sill, reveal head and lintel block (concrete), glass and white frames of a lower tall
        window at x = 0. The recess runs up to the lintel band; a ~0.7 x 0.3 concrete block sits
        in the 67.4-67.9 band right above it (photo p4_facewin). Jambs = glazed-brick reveals."""
        c = [fb(-0.35, 0.35, dsurf + 0.05, dsurf + 0.11, 67.40, 67.70),
             fb(-0.32, 0.32, dsurf - 0.3, dsurf + 0.06, 64.50, 64.55),
             fb(-0.19, 0.19, dw0 - 0.02, dsurf, 67.38, 67.41)]
        g = [fb(-0.19, 0.19, dw0, dw0 + 0.03, 64.55, 67.38)]
        w = window_frame(0.38, 64.55, 67.38, dw0 + 0.03, transoms=(65.19, 65.83, 66.57))
        return c, g, w

    c, g, w = low_window(4.10, 4.40)
    for x in WX:
        fc += shift(c, x)
        fg += shift(g, x)
        fw += shift(w, x)
    c, g, w = low_window(4.95, 5.40)                                         # 13-14: chamfer window (deep reveal)
    dc += c + [fb(-0.45, 0.45, DIAG - 0.2, DIAG + 0.12, 67.41, 67.6)]       # hood block
    dg += g
    dw += w

    # ------------------------------------------------ 15-19: lintel, ledge, fluted spandrel, sill
    conc.append(ext(oc(4.45, 5.45), 67.4, 67.9))                            # 16: lintel band
    conc.append(ext(oc(4.25, 5.20), 67.9, 72.45))                           # inner body behind the rows
    fc.append(fb(-PI_IN, PI_IN, 4.2, 4.78, 67.9, 68.2))                     # 17: ledge
    fc.append(fb(-PI_IN, PI_IN, 4.2, 4.71, 68.2, 69.35))                    # 18: spandrel ground
    for b0, b1 in BAYS:
        n = int((b1 - b0) / 0.25)
        for i in range(n):
            x = (b0 + b1) / 2 + (i - (n - 1) / 2) * 0.25
            fc.append(fb(x - 0.075, x + 0.075, 4.70, 4.75, 68.2, 69.35))
    fc.append(fb(-PI_IN, PI_IN, 4.2, 4.80, 69.35, 69.6))                    # 19: sill band

    # ------------------------------------------------ 25 + 15: intermediate fins with cushion drops
    for s in (-1, 1):
        f0, f1 = s * FIN_H - FIN_W / 2, s * FIN_H + FIN_W / 2
        fc.append(fb(f0, f1, 4.32, 4.82, 67.55, 77.0))
        fc.append(fb(s * FIN_H - 0.13, s * FIN_H + 0.13, 4.32, 4.67, 77.0, 77.18))    # narrower head tier
        fc.append(fb(s * FIN_H - 0.225, s * FIN_H + 0.225, 4.37, 4.82, 67.55, 67.8))
        fc.append(bd.Pos(s * FIN_H * M, 4.595 * M, 67.55 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.225 * M, 0.45 * M))

    # ------------------------------------------------ 20-21: upper window row 69.6-70.85
    for b0, b1 in BAYS:
        xc, ww = (b0 + b1) / 2, 1.2
        fc.append(fb(b0, xc - ww / 2, 4.25, 4.75, 69.6, 70.85))
        fc.append(fb(xc + ww / 2, b1, 4.25, 4.75, 69.6, 70.85))
        fg.append(fb(xc - ww / 2, xc + ww / 2, 4.25, 4.28, 69.65, 70.85))
        fw += shift(window_frame(ww, 69.65, 70.85, 4.28, mullions=(0.0,), bar=0.06), xc)
    fc.append(fb(-PI_IN, PI_IN, 4.2, 4.78, 70.85, 71.55))                   # 21 + 22: lintel and band

    # ------------------------------------------------ 22: ball frieze (faces)
    fc.append(fb(-PI_IN, PI_IN, 4.2, 4.55, 71.55, 72.15))                   # channel back
    fc.append(fb(-PI_IN, PI_IN, 4.2, 4.78, 72.15, 72.45))                   # cap
    for b0, b1 in BAYS:
        xc = (b0 + b1) / 2
        for dx in (-0.38, 0.0, 0.38):
            fc.append(bd.Pos((xc + dx) * M, 4.57 * M, 71.85 * M) * bd.Sphere(0.18 * M))

    # ------------------------------------------------ 30: loggia floor, 29: core with doors
    conc.append(ext(oc(4.60, 5.30), 72.40, 72.50))
    core = B(0, 0, 72.5, 5.5, 5.5, 76.5 - 72.5) - rot4([fb(-0.4, 0.4, 2.5, 2.8, 72.5, 74.6)])
    conc.append(core)
    # 44: square plinth under the spire, narrowing slowly to 77.6 (mesh h=0: 2.8-2.9 at 77.2-77.4)
    sq = [bd.Pos(0, 0, z * M) * bd.Rectangle(2 * a * M, 2 * a * M) for z, a in ((76.5, 2.88), (77.2, 2.80))]
    conc.append(bd.loft(sq))
    conc.append(bd.loft([sq[1], bd.Pos(0, 0, 77.6 * M) * bd.Rectangle(5.40 * M, 5.40 * M)]))

    # ------------------------------------------------ 23: diamond-point parapet panels (faces)
    # convex in plan (front 4.68 at the fins, 4.75 mid-bay, points to ~4.83: mesh 4.78-4.84), arched
    # top, 5 tiers of diamond points at 0.23 pitch continuing into the arch (photos rb / p4)
    panels = {}
    for b0, b1 in BAYS:
        xc, w = (b0 + b1) / 2, b1 - b0
        key = round(w, 3)
        if key not in panels:
            panels[key] = face_panel(w)
        fc += shift(panels[key], xc)

    # ------------------------------------------------ 26-28: loggia entablature, roof slab, rafters
    for z0, z1, d in ((75.8, 75.95, 4.64), (75.95, 76.1, 4.68), (76.1, 76.3, 4.72), (76.3, 76.5, 4.76)):
        fc.append(fb(-PI_IN, PI_IN, 4.2, d, z0, z1))
    # roof slab behind the face beam, 0.2 thick, falling 76.40 -> 76.00 towards the core (mesh
    # vertical sections); reaches the turret walls (diag 5.32, no slit)
    conc.append(sloped_roof())
    # 27: rafters on the fin axes and inside the big piers, running back to the core, a transverse
    # beam set back in each bay, slim posts under the inner ends, close joists parallel to the face
    # under the slab (photos Lille_4 / gros plan: ribbed soffit seen through the netting)
    for x in (-2.45, -FIN_H, FIN_H, 2.45):
        fc.append(sbeam(x - 0.20, x + 0.20, 2.75, 4.3, 0.35))
        fc.append(fb(x - 0.075, x + 0.075, 2.825, 2.975, 72.5, 75.70))
    for b0, b1 in BAYS:
        fc.append(sbeam(b0, b1, 3.5, 3.8, 0.35))
        for d in (4.05, 3.77, 3.49, 3.21, 2.93):
            fc.append(sbeam(b0, b1, d - 0.06, d + 0.06, 0.17))
        fi += bay_net(b0, b1)                                               # see-through pigeon netting

    # ------------------------------------------------ 31-38: corner turrets (in plan, (+,+) corner)
    for z0, z1, r in ((67.4, 67.67, 1.6), (67.67, 67.93, 1.83), (67.93, 68.2, 2.05)):   # 31: soffit
        tcn.append(sector(0, r, 0, 90, z0, z1))
    # 32: fluted curved parapet: 12 flat flutes split by shallow grooves under a heavy rim
    # (photo p4_turret_low; mesh diag max ~6.06 -> flute front r 1.98, rim r 2.03)
    tcn.append(sector(1.80, 1.93, 0, 90, 68.2, 69.25))
    for k in range(12):
        a = 0.5 + 7.5 * k
        tcn.append(sector(1.92, 1.98, a, a + 6.5, 68.2, 69.25))
    tcn.append(sector(1.80, 2.03, 0, 90, 69.25, 69.60))                    # parapet rim (0.35 thick)
    tcn.append(sector(0, 1.6, 0, 90, 68.2, 69.6))                          # turret wall
    wa0, wa1 = 45 - 28.6, 45 + 28.6                                        # 33: curved 3-light window
    tcn.append(sector(0, 1.45, 0, 90, 69.6, 70.85))
    tcn.append(sector(1.45, 1.6, 0, wa0, 69.6, 70.85))
    tcn.append(sector(1.45, 1.6, wa1, 90, 69.6, 70.85))
    tg.append(sector(1.45, 1.48, wa0, wa1, 69.65, 70.85))
    tw.append(sector(1.48, 1.52, wa0, wa1, 69.65, 69.71))
    tw.append(sector(1.48, 1.52, wa0, wa1, 70.79, 70.85))
    for a in (wa0 + 1, 45 - 9.5, 45 + 9.5, wa1 - 1):
        tw.append(bd.Pos(TC * M, TC * M, 69.65 * M) * bd.Rot(0, 0, a - 90) * B(0, 1.50, 0, 0.06, 0.04, 1.2))
    # 34-36 (mesh: turret slab peaks at diag 6.5-6.7 at 71.6-72.0, falls to 5.6 by 72.4)
    tcn.append(sector(0, 2.12, 0, 90, 70.85, 71.3))                        # 34: hood slab (deeper lintel)
    tcn.append(sector(0, 2.05, 0, 90, 71.3, 71.65))                        # 35: ball channel
    for k in range(-3, 4):                                                 # 7 balls, pitch ~0.365
        a = math.radians(45 + 9.5 * k)
        tcn.append(bd.Pos((TC + 2.2 * math.cos(a)) * M, (TC + 2.2 * math.sin(a)) * M, 71.47 * M) * bd.Sphere(0.17 * M))
    tcn.append(sector(0, 2.55, 0, 90, 71.65, 72.0))                        # 36: balcony 2 slab
    tcn.append(sector(0, 2.25, 0, 90, 72.0, 72.15))                        # weathered top steps
    tcn.append(sector(0, 1.95, 0, 90, 72.15, 72.30))
    tcn.append(sector(0, 1.60, 0, 90, 72.30, 72.45))
    # 38: curved diamond-point parapet in the arch, chord = arch width, in the arch plane
    # (mesh: front at diag 5.56-5.58 at 72.5, no further out than the wall)
    pr = (0.675 ** 2 + 0.12 ** 2) / 0.24
    pc = (UDIAG - 0.03 - pr) / SQ2
    th = math.degrees(math.asin(0.675 / pr))
    tcn.append(sector(pr - 0.2, pr, 45 - th, 45 + th, 72.45, 73.5, pc, pc))
    tcn.append(sector(pr - 0.25, pr + 0.03, 45 - th, 45 + th, 73.5, 73.58, pc, pc))
    # 5 tiers of smaller points (0.34 x 0.40), 4 / 3 alternately along the arc (photo p4_loggia)
    tpyr = pyramid(0.34, 0.40, 0.07)
    tl = []
    for j, z in enumerate((72.60, 72.82, 73.04, 73.26, 73.48)):
        for s_ in ((-0.51, -0.17, 0.17, 0.51) if j % 2 == 0 else (-0.34, 0.0, 0.34)):
            tl.append(bd.Pos((pc + pr * math.cos(math.radians(45) - s_ / pr)) * M,
                             (pc + pr * math.sin(math.radians(45) - s_ / pr)) * M, z * M)
                      * bd.Rot(0, 0, 45 - math.degrees(s_ / pr) - 90) * tpyr)
    tcn.append(bd.Compound(children=tl) & sector(pr - 0.3, pr + 0.2, 45 - th, 45 + th, 72.45, 73.5, pc, pc))
    # 37: diagonal beak console at the balcony 2 slab: thick root, flat top flush with the slab top,
    # underside rising to a thin tip ~0.8 beyond the slab (photos gros plan / p4; mesh W corner 6.76)
    r0 = bd.Plane(origin=(0, 6.0 * M, 71.775 * M), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * bd.Rectangle(0.55 * M, 0.45 * M)
    r1 = bd.Plane(origin=(0, 7.35 * M, 71.95 * M), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * bd.Rectangle(0.08 * M, 0.10 * M)
    dc.append(bd.loft([r0, r1]))
    # 39-41: flat turret upper wall (mesh diag 5.6) with the arched opening (springing 74.88, apex
    # 75.555 per mesh) and see-through netting; no bars across the arch (photos)
    wall = fb(-1.30, 1.30, UDIAG - 0.3, UDIAG, 72.45, 76.5)               # flush to the coping (no band)
    arch = fb(-ARCH_R, ARCH_R, UDIAG - 0.5, UDIAG + 0.2, 72.45, ARCH_Z) + \
        bd.Pos(0, (UDIAG - 0.15) * M, ARCH_Z * M) * bd.Rot(90, 0, 0) * bd.Cylinder(ARCH_R * M, 0.7 * M)
    dc.append(wall - arch)
    di += arch_net(UDIAG - 0.27)
    # 9: diagonal corner rafter behind the arch, core corner -> turret wall, under the sloped roof
    # (valley on the diagonal: roof height at diag t is roof_top(t / sqrt 2))
    dc.append(sbeam(-0.20, 0.20, 3.95, UDIAG - 0.29, 0.35, top=lambda t: roof_top(t / SQ2)))
    # 42: turret crest: flat coping and one keystone pilaster rising from the arch crown with a
    # stepped top (photos); shoulders to ~77.2 at lateral 0.4, centre to 77.4 (mesh)
    dc.append(fb(-1.25, 1.25, UDIAG - 0.3, UDIAG + 0.05, 76.5, 76.6))
    dc.append(fb(-0.25, 0.25, UDIAG - 0.3, UDIAG + 0.12, ARCH_Z + ARCH_R + 0.005, 77.18))
    dc.append(fb(-0.42, 0.42, UDIAG - 0.3, UDIAG + 0.05, 76.6, 77.18))    # stepped shoulders
    dc.append(fb(-0.17, 0.17, UDIAG - 0.3, UDIAG + 0.08, 77.18, 77.4))

    # ------------------------------------------------ assemble the copies
    tcn = [clip(s) for s in tcn]
    conc += rot4(fc) + rot4(to_diag(dc)) + rot4(tcn)
    glass += rot4(fg) + rot4(to_diag(dg)) + rot4(tg)
    frames += rot4(fw) + rot4(to_diag(dw)) + rot4(tw)
    iron += rot4(to_diag(di)) + rot4(fi)
    return glazed, conc, glass, frames, iron


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    gz, c, g, w, i = crown_parts()
    return [('crown_glazed_brick', GLAZED, gz), ('crown_concrete', CONCRETE, c), ('crown_windows', GLASS, g),
            ('crown_window_frames', CLOCK, w), ('crown_netting', IRON, i)]


@model
def beffroi_v2_crown():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_crown")


if __name__ == "__main__":
    beffroi_v2_crown()
