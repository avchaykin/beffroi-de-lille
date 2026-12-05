"""Blueprint of the Lille belfry: front, side and top views, 1:200 on A1, black ink."""
import cad.eng_drawing as _ed
from cad.eng_drawing import Sheet, eng_drawing

_orig_polyline = _ed._edge_polyline


def _robust_polyline(edge, samples: int = 24):
    """Some projected edges (tiny cone tips, torus seams) fail arc-length sampling in OCCT;
    fall back to sampling by curve parameter, then to the end points."""
    try:
        return _orig_polyline(edge, samples)
    except Exception:
        try:
            n = samples
            return [(float(v.X), float(v.Y)) for v in
                    (edge.position_at(i / (n - 1), position_mode=__import__("build123d").PositionMode.PARAMETER) for i in range(n))]
        except Exception:
            a, b = edge.start_point(), edge.end_point()
            return [(float(a.X), float(a.Y)), (float(b.X), float(b.Y))]


_ed._edge_polyline = _robust_polyline

_orig_project = _ed._project_to_viewport


def _project_clean(*args, **kwargs):
    """Drop projected edges shorter than 5 mm of model (0.025 mm on paper at 1:200)."""
    vis, hid = _orig_project(*args, **kwargs)

    def ok(e):
        try:
            return e.length > 5.0
        except Exception:
            return False
    return [e for e in vis if ok(e)], [e for e in hid if ok(e)]


_ed._project_to_viewport = _project_clean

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
    front = sheet.view(part, "front", at=(285, y0), label="FRONT ELEVATION (SE)", hidden=False)
    side = sheet.view(part, "right", at=(470, y0), label="SIDE ELEVATION (NE)", hidden=False)
    top = sheet.view(part, "top", at=(680, 440), label="PLAN / TOP VIEW", hidden=False)

    # front: overall, base, shaft stages, crown
    front.overall()
    front.note("SHAFT 8660 (27.1-36.8 M)", P(-4.33, 0, 32.0), offset=(-45, 0))
    front.note("SHAFT 8240 (36.8-45.8 M)", P(-4.12, 0, 41.0), offset=(-45, 0))
    front.note("SHAFT 7880 (45.8-60.5 M)", P(-3.94, 0, 52.0), offset=(-45, 0))
    front.note("CROWN 9900, CORNER TURRETS R 1350", P(-4.95, 0, 66.0), offset=(-45, 0))
    front.note("OCTAGONAL SPIRE, MAX 5100 A/F", P(-2.4, 0, 82.6), offset=(-50, 0))
    front.note("IRON BEACON CAGE", P(-1.0, 0, 98.6), offset=(-50, 0))
    front.note("BASE 13500 + CORNER PIERS", P(-6.75, 0, 12.0), offset=(-40, 0))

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
