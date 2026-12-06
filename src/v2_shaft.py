"""Beffroi de Lille v2: SHAFT (27.1 - 63.2 m).

Detail on the fitted envelope (stage half-widths SHAFT = 4.33 / 4.12 / 3.94 are reached only by the
corner ribs, t 2.35-2.95). Survey: research/v2/shaft.md (MEL 2020 mesh slices, 1928 drawing, photos).

Face-local coordinates: one face is built on +Y and copied with rot4.
  t = offset along the face (x), n = distance from the axis along the face normal (y).
Corner items are built for the (+X, +Y) corner (on the diagonal) and copied with rot4.

Preview alone: cad run src/v2_shaft.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, C, MIN, BRICK, CONCRETE, GLASS, GLASSBLOCK, IRON, CLOCK, SHAFT, CROWN0, B, CYL, rod, octo_face, ext,
    rot4, groups,
)

# ================================================================= frame of one face
N_BRICK = 3.58         # brick panel plane (mesh, constant 27.5 - 58.4)
N_GRID = 3.77          # front of the concrete grid (mullions, frames)
N_LINTEL = 3.60        # floor bands / lintel blocks: nearly flush, the mullions run over them (mesh, photos)
N_BACK = 3.45          # back of face elements; window joinery is recessed to here
T_BAY = 2.35           # half width of the brick bay zone (corner rib starts here)
T_A1 = 2.65            # joint line between strip A and rib B (one plateau in the mesh)
T_B1 = 2.95            # outer edge of the corner rib
MUL = (0.70, 1.05)     # mullion pilaster t range
SIDE = 1.65            # side bay centre (storey windows, top frames; photos)
FOOT_SIDE = 1.72       # foot side windows (photo 0)
TOP_HW = 0.66          # half width of the top recessed frames (outer edge 2.31)
STOREYS = (36.50, 45.50, 54.50)
BRICK_TOP = 58.4
COL = (3.24, 3.24)     # corner column centre (on the diagonal, d 4.58; mesh)
CLOCK_ZC = 33.25
FRIEZE_N = 3.78
Z0 = 27.05             # shaft foot (top of the base terrace slab)


# ================================================================= local helpers (metres in, mm out)
def FB(t0, t1, n0, n1, z0, z1):
    """Box on the +Y face given by face-local ranges."""
    return B((t0 + t1) / 2, (n0 + n1) / 2, z0, t1 - t0, n1 - n0, z1 - z0)


def sym(t0, t1, n0, n1, z0, z1):
    """The same box on both halves of the face (t>0 and mirrored)."""
    return [FB(t0, t1, n0, n1, z0, z1), FB(-t1, -t0, n0, n1, z0, z1)]


def plate_face(face_xy, n0, n1):
    """A face drawn in (t, z) metres-as-mm in XY, extruded through the wall from n0 to n1 (+Y face)."""
    s = bd.extrude(face_xy, (n1 - n0) * M)              # (t, z, w)
    return bd.Pos(0, n1 * M, 0) * bd.Rot(90, 0, 0) * s    # -> X=t, Y=n1-w, Z=z


def plate(pts, n0, n1):
    return plate_face(bd.make_face(bd.Polyline(*[(t * M, z * M) for t, z in pts], close=True)), n0, n1)


def prof(pts, t0, t1):
    """Profile drawn in (n, z) metres, extruded along t from t0 to t1."""
    f = bd.make_face(bd.Polyline(*[(n * M, z * M) for n, z in pts], close=True))
    loc = bd.Location(bd.Plane(origin=(t0 * M, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)))
    return loc * bd.extrude(f, (t1 - t0) * M)


def diag_prof(pts, width):
    """Profile drawn in (d, z) metres (d = radius along the +X+Y diagonal), extruded +-width/2 across it."""
    f = bd.make_face(bd.Polyline(*[(d * M, z * M) for d, z in pts], close=True))
    s2 = math.sqrt(0.5)
    zd = bd.Vector(s2, -s2, 0)
    o = zd * (-width / 2 * M)
    loc = bd.Location(bd.Plane(origin=o, x_dir=(s2, s2, 0), z_dir=zd))
    return loc * bd.extrude(f, width * M)


def ellipsoid(x, y, z, rx, ry, rz):
    s = bd.scale(bd.Sphere(M), by=(rx, ry, rz))
    return bd.Pos(x * M, y * M, z * M) * s


def ycyl(t, n0, z, r, length):
    """Cylinder with its axis along the face normal, from n0 outwards."""
    return bd.Pos(t * M, n0 * M, z * M) * bd.Rot(-90, 0, 0) * bd.Cylinder(r * M, length * M, align=(C, C, MIN))


def ycone(t, n0, z, r0, r1, length):
    return bd.Pos(t * M, n0 * M, z * M) * bd.Rot(-90, 0, 0) * bd.Cone(r0 * M, r1 * M, length * M, align=(C, C, MIN))


def tbar(t0, t1, n, z, w, h):
    """A thin bar in the face plane between two (t, z) points (w deep, h thick)."""
    (ta, za), (tb, zb) = t0, t1
    L = math.hypot(tb - ta, zb - za)
    ang = math.degrees(math.atan2(zb - za, tb - ta))
    box = bd.Box(L * M, w * M, h * M)
    return bd.Pos((ta + tb) / 2 * M, n * M, (za + zb) / 2 * M) * bd.Rot(0, -ang, 0) * box


# ================================================================= face grid (one face, +Y)
def rib_profile(off=0.0):
    """(n, z) profile of the corner rib: 4.33 / 4.12 / 3.94 with quarter-round setbacks at 36.55 and 45.55."""
    pts = [(N_BACK, Z0), (4.6 - off, Z0), (4.6 - off, 27.30), (4.33 - off, 27.50)]      # 56 foot block + chamfer
    for (zs, n_hi, n_lo) in ((36.55, 4.33, 4.12), (45.55, 4.12, 3.94)):
        a, b = n_hi - n_lo, 0.25
        for k in range(0, 7):
            th = math.radians(15 * k)
            pts.append((n_lo - off + a * math.cos(th), zs + b * math.sin(th)))
    return pts + [(3.94 - off, 60.9), (N_BACK, 60.9)]


def balc_n(t):
    """Front edge of the bowed foot balcony slab (mesh: 6.33 at the axis, 6.06 at |t| 1.0, 5.55 at 1.25)."""
    t = abs(t)
    if t <= 1.0:
        return 6.33 - 0.27 * t * t
    x = min(1.0, (t - 1.0) / 0.25)
    return 6.06 - 0.51 * (1 - math.sqrt(1 - x * x))


def balc_face(inset, n_back):
    """Plan of the balcony slab as a face (X = t, Y = n), front edge pulled in by `inset`."""
    tm = 1.25 - inset
    ts = [tm * (i / 20.0) for i in range(-20, 21)]
    # denser near the rounded ends
    ts = sorted(set(ts + [s * tm * f for s in (-1, 1) for f in (0.97, 0.99, 0.995)]))
    pts = [(t * M, (balc_n(t * 1.25 / tm) - inset) * M) for t in ts]
    pts = [(tm * M, n_back * M)] + pts[::-1] + [(-tm * M, n_back * M)]
    return bd.make_face(bd.Polyline(*pts, close=True))


def face_grid():
    brick, conc, glass, gblock, white, iron = [], [], [], [], [], []
    # 1 / 4 brick panel (bays) with the window / door openings cut 0.13 deep (joinery recessed to n 3.45)
    panel = FB(-T_BAY, T_BAY, N_BACK, N_BRICK, Z0, BRICK_TOP)
    holes = []
    for zf in STOREYS:
        for tc in (-SIDE, 0.0, SIDE):
            holes.append(FB(tc - 0.28, tc + 0.28, N_BACK - 0.01, N_BRICK + 0.01, zf, zf + 1.88))
    for tc in (-FOOT_SIDE, FOOT_SIDE):
        holes.append(FB(tc - 0.255, tc + 0.255, N_BACK - 0.01, N_BRICK + 0.01, 28.25, 30.25))
    holes.append(FB(-0.48, 0.48, N_BACK - 0.01, N_BRICK + 0.01, 27.55, 30.25))
    holes.append(FB(-0.28, 0.28, N_BACK - 0.01, N_BRICK + 0.01, 30.70, BRICK_TOP))   # centre strip (n 3.52-3.57)
    brick.append(panel.cut(*holes))
    # 27 faint vertical relief ridges in the side bays, in line with the window jambs
    for tc in (SIDE - 0.30, SIDE + 0.30):
        brick += sym(tc - 0.02, tc + 0.02, N_BRICK, N_BRICK + 0.015, 30.65, BRICK_TOP)
    # 3 mullion pilasters
    conc += sym(MUL[0], MUL[1], N_BACK, N_GRID, 27.55, 61.0)
    # 5-7 corner rib (strip A + rib B read as one plateau, mesh |t| 2.4-3.0) with a 0.02 joint at T_A1
    for t0, t1, off in ((T_BAY, T_A1 - 0.01, 0.0), (T_A1 - 0.01, T_A1 + 0.01, 0.03), (T_A1 + 0.01, T_B1, 0.0)):
        conc.append(prof(rib_profile(off), t0, t1))
        conc.append(prof(rib_profile(off), -t1, -t0))
    # 54 stepped glacis beside the balcony box (top steps above the base terrace)
    # (the face under the side-window sills, down to the glacis, is concrete: photos 0 / 1)
    for z0, z1, nf in ((Z0, 27.35, 4.15), (27.35, 27.65, 4.08), (27.65, 27.9, 3.98), (27.9, 28.10, 3.70)):
        conc += sym(1.2, T_BAY, N_BACK, nf, z0, z1)
    # 18 small, nearly flush corbel squares on the brick edge, against the rib (photo 3, mesh: no bump)
    for z0 in (39.27, 42.45, 48.27, 51.45):
        conc += sym(2.23, 2.35, N_BRICK, N_BRICK + 0.05, z0, z0 + 0.25)
    # 19 floor bands: flush (n 3.60), the mullions run over them
    for z0 in (36.15, 45.15, 54.10):
        conc.append(FB(-T_BAY, T_BAY, N_BACK, N_LINTEL, z0, z0 + (0.40 if z0 == 54.10 else 0.35)))
    # 20 separate lintel blocks over the foot openings
    conc += sym(FOOT_SIDE - 0.26, FOOT_SIDE + 0.26, N_BACK, N_LINTEL, 30.25, 30.58)
    conc.append(FB(-0.68, 0.68, N_BACK, N_LINTEL + 0.02, 30.25, 30.70))

    # 21-24 storey windows (one per bay): white frame sitting directly on the floor band (photos 0 / 2 / 3)
    for zf in STOREYS:
        for tc in (-SIDE, 0.0, SIDE):
            w0, w1 = zf + 0.02, zf + 1.88
            conc.append(FB(tc - 0.28, tc + 0.28, N_BACK, N_LINTEL, w1, zf + 2.42))          # lintel block
            white.append(FB(tc - 0.275, tc + 0.275, 3.35, 3.44, w0, w1))                    # sash backing
            white += [FB(tc - 0.28, tc - 0.15, 3.44, 3.47, w0, w1),                         # frame stiles
                      FB(tc + 0.15, tc + 0.28, 3.44, 3.47, w0, w1),
                      FB(tc - 0.28, tc + 0.28, 3.44, 3.47, w1 - 0.13, w1)]                   # head
            glass.append(FB(tc - 0.15, tc + 0.15, 3.44, 3.45, zf + 1.13, zf + 1.75))          # upper sash glass
            white.append(FB(tc - 0.28, tc + 0.28, 3.44, 3.48, zf + 1.06, zf + 1.13))          # transom
            for k in range(4):                                                                 # lower panels
                zz = w0 + 0.08 + k * 0.235
                white.append(FB(tc - 0.15, tc + 0.15, 3.45, 3.48, zz, zz + 0.18))
            white.append(FB(tc - 0.28, tc + 0.28, 3.44, 3.47, w0, w0 + 0.06))                 # sill rail
            iron.append(rod((tc - 0.27, 3.52, zf + 1.04), (tc + 0.27, 3.52, zf + 1.04), 0.012))  # guard bar

    # 25 / 26 / 47 glass-block strip in the centre bay: 4 blocks across, 0.48 m, flush with the brick (mesh)
    N_GB = 3.52
    segs = [(39.50, 45.15), (48.50, 54.10), (56.92, BRICK_TOP)]
    transoms = [(42.15, 42.55), (51.00, 51.45)]
    conc.append(FB(-0.28, 0.28, N_BACK, 3.57, 38.92, 39.50))                      # solid block over storey II
    conc.append(FB(-0.28, 0.28, N_BACK, 3.57, 47.92, 48.50))                      # solid block over storey III
    # stage 1 (behind the clock): grey concrete strip with six small glass-block patches (photos 0 / 1)
    conc += sym(0.24, 0.27, N_BACK, 3.56, 30.70, 36.15)
    patches = [31.95, 32.70, 33.45, 34.20, 34.95, 35.70]
    fill = FB(-0.24, 0.24, N_BACK, 3.56, 30.70, 36.15)
    conc.append(fill.cut(*[FB(-0.18, 0.18, 3.53, 3.57, zc - 0.15, zc + 0.15) for zc in patches]))
    for zc in patches:
        gblock.append(FB(-0.18, 0.18, 3.50, 3.53, zc - 0.15, zc + 0.15))
        for tj in (-0.06, 0.06):
            conc.append(FB(tj - 0.008, tj + 0.008, 3.53, 3.535, zc - 0.15, zc + 0.15))
        conc.append(FB(-0.18, 0.18, 3.53, 3.535, zc - 0.007, zc + 0.007))
    for z0, z1 in segs:
        conc += sym(0.24, 0.27, N_BACK, 3.56, z0, z1)                       # thin frame jambs
        gblock.append(FB(-0.24, 0.24, N_BACK, N_GB, z0, z1))
        for tj in (-0.12, 0.0, 0.12):                                        # vertical joints
            conc.append(FB(tj - 0.008, tj + 0.008, N_GB, N_GB + 0.005, z0, z1))
        cuts = [(a, b) for a, b in transoms if z0 < a < z1]
        zz = z0 + 1.2
        while zz < z1 - 0.5:
            if all(abs(zz - a) > 0.6 for a, b in cuts):
                conc.append(FB(-0.27, 0.27, N_BACK, 3.56, zz, zz + 0.06))
            zz += 1.2
        for a, b in cuts:
            conc.append(FB(-0.27, 0.27, N_BACK, 3.57, a, b))
        zz = z0 + 0.12
        while zz < z1 - 0.05:                                                # horizontal joints, 0.12 pitch
            if all(not (a - 0.05 < zz < b + 0.05) for a, b in cuts):
                conc.append(FB(-0.24, 0.24, N_GB, N_GB + 0.005, zz - 0.007, zz + 0.007))
            zz += 0.12

    # 28-31 concrete top zone with stepped recessed frames (no pendant brackets on the built frames)
    for tc in (-SIDE, 0.0, SIDE):
        hw = TOP_HW
        for (o, front) in ((0.0, N_GRID), (0.10, N_GRID - 0.10)):
            a = hw - o                                      # outer half width of this ring
            zb, zt = BRICK_TOP + o, 60.40 - o
            conc.append(FB(tc - a, tc - a + 0.10, N_BACK, front, zb, zt))
            conc.append(FB(tc + a - 0.10, tc + a, N_BACK, front, zb, zt))
            conc.append(FB(tc - a, tc + a, N_BACK, front, zt - 0.10, zt))
            conc.append(FB(tc - a + 0.10, tc - 0.25, N_BACK, front, zb, zb + 0.10))  # bottom rail, split by the slot
            conc.append(FB(tc + 0.25, tc + a - 0.10, N_BACK, front, zb, zb + 0.10))
        f = N_GRID - 0.20                                   # inner field
        ai = hw - 0.20
        conc.append(FB(tc - ai, tc - 0.25, N_BACK, f, BRICK_TOP + 0.2, 60.20))
        conc.append(FB(tc + 0.25, tc + ai, N_BACK, f, BRICK_TOP + 0.2, 60.20))
        conc.append(FB(tc - 0.25, tc + 0.25, N_BACK, f - 0.06, BRICK_TOP, 59.15))       # 31 slot under the window
        conc.append(FB(tc - 0.25, tc + 0.25, N_BACK, f, 59.85, 60.20))
        white.append(FB(tc - 0.25, tc + 0.25, N_BACK, f - 0.04, 59.15, 59.65))         # 30 top window: louvred panel
        for k in range(3):                                                             # louvre slats
            zz = 59.24 + 0.13 * k
            white.append(FB(tc - 0.22, tc + 0.22, f - 0.04, f - 0.02, zz, zz + 0.04))
        glass.append(FB(tc - 0.25, tc + 0.25, N_BACK, f - 0.03, 59.65, 59.85))         # dark glazed head

    # 48 foot door under the clock (two white leaves with narrow glazed panels), recessed to n 3.44
    conc += sym(0.48, 0.58, N_BACK, N_LINTEL + 0.02, 27.55, 30.25)
    for s in (-1, 1):
        white.append(FB(min(0, s * 0.48), max(0, s * 0.48), 3.35, 3.44, 27.55, 30.25))
        tcx = s * 0.24
        glass.append(FB(tcx - 0.095, tcx + 0.095, 3.44, 3.45, 29.35, 30.08))
        white += [FB(tcx - 0.20, tcx - 0.095, 3.44, 3.46, 29.30, 30.13),                # glazed panel frame
                  FB(tcx + 0.095, tcx + 0.20, 3.44, 3.46, 29.30, 30.13)]
        white.append(FB(tcx - 0.15, tcx + 0.15, 3.44, 3.46, 28.05, 28.75))             # lower raised panel
    # 49 foot side windows (two stacked narrow panes) in the brick, with a thin sill
    for tc in (-FOOT_SIDE, FOOT_SIDE):
        conc.append(FB(tc - 0.42, tc + 0.42, N_BACK, 3.70, 28.10, 28.25))
        white.append(FB(tc - 0.255, tc + 0.255, 3.35, 3.44, 28.25, 30.25))
        white += [FB(tc - 0.255, tc - 0.14, 3.44, 3.47, 28.25, 30.25),
                  FB(tc + 0.14, tc + 0.255, 3.44, 3.47, 28.25, 30.25),
                  FB(tc - 0.14, tc + 0.14, 3.44, 3.47, 29.15, 29.35)]
        glass.append(FB(tc - 0.14, tc + 0.14, 3.44, 3.45, 29.35, 30.08))
        glass.append(FB(tc - 0.14, tc + 0.14, 3.44, 3.45, 28.45, 29.15))

    # 50 / 51 / 53(top) foot balcony: bowed slab with rounded nosing, brick box, end posts, iron railing
    for z0, z1, ins in ((27.33, 27.37, 0.07), (27.37, 27.53, 0.0), (27.53, 27.57, 0.07)):
        conc.append(ext(balc_face(ins, N_BRICK), z0, z1))
    brick.append(ext(balc_face(0.10, N_BRICK), Z0, 27.33))
    for s in (-1, 1):                                                                   # round-fronted posts
        conc.append(FB(s * 1.12 - 0.10, s * 1.12 + 0.10, 5.65, 5.85, Z0, 28.65))
        conc.append(CYL(s * 1.12, 5.85, Z0, 0.10, 28.65 - Z0))
    iron += balcony_railing()
    # 32 plain band over the frames, 33 frieze base fillet, 34 fluted frieze: 11 broad ribs (photos 0 / 3, mesh)
    conc.append(FB(-2.31, 2.31, N_BACK, 3.80, 60.40, 60.80))
    conc.append(FB(-2.31, 2.31, N_BACK, FRIEZE_N + 0.05, 60.80, 60.95))
    for j in range(11):
        tc = 0.42 * (j - 5)
        conc.append(FB(tc - 0.165, tc + 0.165, FRIEZE_N - 0.02, FRIEZE_N + 0.15, 61.10, 61.95))
        conc.append(ycyl(tc, FRIEZE_N - 0.02, 61.10, 0.165, 0.17))
        conc.append(FB(tc - 0.165, tc + 0.165, FRIEZE_N - 0.02, FRIEZE_N + 0.05, 60.95, 61.10))
    # 38 side scroll consoles flanking the frieze (mesh plateau |t| 2.32-2.92): plain volute, convex bottom curl
    sp = [(3.95, 60.45), (4.05, 60.75), (4.20, 60.95), (4.32, 61.15), (4.40, 61.4), (4.48, 61.7), (4.56, 62.0),
          (4.63, 62.3), (4.75, 62.6), (4.82, 63.0), (4.82, CROWN0)]
    spp = sp + [(3.6, CROWN0), (3.6, 60.45)]
    conc.append(prof(spp, 2.32, 2.92))
    conc.append(prof(spp, -2.92, -2.32))
    return brick, conc, glass, gblock, white, iron


def balcony_railing():
    """Iron railing with square-scroll panels: bowed front between the end posts, sides back to the wall."""
    def run(L, npan):
        out = [B(0, 0, 1.05, L, 0.035, 0.05), B(0, 0, 0.05, L, 0.025, 0.04)]   # top and bottom rails
        w = L / npan
        for i in range(npan + 1):
            out.append(B(-L / 2 + i * w, 0, 0.0, 0.04, 0.04, 1.1))           # posts
        for i in range(npan):
            cx = -L / 2 + (i + 0.5) * w
            for (a, zc, h) in ((w * 0.36, 0.58, 0.72), (w * 0.2, 0.58, 0.4)):  # two nested squares
                out += [B(cx - a, 0, zc - h / 2, 0.02, 0.02, h), B(cx + a, 0, zc - h / 2, 0.02, 0.02, h),
                        B(cx, 0, zc - h / 2, 2 * a, 0.02, 0.02), B(cx, 0, zc + h / 2 - 0.02, 2 * a, 0.02, 0.02)]
            out.append(B(cx, 0, 0.09, 0.02, 0.02, 0.29))                     # scroll stems to the rails
            out.append(B(cx, 0, 0.94, 0.02, 0.02, 0.11))
            out.append(B(cx - w * 0.2, 0, 0.58, 0.02, 0.02, 0.2 - 0.02))     # spiral inner hook
            out.append(B(cx - w * 0.1, 0, 0.58, w * 0.2, 0.02, 0.02))
        return out
    z = 27.57
    out = []
    ts = [-1.02, -0.52, 0.0, 0.52, 1.02]
    pts = list(zip(ts, (5.85, 5.88, 5.90, 5.88, 5.85)))                 # nearly straight front (mesh)
    for (ta, na), (tb, nb) in zip(pts, pts[1:]):                         # front chords following the bow
        L = math.hypot(tb - ta, nb - na)
        ang = math.degrees(math.atan2(nb - na, tb - ta))
        out += [bd.Pos((ta + tb) / 2 * M, (na + nb) / 2 * M, z * M) * bd.Rot(0, 0, ang) * s for s in run(L, 1)]
    for sx in (-1, 1):                                                   # sides from the wall to the end posts
        n0, n1 = N_BRICK, 5.65
        out += [bd.Pos(sx * 1.12 * M, (n0 + n1) / 2 * M, z * M) * bd.Rot(0, 0, 90) * s for s in run(n1 - n0, 2)]
    return out


def lamp_bar():
    """52 lamp bar along the balcony top with two lamps (all four faces, mesh)."""
    # on the railing top line in front of the side windows (mesh n 5.65-5.95, photo 0)
    out = [rod((-1.85, 5.75, 28.62), (1.85, 5.75, 28.62), 0.025)]
    for tc in (-1.75, 1.75):
        out.append(rod((tc, 5.70, 28.62), (tc, 5.70, 28.50), 0.015))
        out.append(CYL(tc, 5.70, 28.20, 0.10, 0.30))
        out.append(bd.Pos(tc * M, 5.70 * M, 28.50 * M) * bd.Cone(0.14 * M, 0.03 * M, 0.10 * M, align=(C, C, MIN)))
    for s in (-1, 1):                                                    # stays back to the brick
        out.append(rod((s * 1.85, 5.75, 28.62), (s * 2.0, N_BRICK, 28.95), 0.02))
    return out


# ================================================================= clock (one face, +Y)
def clock_face():
    iron, white = [], []
    cz = CLOCK_ZC

    def P(u, v, a):
        """(radial u, perpendicular v) at clock angle a (clockwise from 12, seen from outside) -> (t, z)."""
        r = math.radians(a)
        e = (-math.sin(r), math.cos(r))
        p = (math.cos(r), math.sin(r))
        return (u * e[0] + v * p[0], cz + u * e[1] + v * p[1])

    for R, w in ((1.92, 0.08), (1.40, 0.06)):                                        # 40 / 41 iron rings
        ring = bd.Pos(0, cz * M) * (bd.Circle((R + w / 2) * M) - bd.Circle((R - w / 2) * M))
        iron.append(plate_face(ring, 3.84, 3.92))
    for k in range(12):                                                               # 42 / 43 markers
        a = 30 * k
        if k % 3 == 0:
            r0, r1, w = 1.42, 2.05, 0.24
            pts = [(r0, 0), (r0 + 0.12, -w / 2), (r1 - 0.12, -w / 2), (r1, 0), (r1 - 0.12, w / 2), (r0 + 0.12, w / 2)]
        else:
            r0, r1, w = 1.45, 2.03, 0.17
            pts = [(r0, -w / 2), (r1, -w / 2), (r1, w / 2), (r0, w / 2)]
        white.append(plate([P(u, v, a) for u, v in pts], 3.92, 3.97))
    # 44 hands (about 10:45), 45 centre boss
    hour = [(-0.2, -0.06), (0.3, -0.10), (1.30, -0.08), (1.48, 0), (1.30, 0.08), (0.3, 0.10), (-0.2, 0.06)]
    minute = [(-0.55, -0.09), (-0.35, -0.06), (1.88, -0.08), (2.03, 0), (1.88, 0.08), (-0.35, 0.06), (-0.55, 0.09)]
    white.append(plate([P(u, v, 322.5) for u, v in hour], 3.97, 4.01))
    white.append(plate([P(u, v, 270.0) for u, v in minute], 4.01, 4.05))
    white.append(ycone(0, 4.05, cz, 0.20, 0.0, 0.35))
    iron.append(ycyl(0, 3.58, cz, 0.05, 0.47))                                       # spindle
    for k in range(12):                       # 46 anchor studs just outside each marker, standoffs hidden under it
        t, z = P(2.20, 0, 30 * k)
        iron.append(ycyl(t, N_BRICK, z, 0.045, 0.30))
        t, z = P(1.75, 0, 30 * k)
        iron.append(ycyl(t, N_BRICK, z, 0.025, 0.34))
    return iron, white


# ================================================================= corner (+X, +Y) column and console
def drip_collar(cx, cy, z0, z1, r):
    """Collar sleeve with a flat top and a rolled drip lip at its lower edge (photos 0 / 1 / 2)."""
    return [CYL(cx, cy, z0 + 0.03, r, z1 - z0 - 0.03),
            CYL(cx, cy, z0, r + 0.04, 0.07),
            bd.Pos(cx * M, cy * M, (z0 + 0.035) * M) * bd.Torus((r + 0.03) * M, 0.04 * M)]


def corner():
    conc = []
    cx, cy = COL
    s2 = math.sqrt(0.5)
    # 11 cushion ring, 10 straight fluted drum pedestal, smooth shoulder into the column
    conc.append(CYL(cx, cy, Z0 - 0.05, 0.85, 0.35))
    conc.append(CYL(cx, cy, 27.30, 0.80, 0.08))
    n_lobes = 10
    faces = []
    for z in (27.38, 29.9):
        pts = []
        for i in range(8 * n_lobes):
            a = 2 * math.pi * i / (8 * n_lobes)
            r = 0.70 - 0.03 * max(0.0, math.cos(n_lobes * a)) ** 4          # broad drum, narrow shallow flutes
            pts.append(((cx + r * math.cos(a)) * M, (cy + r * math.sin(a)) * M))
        faces.append(bd.Pos(0, 0, z * M) * bd.make_face(bd.Polyline(*pts, close=True)))
    conc.append(bd.loft(faces, ruled=True))
    conc.append(bd.Pos(cx * M, cy * M, 29.9 * M) * bd.scale(bd.Sphere(M), by=(0.70, 0.70, 0.38)))   # shoulder
    # 8 plain column with collar rings
    conc.append(CYL(cx, cy, 30.0, 0.32, 36.8 - 30.0))
    conc.append(CYL(cx, cy, 36.8, 0.27, 54.0 - 36.8))
    for z0, z1 in ((33.10, 33.35), (36.20, 36.45), (39.10, 39.40), (42.15, 42.45), (45.15, 45.45),
                   (48.10, 48.40), (51.00, 51.35)):
        rc = 0.32 if z1 < 36.8 else 0.27
        conc += drip_collar(cx, cy, z0, z1, rc + 0.08)
        # tie blocks to the ribs of both faces
        conc.append(B((T_B1 - 0.02 + cx) / 2, cy, z0, cx - T_B1 + 0.02, 0.5, z1 - z0))
        conc.append(B(cx, (T_B1 - 0.02 + cy) / 2, z0, 0.5, cy - T_B1 + 0.02, z1 - z0))
    # 14 drip collar under the bundle; each reed starts with a rounded foot on it (photo 2)
    conc += drip_collar(cx, cy, 54.0, 54.30, 0.36)
    conc.append(CYL(cx, cy, 54.30, 0.32, 0.25))
    for k in range(7):
        a = math.radians(45 - 135 + 45 * k)
        conc.append(ellipsoid(cx + 0.40 * math.cos(a), cy + 0.40 * math.sin(a), 54.50, 0.10, 0.10, 0.22))
    # 15 / 16 reeded bundle (mesh: +0.22 m in radius over the plain column), rounded reed tops
    conc.append(CYL(cx, cy, 54.55, 0.38, 60.75 - 54.55))
    for k in range(7):
        a = math.radians(45 - 135 + 45 * k)                                   # 270 deg, facing outwards
        x, y = cx + 0.40 * math.cos(a), cy + 0.40 * math.sin(a)
        conc.append(CYL(x, y, 54.55, 0.10, 60.80 - 54.55))
        conc.append(ellipsoid(x, y, 60.80, 0.10, 0.10, 0.15))
    conc.append(CYL(cx, cy, 60.75, 0.46, 0.20))
    # 9 solid core between rib B and the column (1928 plan niveaux II; mesh n 3.6-4.0 at t 3.05-3.25),
    #   chamfered at diagonal 4.80 so the column (front d 4.85+) stays proud
    fill = [(2.90, 2.90), (3.60, 2.90), (3.60, 3.19), (3.19, 3.60), (2.90, 3.60)]
    conc.append(ext(bd.make_face(bd.Polyline(*[(x * M, y * M) for x, y in fill], close=True)), Z0, 60.9))
    # 37 main corner console: quarter-round from d 5.0 (60.95) to 5.45 (62.0), stepped blocks above
    pts = [(4.5, 60.95)]
    for k in range(0, 9):
        th = math.radians(10 * k)
        pts.append((5.0 + 0.45 * math.sin(th), 60.95 + 1.05 * (1 - math.cos(th))))
    pts += [(5.45, 62.0), (5.45, 62.45), (4.5, 62.45)]
    conc.append(diag_prof(pts, 0.9))
    # stepped blocks 62.45 - 62.95: two 0.3 wide fins to 5.50, centre recessed to 5.35
    for off in (-0.3, 0.3):
        c = bd.Vector(5.0 * s2 + off * s2, 5.0 * s2 - off * s2, 0)
        conc.append(bd.Pos(c.X * M, c.Y * M, 62.45 * M) * bd.Rot(0, 0, 45)
                    * bd.Pos(0.25 * M, 0, 0) * bd.Box(0.5 * M, 0.3 * M, 0.5 * M, align=(C, C, MIN)))
    conc.append(diag_prof([(4.5, 62.45), (5.35, 62.45), (5.35, 62.95), (4.5, 62.95)], 0.3))
    return conc


# ================================================================= assembly
def shaft_parts():
    brick, conc, glass, gblock, white, iron = face_grid()
    brick, conc, glass, gblock, white, iron = (rot4(x) for x in (brick, conc, glass, gblock, white, iron))
    c_iron, c_white = clock_face()
    clock = rot4(c_white)
    iron += rot4(c_iron)
    iron += rot4(lamp_bar())
    conc += rot4(corner())
    # concrete core behind the recessed joinery (n 3.30), chamfered at the corners so the columns stay engaged
    conc.append(ext(octo_face(3.30, 0.30), Z0, 61.0))
    # frieze / cornice core and cornice (35): fascia 4.35 -> 4.45, flat soffit, corners at diag radius 5.3-5.45
    conc.append(ext(octo_face(FRIEZE_N, 0.9), 60.80, CROWN0))
    # cornice as a stepped cove (mesh 4.03 at 62.0 -> 4.31 at 62.6 -> 4.45 at 62.9)
    conc.append(ext(octo_face(4.12, 1.2), 62.05, 62.35))
    conc.append(ext(octo_face(4.28, 1.2), 62.35, 62.65))
    conc.append(ext(octo_face(4.38, 1.2), 62.65, 62.85))
    conc.append(ext(octo_face(4.47, 1.2), 62.85, CROWN0))
    return brick, conc, glass, gblock, clock, white, iron


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b, c, g, gb, cl, w, ir = shaft_parts()
    return [('shaft_brick', BRICK, b), ('shaft_concrete', CONCRETE, c), ('shaft_windows', GLASS, g),
            ('shaft_glass_blocks', GLASSBLOCK, gb), ('clock_dials', CLOCK, cl), ('shaft_joinery', CLOCK, w),
            ('shaft_iron', IRON, ir)]


@model
def beffroi_v2_shaft():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_shaft")


if __name__ == "__main__":
    beffroi_v2_shaft()
