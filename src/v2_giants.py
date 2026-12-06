"""Beffroi de Lille v2: GIANTS (W corner, 0 - 6.5 m): Lydéric and Phinaert on the corner column.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_giants.py

Sources (research/v2/giants.md): 1928 elevation of the SW (-X) face, 1:100, and the freehand study of
the same column seen along the W diagonal drawn beside it (ground "24.08"). Photos only show the column
base behind trees; the MEL mesh is canopy at this corner, so nothing here is fitted to it.

ONE fluted column stands on the W corner diagonal, centred on the W pier axis C = (-6.20, 6.20). Its
capital is a sculpted group, the two giants of the Lille legend (z 3.95-6.45), who carry the corner pier
like atlantes. Column heights and the group silhouettes are measured on the drawing. Poses, attributes and
which giant stands on which side are guessed: Lydéric (sword, shield, helmet) in front of the SW face,
Phinaert (beard, club) in front of the NW face. Style: Sarrabezolles carved directly in setting concrete,
so every body part is a faceted, ruled loft or a square-section bar, with no smooth anatomy.

Coordinates used here: d = outward W diagonal (-0.707, 0.707); s = toward the S corner (-0.707, -0.707);
a point "t along s, k along d" is C + t*s + k*d (the diagonal study gives t, the SW elevation gives h = -y).

Interface with v2_base (not done here, see interface_cuts()): the W corner pier and the brick corner must be
notched (x < -5.40 and y > 5.40) up to 6.45 m, except the SW-side inner pier strip (y 5.40..5.92) that starts
at 5.35 m, and the 1.2 m plinth band cut (x < -5.34 and y > 5.34), so the column stands free in a re-entrant
corner. Plinth on the pier axis (-6.20, 6.20); group anchored at G = (-6.15, 6.15) (drawn silhouettes).

Column AS BUILT (photo Beffroi_Hôtel_Ville_Lille_3.jpg, W corner seen from SW): a slender fluted shaft
(dia ~0.56) on a double-torus base ~0.74 wide, axis at h -6.50, i.e. (-6.50, 6.50). The 1928 drawing has
a dia 1.27 shaft on axis -6.15; set AS_BUILT = False to get the drawn column back.
"""
import math

import build123d as bd
from v2_common import (
    model, M, C, MIN, CONCRETE, B, CYL, rod, groups, octo_face, ext,
)

AS_BUILT = True                           # column after photo 3 (True) or the 1928 drawing (False)
GX, GY = -6.15, 6.15                      # group anchor: drawn column axis h -6.15 (all group silhouettes)
CX, CY = (-6.50, 6.50) if AS_BUILT else (GX, GY)   # column axis
SC = 0.28 / 0.635 if AS_BUILT else 1.0    # radial scale of the column relative to the drawing
PX, PY = -6.20, 6.20                      # plinth centre = W pier axis (the only feature drawn at -6.20)
NOTCH = 5.40                              # re-entrant notch walls x = -5.40, y = 5.40
SPLIT = 5.92                              # SW side: pier strip y 5.40..5.92 comes down to PIER_IN
PIER_IN = 5.35
R2 = math.sqrt(0.5)
S_DIR = (-R2, -R2)                        # toward the S corner (in front of the SW face)
D_DIR = (-R2, R2)                         # outward along the W diagonal
GROUP0, GROUP1 = 3.95, 6.45               # sculpted group above the abacus, up to the pier foot
PIER0 = 6.45                              # the W corner pier starts here (v2_base interface)


# ================================================================= local helpers
def P(t, k, z):
    """World point (m) at t along s and k along d from the column axis, height z."""
    return (GX + t * S_DIR[0] + k * D_DIR[0], GY + t * S_DIR[1] + k * D_DIR[1], z)


def _sec(w, d, z, cx=0.0, cy=0.0, ch=0.3, n_pleat=0, pleat=0.0):
    """Closed polygon (m) at height z: w wide along y, d deep along x. Plain: rectangle with
    45-degree chamfers (ch = fraction of the half sizes). Pleated: 2*n_pleat points on an ellipse
    with every other point pulled in by `pleat` (V folds)."""
    a, b = d / 2, w / 2
    if n_pleat:
        pts = []
        for i in range(2 * n_pleat):
            ang = math.pi * i / n_pleat
            r = 0.0 if i % 2 == 0 else pleat
            pts.append((cx + (a - r) * math.cos(ang), cy + (b - r) * math.sin(ang), z))
    else:
        ca, cb = a * ch, b * ch
        pts = [(cx + a, cy - b + cb), (cx + a, cy + b - cb), (cx + a - ca, cy + b), (cx - a + ca, cy + b),
               (cx - a, cy + b - cb), (cx - a, cy - b + cb), (cx - a + ca, cy - b), (cx + a - ca, cy - b)]
        pts = [(x, y, z) for x, y in pts]
    return bd.Wire.make_polygon([bd.Vector(*p) * M for p in pts], close=True)


def loft(secs):
    """Ruled (faceted) loft through sections given as kwargs dicts for _sec."""
    return bd.Solid.make_loft([_sec(**s) for s in secs], ruled=True)


def bar(p0, p1, w):
    """Square-section bar (faceted limb) from p0 to p1 (m)."""
    v0, v1 = bd.Vector(*p0) * M, bd.Vector(*p1) * M
    dv = v1 - v0
    pl = bd.Plane(origin=v0, z_dir=dv.normalized())
    return pl.location * bd.Box(w * M, w * M, dv.length, align=(C, C, MIN))


def knot(p, w):
    """Chamfered cube (joint, hand, fist) centred at p (m)."""
    b = bd.Box(w * M, w * M, w * M)
    b = bd.chamfer(b.edges(), w * 0.22 * M)
    return bd.Pos(*(bd.Vector(*p) * M)) * bd.Rot(0, 0, 45) * b


def cone(p0, p1, r0, r1):
    v0, v1 = bd.Vector(*p0) * M, bd.Vector(*p1) * M
    dv = v1 - v0
    return bd.Solid.make_cone(r0 * M, r1 * M, dv.length, bd.Plane(origin=v0, z_dir=dv.normalized()))


def ring(r, z0, z1, fillet=0.0):
    c = CYL(CX, CY, z0, r, z1 - z0)
    if fillet:
        c = bd.fillet(c.edges().filter_by(bd.GeomType.CIRCLE), fillet * M)
    return c


def lens_face(w, h, n=14):
    """Pointed oval (almond / kite) in the local XZ plane, w wide, h tall, centred at the origin."""
    pts = []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        pts.append((w / 2 * (1 - u * u) ** 0.8, h / 2 * u))
    pts += [(-x, z) for x, z in reversed(pts[1:-1])]
    return bd.make_face(bd.Polyline(*[(x * M, 0, z * M) for x, z in pts], close=True))


def place_vertical(face, centre, normal_deg, depth):
    """Extrude a local-XZ face `depth` along its normal (model angle normal_deg) and place it."""
    sol = bd.extrude(face, depth * M, dir=(0, -1, 0))        # local -Y = normal
    return bd.Pos(*(bd.Vector(*centre) * M)) * bd.Rot(0, 0, normal_deg + 90) * sol


# ================================================================= column (0 - 3.95)
def fluted_shaft(z0, z1, r=0.635, n=16, width=0.20, depth=0.04):
    """Shaft with n concave flutes: one extrusion of a lobed profile."""
    rf = (width ** 2 / 4 + depth ** 2) / (2 * depth)          # flute cutter radius
    rc = r - depth + rf
    prof = bd.Circle(r * M)
    for k in range(n):
        a = math.radians(360 / n * k)
        prof -= bd.Pos(rc * math.cos(a) * M, rc * math.sin(a) * M) * bd.Circle(rf * M)
    return bd.Pos(CX * M, CY * M, z0 * M) * bd.extrude(prof, (z1 - z0) * M)


def column():
    out = []
    # 2 plinth 0-0.40: square 1.70 with 45-degree corner chamfers (leg 0.25), rounded top edges,
    # centred on the pier axis (drawn edges h -7.05/-5.355, inner chamfer lines -6.77/-5.59)
    pl = bd.Pos(PX * M, PY * M, 0) * ext(octo_face(0.85, 0.25), 0, 0.40)
    out.append(bd.fillet(pl.edges().group_by(bd.Axis.Z)[-1], 0.10 * M))
    if AS_BUILT:                          # photo 3: base ~0.74 wide, lit shaft ~0.5 wide
        rb, rs, fw, fd = 0.37, 0.28, 0.09, 0.02
        r_neck, r_neck2, r_drum, r_band, r_aba = 0.31, 0.32, 0.36, 0.365, 0.40
    else:                                 # 1928 drawing: base 1.44, shaft 1.27, drum 1.47
        rb, rs, fw, fd = 0.72, 0.635, 0.20, 0.04
        r_neck, r_neck2, r_drum, r_band, r_aba = 0.68, 0.70, 0.735, 0.745, 0.74
    # 3-4 base (photo 3): two stacked convex tori of similar height split by a dark groove, the lower
    # one wider; a low seating ring on the plinth below, a fillet ring above, flutes from 0.80
    out.append(ring(rb - 0.02, 0.40, 0.45))
    out.append(ring(rb, 0.45, 0.60, fillet=0.07))
    out.append(ring(0.90 * rb, 0.60, 0.63))
    out.append(ring(0.90 * rb, 0.63, 0.78, fillet=0.07))
    out.append(ring(rs + 0.01, 0.78, 0.80))
    # 5-6 fluted shaft, 16 flutes
    out.append(fluted_shaft(0.80, 2.95, r=rs, width=fw, depth=fd))
    out.append(ring(rs, 2.95, 3.00))
    # 7-8 necking astragal and second neck ring
    out.append(ring(r_neck, 3.00, 3.10, fillet=0.045 * SC))
    out.append(ring(r_neck2, 3.10, 3.15))
    # 9 capital drum, rounded lower edge
    bell = bd.Pos(CX * M, CY * M, 3.15 * M) * bd.Cylinder(r_drum * M, 0.60 * M, align=(C, C, MIN))
    out.append(bd.fillet(bell.edges().sort_by(bd.Axis.Z)[0:1], 0.08 * SC * M))
    # 10 reeds continuing the flute fillets; 11 pendant drips between them, hanging from 3.30
    rr, rd = r_drum - 0.005, r_drum - 0.007
    for k in range(16):
        a = math.radians(22.5 * k + 11.25)
        ca, sa = math.cos(a), math.sin(a)
        out.append(rod((CX + rr * ca, CY + rr * sa, 3.20), (CX + rr * ca, CY + rr * sa, 3.75), 0.025 * SC))
        a2 = math.radians(22.5 * k)
        c2, s2 = math.cos(a2), math.sin(a2)
        ln = 0.30 if k % 2 == 0 else 0.20
        out.append(rod((CX + rd * c2, CY + rd * s2, 3.60 - ln), (CX + rd * c2, CY + rd * s2, 3.60), 0.02 * SC))
        out.append(bd.Pos((CX + rd * c2) * M, (CY + rd * s2) * M, (3.60 - ln) * M) * bd.Sphere(0.022 * SC * M))
    out.append(ring(r_band, 3.28, 3.32))                      # band the drips hang from
    # 12 abacus band with incised lines at 3.77 and 3.86 (drawn rows, zE)
    out.append(ring(r_aba, 3.75, 3.76))
    out.append(ring(r_aba - 0.015, 3.76, 3.78))
    out.append(ring(r_aba, 3.78, 3.85))
    out.append(ring(r_aba - 0.015, 3.85, 3.87))
    out.append(ring(r_aba, 3.87, 3.95))
    return out


# ================================================================= sculpted group (3.95 - 6.45)
def figure_body(side, bearded, wing=1.0):
    """One giant in a local frame: origin at the foot centre on the figure plinth, facing +X.
    side = +1 when the figure's outer side (away from the diagonal) is local +Y (figure S), -1 for N.
    wing scales how far the outer cloak wing swings out from the shoulder."""
    z0 = 4.15
    o, i = side, -side                                       # outer / inner sign along local y
    out = []
    # 19 legs (ankle 0.14 -> knee 0.17 -> thigh 0.20 wide, 0.22 deep), stance 0.30, outer leg forward
    for sgn, fwd in ((o, 0.06), (i, -0.02)):
        y = 0.15 * sgn
        out.append(loft([dict(w=0.14, d=0.16, z=z0 + 0.08, cx=fwd, cy=y),
                         dict(w=0.17, d=0.20, z=4.55, cx=fwd * 0.6, cy=y),
                         dict(w=0.20, d=0.22, z=4.95, cx=0.0, cy=y * 0.8)]))
        foot = B(0, 0, z0, 0.30, 0.13, 0.10)
        out.append(bd.Pos((fwd + 0.06) * M, y * M, 0) * bd.chamfer(foot.edges().group_by(bd.Axis.Z)[-1], 0.04 * M))
    # 20 tunic / cloak skirt: pleated loft (V folds 0.08-0.10 deep), flares toward the hem
    out.append(loft([dict(w=0.70, d=0.60, z=4.30, n_pleat=8, pleat=0.10),
                     dict(w=0.66, d=0.50, z=4.90, n_pleat=8, pleat=0.08),
                     dict(w=0.60, d=0.45, z=5.40, n_pleat=8, pleat=0.06)]))
    # 22 torso (waist 0.42 -> chest 0.55, 0.32 deep) and belt
    out.append(loft([dict(w=0.42, d=0.28, z=5.38),
                     dict(w=0.55, d=0.32, z=5.78, cx=0.02),
                     dict(w=0.58, d=0.32, z=5.92)]))
    out.append(loft([dict(w=0.48, d=0.34, z=5.40), dict(w=0.48, d=0.34, z=5.45)]))
    # 23 shoulder cape 0.75 x 0.35, chamfered
    out.append(loft([dict(w=0.62, d=0.33, z=5.85, ch=0.4),
                     dict(w=0.75, d=0.36, z=5.96, ch=0.35),
                     dict(w=0.48, d=0.28, z=6.05, ch=0.45)]))
    # 21 cloak back drape: pleated slab behind, shifted toward the diagonal, shoulders to 4.15
    out.append(loft([dict(w=0.84, d=0.16, z=z0, cx=-0.24, cy=i * 0.12, n_pleat=7, pleat=0.05),
                     dict(w=0.76, d=0.14, z=5.10, cx=-0.22, cy=i * 0.10, n_pleat=7, pleat=0.05),
                     dict(w=0.70, d=0.12, z=6.00, cx=-0.18, cy=i * 0.06, n_pleat=7, pleat=0.04)]))
    # outer cloak wing: the cloak swings out from the outer shoulder and fills the group outline
    # (diagonal study: t +/-1.0..1.1 at z 5.6; SW elevation: outer edge -0.75..-0.83 from 4.6 to 5.5)
    out.append(loft([dict(w=0.30, d=0.22, z=6.00, cx=-0.10, cy=o * 0.30 * wing, n_pleat=5, pleat=0.04),
                     dict(w=0.46, d=0.20, z=5.55, cx=-0.08, cy=o * 0.46 * wing, n_pleat=5, pleat=0.07),
                     dict(w=0.52, d=0.18, z=4.95, cx=-0.10, cy=o * 0.48 * wing, n_pleat=5, pleat=0.08),
                     dict(w=0.36, d=0.16, z=4.30, cx=-0.12, cy=o * 0.25, n_pleat=5, pleat=0.07)]))
    # 24 neck and head, head shifted 0.1 toward the column axis (inner side)
    hy = i * 0.10
    out.append(bd.Pos(0, hy * M, 6.00 * M) * bd.Cylinder(0.08 * M, 0.10 * M, align=(C, C, MIN)))
    # 25-26 heads: only the measured masses (no source for beard, hair, crest or nasal details)
    if bearded:                                               # Phinaert: bushy head 0.32 wide
        out.append(loft([dict(w=0.30, d=0.30, z=6.06, cy=hy, ch=0.35),
                         dict(w=0.32, d=0.32, z=6.25, cy=hy, ch=0.4),
                         dict(w=0.24, d=0.26, z=6.42, cy=hy, ch=0.45)]))
    else:                                                     # Lydéric: close helmet, up to the pier foot
        out.append(loft([dict(w=0.22, d=0.25, z=6.08, cy=hy, ch=0.35),
                         dict(w=0.24, d=0.27, z=6.24, cy=hy, ch=0.4),
                         dict(w=0.22, d=0.24, z=6.32, cy=hy, ch=0.45)]))
        out.append(loft([dict(w=0.28, d=0.29, z=6.28, cy=hy, ch=0.45),
                         dict(w=0.20, d=0.22, z=6.41, cy=hy, ch=0.5)]))
    return out


def placed(shapes, foot, heading):
    loc = bd.Pos(foot[0] * M, foot[1] * M, 0) * bd.Rot(0, 0, heading)
    return [loc * s for s in shapes]


def local_to_world(foot, heading, x, y, z):
    a = math.radians(heading)
    return (foot[0] + x * math.cos(a) - y * math.sin(a), foot[1] + x * math.sin(a) + y * math.cos(a), z)


def group_sculpture():
    out = []
    # 13 figure plinth: faceted slab 1.5 along s x 1.0 along d, centred on C (SW outer edge h -6.94)
    base = loft([dict(w=1.50, d=1.00, z=3.95, ch=0.40), dict(w=1.40, d=0.95, z=4.15, ch=0.4)])
    out.append(bd.Pos(*(bd.Vector(*P(0, 0, 0)) * M)) * bd.Rot(0, 0, 135) * base)

    # 17-18 the two figures (feet 0.45 either side of the diagonal, 0.1 outward of C)
    # The SW elevation and the diagonal study agree on figure N (in the plane of both views) but not on
    # figure S: the study puts its outer mass at t +1.0..1.3, the elevation keeps it within h +0.2..0.7 above
    # 5.0 m. Both hold only if figure S stands further out (k 0.30) and is turned toward W (heading 125,
    # bearing ~282, not the ~250 first proposed), so its outer side projects toward the SW viewer.
    # Above 5.40 the SW elevation keeps the group's interior edge at h >= -5.92 (pier grooves h -5.87/-5.80
    # unbroken down to 5.35), so figure S stands a little toward the diagonal, its wing swings out less,
    # and whatever still reaches y < 5.92 above 5.40 is trimmed flat against that line (see clip below).
    foot_s, foot_n = P(0.38, 0.40, 0)[:2], P(-0.45, 0.1, 0)[:2]
    head_s, head_n = 125.0, 112.5                            # model angles (bearings ~282 / ~295)
    fig_s = placed(figure_body(+1, bearded=False, wing=0.6), foot_s, head_s)
    out += placed(figure_body(-1, bearded=True, wing=0.8), foot_n, head_n)

    # filler mass between the figures (dark voids of the drawing) carrying the central almond (33)
    mid = loft([dict(w=0.50, d=0.55, z=4.15, ch=0.3, n_pleat=0), dict(w=0.40, d=0.50, z=5.30, ch=0.35),
                dict(w=0.56, d=0.50, z=6.10, ch=0.3)])
    out.append(bd.Pos(*(bd.Vector(*P(0, -0.02, 0)) * M)) * bd.Rot(0, 0, 135) * mid)
    out.append(place_vertical(lens_face(0.25, 1.0), P(-0.15, 0.28, 5.50), 135, 0.10))

    # 27 raised outer arms (atlas pose): shoulder -> elbow at t +/-1.25..1.30 (z 6.0-6.15) -> hand under the pier
    sh_s = local_to_world(foot_s, head_s, -0.02, 0.33, 5.93)
    sh_n = local_to_world(foot_n, head_n, -0.02, -0.33, 5.93)
    # figure S elbow comes forward (k 1.0) so that the SW elevation and the diagonal study (t +1.30) both
    # hold; figure N's elbow lies almost in the plane of both views (k -0.10, SW outer lobe h -7.05).
    # Elbows at z 5.98 with 0.20 knots: the diagonal study is at full width (+/-1.2) from z 5.9.
    # Hands under the pier: S at y >= 6.20 (SW elevation blank inside h -6.27 above 6.15), N at t -0.65.
    for dst, sh, el, hd in ((fig_s, sh_s, P(1.26, 1.00, 5.98), P(0.40, 0.50, 6.36)),
                            (out, sh_n, P(-1.28, -0.10, 5.98), P(-0.65, 0.20, 6.36))):
        dst.append(bar(sh, el, 0.13))
        dst.append(bar(el, hd, 0.12))
        dst.append(knot(el, 0.20))
        dst.append(knot(hd, 0.16))
        dst.append(B(hd[0], hd[1], hd[2], 0.14, 0.14, 6.45 - hd[2]))   # palm against the pier foot

    # 31 Lydéric's sword, point down, in front of the diagonal: blade 5.30-6.35, crossguard 6.35,
    # grip ending under the pier at 6.45 (no pommel: none drawn on the SW elevation)
    sw = P(0.03, 0.86, 0)
    a = math.radians(135)
    blade = bd.Pos(sw[0] * M, sw[1] * M, 5.30 * M) * bd.Rot(0, 0, 45) * \
        bd.Box(0.07 * M, 0.02 * M, 1.05 * M, align=(C, C, MIN))
    out.append(blade)
    out.append(bd.Pos(sw[0] * M, sw[1] * M, 5.18 * M) * bd.Rot(0, 0, 45) *
               bd.Cone(0.002 * M, 0.035 * M, 0.12 * M, align=(C, C, MIN)))      # point
    out.append(bd.Pos(sw[0] * M, sw[1] * M, 6.33 * M) * bd.Rot(0, 0, 45) *
               bd.Box(0.25 * M, 0.04 * M, 0.04 * M, align=(C, C, MIN)))      # crossguard
    out.append(CYL(sw[0], sw[1], 6.37, 0.025, 0.08))          # grip
    # Lydéric's inner hand rests on the crossguard
    sh_si = local_to_world(foot_s, head_s, 0.0, -0.30, 5.92)
    el_si = P(0.25, 0.65, 5.80)
    hd_si = (sw[0] + 0.05 * math.cos(a), sw[1] + 0.05 * math.sin(a), 6.24)
    out += [bar(sh_si, el_si, 0.12), bar(el_si, hd_si, 0.11), knot(el_si, 0.15), knot(hd_si, 0.15)]

    # 29 Lydéric's shield on the outer side, facing SW, outer edge at t ~ +1.1 (outline only)
    sc = (GX - 0.90, GY - 0.45, 4.975)
    out.append(place_vertical(lens_face(0.50, 0.85), sc, 180, 0.06))
    fig_s.append(bar(local_to_world(foot_s, head_s, 0.05, 0.32, 5.45), (sc[0] + 0.03, sc[1], 5.10), 0.11))  # shield arm
    # 30 low hand / paw at t +1.02 (diagonal study edge s +1.15) (z 4.55-4.85) holding the shield's lower point; 28 shield rim reaches t ~1.17
    paw = P(1.02, 0.24, 4.70)
    out.append(knot(paw, 0.25))
    out.append(bar((sc[0] + 0.02, sc[1], 4.62), paw, 0.10))

    # 32 Phinaert's club: butt on the plinth, head outward at t -1.0 (SW outer edge h -7.0, z 5.23-5.78:
    # the drawn almond-shaped mass 28; diagonal outer edge s ~ -1.15)
    c0, c1 = P(-0.55, 0.30, 4.20), P(-1.00, 0.05, 5.50)
    out.append(cone(c0, (c1[0], c1[1], 5.25), 0.05, 0.10))
    out.append(bd.Pos(c1[0] * M, c1[1] * M, 5.23 * M) * bd.Rot(0, 0, 30) *
               bd.chamfer(bd.Box(0.22 * M, 0.22 * M, 0.55 * M, align=(C, C, MIN)).edges(), 0.05 * M))
    # Phinaert's club hand: a fist low on the club shaft from the outer hip
    fist = (c0[0] + 0.55 * (c1[0] - c0[0]), c0[1] + 0.55 * (c1[1] - c0[1]), c0[2] + 0.55 * (5.25 - c0[2]))
    out.append(bar(local_to_world(foot_n, head_n, 0.0, -0.30, 5.45), fist, 0.11))
    out.append(knot(fist, 0.15))

    # figure S outer cloak fold (diagonal study right edge s +0.95 at z 5.4-5.8), inside y >= SPLIT
    fs = P(0.95, 0.75, 0)
    out.append(bd.Pos(fs[0] * M, fs[1] * M, 0) * loft([dict(w=0.16, d=0.16, z=5.35, ch=0.4),
                                                       dict(w=0.18, d=0.18, z=5.60, ch=0.4),
                                                       dict(w=0.14, d=0.14, z=5.85, ch=0.4)]))

    # trim figure S (and the filler) above 5.40 to the drawn interior edge y >= SPLIT: the SW-side pier
    # strip y 5.40..SPLIT starts at 5.35 (see interface_cuts)
    # and, above 6.15, to y >= 6.20 (SW elevation blank inside h -6.27 at z 6.2-6.45)
    clip = B(-6.85, (SPLIT + 4.0) / 2, PIER_IN, 4.4, SPLIT - 4.0, 1.2)
    clip2 = B(-6.85, (6.20 + 4.0) / 2, 6.15, 4.4, 2.20, 0.35)
    trimmed = []
    for sh in out + fig_s:
        bb = sh.bounding_box()
        if bb.max.Z > PIER_IN * M and bb.min.Y < SPLIT * M:
            sh = sh - clip
        if bb.max.Z > 6.15 * M and bb.min.Y < 6.20 * M:
            sh = sh - clip2
        trimmed += [x for x in sh.solids() if x.volume > 1e-9 * M ** 3]
    return trimmed



# ================================================================= side-bay corbels (interface)
def jambs():
    """40 corbel springing from the capital edge toward the side bay, on the SW face (plane x = -6.20,
    0.10 proud): back at the notch wall y 5.40 (z 4.45-4.95), top z 4.95 out to y 4.92, flat soffit at
    4.45 to y 5.32, then a convex quarter-round r 0.40 (centre y 5.32, z 4.85) up to (4.92, 4.85).
    Mirrored about the W diagonal onto the NW face. (No jamb strip below: the drawing is blank there.)"""
    xf = -6.20
    pts = [(NOTCH, 4.45), (NOTCH, 4.95), (4.92, 4.95), (4.92, 4.85)]
    n = 10
    for j in range(1, n + 1):                                 # quarter-round from (4.92, 4.85) to (5.32, 4.45)
        a = math.pi + (math.pi / 2) * j / n
        pts.append((5.32 + 0.40 * math.cos(a), 4.85 + 0.40 * math.sin(a)))
    face = bd.make_face(bd.Polyline(*[(xf * M, y * M, z * M) for y, z in pts], close=True))
    out = [bd.extrude(face, 0.10 * M, dir=(-1, 0, 0))]
    mir = bd.Plane(origin=(0, 0, 0), z_dir=(1, 1, 0))
    return out + [bd.mirror(s, about=mir) for s in out]


def interface_cuts():
    """Solids v2_base (or beffroi_v2) should subtract from the brick body, the W corner pier and the
    1.2 m plinth band (not used by parts()):
      38 re-entrant notch x < -5.40, y > 5.40 up to PIER_IN 5.35 everywhere, and up to PIER0 6.45 except
         the SW-side inner pier strip y 5.40..5.92 (its grooves h -5.87/-5.80 run unbroken down to 5.35);
         figure N fills the NW side of the notch up to 6.45, so no strip is kept there;
      41 the plinth band around the column plinth, x < -5.34, y > 5.34, z < 1.22 (the column plinth
         reaches h -5.355); subtract all three from the body, the W pier and the plinth band."""
    far = 8.0                                                 # well beyond the pier faces (6.75)

    def box(x1, y0, z0, z1):                                  # x in [-far, x1], y in [y0, far]
        return B((-far + x1) / 2, (y0 + far) / 2, z0, x1 + far, far - y0, z1 - z0)
    return [box(-NOTCH, NOTCH, -0.01, PIER_IN),
            box(-NOTCH, SPLIT, PIER_IN - 0.01, PIER0),
            box(-5.34, 5.34, -0.01, 1.22)]


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    # jambs() (the drawn quarter-round corbel) is not used: v2_base owns the side-bay console at this spot
    return [('giants column', CONCRETE, column()),
            ('giants', CONCRETE, group_sculpture())]


@model
def beffroi_v2_giants():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_giants")


if __name__ == "__main__":
    beffroi_v2_giants()
