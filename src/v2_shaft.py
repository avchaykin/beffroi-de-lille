"""Beffroi de Lille v2: SHAFT (27.1 - 63.2 m): pier clusters, bays, windows, clock, corbel frieze.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_shaft.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, BRICK, CONCRETE, GLASS, GLASSBLOCK, IRON, CLOCK, SHAFT, FLOORS, CROWN0, B, CYL, octo_face, ext, rot4, groups,
)


# ================================================================= SHAFT (27.1 - 61 m)
SHAFT_IRON = []


def shaft_parts():
    SHAFT_IRON.clear()
    brick, conc, glass, gblock, clock = [], [], [], [], []
    P = 1.5      # corner pier cluster size
    R = 0.22     # recess of brick panel behind the pier face
    for i, (z0, z1, h) in enumerate(SHAFT):
        dz = z1 - z0
        brick.append(B(0, 0, z0, 2 * (h - R), 2 * (h - R), dz))
        for sx in (-1, 1):
            for sy in (-1, 1):
                pier = B(sx * (h - P / 2), sy * (h - P / 2), z0, P, P, dz)
                notch = B(sx * (h - 0.2), sy * (h - 0.2), z0 - 0.01, 0.42, 0.42, dz + 0.02)
                conc.append(pier - notch)
                # flutes: half-round colonnettes on the two outer faces of each pier
                for t in (0.45, 1.05):
                    conc.append(CYL(sx * (h - t), sy * (h - 0.12), z0, 0.12, dz))
                    conc.append(CYL(sx * (h - 0.12), sy * (h - t), z0, 0.12, dz))
        # pier collars every ~3.15 m (1928 elevation)
        zc = 30.3
        while zc < z1 - 0.3:
            if zc > z0 + 0.2:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        conc.append(B(sx * (h - P / 2), sy * (h - P / 2), zc, P + 0.1, P + 0.1, 0.3))
            zc += 3.15
        f_conc, f_glass, f_gb, f_iron = [], [], [], []
        yb = h - R
        bay = (h - P + 0.85 + 0.15) / 2                          # outer bay centre
        for x in (-0.85, 0.85):                                 # two mullion pilasters
            f_conc.append(B(x, yb + R / 2, z0, 0.3, R, dz))
        for f in FLOORS:
            if z0 - 0.01 <= f < z1:
                f_conc.append(B(0, yb + 0.06, f - 0.2, 2 * (h - P) + 0.2, 0.12, 0.4))   # floor band
        # per floor: small window + taller window in each of the three bays,
        # glass-block strip ("paves de verre dans la rainure centrale") above
        for zf in (36.47, 45.47, 54.47):
            if not (z0 - 0.01 <= zf < z1):
                continue
            for x in (-bay, 0.0, bay):
                for zw, hw in ((zf + 0.45, 0.6), (zf + 1.5, 0.9)):
                    f_conc.append(B(x, yb + 0.04, zw - 0.12, 0.62, 0.08, hw + 0.24))
                    f_glass.append(B(x, yb + 0.07, zw, 0.4, 0.06, hw))
            top = min(zf + 9.0, 58.6) - 0.4
            f_gb.append(B(0, yb + 0.03, zf + 2.7, 0.55, 0.06, top - (zf + 2.7)))
        if i == 0:
            # foot of the shaft: central door with iron balcony, side windows
            f_conc.append(B(0, yb + 0.04, 28.3, 1.2, 0.08, 2.7))
            f_glass.append(B(0, yb + 0.07, 28.4, 0.9, 0.06, 2.4))
            for x in (-bay, bay):
                f_conc.append(B(x, yb + 0.04, 28.9, 0.62, 0.08, 1.5))
                f_glass.append(B(x, yb + 0.07, 29.0, 0.4, 0.06, 1.25))
            f_conc.append(B(0, yb + 0.35, 28.15, 1.9, 0.7, 0.2))
            f_iron.append(B(0, yb + 0.68, 28.35, 1.9, 0.04, 0.9))
        if z1 >= 60.5:
            # top band: three framed small windows (59 - 60.8)
            for x in (-bay, 0.0, bay):
                f_conc.append(B(x, yb + 0.06, 59.0, 0.95, 0.12, 1.8))
                f_glass.append(B(x, yb + 0.13, 59.4, 0.4, 0.06, 0.9))
            f_conc.append(B(0, yb + 0.06, 58.6, 2 * (h - P) + 0.2, 0.12, 0.35))
        conc += rot4(f_conc)
        glass += rot4(f_glass)
        gblock += rot4(f_gb)
        SHAFT_IRON.extend(rot4(f_iron))
    # clocks on the four faces (1928 elevation: centre 33.2 m, dial r 2.1 m)
    h = SHAFT[0][2] - R
    f_clock = []
    cz = 33.2
    for rr, t in ((2.05, 0.07), (1.2, 0.05)):
        f_clock.append(bd.Pos(0, (h + 0.06) * M, cz * M) * bd.Rot(90, 0, 0) * bd.Torus(rr * M, t * M))
    for k in range(12):
        a = math.radians(30 * k)
        f_clock.append(bd.Pos(1.68 * math.sin(a) * M, (h + 0.08) * M, (cz + 1.68 * math.cos(a)) * M) * bd.Sphere((0.16 if k % 3 == 0 else 0.11) * M))
    f_clock.append(bd.Pos(0, (h + 0.1) * M, cz * M) * bd.Rot(0, -40, 0) * bd.Pos(0, 0, 0.5 * M) * bd.Box(0.14 * M, 0.06 * M, 1.1 * M))
    f_clock.append(bd.Pos(0, (h + 0.14) * M, cz * M) * bd.Rot(0, 95, 0) * bd.Pos(0, 0, 0.75 * M) * bd.Box(0.1 * M, 0.06 * M, 1.6 * M))
    clock += rot4(f_clock)
    # corbel 61.0 - 63.2: flare, then fluted frieze
    f0 = bd.Pos(0, 0, 60.5 * M) * octo_face(3.94, 0.4)
    f1 = bd.Pos(0, 0, 61.9 * M) * octo_face(4.75, 0.55)
    conc.append(bd.loft([f0, f1], ruled=True))
    conc.append(ext(octo_face(4.72, 0.55), 61.9, CROWN0))
    fr = []
    for j in range(17):
        fr.append(B(-3.2 + 0.4 * j, 4.74, 61.95, 0.16, 0.14, 62.5 - 61.95))
    for j in range(8):   # zigzag (chevron) band 62.5 - 63.2
        fr.append(bd.Pos((-2.8 + 0.8 * j) * M, 4.86 * M, 62.85 * M) * bd.Rot(0, 45, 0) * bd.Box(0.35 * M, 0.06 * M, 0.35 * M))
    conc += rot4(fr)
    return brick, conc, glass, gblock, clock


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b, c, g, gb, cl = shaft_parts()
    return [('shaft_brick', BRICK, b), ('shaft_concrete', CONCRETE, c), ('shaft_windows', GLASS, g), ('shaft_glass_blocks', GLASSBLOCK, gb), ('clock_dials', CLOCK, cl), ('shaft_iron', IRON, list(SHAFT_IRON))]


@model
def beffroi_v2_shaft():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_shaft")


if __name__ == "__main__":
    beffroi_v2_shaft()
