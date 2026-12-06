"""Write the 3-piece print kit as ONE Bambu Studio project 3MF in three filaments:
  filament 1 = brick (red-brown), 2 = grey (concrete, stone, joinery), 3 = black (ironwork,
  window glass, the dark glazed brick of crown and spire, the lantern).
All three pieces stand side by side on one 256 x 256 plate (P2S). Each piece is one object made of
three parts (one per filament), listed black, grey, brick: with Bambu Studio's default
"clip multi-part objects", where parts overlap the earlier one wins, so ironwork, glass and the
concrete frame stay visible on top of the brick body.
Window glass in v2 is 0.03-0.06 m thin (0.2 mm printed) and would vanish; here it is thickened
to 0.8 mm back into the wall so the windows print black.

No "Application: BambuStudio" tag and no project_settings.config: Bambu Studio then opens it as a model
(parts, names, filament slots and plate layout from model_settings.config) with your own printer and
filament presets; tagged as a Bambu project without settings, its CLI crashes after loading.
Checked with BambuStudio 02.09.02.62 CLI (P2S profile, tree supports, a 3x3 flush matrix): loads, keeps the
3 objects x 3 parts and slots, and slices.

Run: cad run tools/make_color_3mf.py   ->  print/beffroi_print_3color.3mf
"""
import sys
import uuid
import zipfile
from pathlib import Path

import build123d as bd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
import beffroi_print as P  # noqa: E402

OUT = ROOT / 'print' / 'beffroi_print_3color.3mf'
FILAMENTS = [('brick', '#8C3B27'), ('grey', '#8A8B87'), ('black', '#1E1E1E')]   # slots 1, 2, 3
ORDER = ['black', 'grey', 'brick']          # part order inside each object (earlier wins overlaps)
BED, GAP = 256.0, 12.0
TOL = 0.02                                  # mm chordal tolerance, as the STL export
T = 0.8                                     # mm, printed glass thickness

BLACK_LABELS = ('iron', 'glass', 'window', 'glazed', 'lantern', 'panel_holes')


def colour_of(label):
    if label in ('crown_window_frames', 'shaft_glass_blocks'):
        return 'grey'
    if any(k in label for k in BLACK_LABELS):
        return 'black'
    if 'brick' in label or label == 'spire_equipment':
        return 'brick'
    return 'grey'


def is_glass(label):
    return 'glass' in label or label in ('crown_windows', 'shaft_windows')


def thicken_glass(s):
    """Thin axis-aligned pane (printed mm) -> box T thick, grown back toward the tower axis."""
    bb = s.bounding_box()
    sx, sy = bb.size.X, bb.size.Y
    bbv = bb.size.X * bb.size.Y * bb.size.Z
    if bbv <= 0 or s.volume / bbv < 0.6 or min(sx, sy) >= T:
        return s
    x0, x1, y0, y1 = bb.min.X, bb.max.X, bb.min.Y, bb.max.Y
    if sx < sy:                                        # pane faces +-X
        if (x0 + x1) / 2 > 0:
            x0 = x1 - T
        else:
            x1 = x0 + T
    else:                                              # pane faces +-Y
        if (y0 + y1) / 2 > 0:
            y0 = y1 - T
        else:
            y1 = y0 + T
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (bb.min.Z + bb.max.Z) / 2) * bd.Box(x1 - x0, y1 - y0, bb.size.Z)


def mesh_of(shapes):
    """Tessellate and WELD each solid: build123d repeats vertices on every face, which leaves each face an
    open patch; slicers chain section loops through shared vertices, so unwelded meshes give empty layers."""
    verts, tris = [], []
    for s in shapes:
        v, t = s.tessellate(TOL, 0.3)
        index, local = {}, []
        for p in v:
            k = (round(p.X, 4), round(p.Y, 4), round(p.Z, 4))
            if k not in index:
                index[k] = len(verts)
                verts.append(k)
            local.append(index[k])
        for a, b, c in t:
            a, b, c = local[a], local[b], local[c]
            if a != b and b != c and a != c:
                tris.append((a, b, c))
    return verts, tris


def mesh_xml(oid, verts, tris):
    vs = ''.join(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in verts)
    ts = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    return (f' <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">\n  <mesh>\n'
            f'   <vertices>{vs}</vertices>\n   <triangles>{ts}</triangles>\n  </mesh>\n </object>\n')


HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n')

NAMES = ['1 base', '2 shaft', '3 crown + spire']


def main():
    pieces = []                       # (name, {colour: (verts, tris)}, bbox)
    for i in range(3):
        by = {c: [] for c in ORDER}
        for label, _, shapes in P._print_pose(P.piece_spec(i), i):
            c = colour_of(label)
            if c == 'black' and is_glass(label):
                shapes = [thicken_glass(s) for s in shapes]
            by[c] += shapes
        meshes = {c: mesh_of(by[c]) for c in ORDER if by[c]}
        xs = [v[0] for m in meshes.values() for v in m[0]]
        ys = [v[1] for m in meshes.values() for v in m[0]]
        pieces.append((NAMES[i], meshes, (min(xs), max(xs), min(ys), max(ys))))
        print(f'{NAMES[i]}: ' + ', '.join(f'{c} {len(m[1])} tris' for c, m in meshes.items()))

    # plate layout: base front-left, shaft back-right, crown + spire front-right, back-left left free for the
    # prime tower. In a row 12 mm apart the organic tree supports of neighbouring pieces collided
    # (Bambu G-code conflict check); in the corners the pieces are > 100 mm apart.
    M_ = 15.0
    place = []
    for (_, _, b), (cx, cy) in zip(pieces, ((0, 0), (1, 1), (1, 0))):
        w, h = b[1] - b[0], b[3] - b[2]
        x = M_ if cx == 0 else BED - M_ - w
        y = M_ if cy == 0 else BED - M_ - h
        place.append((x - b[0], y - b[2]))

    sub, top, cfg, items, rels = [], [], [], [], []
    oid = 1
    for k, (name, meshes, _) in enumerate(pieces):
        comps, parts = [], []
        path = f'/3D/Objects/object_{k + 1}.model'
        objs = []
        for c in ORDER:
            if c not in meshes:
                continue
            objs.append(mesh_xml(oid, *meshes[c]))
            comps.append(f'   <component p:path="{path}" objectid="{oid}" p:UUID="{uuid.uuid4()}" '
                         f'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n')
            slot = [f[0] for f in FILAMENTS].index(c) + 1
            parts.append(f'    <part id="{oid}" subtype="normal_part">\n'
                         f'      <metadata key="name" value="{c}"/>\n'
                         f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                         f'      <metadata key="extruder" value="{slot}"/>\n    </part>\n')
            oid += 1
        sub.append((path, HEAD + ' <resources>\n' + ''.join(objs) + ' </resources>\n <build/>\n</model>\n'))
        rels.append(f' <Relationship Target="{path}" Id="rel-{k + 1}" '
                    'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
        top_id = 100 + k
        top.append(f'  <object id="{top_id}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n'
                   + ''.join(comps) + '   </components>\n  </object>\n')
        tx, ty = place[k]
        items.append(f'  <item objectid="{top_id}" p:UUID="{uuid.uuid4()}" '
                     f'transform="1 0 0 0 1 0 0 0 1 {tx:.3f} {ty:.3f} 0" printable="1"/>\n')
        cfg.append(f'  <object id="{top_id}">\n    <metadata key="name" value="Beffroi {name}"/>\n'
                   f'    <metadata key="extruder" value="2"/>\n' + ''.join(parts) + '  </object>\n')

    model = (HEAD.replace(' <metadata name="BambuStudio:3mfVersion">1</metadata>\n',
                          ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                          ' <metadata name="Title">Beffroi de Lille, 3-colour print kit</metadata>\n')
             + ' <resources>\n' + ''.join(top) + ' </resources>\n'
             + f' <build p:UUID="{uuid.uuid4()}">\n' + ''.join(items) + ' </build>\n</model>\n')
    plate = ('  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value=""/>\n'
             '    <metadata key="locked" value="false"/>\n'
             '    <metadata key="filament_map_mode" value="Manual"/>\n'
             '    <metadata key="filament_maps" value="1 1 1"/>\n'
             + ''.join(f'    <model_instance>\n      <metadata key="object_id" value="{100 + k}"/>\n'
                       '      <metadata key="instance_id" value="0"/>\n    </model_instance>\n'
                       for k in range(len(pieces)))
             + '  </plate>\n')
    config = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + ''.join(cfg) + plate + '</config>\n'
    ctypes = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
              ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
              ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
              ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    root_rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                 ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
                 'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    model_rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                  + ''.join(rels) + '</Relationships>\n')
    OUT.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ctypes)
        z.writestr('_rels/.rels', root_rels)
        z.writestr('3D/3dmodel.model', model)
        z.writestr('3D/_rels/3dmodel.model.rels', model_rels)
        for path, xml in sub:
            z.writestr(path.lstrip('/'), xml)
        z.writestr('Metadata/model_settings.config', config)
    print(f'wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB); plate x offsets {[round(p[0], 1) for p in place]}')


main()
