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
    B, CYL, rod, oct_reg, octo_face, ext, rot8, groups,
)

# Spire brick is darker and browner than the shaft brick: in p3 the spire SW face (same orientation and light
# as the shaft SW face) averages #2d282b against #594441 on the shaft (p4: #27262e vs #473639), i.e. about 0.55x
# the luminance and less red; sunlit faces show specular glare (glazed headers). Shaft BRICK #8c3b27 scaled
# accordingly.
SPIRE_BRICK = "#5e382e"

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


def tube(pts, r):
    """Round bar of radius r swept along a smooth spline through 3D points (metres)."""
    path = bd.Spline(*[bd.Vector(*p) * M for p in pts])
    prof = bd.Plane(origin=path @ 0, z_dir=path % 0) * bd.Circle(r * M)
    return bd.sweep(prof, path=path)


# ================================================================= 1-16: plinth, brick body, figure ribs
def body_parts():
    brick, conc, glazed, glass, iron = [], [], [], [], []
    # 1: sloped skirt: chamfered square, not a regular octagon (mesh face sectors, tower frame: at 77.3-77.4
    # cardinal 2.71-2.99, diagonal 3.0-3.27; 77.7 2.60-2.86 / 2.91-2.99; 78.3 2.52-2.69 / 2.46-2.64).
    # Base = crown plinth top oc(2.81, 3.30) at 77.1 -> 2.79/2.95 at 77.7 -> regular 2.58 at 78.3.
    def skirt_sec(z, h, d):
        return bd.Pos(0, 0, z * M) * octo_face(h, 2 * h - math.sqrt(2) * d)
    skirt = bd.loft([skirt_sec(SPIRE0, 2.81, 3.30), skirt_sec(77.70, 2.79, 2.95), skirt_sec(78.30, 2.58, 2.58)],
                    ruled=True)
    # vertex corners cut back (r 2.98 -> 2.68) so the fins below stand 0.12-0.2 proud, as in the photos
    skirt = skirt & bd.loft([bd.Pos(0, 0, (SPIRE0 - 0.01) * M) * bd.Rot(0, 0, 22.5) * oct_reg(2.98),
                             bd.Pos(0, 0, 78.31 * M) * bd.Rot(0, 0, 22.5) * oct_reg(2.68)], ruled=True)
    conc.append(skirt)
    # 1b: sloped buttress fins at the 8 vertices (photos p3 base: lit sloped wedge under each band pilaster,
    # p4 base), standing on the crown plinth top (77.08) with the toe flush with the plinth edge (outer corner
    # 2.98*cos22.5 + 0.15*sin22.5 = 2.81 = plinth half-width), up to the band pilaster face (r 2.68 at 78.6).
    # Mesh vertex sectors: 77.75 2.96, 78.25 2.78, 78.5 2.67.
    fin = rz_face([(2.40, 77.08), (2.98, 77.08), (2.95, 77.75), (2.68, 78.60), (2.40, 78.60)])
    conc += vrot8([bd.extrude(fin, 0.15 * M, both=True)])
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
    # slit 0.22 wide (photos p3/p4: 0.22-0.25 incl. reveal)
    SW = 0.11
    prism = prism - bd.Compound(rot8([RB(BODY_A - 0.20, BODY_A + 0.1, -SW, SW, 80.45, 84.50)]))
    brick.append(prism)
    glass += rot8([RB(BODY_A - 0.21, BODY_A - 0.19, -SW, SW, 80.45, 84.50)])
    # 7: grey stone chequer (photos p3/p4 face zooms, both faces agree within 0.05): U-shaped head and sill
    # stones wrapping the slit ends, 2 tiers of symmetric slit-side blocks, and 3 tiers of edge quoins along
    # the rib edges at the heights in between
    a0, a1 = BODY_A - 0.02, BODY_A + 0.02
    lad = [RB(a0, a1, -0.35, 0.35, 84.50, 84.83), RB(a0, a1, -0.35, 0.35, 80.16, 80.45)]
    for s in (1, -1):
        lad.append(RB(a0, a1, *sorted((s * SW, s * 0.35)), 84.13, 84.50))       # head lugs
        lad.append(RB(a0, a1, *sorted((s * SW, s * 0.35)), 80.45, 80.62))       # sill lugs
        for z0, z1 in ((81.52, 81.94), (82.93, 83.26)):                         # slit-side tiers
            lad.append(RB(a0, a1, *sorted((s * SW, s * 0.36)), z0, z1))
        for z0, z1 in ((80.90, 81.26), (82.20, 82.56), (83.56, 83.93)):         # edge quoins by the ribs
            lad.append(RB(a0, a1, *sorted((s * 0.53, s * 0.80)), z0, z1))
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


def cr_spline(ctrl, n=6):
    """Catmull-Rom curve through [(z, r), ...] -> dense [(z, r), ...]."""
    pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1:i + 3]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in range(2)))
    out.append(tuple(ctrl[-1]))
    return out


# Figure-rib side profile = outer radius r(z), smooth (photos p4_rib_right / p4 body / p3 body: a hooded
# standing figure seen in profile, a lens-shaped buttress). Two lenses: the lower body (79.0-81.95) and the
# upper cloak that overhangs it with a sloped underside at ~81.9 (the notch in p4_rib_right, the step 2.83 ->
# 2.95 in the mesh at 81.75-82.25), narrowing to a neck at 84.2, then the head block with its C ear.
# Radii fitted to the mesh vertex sectors (median: 79.5 2.74, 80-81.75 2.80-2.86, 82.5-82.75 3.00-3.01,
# 83.5 2.87, 84.0 2.84, 84.5-84.75 2.89, 85.0 2.78, 85.5 2.67). The photos (p4 body, vertex view, scaled on
# the glazed bands) put the profile ribs at r 3.07-3.2 and the mesh erodes thin fins, so the lens sits
# between the mesh sector medians and maxima (+0.03..0.08; belt 3.05 = mesh max 3.06 at 82.5).
RIB_LOW = [(79.00, 2.64), (79.50, 2.75), (80.20, 2.84), (81.00, 2.88), (81.60, 2.89), (81.95, 2.86)]
RIB_UP = [(82.05, 2.97), (82.50, 3.03), (82.90, 3.02), (83.35, 2.96), (83.85, 2.88), (84.20, 2.84)]
# head block with rounded (quarter-round) bottom and top outer edges (photo p3_face_z)
RIB_HEAD = [(84.30, 2.87), (84.38, 2.905), (84.48, 2.92), (84.80, 2.92), (84.90, 2.905), (84.98, 2.87),
            (85.15, 2.80), (85.55, 2.67)]
RIB_HW = 0.25          # half front width (photos 0.45-0.55)
RIB_IN = BODY_A - 0.05  # inner edge, buried in the brick vertex


def _rib_curves():
    low = cr_spline(RIB_LOW)
    up = [(81.80, 2.85)] + cr_spline(RIB_UP) + RIB_HEAD
    return low, up


def _fin(curve, r_in, dr=0.0, hw=RIB_HW, z_lo=None, z_hi=None, base=None):
    """Side-profile fin from a (z, r) curve, offset dr, clipped to z_lo..z_hi, extruded +-hw."""
    pts = [(z, r + dr) for z, r in curve if (z_lo is None or z >= z_lo) and (z_hi is None or z <= z_hi)]
    z0, z1 = pts[0][0], pts[-1][0]
    if base is not None:          # sloped underside: inner corner at a different height
        poly = [(r_in, base)] + [(r, z) for z, r in pts] + [(r_in, z1)]
    else:
        poly = [(r_in, z0)] + [(r, z) for z, r in pts] + [(r_in, z1)]
    return bd.extrude(rz_face(poly), hw * M, both=True)


def figure_rib():
    low, up = _rib_curves()
    # 9: body = lower lens + upper cloak (sloped underside 81.70 at the brick -> 81.80 at the front) + head
    rib = _fin(low, RIB_IN) + _fin(up, RIB_IN, base=81.70)
    # 12: foot block, 11: belt / cross knot (mesh max 3.06 at 82.5)
    # (rounded bulbs, not sharp boxes: outer edges filleted r 0.10, photos p3_face_z / p3_base)
    def bulb(r0, r1, hw, z0, z1, rf=0.10):
        b = RB(r0, r1, -hw, hw, z0, z1)
        return bd.fillet(b.edges().group_by(bd.Axis.X)[-1], rf * M)
    rib = rib + bulb(RIB_IN, 2.72, 0.29, 79.05, 79.50)
    rib = rib + bulb(RIB_IN, 3.05, 0.30, 82.15, 82.95)
    # sunken lens panels on both side faces, leaving a raised border 0.07 wide along the outer edge (the
    # "cloak" outline that makes the ribs read as wide buttresses in oblique views, photos p3/p4)
    cut = []
    for curve, zl, zh in ((low, 79.50, 81.60), (up, 82.15, 83.95)):
        for s in (1, -1):
            pk = _fin(curve, BODY_V + 0.03, dr=-0.07, hw=0.05, z_lo=zl, z_hi=zh)
            cut.append(bd.Pos(0, s * (RIB_HW + 0.02) * M, 0) * pk)
    # 13: front grooves (photo p4_rib_right): a V-shaped recess from under the head (half-width 0.03 at 84.15)
    # widening to the belt (0.12 at 82.95), 0.10 deep; a straight 0.15 recess below the belt, 0.08 deep
    # (built as the skin of the outer curve)
    outer = _fin(low, 0.0, dr=0.10, hw=0.075, z_lo=79.60, z_hi=81.90)
    inner = _fin(low, 0.0, dr=-0.08, hw=0.09, z_lo=79.50, z_hi=82.00)
    cut.append(outer - inner)
    outer = _fin(up, 0.0, dr=0.10, hw=0.13, z_lo=82.85, z_hi=84.25)
    inner = _fin(up, 0.0, dr=-0.10, hw=0.14, z_lo=82.75, z_hi=84.35)
    vee = bd.make_face(bd.Polyline(*[(2.4 * M, y * M, z * M) for y, z in
                                     ((-0.03, 84.15), (0.03, 84.15), (0.12, 82.95), (-0.12, 82.95))], close=True))
    vee = bd.extrude(vee, 0.9 * M, dir=(1, 0, 0))
    cut.append((outer - inner) & vee)
    # 10: carved C ear on both sides of the head
    for s in (1, -1):
        y = s * RIB_HW
        ear = bd.Pos(2.78 * M, y * M, 84.65 * M) * bd.Rot(90, 0, 0) * (
            bd.Cylinder(0.11 * M, 0.08 * M) - bd.Cylinder(0.07 * M, 0.1 * M))
        ear = ear - B(2.87, y, 84.60, 0.10, 0.1, 0.10)
        cut.append(ear)
    rib = rib - bd.Compound(cut)
    # 14: rib-top console under the balcony, stepped underside (mesh vertex r 2.62-2.68 at 85.7-86.0)
    cons = [RB(RIB_IN, BODY_V + 0.02, -0.225, 0.225, 85.55, 85.85),
            RB(RIB_IN, BODY_V + 0.05, -0.225, 0.225, 85.85, 86.30)]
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
    # lower block lands on the slab (mesh vertex 2.61-2.63 continuous from 85.75 to 88.0); upper shaft
    # outer face r 2.36 (mesh vertex medians 2.32-2.35 at 88.5-90.0)
    pv, pu = 2.43, 2.16
    pier = [RB(2.24, 2.62, -0.19, 0.19, 86.45, 88.20),
            RB(1.96, 2.36, -0.20, 0.20, 88.20, 90.30)]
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
# scroll frieze rings: the band straddles the drum glass top at the silhouette (p3 cage grid), 0.45-0.5 tall
# (p3 wires: 0.40-0.47; research 43: 99.00-99.55)
FR0, FR1 = 98.95, 99.45
DTOP = 100.30             # dome top ring (mesh r 0.31-0.35 at 100.3)
RT = 0.36                 # dome top ring radius (mesh 0.33-0.36, photo ~0.36)
DR = 0.85    # beacon glass drum radius (photo drum/cage ratio 0.66-0.75)
# bell dome, rise 0.85 (~0.34x the cage diameter, photos 0.31-0.4x); a full superellipse keeps the ribs at
# r 1.1-1.2 up to ~100.0 (mesh r 1.07-1.31 at 99.6-99.9; photo 99.68 r 1.14, 100.0 r 0.96-1.1)
DOME_K = 0.6
DRUM0, DRUM1 = 97.75, 99.15   # drum glass (photo 97.8-99.15)


def dome_r(z, off=0.0):
    """Outer radius of the dome ribs at height z (FR1..DTOP)."""
    s = min(1.0, max(0.0, (z - FR1) / (DTOP - FR1)))
    return RT + (CR - RT + off) * math.sqrt(1 - s * s) ** DOME_K


def _cyl_pt(az_deg, u, v, zc, R):
    """Point on the cylinder R at bay azimuth az_deg, tangent offset u (arc length) and height zc + v."""
    a = math.radians(az_deg) + u / R
    return (R * math.cos(a), R * math.sin(a), zc + v)


def frieze_scrolls():
    """Running-wave band (43): 2 single Archimedean spirals per bay (0.34 across, 1.5 turns, R 0.17 -> 0.03),
    centred at tangent +-0.24 on the bay axis, each joined to the next by an S-link that grazes the top ring
    (p3 wires zoom: centres ~0.46 apart, spirals 0.33-0.36 across). Built for the bay on +X (vrot8 turns it to
    22.5 + 45k, between the posts)."""
    R = CR - 0.01
    zc = (FR0 + FR1) / 2
    hb = (FR1 - FR0) / 2 - 0.03          # wave crest just under the top ring
    out = []
    for u0 in (-0.24, 0.24):
        pts = []
        for i in range(37):
            t = i / 36
            phi = math.pi / 2 - t * 3 * math.pi      # start at the top, curl clockwise inwards
            rr = 0.17 - 0.14 * t
            pts.append(_cyl_pt(0, u0 + rr * math.cos(phi), rr * math.sin(phi), zc, R))
        out.append(tube(pts, 0.012))
    # S-links: from the top of each spiral, rising over the crest and down into the bottom-left of the next
    # spiral's outer turn (the next one is 0.48 away: within the bay, and across the post to the next bay)
    bay_u = R * math.radians(45)
    for u0, u1 in ((-0.24, 0.24), (0.24, -0.24 + bay_u)):
        pts = [(u0, 0.17), (u0 + 0.10, hb), (0.5 * (u0 + u1), 0.05), (u1 - 0.17, -0.06),
               (u1 - 0.12 * math.cos(math.radians(40)), -0.12 * math.sin(math.radians(40)))]
        out.append(tube([_cyl_pt(0, u, v, zc, R) for u, v in pts], 0.012))
    return out


def iron_parts():
    iron, glass, ant = [], [], []
    # 37: platform railing, 2 rails between the parapet posts (vertices)
    for k in range(8):
        a0, a1 = 22.5 + 45 * k, 22.5 + 45 * (k + 1)
        for z in (96.35, 96.70):
            iron.append(rod(polar(1.70, a0, z), polar(1.70, a1, z), 0.015))
    # 39-42: cage posts = radial lattice girders (outer and inner chord, rungs, zig-zag diagonals, top scroll)
    gird = [RB(CR - 0.03, CR + 0.03, -0.03, 0.03, 95.92, FR1),
            RB(RI - 0.025, RI + 0.025, -0.025, 0.025, 95.92, 98.95)]
    rungs = [95.92, 96.45, 96.95, 97.45, 97.95, 98.45]
    for z in rungs[1:]:
        gird.append(rod((RI, 0, z), (CR, 0, z), 0.012))
    gird.append(rod((RI, 0, 98.95), (CR, 0, 98.95), 0.012))
    for i, (z0, z1) in enumerate(zip(rungs, rungs[1:])):
        r0, r1 = (RI, CR) if i % 2 == 0 else (CR, RI)
        gird.append(rod((r0, 0, z0), (r1, 0, z1), 0.012))
    gird.append(bd.Pos((RI + CR) / 2 * M, 0, 98.70 * M) * bd.Rot(90, 0, 0) * bd.Torus(0.11 * M, 0.012 * M))
    # strut from each parapet post (vertex) to the cage post on the face
    strut = rod(polar(1.70, 22.5, 96.75), polar(CR, 0, 97.10), 0.015)
    strut2 = rod(polar(1.70, 22.5, 96.75), polar(CR, 45, 97.10), 0.015)
    iron += rot8(gird + [strut, strut2])
    # 41: horizontal rings, 43: frieze rings
    for z in (96.00, 97.00, 98.00):
        iron.append(annulus(CR + 0.02, CR - 0.02, z - 0.02, z + 0.02))
    for z in (FR0, FR1):
        iron.append(annulus(CR + 0.025, CR - 0.025, z - 0.02, z + 0.02))
    # 43: running-wave scroll frieze
    iron += vrot8(frieze_scrolls())
    # 44: openwork bell-dome ribs over the posts, R 1.25 -> RT, 0.12 deep with round holes
    b_ = DTOP - FR1
    outer, inner = [], []
    n = 18
    for i in range(n + 1):
        t = math.pi / 2 * i / n
        z = FR1 + b_ * math.sin(t)
        outer.append((dome_r(z, 0.03), z))
        zi = FR1 + (b_ - 0.10) * math.sin(t)
        inner.append((RT + (CR - RT - 0.10) * math.cos(t) ** DOME_K, zi))
    prof = outer + inner[::-1]
    face = bd.make_face(bd.Polyline(*[(x * M, z * M) for x, z in prof], close=True))
    for i in range(1, 6):
        t = math.pi / 2 * (i + 0.2) / 6.6
        hx = RT + (CR - RT - 0.035) * math.cos(t) ** DOME_K
        hz = FR1 + (b_ - 0.05) * math.sin(t)
        face = face - bd.Pos(hx * M, hz * M) * bd.Circle(0.025 * M)
    rib = bd.Pos(0, 0.02 * M, 0) * bd.Rot(90, 0, 0) * bd.extrude(face, 0.04 * M)
    iron += rot8([rib])
    # 45: dome top ring
    iron.append(annulus(RT + 0.025, RT - 0.035, DTOP - 0.05, DTOP + 0.05))
    # 46: crown ornament (photos p3 wires zoom, cu_cage): an openwork vase / onion on the dome top ring: 8 bars
    # (over the dome ribs) swelling from R 0.36 at the top ring to R 0.48 about 60% up (double ring there),
    # drawing in to R 0.43 at the top ring, then an 8-bar convex pyramid converging on the mast at 101.60
    # (sheet: 101.50), and 4 C-scroll brackets on the face axes, outer R 0.64, 100.67-101.08, curling inwards
    # at the bottom. (Mesh r 0.19-0.35 here: the openwork is not captured.)
    OR, OT = 0.43, 101.18
    orn = [tube([(RT, 0, DTOP), (0.46, 0, DTOP + 0.45), (0.48, 0, DTOP + 0.65), (OR, 0, OT)], 0.018),
           tube([(OR, 0, OT - 0.01), (0.37, 0, OT + 0.17), (0.20, 0, OT + 0.33), (0.04, 0, 101.60)], 0.016)]
    iron += rot8(orn)
    for z, r in ((DTOP + 0.60, 0.48), (DTOP + 0.70, 0.48), (OT - 0.02, OR)):
        iron.append(annulus(r + 0.02, r - 0.02, z - 0.018, z + 0.018))
    scroll = [(0.47, 101.08), (0.52, 101.09), (0.60, 101.07), (0.635, 101.01), (0.64, 100.89), (0.635, 100.77),
              (0.605, 100.695), (0.555, 100.675), (0.515, 100.705), (0.52, 100.75), (0.555, 100.76)]
    iron += [bd.Rot(0, 0, 90 * k) * tube([(x, 0, z) for x, z in scroll], 0.016) for k in range(4)]
    iron.append(rod((0, 0, DTOP), (0, 0, 101.60), 0.04))                 # mast foot through the crown
    iron.append(bd.Pos(0, 0, 101.60 * M) * bd.Sphere(0.06 * M))
    # 47-50: beacon pedestal (as wide as the drum, photos), glass drum in 2 tiers, roof and vent ball
    iron.append(CYL(0, 0, 96.10, DR - 0.02, DRUM0 - 96.10))
    glass.append(CYL(0, 0, DRUM0, DR, DRUM1 - DRUM0))
    iron += rot8([B(DR, 0, DRUM0, 0.05, 0.04, DRUM1 - DRUM0)])
    for z in (DRUM0, (DRUM0 + DRUM1) / 2 - 0.02, DRUM1 - 0.04):
        iron.append(annulus(DR + 0.02, DR - 0.02, z, z + 0.04))
    dome = [(0, DRUM1), (DR + 0.02, DRUM1)]
    for i in range(1, 9):
        t = math.pi / 2 * i / 8
        dome.append((0.15 + (DR - 0.13) * math.cos(t), DRUM1 + 0.45 * math.sin(t)))
    dome.append((0, DRUM1 + 0.45))
    iron.append(bd.revolve(rz_face(dome), bd.Axis.Z))
    iron.append(bd.Pos(0, 0, (DRUM1 + 0.57) * M) * bd.Sphere(0.15 * M))
    # 51-53: mast with ring, collar, bright knob and needle; 4 guy wires (az 0/90/180/270: p3, looking at a
    # flat, shows only 2, nearly parallel to the mast) anchored on the dome ribs near r 0.70 (p3 cage grid)
    iron.append(bd.Pos(0, 0, 101.60 * M) * bd.Cone(0.05 * M, 0.02 * M, (103.15 - 101.60) * M, align=(C, C, MIN)))
    iron.append(CYL(0, 0, 101.84, 0.05, 0.04))
    iron.append(CYL(0, 0, 102.80, 0.06, 0.08))
    iron.append(bd.Pos(0, 0, 103.19 * M) * bd.Cone(0.012 * M, 0.002 * M, (ROD_TOP - 103.19) * M, align=(C, C, MIN)))
    knob = [bd.Pos(0, 0, 103.15 * M) * bd.Sphere(0.045 * M)]
    zw = next(z / 1000 for z in range(int(FR1 * 1000), int(DTOP * 1000), 5) if dome_r(z / 1000, 0.03) <= 0.72)
    for k in range(4):
        iron.append(rod((0, 0, 102.84), polar(0.70, 90 * k, zw), 0.006))
    # 54-57: antennas (later additions; white / light grey in the photos)
    # arms are clamped to the upper loggia piers (outer face r 2.36, az 112.5 / -112.5 / -67.5)
    ant += [rod((-0.84, 2.07, 88.8), (-0.84, 3.30, 88.8), 0.025),         # A1 NW
            rod((-0.84, 3.30, 88.75), (-0.84, 3.30, 90.30), 0.015),
            rod((-0.84, -2.07, 88.3), (-0.84, -3.10, 88.3), 0.025),       # A2 SE
            rod((-0.84, -3.10, 88.25), (-0.84, -3.10, 90.00), 0.015),
            rod(polar(2.22, -67.5, 88.3), polar(2.95, -67.5, 88.3), 0.025),   # A3 S corner
            rod(polar(2.95, -67.5, 88.25), polar(2.95, -67.5, 90.50), 0.015),
            rod((-0.5, 2.55, 90.30), (-0.5, 2.55, 94.00), 0.02),          # A4 vertical whip
            rod((-0.5, 2.55, 90.30), (-0.81, 1.96, 89.95), 0.02)]         #    cranked stay to the pier head
    bend = bd.Vector(-0.5, 2.55, 90.40)
    for az in (45, 135):
        d = bd.Vector(math.cos(math.radians(az)), math.sin(math.radians(az)), 0) * 0.3
        ant.append(rod(tuple(bend - d), tuple(bend + d), 0.012))
    return iron, glass, knob, ant


# ================================================================= 58-59: equipment (optional)
def equipment_parts():
    cab, sig = [], []
    for az, y in ((-90, 0.6), (-135, -0.6), (180, 0.6)):          # loggia, on the inner wall
        cab += at_az([RB(1.95, 2.20, y - 0.175, y + 0.175, 88.30, 88.85)], az)
    for az, y in ((-90, 0.35), (-135, 0.35), (180, -0.35)):        # neck, on the core between colonnettes
        cab += at_az([RB(0.95, 1.20, y - 0.175, y + 0.175, 90.80, 91.35)], az)
    sig += at_az([RB(2.36, 2.49, -0.16, 0.16, 89.80, 90.25)], 202.5)   # hung on the SW vertex pier, over the slab edge
    return cab, sig


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b1, c1, gz, g1, i1 = body_parts()
    b2, c2, g2, gz2 = balcony_parts()
    b3, c3, g3, gz3 = lantern_parts()
    i4, g4, knob, ant = iron_parts()
    cab, sig = equipment_parts()
    return [('spire_brick', SPIRE_BRICK, b1 + b2 + b3),
            ('spire_concrete', CONCRETE, c1 + c2 + c3),
            ('spire_glazed', GLAZED, gz + gz2 + gz3),
            ('spire_glass', GLASS, g1 + g2 + g3),
            ('spire_beacon_glass', '#8a9ea2', g4),          # pale frosted drum (p3: #95a8aa lit, #3f5260 shade)
            ('spire_antenna', '#d8d8d2', ant),
            ('spire_iron', IRON, i1 + i4),
            ('spire_equipment', BRICK, cab),
            ('spire_signal', CLOCK, sig + knob)]


@model
def beffroi_v2_spire():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_spire")


if __name__ == "__main__":
    beffroi_v2_spire()
