"""Blueprint of the Lille belfry: front, side and top views, 1:200 on A1, black ink."""
from cad.eng_drawing import Sheet, eng_drawing

from beffroi import SHAFT, CROWN0, SPIRE1, TERRACE, BASE_TOP, ROD_TOP, beffroi

M = 1000.0


def P(x, y, z):
    return (x * M, y * M, z * M)


@eng_drawing(out="../PDF/beffroi_blueprint.pdf")
def beffroi_blueprint():
    part = beffroi().shape
    sheet = Sheet(
        "A1", scale=1 / 200, title="BEFFROI DE L'HOTEL DE VILLE DE LILLE",
        part_number="BEFFROI-LILLE-01", material="R.C. FRAME, BRICK, CONCRETE",
        revision="A", author="E. DUBUISSON 1928-32 / MODEL 2026", ink="mono",
        projection="THIRD ANGLE", text_height=4,
        notes=[
            "SCALE 1:200. DIMENSIONS IN MM, HEIGHTS ABOVE GROUND AT TOWER FOOT (IGN69 23.73 M).",
            "MASSING FITTED TO MEL 2020 PHOTOGRAMMETRIC MESH, MEAN DEVIATION 0.09 M.",
            "FLOOR LEVELS: DUBUISSON 1928, ARCHIVES MUNICIPALES DE LILLE 1M/1/178/034.",
            "FRONT VIEW FROM SE (BEARING 137.5 DEG FACE). SIDE VIEW FROM NE.",
            "FACADE DETAIL FROM PHOTOGRAPHS, +/-0.2-0.5 M. HOTEL DE VILLE NOT SHOWN.",
        ],
    )
    y0 = 300.0
    front = sheet.view(part, "front", at=(150, y0), label="FRONT ELEVATION (SE)", hidden=False)
    side = sheet.view(part, "right", at=(360, y0), label="SIDE ELEVATION (NE)", hidden=False)
    top = sheet.view(part, "top", at=(560, 440), label="PLAN / TOP VIEW", hidden=False)

    # front: overall, base, shaft stages, crown
    front.overall()
    front.dim(P(-4.33, 0, 30.0), P(4.33, 0, 30.0), offset=6)
    front.dim(P(-3.94, 0, 52.0), P(3.94, 0, 52.0), offset=6)
    front.dim(P(-4.95, 0, 68.6), P(4.95, 0, 68.6), offset=6)

    # side: levels from ground
    g = P(0, -6.75, 0)
    for pt in [P(0, -6.75, BASE_TOP + 0.2), P(0, -6.25, TERRACE), P(0, -4.33, SHAFT[0][1]),
               P(0, -4.12, SHAFT[1][1]), P(0, -4.85, CROWN0), P(0, -4.95, 72.9),
               P(0, -2.4, SPIRE1), P(0, -1.75, 92.8), P(0, 0, ROD_TOP)]:
        side.dim(g, pt, orientation="v")

    # top: overall plan and crown
    top.overall()
    return sheet


if __name__ == "__main__":
    beffroi_blueprint()
