"""Beffroi de Lille v2: BASE (0 - 26.5 m): portal facades, corner piers, gallery stage, terrace.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_base.py
"""
import build123d as bd
from v2_common import (
    model, M, C, MIN, BRICK, CONCRETE, GLASS, IRON, BASE_TOP, TERRACE, B, CYL, octo_face, railing, oct_reg, ext, rot4, groups,
)

# ================================================================= BASE (0 - 26.5 m)
def base_parts():
    brick, conc, glass, iron = [], [], [], []
    H = 6.2  # half width of brick body; corner piers bring it to 6.75 (mesh)
    brick.append(B(0, 0, 0, 2 * H, 2 * H, BASE_TOP))
    conc.append(B(0, 0, 0, 2 * H + 0.3, 2 * H + 0.3, 1.2))            # plinth
    # corner piers with bell-capped pinnacles (1928 elevation; mesh: pinnacles end ~23.5 m)
    for sx in (-1, 1):
        for sy in (-1, 1):
            conc.append(B(sx * 6.2, sy * 6.2, 0, 1.1, 1.1, BASE_TOP))
            conc.append(CYL(sx * 6.2, sy * 6.2, BASE_TOP, 0.45, 0.35))
            conc.append(bd.Pos(sx * 6.2 * M, sy * 6.2 * M, (BASE_TOP + 0.35) * M) * bd.Cone(0.42 * M, 0.06 * M, 0.85 * M, align=(C, C, MIN)))
    # facade of each face, from the 1928 elevation (+Y face drawn, rotated 4x).
    # x measured from the tower axis; z above ground.
    f_conc, f_glass, f_iron = [], [], []
    y = H
    for x in (-2.85, 2.85):                                           # central bay pilasters
        f_conc.append(B(x, y + 0.15, 1.2, 0.5, 0.3, BASE_TOP - 1.2))
    for x in (-2.45, 2.45):
        f_conc.append(B(x, y + 0.08, 1.2, 0.3, 0.16, 17.2 - 1.2))
    # portal: five lights with capitals and upper lights
    for i in range(5):
        x = -2.0 + 1.0 * i
        f_glass.append(B(x, y + 0.03, 0.9, 0.55, 0.08, 4.4))
        f_conc.append(B(x, y + 0.1, 5.3, 0.7, 0.2, 0.6))
        f_glass.append(B(x, y + 0.03, 6.0, 0.55, 0.08, 2.4))
    for x in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        f_conc.append(B(x, y + 0.08, 0.6, 0.25, 0.16, 8.2))
    f_conc.append(B(0, y + 0.08, 8.8, 5.0, 0.16, 0.2))
    # rosette balcony 9.0 - 10.2
    f_conc.append(B(0, y + 0.3, 9.0, 4.8, 0.6, 1.2))
    for i in range(5):
        disc = bd.Pos((-1.9 + 0.95 * i) * M, (y + 0.62) * M, 9.6 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.35 * M, 0.08 * M)
        f_conc.append(disc)
    # great window 10.2 - 13.4 with two mullions
    f_conc.append(B(0, y + 0.08, 10.2, 3.2, 0.16, 3.3))
    f_glass.append(B(0, y + 0.18, 10.3, 2.8, 0.06, 2.9))
    for x in (-0.55, 0.55):
        f_conc.append(B(x, y + 0.22, 10.3, 0.14, 0.08, 2.9))
    # octagonal plaque with carved side panels, small square panel above
    f_conc.append(B(0, y + 0.08, 13.4, 1.9, 0.16, 2.3))
    f_conc.append(bd.Pos(0, (y + 0.24) * M, 14.5 * M) * bd.Rot(90, 0, 0) * bd.extrude(oct_reg(0.6), 0.12 * M))
    for x in (-1.3, 1.3):
        f_conc.append(B(x, y + 0.1, 13.5, 0.45, 0.2, 2.0))
    f_conc.append(B(0, y + 0.08, 15.9, 2.6, 0.16, 0.8))
    # chequered band 17.2 - 18.2
    f_conc.append(B(0, y + 0.06, 17.2, 5.0, 0.12, 1.0))
    for i in range(8):
        for j in range(3):
            if (i + j) % 2 == 0:
                f_glass.append(B(-2.1 + 0.6 * i, y + 0.13, 17.3 + 0.3 * j, 0.45, 0.04, 0.22))
    # central balcony 19.8 - 21.0
    f_conc.append(B(0, y + 0.35, 19.8, 4.6, 0.7, 0.2))
    f_conc.append(B(0, y + 0.66, 20.85, 4.6, 0.08, 0.15))
    for i in range(10):
        f_conc.append(CYL(-2.05 + 0.455 * i, y + 0.6, 20.0, 0.08, 0.85))
    # side bays: lower window with medallion, upper window with carved panel, slit
    for sx in (-1, 1):
        x = sx * 4.3
        f_conc.append(B(x, y + 0.08, 1.0, 1.6, 0.16, 7.3))
        f_glass.append(B(x, y + 0.18, 1.3, 0.9, 0.06, 4.1))
        f_glass.append(B(x, y + 0.18, 6.6, 0.9, 0.06, 1.3))
        f_conc.append(bd.Pos(x * M, (y + 0.3) * M, 6.0 * M) * bd.Rot(90, 0, 0) * bd.Cylinder(0.45 * M, 0.14 * M))
        f_conc.append(B(x, y + 0.08, 10.1, 0.95, 0.16, 3.7))
        f_glass.append(B(x, y + 0.18, 10.3, 0.65, 0.06, 2.3))
        f_conc.append(B(x, y + 0.2, 12.7, 0.65, 0.08, 0.9))
        f_glass.append(B(x, y + 0.03, 16.0, 0.2, 0.06, 1.0))
        # bracket band, pierced balustrade, loggia openings
        f_conc.append(B(x, y + 0.2, 17.4, 2.4, 0.4, 0.9))
        f_conc.append(B(x, y + 0.3, 18.3, 2.4, 0.2, 1.1))
        for dx in (-0.55, 0.55):
            f_glass.append(B(x + dx, y + 0.03, 19.6, 0.75, 0.06, 2.7))
    conc += rot4(f_conc)
    glass += rot4(f_glass)
    conc.append(B(0, 0, 22.3, 2 * H + 0.3, 2 * H + 0.3, BASE_TOP - 22.3))     # top band

    # gallery stage between base and shaft (22.6 - 26.5): chamfered square
    g = ext(octo_face(5.8, 1.9), BASE_TOP, TERRACE)
    brick.append(g)
    for k in range(4):
        for x in (-2.4, 0.0, 2.4):
            conc.append(bd.Rot(0, 0, 90 * k) * B(x, 5.85, 23.3, 1.3, 0.14, 2.4))
            glass.append(bd.Rot(0, 0, 90 * k) * B(x, 5.93, 23.6, 0.9, 0.05, 1.9))
    # level I terrace slab + iron railing
    conc.append(ext(octo_face(6.25, 2.0), TERRACE, TERRACE + 0.55))
    iron += railing(6.15, 1.95, TERRACE + 0.55, 1.05)
    return brick, conc, glass, iron


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    b, c, g, i = base_parts()
    return [('base_brick', BRICK, b), ('base_stone', CONCRETE, c), ('base_glass', GLASS, g), ('base_iron', IRON, i)]


@model
def beffroi_v2_base():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_base")


if __name__ == "__main__":
    beffroi_v2_base()
