"""The lamp for the web viewer (web/lamp): every printed piece as its own labelled node, in printed mm, so the page
can move each one along its own direction for the exploded view.
Run: cad run tools/make_lamp_web.py  ->  web/lamp/lamp.glb, and lamp.glb.b64.txt (the same bytes as base64 text,
for hosts that do not serve .glb; the page falls back to it). View: python3 -m http.server -d web/lamp"""
import base64
import sys
from pathlib import Path

import build123d as bd
from cad import model

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
import beffroi_lamp as K  # noqa: E402

OUT = ROOT / 'web' / 'lamp' / 'lamp.glb'


def _piece(shape, label, color):
    sol = K.solids_of(shape)
    g = sol[0] if len(sol) == 1 else bd.Compound(sol)
    g.label, g.color = label, color
    return g


@model
def beffroi_lamp_web():
    L = K.lamp()
    kids = [_piece(K.scaled(L['base']), 'base', K.GREY),
            _piece(K.scaled(L['lower']), 'lower', K.GREY),
            _piece(K.scaled(L['upper']), 'upper', K.GREY),
            _piece(K.scaled(L['cover']), 'cover', K.CLEAR)]
    for i, (name, p3, _) in enumerate(L['panels']):
        kids.append(_piece(K.scaled(p3), f'panel {i:03d} {name}', K.BRICKC))
    for i, (name, w, _) in enumerate(L['windows']):
        kids.append(_piece(K.scaled(w), f'window {i:03d} {name[7:]}', K.GLOW))
    return bd.Compound(children=kids, label='beffroi_lamp_web')


if __name__ == '__main__':
    h = beffroi_lamp_web()
    h.export(str(OUT))
    OUT.with_suffix('.glb.b64.txt').write_text(base64.b64encode(OUT.read_bytes()).decode())
    print('wrote', OUT, round(OUT.stat().st_size / 1e6, 2), 'MB, and its base64 copy')
