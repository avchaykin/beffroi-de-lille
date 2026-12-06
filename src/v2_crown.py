"""Beffroi de Lille v2: CROWN (63.2 - 77.1 m): glazed-brick zone, window rows, balcony, loggia, turrets.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_crown.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, C, MIN, CONCRETE, GLAZED, GLASS, CROWN0, CROWN1, CROWN_H, CROWN_R, B, CYL, rrect, rot4, groups,
)


# ================================================================= CROWN (63.2 - 77.6 m)
def crown_parts():
    glazed, conc, glass = [], [], []
    h, r = CROWN_H, CROWN_R
    tc = h - r  # turret centre offset

    # lower zone: glazed brick with 3 tall windows per face
    glazed.append(bd.Pos(0, 0, CROWN0 * M) * bd.extrude(rrect(h - 0.1, r - 0.1), (68.3 - CROWN0) * M))
    f_c, f_g = [], []
    for x in (-2.2, -0.75, 0.75, 2.2):                                   # pilasters (1928)
        f_c.append(B(x, h - 0.05, CROWN0, 0.32, 0.18, 68.3 - CROWN0))
    f_c.append(B(0, h - 0.04, CROWN0, 2 * tc, 0.12, 0.9))                 # base band 63.2-64.1
    for x in (-1.5, 0.0, 1.5, -3.9, 3.9):
        f_g.append(B(x, h - 0.08 - (0.25 if abs(x) > 3 else 0), 64.9, 0.5, 0.06, 2.4))
        f_c.append(B(x, h - 0.04 - (0.25 if abs(x) > 3 else 0), 64.7, 0.7, 0.1, 0.2))
    # band, window row (lift landing ~69 m), balcony slab
    conc.append(bd.Pos(0, 0, 68.3 * M) * bd.extrude(rrect(h, r), 0.6 * M))
    conc.append(bd.Pos(0, 0, 68.9 * M) * bd.extrude(rrect(h - 0.08, r - 0.08), (71.3 - 68.9) * M))
    for x in (-1.1, 0.0, 1.1):                                           # 69.6 - 71.1 (1928)
        f_c.append(B(x, h - 0.02, 69.45, 1.0, 0.08, 1.8))
        f_g.append(B(x, h, 69.6, 0.85, 0.06, 1.5))
    for x in (-2.75, 2.75):
        f_c.append(B(x, h - 0.02, 69.45, 0.8, 0.08, 1.8))
        f_g.append(B(x, h, 69.6, 0.6, 0.06, 1.5))
    conc.append(bd.Pos(0, 0, 71.3 * M) * bd.extrude(rrect(h + 0.22, r + 0.22), 0.4 * M))
    # parapet with diamond pattern (73 m terrace)
    conc.append(bd.Pos(0, 0, 71.7 * M) * bd.extrude(rrect(h, r) - rrect(h - 0.25, r - 0.25), 1.2 * M))
    for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
        dia = bd.Pos(x * M, (h + 0.02) * M, 72.3 * M) * bd.Rot(0, 45, 0) * bd.Box(0.5 * M, 0.12 * M, 0.5 * M)
        f_c.append(dia)
    # open loggia: inner core + fins rising to crenellated top
    conc.append(B(0, 0, 71.7, 7.0, 7.0, CROWN1 - 71.7))
    for x in (-2.55, -1.3, 0.0, 1.3, 2.55):
        f_c.append(B(x, h - 0.3, 72.9, 0.32, 0.6, CROWN1 + 0.6 - 72.9))
    f_c.append(B(0, h - 0.3, CROWN1 - 0.6, 2 * tc, 0.6, 0.6))           # top beam
    for x in (-1.95, -0.65, 0.65, 1.95):                                # merlons
        f_c.append(B(x, h - 0.3, CROWN1, 0.5, 0.6, 0.55))
    conc.append(B(0, 0, CROWN1 - 1.0, 2 * tc + 0.6, 2 * tc + 0.6, 0.35))  # roof slab
    # corner turrets with arched openings
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = CYL(sx * tc, sy * tc, 72.9, r, CROWN1 + 0.3 - 72.9)
            cuts = []
            for ang in (0, 90):
                op = bd.Pos(sx * tc * M, sy * tc * M, 73.4 * M) * bd.Rot(0, 0, ang) * (
                    bd.Box(2.0 * r * M + 10, 0.7 * M, 2.4 * M, align=(C, C, MIN))
                    + bd.Pos(0, 0, 2.4 * M) * bd.Rot(0, 90, 0) * bd.Cylinder(0.35 * M, 2.0 * r * M + 10))
                cuts.append(op)
            t = t - cuts
            conc.append(t)
            conc.append(CYL(sx * tc, sy * tc, CROWN1 + 0.3, r + 0.08, 0.25))
            for k in range(6):
                a = math.radians(60 * k + 15)
                conc.append(B(sx * tc + 1.1 * math.cos(a), sy * tc + 1.1 * math.sin(a), CROWN1 + 0.55, 0.35, 0.35, 0.5))
    glazed += []
    conc += rot4(f_c)
    glass += rot4(f_g)
    return glazed, conc, glass


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    gz, c, g = crown_parts()
    return [('crown_glazed_brick', GLAZED, gz), ('crown_concrete', CONCRETE, c), ('crown_windows', GLASS, g)]


@model
def beffroi_v2_crown():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_crown")


if __name__ == "__main__":
    beffroi_v2_crown()
