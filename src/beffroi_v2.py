"""Beffroi de l'Hôtel de Ville de Lille, model v2 (detailed): assembles the zone modules.

v1 (massing fit + first details) stays in src/beffroi.py and git tag v1.
Run: cad run src/beffroi_v2.py
"""
import build123d as bd
from v2_common import (
    model, groups,
)
from v2_base import parts as base
from v2_shaft import parts as shaft
from v2_crown import parts as crown
from v2_spire import parts as spire
from v2_giants import parts as giants


@model
def beffroi_v2():
    spec = base() + shaft() + crown() + spire() + giants()
    return bd.Compound(children=groups(spec), label="beffroi_v2")


if __name__ == "__main__":
    beffroi_v2()
