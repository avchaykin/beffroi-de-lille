"""Beffroi de Lille v2: GIANTS (W corner, 0 - 6.5 m): Lyderic and Phinaert on fluted columns.

Edit only this zone here; shared frame/levels/helpers are in v2_common.py.
Preview alone: cad run src/v2_giants.py
"""
import math
import build123d as bd
from v2_common import (
    model, M, CYL, group, groups,
)


# ================================================================= GIANTS (placeholders)
def giants():
    """Lydéric and Phinaert at the west corner (-X/+Y): in the 1928 elevation of the main
    (SW, -X) facade a sculpted group stands on a fluted column, 0-4.1 m, figure to ~6.4 m.
    Simplified stand-ins (column + figure envelope), not sculpted figures."""
    out = []
    for px, py in ((-7.2, 5.6), (-5.6, 7.2)):          # one beside each face of the W corner
        out.append(CYL(px, py, 0, 0.5, 0.35))
        out.append(CYL(px, py, 0.35, 0.4, 3.45))
        for k in range(10):                             # flutes
            a = math.radians(36 * k)
            out.append(CYL(px + 0.4 * math.cos(a), py + 0.4 * math.sin(a), 0.35, 0.05, 3.45))
        out.append(CYL(px, py, 3.8, 0.55, 0.3))         # capital
        out.append(CYL(px, py, 4.1, 0.35, 1.7))         # figure envelope
        out.append(bd.Pos(px * M, py * M, 6.05 * M) * bd.Sphere(0.25 * M))
    return out


def parts():
    """Labelled groups of this zone: [(label, color, shapes), ...]."""
    return [('giants', '#6d6a63', giants())]


@model
def beffroi_v2_giants():
    return bd.Compound(children=groups(parts()), label="beffroi_v2_giants")


if __name__ == "__main__":
    beffroi_v2_giants()
