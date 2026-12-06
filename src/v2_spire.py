"""Beffroi de Lille v2: SPIRE (77.1 - 103.4 m): octagonal brick spire with 8 figure-ribs, balcony (XI),
open loggia, neck with colonnettes, lantern room (XIII), platform (XIV), iron beacon cage, crown ornament, mast.

Survey and sources: research/v2/spire.md (item numbers in comments refer to its inventory).
All octagons are regular with flats facing +-X/+-Y ("apothem" = axis-to-flat distance); vertices,
ribs, piers, colonnettes and parapet posts sit at azimuth 22.5 + 45k deg;
the iron cage posts and dome ribs stand over the flats (azimuth 0 + 45k).
Face details are built for the +X face (radial = x, tangent = y) and copied with rot8; vertex details
are built along +X and turned by 22.5 deg (vrot8).

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_spire.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, C, MIN, BRICK, CONCRETE, GLAZED, GLASS, IRON, CLOCK, SPIRE0, ROD_TOP,
    B, CYL, rod, oct_reg, ext, rot8, groups,
)

VK = 1.0 / math.cos(math.radians(22.5))   # vertex radius / apothem
BODY_A = 2.42                             # brick prism apothem (5)
BODY_V = BODY_A * VK                      # 2.62 brick vertex radius


# ---------------------------------------------------------------- local helpers
def oloft(secs, ruled=True):
    """Loft of regular octagons [(z, apothem), ...]."""
    return bd.loft([bd.Pos(0, 0, z * M) * oct_reg(a) for z, a in secs], ruled=ruled)


def oring(a_out, a_in, z0, z1):
    return ext(oct_reg(a_out), z0, z1) - ext(oct_reg(a_in), z0 - 0.01, z1 + 0.01)


def annulus(r_out, r_in, z0, z1):
    return CYL(0, 0, z0, r_out, z1 - z0) - CYL(0, 0, z0 - 0.01, r_in, z1 - z0 + 0.02)


def RB(r0, r1, y0, y1, z0, z1):
    """Box in the local radial frame: x = radial r0..r1, y = tangent y0..y1."""
    return B((r0 + r1) / 2, (y0 + y1) / 2, z0, r1 - r0, y1 - y0, z1 - z0)


def vrot8(shapes):
    """Copy shapes built on +X to the 8 vertex azimuths 22.5 + 45k."""
    return rot8([bd.Rot(0, 0, 22.5) * s for s in shapes])


def at_az(shapes, az):
    return [bd.Rot(0, 0, az) * s for s in shapes]


def polar(r, az, z):
    a = math.radians(az)
    return (r * math.cos(a), r * math.sin(a), z)


def clip_oct(a, rc):
    """Regular octagon of apothem a (flats on +-X/+-Y) with each vertex cut back to radius rc (16-gon face)."""
    pts = []
    for k in range(8):
        f0, v, f1 = math.radians(45 * k), math.radians(45 * k + 22.5), math.radians(45 * k + 45)
        for f in (f0, f1):
            # intersection of face line (normal f, dist a) with clip line (normal v, dist rc)
            det = math.cos(f) * math.sin(v) - math.sin(f) * math.cos(v)
            x = (a * math.sin(v) - rc * math.sin(f)) / det
            y = (rc * math.cos(f) - a * math.cos(v)) / det
            pts.append((x * M, y * M))
    return bd.make_face(bd.Polyline(*pts, close=True))


def rz_face(pts):
    """Closed polygon in the radial (x) / vertical (z) plane, points in metres (x, z)."""
    return bd.make_face(bd.Polyline(*[(x * M, 0, z * M) for x, z in pts], close=True))


# ================================================================= 1-16: plinth, brick body, figure ribs
def body_parts():
    brick, conc, glazed, glass, iron = [], [], [], [], []
    # 1: sloped skirt
    # corners clipped (mesh corner r 3.16 at 77.1, flats match)
    conc.append(bd.loft([bd.Pos(0, 0, SPIRE0 * M) * clip_oct(3.10, 3.18),
                         bd.Pos(0, 0, 78.30 * M) * clip_oct(2.60, 2.80)], ruled=True))
    # 2-3: plinth glazed band with one small window per face (cross glazing bar)
    band = ext(oct_reg(2.45), 78.30, 79.00)
    band = band - bd.Compound(rot8([RB(2.36, 2.60, -0.30, 0.30, 78.40, 78.90)]))
    glazed.append(band)
    conc += vrot8([RB(BODY_V - 0.15, 2.65, -0.225, 0.225, 78.30, 79.00)])   # vertex pilasters (mesh vertex 2.62-2.64)
    glass += rot8([RB(2.34, 2.37, -0.30, 0.30, 78.40, 78.90)])
    iron += rot8([RB(2.37, 2.40, -0.015, 0.015, 78.40, 78.90), RB(2.37, 2.40, -0.30, 0.30, 78.64, 78.67)])
    # 4: rib-foot / sill moulding ring with top chamfer
    conc.append(ext(oct_reg(2.38), 79.00, 79.32))                       # mesh waist: faces 2.34-2.40
    conc.append(oloft([(79.32, 2.38), (79.40, 2.42)]))                   # small outward chamfer into the prism
    # 5-6: straight brick prism with recessed slit windows, glass at the back
    prism = ext(oct_reg(BODY_A), 79.40, 85.20)
    prism = prism - bd.Compound(rot8([RB(BODY_A - 0.20, BODY_A + 0.1, -0.08, 0.08, 80.45, 84.50)]))
    brick.append(prism)
    glass += rot8([RB(BODY_A - 0.21, BODY_A - 0.19, -0.08, 0.08, 80.45, 84.50)])
    # 7: grey stone surround of each slit: lintel, sill and toothed jambs (alternating long/short quoins
    # butting on the slit), photos p3/p4
    a0, a1 = BODY_A - 0.02, BODY_A + 0.02
    lad = [RB(a0, a1, -0.35, 0.35, 84.50, 84.72), RB(a0, a1, -0.35, 0.35, 80.23, 80.45)]
    for i, zc in enumerate((81.25, 82.05, 82.85, 83.65)):
        for s in (1, -1):
            w = 0.38 if (i % 2 == 0) == (s == 1) else 0.23
            lad.append(RB(a0, a1, *sorted((s * 0.08, s * w)), zc - 0.09, zc + 0.09))
    conc += rot8(lad)
    # 8: capital / lintel ring
    conc.append(ext(oct_reg(2.44), 85.20, 85.55))                       # mesh faces 2.40-2.46
    # 15-16: upper glazed band with small windows
    ub = ext(oct_reg(2.45), 85.55, 86.30)
    ub = ub - bd.Compound(rot8([RB(2.30, 2.60, -0.16, 0.16, 85.62, 86.05)]))
    glazed.append(ub)
    glass += rot8([RB(2.29, 2.31, -0.16, 0.16, 85.62, 86.05)])
    iron += rot8([RB(2.31, 2.34, -0.015, 0.015, 85.62, 86.05), RB(2.31, 2.34, -0.16, 0.16, 85.82, 85.85)])
    # 9-14: corner figure-ribs (one built on +X, copied to the 8 vertices)
    conc += vrot8(figure_rib())
    return brick, conc, glazed, glass, iron


# projection beyond the brick vertex (2.62), fitted to the mesh vertex radii (79.4: 2.72, 80-81.8: 2.80-2.85,
# belt 82.1-83.0: 2.93-3.02, 84.2: 2.83, head 84.5-84.8: 2.90, 85.4: 2.69); the survey's photo estimate
# (0.55 max) exceeds the mesh, so the mesh wins (envelope fixed)
RIB_PROF = [(79.40, 0.10), (80.00, 0.20), (81.80, 0.24), (82.90, 0.34), (83.60, 0.26), (84.60, 0.22), (85.55, 0.10)]


def rib_out(z):
    """Radial outer face of the figure-rib body at height z."""
    for (z0, p0), (z1, p1) in zip(RIB_PROF, RIB_PROF[1:]):
        if z0 <= z <= z1:
            return BODY_V + p0 + (p1 - p0) * (z - z0) / (z1 - z0)
    return BODY_V + RIB_PROF[-1][1]


def _zs(z0, z1):
    return [z0] + [z for z, _ in RIB_PROF if z0 < z < z1] + [z1]


def _rloft(z0, z1, f):
    """Loft of rectangles; f(z) -> (r0, r1, y0, y1)."""
    secs = []
    for z in _zs(z0, z1):
        r0, r1, y0, y1 = f(z)
        secs.append(bd.Pos((r0 + r1) / 2 * M, (y0 + y1) / 2 * M, z * M) * bd.Rectangle((r1 - r0) * M, (y1 - y0) * M))
    return bd.loft(secs, ruled=True)


def figure_rib():
    r_in = BODY_A - 0.05
    # 9: body, bulging profile, front width 0.45
    rib = _rloft(79.40, 85.55, lambda z: (r_in, rib_out(z), -0.225, 0.225))
    # 12: foot block, 11: belt / cross knot, 10: head block
    rib = rib + RB(r_in, BODY_V + 0.18, -0.275, 0.275, 79.40, 79.95)
    rib = rib + RB(r_in, rib_out(82.5) + 0.06, -0.30, 0.30, 82.10, 83.05)
    rib = rib + RB(r_in, BODY_V + 0.28, -0.25, 0.25, 84.45, 84.95)
    rib = rib + RB(r_in, BODY_V + 0.14, -0.25, 0.25, 84.95, 85.25)
    # 13: vertical fold grooves on both sides, 0.15 behind the front
    cut = []
    for s in (1, -1):
        cut.append(_rloft(80.00, 82.05, lambda z, s=s: (rib_out(z) - 0.18, rib_out(z) - 0.12, *sorted((s * 0.145, s * 0.32)))))
        cut.append(_rloft(83.10, 84.30, lambda z, s=s: (rib_out(z) - 0.18, rib_out(z) - 0.12, *sorted((s * 0.145, s * 0.32)))))
    # (grooves sit 0.12-0.18 behind the rib front)
    # front groove (dark central line between foot, belt and head, photo p4_low)
    for z0, z1 in ((79.95, 82.10), (83.05, 84.45)):
        cut.append(_rloft(z0, z1, lambda z: (rib_out(z) - 0.06, rib_out(z) + 0.1, -0.05, 0.05)))
    # 10: carved C ear on both sides of the head
    for s in (1, -1):
        y = s * 0.25
        ear = bd.Pos((BODY_V + 0.14) * M, y * M, 84.75 * M) * bd.Rot(90, 0, 0) * (
            bd.Cylinder(0.11 * M, 0.08 * M) - bd.Cylinder(0.07 * M, 0.1 * M))
        ear = ear - B(BODY_V + 0.23, y, 84.70, 0.10, 0.1, 0.10)
        cut.append(ear)
    rib = rib - bd.Compound(cut)
    # 14: rib-top console under the balcony, stepped underside (mesh vertex r 2.62-2.68 at 85.7-86.0,
    # so the survey's r 2.95 is reduced to r 2.72)
    cons = [RB(r_in, BODY_V + 0.02, -0.225, 0.225, 85.55, 85.85),
            RB(r_in, BODY_V + 0.05, -0.225, 0.225, 85.85, 86.30)]
    return [rib] + cons


# ================================================================= 17-25: balcony XI, balustrade, loggia, XII slab
def balcony_parts():
    brick, conc, glass = [], [], []
    # 17: slab with bull-nose edge (mesh: vertex r 2.61, half-width 2.46 at 86.6 -> apothem 2.48-2.54,
    # narrower than the 1928 +-2.68)
    # (mesh widest ring at 86.2-86.45)
    # mesh: apothem 2.40-2.43 at 86.2-86.45 (vertex 2.61), flats 2.28-2.30 above 86.6
    conc.append(oloft([(86.10, 2.38), (86.20, 2.43), (86.45, 2.43), (86.55, 2.36), (86.60, 2.28), (86.92, 2.28)]))
    # 18: face-axis console: inverted-trapezoid wedge standing proud of the slab edge (photo p4; mesh 2.59-2.63
    # on the face axis at 86.2-86.45, back to 2.43 at az 6 -> half-width kept <= 0.22 there)
    wedge = bd.make_face(bd.Polyline((0, -0.13 * M, 86.10 * M), (0, 0.13 * M, 86.10 * M),
                                     (0, 0.30 * M, 86.55 * M), (0, -0.30 * M, 86.55 * M), close=True))
    conc += rot8([bd.Pos(2.30 * M, 0, 0) * bd.extrude(wedge, 0.32 * M)])
    # 19-20: balustrade, 3 framed through openings per face
    # set back between the vertex piers (mesh flats 2.23-2.30 at 86.7-87.9, piers 2.61-2.64)
    pan = oring(2.27, 2.12, 87.10, 87.80)
    pan = pan + oring(2.28, 2.12, 86.92, 87.10)
    pan = pan + oloft([(87.80, 2.28), (87.95, 2.28), (88.02, 2.23)]) - ext(oct_reg(2.07), 87.7, 88.1)
    cut = []
    for k in (-1, 0, 1):
        y = 0.42 * k
        cut.append(RB(2.0, 2.4, y - 0.125, y + 0.125, 87.08, 87.72))
        cut.append(RB(2.245, 2.4, y - 0.155, y + 0.155, 87.05, 87.75))   # frame line recess 0.025
    pan = pan - bd.Compound(rot8(cut))
    conc.append(pan)
    # 21-22: vertex pinnacle piers with rounded (tombstone) heads pierced by a small eye
    # mesh vertex radius: 2.63 at 86.9-87.8, 2.32-2.35 at 88.4-90.2 -> the upper shaft is set back under
    # the XII slab edge (lower block outer r 2.68, upper outer r 2.35)
    # mesh vertex radius 2.61-2.63 at 86.7-87.9 (lower block), 2.38-2.47 at 88.5-90.25 (upper shaft, which
    # reads as wide as the lower block in photo p4)
    pv, pu = 2.43, 2.24
    pier = [RB(2.24, 2.62, -0.19, 0.19, 86.92, 88.20),
            RB(2.04, 2.44, -0.20, 0.20, 88.20, 90.30)]
    head = (bd.Pos(pu * M, 0, 90.30 * M) * bd.Rot(0, 90, 0) * bd.Cylinder(0.20 * M, 0.40 * M)) \
        & RB(pu - 0.21, pu + 0.21, -0.21, 0.21, 90.30, 90.52)
    head = head - bd.Pos(pu * M, 0, 90.40 * M) * bd.Rot(0, 90, 0) * bd.Cylinder(0.03 * M, 0.50 * M)
    pier.append(head)
    conc += vrot8(pier)
    # 24: curved brackets (haunches) from the side of each upper pier to the XII slab soffit, built in the
    # FACE frame so they stay under the slab: profile in the face plane (tangent y, z), 0.125 thick with its
    # outer face at apothem 2.08 (slab 2.10). The pier side (vertex frame y = -0.20) meets the face plane at
    # about y 0.62 -> start at 0.66 (embedded), reach 0.30 along the face.
    hb = []
    y0 = 0.66
    for s in (1, -1):
        pts = [(y0, 89.65), (y0, 89.25), (y0 - 0.04, 89.25)]
        for i in range(1, 7):
            t = math.pi / 2 * i / 6
            pts.append((y0 - 0.04 - 0.30 * (1 - math.cos(t)), 89.25 + 0.40 * math.sin(t)))
        face = bd.make_face(bd.Polyline(*[(0, s * y * M, z * M) for y, z in pts], close=True))
        hb.append(bd.Pos(1.955 * M, 0, 0) * bd.extrude(face, 0.125 * M))
    conc += rot8(hb)
    # 23: loggia inner wall (grey-violet glazed brick like the neck, photo p4), one large opening per face,
    # and the solid core continuing the neck core (mesh rmin 0.92-1.09 at 88.25-90.0; dark void in the photos)
    wall = oring(1.95, 1.70, 86.92, 89.65)
    wall = wall - bd.Compound(rot8([RB(1.6, 2.1, -0.45, 0.45, 88.20, 89.40)]))
    glazed = [wall, ext(oct_reg(0.95), 86.92, 90.05)]
    # 25: XII slab
    conc.append(ext(oct_reg(2.10), 89.65, 90.05))   # mesh face 2.07-2.09, drawing 2.09
    return brick, conc, glass, glazed


# ================================================================= 26-38: neck, lantern XIII, platform XIV
def lantern_parts():
    brick, conc, glass = [], [], []
    # 26-27: neck core with slit windows (1928 elevation: slit z 90.57-92.30)
    core = ext(oct_reg(0.95), 90.05, 92.80)
    core = core - bd.Compound(rot8([RB(0.80, 1.05, -0.10, 0.10, 90.57, 92.30)]))
    glazed = [core]                      # grey-violet brick with whitish headers (photo p4), not red
    glass += rot8([RB(0.79, 0.81, -0.10, 0.10, 90.57, 92.30)])
    # 28-29: colonnettes with base blocks, capitals and stepped corbels
    # colonnette centre r 1.38 (plan XII ~1.30; mesh vertex r 1.52-1.54 and half-width 1.41-1.45 need 1.38)
    col = [RB(1.22, 1.54, -0.16, 0.16, 90.05, 90.25),
           RB(1.255, 1.505, -0.125, 0.125, 90.25, 92.60),
           RB(1.22, 1.54, -0.16, 0.16, 92.60, 92.80),
           RB(1.10, 1.66, -0.15, 0.15, 92.80, 93.05),
           RB(1.10, 1.82, -0.15, 0.15, 93.05, 93.30)]
    conc += vrot8(col)
    conc.append(oloft([(92.80, 1.45), (93.30, 1.71)]))
    # 30-34: lantern room wall with vertex pilasters and per-face frame (mesh face 1.68-1.76 -> LA 1.71)
    LA = 1.71
    WT = 95.10                                                       # wall / pilaster top, under the cornice
    wall = oring(LA, LA - 0.20, 93.30, WT)
    cut = [RB(LA - 0.19, LA + 0.1, -0.425, 0.425, 93.75, 94.53),     # 34: recessed brick panel
           RB(LA - 0.16, LA + 0.1, -0.425, 0.425, 94.60, 95.05)]     # 33: upper dark opening, glass at its back
    wall = wall - bd.Compound(rot8(cut))
    conc.append(wall)
    brick += rot8([RB(LA - 0.19, LA - 0.08, -0.425, 0.425, 93.75, 94.53)])
    glass += rot8([RB(LA - 0.17, LA - 0.15, -0.425, 0.425, 94.60, 95.05)])
    fr = [RB(LA - 0.02, LA + 0.03, 0.425, 0.545, 93.55, WT),         # 32: architrave jambs
          RB(LA - 0.02, LA + 0.03, -0.545, -0.425, 93.55, WT),
          RB(LA - 0.02, LA + 0.05, -0.545, 0.545, 93.55, 93.75),      # sill
          RB(LA - 0.02, LA + 0.04, -0.425, 0.425, 94.49, 94.60),      # concrete sill under the upper opening
          RB(LA - 0.02, LA + 0.03, -0.425, 0.425, 95.05, WT)]         # head
    conc += rot8(fr)
    conc += vrot8([RB(LA * VK - 0.25, LA * VK + 0.02, -0.125, 0.125, 93.30, WT)])  # 31
    # 35: cornice (mesh/1928: widest at 95.28-95.58) and set-back XIV deck edge
    # blunted corners (mesh flats 1.92-1.93, vertex 2.03)
    conc.append(bd.loft([bd.Pos(0, 0, WT * M) * oct_reg(1.78), bd.Pos(0, 0, 95.28 * M) * clip_oct(1.93, 2.04)],
                        ruled=True))
    conc.append(ext(clip_oct(1.93, 2.04), 95.28, 95.58))
    conc.append(oloft([(95.58, 1.82), (95.92, 1.76)]))
    # 36: parapet posts (vertices), 38: beacon ring beam + radial beams
    conc += vrot8([RB(1.575, 1.825, -0.125, 0.125, 95.92, 96.75),
                   RB(0.62, 1.58, -0.075, 0.075, 95.92, 96.10)])
    conc.append(oring(0.86, 0.55, 95.92, 96.10))
    return brick, conc, glass, glazed


# ================================================================= 37, 39-57: ironwork, beacon, mast, antennas
# The cage posts stand over the lantern FLATS (azimuth 0 + 45k), photos p3 (post on the face axis) and p4
# (no post on the vertex axis, offset ratio 0.41 = sin22.5/sin67.5). The parapet posts are at the vertices.
CR = 1.25    # cage outer radius, straight from the platform to the dome springing (photos p3/p4; mesh 1.25-1.28)
RI = 0.98    # inner chord of the lattice posts (mesh r 0.85-1.0 at 97-99)
FR0, FR1 = 99.30, 99.95   # scroll frieze rings (mesh ring R 1.2-1.3 at 99.5-100.05; photos band 0.55-0.72 tall)
DTOP = 100.30             # dome top ring (mesh r 0.32-0.36 at 100.3)
RT = 0.40                 # dome top ring radius (photos 0.39-0.46, mesh 0.33)
DR = 0.85    # beacon glass drum radius (photo drum/cage ratio 0.66-0.75)
DOME_K = 0.8  # superellipse exponent of the dome ribs (photos show a rounded bell; mesh misses the thin ribs)


def iron_parts():
    iron, glass = [], []
    # 37: platform railing, 2 rails between the parapet posts (vertices)
    for k in range(8):
        a0, a1 = 22.5 + 45 * k, 22.5 + 45 * (k + 1)
        for z in (96.35, 96.70):
            iron.append(rod(polar(1.70, a0, z), polar(1.70, a1, z), 0.015))
    # 39-42: cage posts = radial lattice girders (outer and inner chord, rungs, zig-zag diagonals, top scroll)
    gird = [RB(CR - 0.03, CR + 0.03, -0.03, 0.03, 95.92, FR1),
            RB(RI - 0.025, RI + 0.025, -0.025, 0.025, 95.92, 99.00)]
    rungs = [95.92, 96.45, 96.95, 97.45, 97.95, 98.45]
    for z in rungs[1:]:
        gird.append(rod((RI, 0, z), (CR, 0, z), 0.012))
    gird.append(rod((RI, 0, 99.00), (CR, 0, 99.00), 0.012))
    for i, (z0, z1) in enumerate(zip(rungs, rungs[1:])):
        r0, r1 = (RI, CR) if i % 2 == 0 else (CR, RI)
        gird.append(rod((r0, 0, z0), (r1, 0, z1), 0.012))
    gird.append(bd.Pos((RI + CR) / 2 * M, 0, 98.725 * M) * bd.Rot(90, 0, 0) * bd.Torus(0.11 * M, 0.012 * M))
    # strut from each parapet post (vertex) to the cage post on the face
    strut = rod(polar(1.70, 22.5, 96.75), polar(CR, 0, 97.10), 0.015)
    strut2 = rod(polar(1.70, 22.5, 96.75), polar(CR, 45, 97.10), 0.015)
    iron += rot8(gird + [strut, strut2])
    # 41: horizontal rings, 43: frieze rings
    for z in (96.00, 97.00, 98.00):
        iron.append(annulus(CR + 0.02, CR - 0.02, z - 0.02, z + 0.02))
    for z in (FR0, FR1):
        iron.append(annulus(CR + 0.025, CR - 0.025, z - 0.02, z + 0.02))
    # 43: S-scroll frieze: 2 three-turn spirals per bay (0.31 m across), centred on the bay (22.5 + 45k)
    zc = (FR0 + FR1) / 2
    sc = []
    for y in (-0.26, 0.26):
        x = math.sqrt(CR ** 2 - y ** 2)
        a = math.degrees(math.atan2(y, x))
        for R, dz in ((0.25, 0.0), (0.16, 0.05), (0.08, 0.08)):
            sc.append(bd.Pos(x * M, y * M, (zc + dz) * M) * bd.Rot(0, 0, a) * bd.Rot(0, 90, 0) * bd.Torus(R * M, 0.012 * M))
        sc.append(bd.Pos(x * M, y * M, zc * M) * bd.Rot(0, 0, a) * bd.Box(0.02 * M, 0.50 * M, 0.03 * M))
    iron += vrot8(sc)
    # 44: openwork dome ribs over the posts, R 1.25 -> 0.32, 0.12 deep with round holes
    a_, b_ = CR - RT, DTOP - FR1
    outer, inner = [], []
    n = 14
    for i in range(n + 1):
        t = math.pi / 2 * i / n
        c = math.cos(t) ** DOME_K
        outer.append((RT + (a_ + 0.03) * c, FR1 + b_ * math.sin(t)))
        inner.append((RT + (a_ - 0.10) * c, FR1 + (b_ - 0.10) * math.sin(t)))
    prof = outer + inner[::-1]
    face = bd.make_face(bd.Polyline(*[(x * M, z * M) for x, z in prof], close=True))
    for i in range(1, 6):
        t = math.pi / 2 * (i + 0.2) / 6.6
        hx = RT + (a_ - 0.035) * math.cos(t) ** DOME_K
        hz = FR1 + (b_ - 0.05) * math.sin(t)
        face = face - bd.Pos(hx * M, hz * M) * bd.Circle(0.025 * M)
    rib = bd.Pos(0, 0.02 * M, 0) * bd.Rot(90, 0, 0) * bd.extrude(face, 0.04 * M)
    iron += rot8([rib])
    # 45: dome top ring
    iron.append(annulus(RT + 0.025, RT - 0.035, DTOP - 0.05, DTOP + 0.05))
    # 46: crown ornament: 8 bars (over the ribs) curling out into C loops, top ring, boss
    orn = [rod((RT, 0, 100.33), (RT, 0, 100.86), 0.015),
           bd.Pos((RT + 0.13) * M, 0, 100.85 * M) * bd.Rot(90, 0, 0) * bd.Torus(0.13 * M, 0.015 * M),
           rod((RT + 0.10, 0, 100.98), (0.15, 0, 101.40), 0.015)]
    iron += rot8(orn)
    iron.append(annulus(0.165, 0.135, 101.38, 101.42))
    iron.append(bd.Pos(0, 0, 101.52 * M) * bd.Sphere(0.08 * M))
    iron.append(CYL(0, 0, 101.40, 0.05, 0.2))
    # 47-50: beacon pedestal (as wide as the drum, photos), glass drum in 2 tiers, roof and vent ball
    iron.append(CYL(0, 0, 96.10, DR - 0.02, 97.50 - 96.10))
    glass.append(CYL(0, 0, 97.50, DR, FR0 - 97.50))
    iron += rot8([B(DR, 0, 97.50, 0.05, 0.04, FR0 - 97.50)])
    for z in (97.50, (97.50 + FR0) / 2 - 0.02, FR0 - 0.04):
        iron.append(annulus(DR + 0.02, DR - 0.02, z, z + 0.04))
    dome = [(0, FR0), (DR + 0.02, FR0)]
    for i in range(1, 9):
        t = math.pi / 2 * i / 8
        dome.append((0.15 + (DR - 0.13) * math.cos(t), FR0 + 0.50 * math.sin(t)))
    dome.append((0, FR0 + 0.50))
    iron.append(bd.revolve(rz_face(dome), bd.Axis.Z))
    iron.append(bd.Pos(0, 0, (FR0 + 0.62) * M) * bd.Sphere(0.15 * M))
    # 51-53: mast with ring, collar, bright knob and needle; 8 guy wires to the posts
    iron.append(bd.Pos(0, 0, 101.60 * M) * bd.Cone(0.05 * M, 0.02 * M, (103.15 - 101.60) * M, align=(C, C, MIN)))
    iron.append(CYL(0, 0, 101.84, 0.05, 0.04))
    iron.append(CYL(0, 0, 102.80, 0.06, 0.08))
    iron.append(bd.Pos(0, 0, 103.19 * M) * bd.Cone(0.012 * M, 0.002 * M, (ROD_TOP - 103.19) * M, align=(C, C, MIN)))
    knob = [bd.Pos(0, 0, 103.15 * M) * bd.Sphere(0.045 * M)]
    for k in range(8):
        iron.append(rod((0, 0, 102.84), polar(CR, 45 * k, FR1 + 0.02), 0.006))
    # 54-57: antennas (later additions)
    # arms are clamped to the upper loggia piers (r 2.20, az 112.5 / -112.5 / -67.5)
    iron += [rod((-0.84, 2.15, 88.8), (-0.84, 3.30, 88.8), 0.025),        # A1 NW
             rod((-0.84, 3.30, 88.75), (-0.84, 3.30, 90.30), 0.015),
             rod((-0.84, -2.15, 88.3), (-0.84, -3.10, 88.3), 0.025),      # A2 SE
             rod((-0.84, -3.10, 88.25), (-0.84, -3.10, 90.00), 0.015),
             rod(polar(2.30, -67.5, 88.3), polar(2.95, -67.5, 88.3), 0.025),   # A3 S corner
             rod(polar(2.95, -67.5, 88.25), polar(2.95, -67.5, 90.50), 0.015),
             rod((-0.5, 2.55, 90.30), (-0.5, 2.55, 94.00), 0.02),         # A4 vertical whip
             rod((-0.5, 2.55, 90.30), (-0.84, 2.03, 89.95), 0.02)]        #    cranked stay to the pier head
    bend = bd.Vector(-0.5, 2.55, 90.40)
    for az in (45, 135):
        d = bd.Vector(math.cos(math.radians(az)), math.sin(math.radians(az)), 0) * 0.3
        iron.append(rod(tuple(bend - d), tuple(bend + d), 0.012))
    return iron, glass, knob


# ================================================================= 58-59: equipment (optional)
def equipment_parts():
    cab, sig = [], []
    for az, y in ((-90, 0.6), (-135, -0.6), (180, 0.6)):          # loggia, on the inner wall
        cab += at_az([RB(1.95, 2.20, y - 0.175, y + 0.175, 88.30, 88.85)], az)
    for az, y in ((-90, 0.35), (-135, 0.35), (180, -0.35)):        # neck, on the core between colonnettes
        cab += at_az([RB(0.95, 1.20, y - 0.175, y + 0.175, 90.80, 91.35)], az)
    sig += at_az([RB(2.44, 2.57, -0.16, 0.16, 89.80, 90.25)], 202.5)   # hung on the SW vertex pier, over the slab edge
    return cab, sig


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b1, c1, gz, g1, i1 = body_parts()
    b2, c2, g2, gz2 = balcony_parts()
    b3, c3, g3, gz3 = lantern_parts()
    i4, g4, knob = iron_parts()
    cab, sig = equipment_parts()
    return [('spire_brick', BRICK, b1 + b2 + b3),
            ('spire_concrete', CONCRETE, c1 + c2 + c3),
            ('spire_glazed', GLAZED, gz + gz2 + gz3),
            ('spire_glass', GLASS, g1 + g2 + g3 + g4),
            ('spire_iron', IRON, i1 + i4),
            ('spire_equipment', BRICK, cab),
            ('spire_signal', CLOCK, sig + knob)]


@model
def beffroi_v2_spire():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_spire")


if __name__ == "__main__":
    beffroi_v2_spire()
