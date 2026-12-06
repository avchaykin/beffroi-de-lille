"""Beffroi de Lille v2: SPIRE (77.1 - 103.4 m): octagonal spire, balcony, lantern, beacon cage, mast.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_spire.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, C, MIN, BRICK, CONCRETE, GLASS, IRON, CROWN1, SPIRE0, SPIRE1, ROD_TOP, B, CYL, rod, oct_reg, ext, rot8, groups,
)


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


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b, c, g, i = spire_parts()
    return [('spire_brick', BRICK, b), ('spire_concrete', CONCRETE, c), ('spire_glass', GLASS, g), ('spire_iron', IRON, i)]


@model
def beffroi_v2_spire():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_spire")


if __name__ == "__main__":
    beffroi_v2_spire()
