"""Beffroi de Lille v2 as a 3D print kit (Bambu Lab P2S, PLA, 0.4 mm nozzle).

Scale: the base footprint (14.9 m over its outermost cornices) prints at 70 mm, i.e. 1:212.9;
the tower stands ~486 mm tall, so it is split into three pieces under the 250 mm height limit.
The splits follow natural horizontal lines of the building, so the joint reads as an existing edge:
  1. BASE    0     - 27.57 m  (~130 mm)  joint = top of the level-I foot balconies, where the shaft
                                          rises from the terrace (an inside corner on the shaft body)
  2. SHAFT  27.57 - 63.20 m  (~167 mm)  joint = band between the fluted shaft frieze and the crown corbel
  3. TOP    63.20 - 103.4 m  (~189 mm)  crown + spire + lantern
Each lower piece carries a keyed square tenon on its top face; the piece above has a matching socket
(0.15 mm clearance per side) with a 45-degree pyramid roof, so every piece prints upright with its
cut face on the bed and no support inside the socket. The chamfered key corner allows one orientation only.

Printability changes from v2 (min. printable feature 0.8 mm = 0.17 m at this scale):
- straight ironwork (railing bars, posts, rails, grilles) is thickened to 0.8 mm; railings print as
  solid fences, which is how they read at this scale;
- the beacon cage, crown ornament and mast become a solid lantern, a solid onion and a 1.6-1.0 mm cone;
- antennas, guy wires, downpipes and the loggia netting are left out (sub-0.5 mm, free-standing).
Run: cad run src/beffroi_print.py ; export each piece model to STL/3MF (see README).
"""
import build123d as bd
from cad import model

from v2_common import M, CONCRETE, IRON, groups
from beffroi_v2 import base, shaft, crown, spire, giants
from v2_spire import CR, DR, FR0, FR1, DTOP, dome_r
from v2_shaft import CLOCK_ZC

# ---------------------------------------------------------------- print parameters (printed mm)
FOOT = 14.9                  # m, base footprint over the outer cornices (x, y -7.45..7.45)
SIZE = 70.0                  # mm printed
S = SIZE / (FOOT * M)        # model mm -> printed mm  (1:212.9)
CUTS = (27.57, 63.20)        # m
MIN_T = 0.8 / S / M          # m, thinnest printable bar (0.8 mm printed)
CLEAR = 0.15                 # mm per side, tenon/socket clearance
TENON = ((14.0, 8.0), (12.0, 8.0))   # (side, height) mm of the tenon at each cut
KEY = 3.0                    # mm, chamfer on one tenon corner (orientation key)
LEAD = 0.6                   # mm, lead-in chamfer on the tenon top edges

DROP = {'spire_antenna', 'spire_signal', 'base_downpipes', 'crown_netting'}


def _p(mm):
    """printed mm -> model mm"""
    return mm / S


def _box_from_bb(bb, t):
    """Replace a straight bar by its bounding box, thickened to t (model mm) in thin directions."""
    dx, dy, dz = (max(v, t) for v in (bb.size.X, bb.size.Y, bb.size.Z))
    c = bb.center()
    return bd.Pos(c.X, c.Y, c.Z) * bd.Box(dx, dy, dz)


def printable_iron(shapes, z_max=None):
    """Thicken straight bars (box- or cylinder-like, fill ratio >= 0.6) to MIN_T; keep the rest as is."""
    t = MIN_T * M
    out = []
    for s in shapes:
        bb = s.bounding_box()
        if z_max is not None and bb.min.Z >= z_max * M:
            continue
        thin = min(bb.size.X, bb.size.Y, bb.size.Z) < t
        bbv = bb.size.X * bb.size.Y * bb.size.Z
        if thin and bbv > 0 and s.volume / bbv >= 0.6:
            out.append(_box_from_bb(bb, t))
        else:
            out.append(s)
    return out


def lantern_solid():
    """Solid stand-in for the beacon cage (95.92 - 100.3), crown ornament and mast."""
    r = MIN_T / 2 + 0.01
    out = [bd.Pos(0, 0, 96.10 * M) * bd.Cylinder(DR * M, (FR1 - 96.10) * M, align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,))]
    for k in range(8):                                            # cage posts over the flats
        out.append(bd.Rot(0, 0, 45 * k) * bd.Pos((CR - r) * M, 0, (95.92 + FR0) / 2 * M)
                   * bd.Box(2 * r * M, 2 * r * M, (FR0 - 95.92) * M))
    ring = bd.Cylinder(CR * M, (FR1 - FR0) * M) - bd.Cylinder((CR - 2 * r) * M, (FR1 - FR0) * M)
    out.append(bd.Pos(0, 0, (FR0 + FR1) / 2 * M) * ring)          # scroll frieze band
    zs = [FR1 + (DTOP - FR1) * i / 6 for i in range(7)]
    secs = [bd.Plane.XY.offset(z * M) * bd.Circle(dome_r(z) * M) for z in zs]
    out.append(bd.loft(secs))                                     # bell dome
    out.append(bd.Pos(0, 0, DTOP * M) * bd.Cone(0.43 * M, 0.06 * M, (101.6 - DTOP) * M,
                                                 align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,)))
    out.append(bd.Pos(0, 0, 101.55 * M) * bd.Cone(0.17 * M, 0.105 * M, (103.4 - 101.55) * M,
                                                  align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,)))
    return out


def clock_backs():
    """The v2 clock is an open iron skeleton on studs 0.26-0.47 m off the wall (1.2-2.2 mm printed),
    which would print in mid-air: a solid disc from inside the wall to just behind the rings carries it."""
    disc = bd.Pos(0, 3.40 * M, CLOCK_ZC * M) * bd.Rot(-90, 0, 0) * bd.Cylinder(
        2.27 * M, (3.86 - 3.40) * M, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return [bd.Rot(0, 0, 90 * k) * disc for k in range(4)]


# loose fragments found by the connectivity check (a 0.035 m gap = 0.16 mm printed, cannot print attached)
DROP_SOLIDS = {('giants', 35)}


def printable_spec():
    spec = []
    for fn in (base, shaft, crown, spire, giants):
        for label, color, shapes in fn():
            if label in DROP or not shapes:
                continue
            if label == 'spire_iron':
                shapes = printable_iron(shapes, z_max=95.9)
            elif color == IRON:
                shapes = printable_iron(shapes)
            elif label == 'spire_beacon_glass':
                continue                                          # replaced by lantern_solid()
            shapes = [x for k, x in enumerate(shapes) if (label, k) not in DROP_SOLIDS]
            if label == 'clock_dials':
                shapes = shapes + clock_backs()
            spec.append((label, color, shapes))
    spec.append(('lantern_print', IRON, lantern_solid()))
    # solid cores under each joint so the tenon / socket always sit in material (hidden inside the walls)
    spec.append(('print_core', CONCRETE, [bd.Pos(0, 0, 26.0 * M) * bd.Box(6.6 * M, 6.6 * M, 3.0 * M),
                                          bd.Pos(0, 0, 61.0 * M) * bd.Box(6.6 * M, 6.6 * M, 4.4 * M),
                                          bd.Pos(0, 0, 65.2 * M) * bd.Box(6.6 * M, 6.6 * M, 4.0 * M)]))
    return spec


# ---------------------------------------------------------------- joints
def _key_prism(side, height, key, z0, lead=0.0):
    """Square prism (model mm) with one chamfered vertical corner (+X,+Y), from z0 up."""
    h = side / 2
    pts = [(-h, -h), (h, -h), (h, h - key), (h - key, h), (-h, h)]
    prism = bd.Pos(0, 0, z0) * bd.extrude(bd.Polygon(*pts, align=None), height)
    if lead > 0:
        top = prism.edges().filter_by(bd.Axis.Z, reverse=True).group_by(bd.Axis.Z)[-1]
        prism = bd.chamfer(top, lead)
    return prism


def tenon(i):
    side, height = TENON[i]
    return _key_prism(_p(side), _p(height), _p(KEY), CUTS[i] * M, _p(LEAD))


def socket(i):
    side, height = TENON[i]
    s = _p(side + 2 * CLEAR)
    z0 = CUTS[i] * M
    depth = _p(height + 0.4)
    # offsetting the keyed square outward by CLEAR lengthens the chamfer legs by (2 - sqrt 2) * CLEAR
    pocket = _key_prism(s, depth, _p(KEY + (2 - 2 ** 0.5) * CLEAR), z0 - 1.0)
    # 45-degree pyramid roof: loft from the pocket square to a point
    sq = bd.Plane.XY.offset(z0 + depth - 1.0) * bd.Rectangle(s, s)
    apex = bd.Plane.XY.offset(z0 + depth - 1.0 + s / 2 - 0.01) * bd.Rectangle(0.02, 0.02)
    roof = bd.loft([sq, apex])
    # 0.5 mm 45-degree flare at the mouth (on the bed) so first-layer squish cannot narrow the socket
    mouth = bd.loft([bd.Plane.XY.offset(z0 - 1.0) * bd.Rectangle(s + _p(1.0), s + _p(1.0)),
                     bd.Plane.XY.offset(z0) * bd.Rectangle(s + _p(1.0), s + _p(1.0)),
                     bd.Plane.XY.offset(z0 + _p(0.5)) * bd.Rectangle(s, s)], ruled=True)
    return pocket + roof + mouth


# ---------------------------------------------------------------- splitting
def _clip(shape, z0, z1):
    big = 40 * M
    box = bd.Pos(0, 0, (z0 + z1) / 2 * M) * bd.Box(big, big, (z1 - z0) * M)
    r = shape & box
    return [s for s in r.solids()] if r is not None else []


def piece_spec(i):
    """Labelled shapes of piece i (0 base, 1 shaft, 2 top) in model mm, assembled position."""
    lo = (0.0,) + CUTS
    hi = CUTS + (200.0,)
    z0, z1 = lo[i], hi[i]
    out = []
    sock = socket(i - 1) if i > 0 else None
    for label, color, shapes in printable_spec():
        keep = []
        for s in shapes:
            bb = s.bounding_box()
            if bb.max.Z <= z0 * M + 1e-3 or bb.min.Z >= z1 * M - 1e-3:
                continue
            parts = [s] if (bb.min.Z >= z0 * M - 1e-3 and bb.max.Z <= z1 * M + 1e-3) else _clip(s, z0, z1)
            if sock is not None:
                sbb = sock.bounding_box()
                cut = []
                for p in parts:
                    pb = p.bounding_box()
                    if (pb.min.X < sbb.max.X and pb.max.X > sbb.min.X and pb.min.Y < sbb.max.Y
                            and pb.max.Y > sbb.min.Y and pb.min.Z < sbb.max.Z):
                        cut += list((p - sock).solids())
                    else:
                        cut.append(p)
                parts = cut
            keep += parts
        if keep:
            out.append((label, color, keep))
    if i < 2:
        out.append(('joint_tenon', CONCRETE, [tenon(i)]))
    return out


def _scaled(s):
    """Uniform scale by S about the origin. bd.scale scales the geometry but not a shape's location,
    so move the result to where the scaled centre must be."""
    c0 = s.bounding_box().center()
    r = bd.scale(s, S)
    c1 = r.bounding_box().center()
    return bd.Pos(c0.X * S - c1.X, c0.Y * S - c1.Y, c0.Z * S - c1.Z) * r


def _print_pose(spec, i):
    """Scale to printed mm and drop the piece onto the bed (z = 0)."""
    z0 = ((0.0,) + CUTS)[i] * M
    res = []
    for label, color, shapes in spec:
        res.append((label, color, [_scaled(bd.Pos(0, 0, -z0) * s) for s in shapes]))
    return res


@model
def beffroi_print_1_base():
    return bd.Compound(children=groups(_print_pose(piece_spec(0), 0)), label="beffroi_print_1_base")


@model
def beffroi_print_2_shaft():
    return bd.Compound(children=groups(_print_pose(piece_spec(1), 1)), label="beffroi_print_2_shaft")


@model
def beffroi_print_3_top():
    return bd.Compound(children=groups(_print_pose(piece_spec(2), 2)), label="beffroi_print_3_top")


if __name__ == "__main__":
    beffroi_print_1_base()
    beffroi_print_2_shaft()
    beffroi_print_3_top()
