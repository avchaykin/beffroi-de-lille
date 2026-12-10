"""Write the hollow light-up print (src/beffroi_lamp.py) as ONE Bambu Studio 3MF with one plate per colour:
grey structure (filament 2: lower and upper piece), brick panels (filament 1), windows (filament 3: translucent /
natural PLA), lighthouse cover (filament 4: clear PLA or PETG). Objects on plate i sit in Bambu's plate grid (stride 1.2 x bed). Same writer as make_kit_3mf.py:
welded meshes, no project settings embedded, so it opens with your own P2S and filament presets.
Run: cad run tools/make_lamp_3mf.py  ->  print/beffroi_lamp.3mf
"""
import math

import build123d as bd  # noqa: F401  (tells cad run to provide build123d)
import sys
import uuid
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
import beffroi_lamp as K  # noqa: E402

OUT = ROOT / 'print' / 'beffroi_lamp.3mf'
SLOT = {K.BRICKC: 1, K.GREY: 2, K.GLOW: 3, K.CLEAR: 4}
TOL = 0.02
PRINTER_BED = 256.0                      # P2S: Bambu's plate grid follows the printer's bed
STRIDE = PRINTER_BED * 1.2
OFF = (PRINTER_BED - K.BED) / 2         # the 25 x 25 cm layout centred on it


def cols_for(n):
    v = math.sqrt(n)
    r = round(v)
    return r + 1 if v > r else r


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


HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n')


def main():
    plates = K.lamp_plates()
    cols = cols_for(len(plates))
    sub, top, items, rels, cfg, plate_cfg = [], [], [], [], [], []
    oid, k = 1, 0
    for pi, (pname, hexc, objs) in enumerate(plates):
        ox, oy = (pi % cols) * STRIDE + OFF, -(pi // cols) * STRIDE + OFF
        inst = []
        for name, shapes in objs:
            k += 1
            verts, tris = mesh_of(shapes)
            # objects are placed by the build item; the mesh is stored relative to its bbox centre
            cx = (min(v[0] for v in verts) + max(v[0] for v in verts)) / 2
            cy = (min(v[1] for v in verts) + max(v[1] for v in verts)) / 2
            z0 = min(v[2] for v in verts)                      # rest exactly on the bed
            vs = ''.join(f'<vertex x="{x - cx:.4f}" y="{y - cy:.4f}" z="{z - z0:.4f}"/>' for x, y, z in verts)
            ts = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
            path = f'/3D/Objects/object_{k}.model'
            sub.append((path, HEAD + f' <resources>\n <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">\n'
                        f'  <mesh>\n   <vertices>{vs}</vertices>\n   <triangles>{ts}</triangles>\n  </mesh>\n'
                        ' </object>\n </resources>\n <build/>\n</model>\n'))
            rels.append(f' <Relationship Target="{path}" Id="rel-{k}" '
                        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
            top_id = 1000 + k
            top.append(f'  <object id="{top_id}" p:UUID="{uuid.uuid4()}" type="model">\n   <components>\n'
                       f'   <component p:path="{path}" objectid="{oid}" p:UUID="{uuid.uuid4()}" '
                       'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n   </components>\n  </object>\n')
            items.append(f'  <item objectid="{top_id}" p:UUID="{uuid.uuid4()}" '
                         f'transform="1 0 0 0 1 0 0 0 1 {ox + cx:.3f} {oy + cy:.3f} 0" printable="1"/>\n')
            slot = SLOT[hexc]
            cfg.append(f'  <object id="{top_id}">\n    <metadata key="name" value="{name}"/>\n'
                       f'    <metadata key="extruder" value="{slot}"/>\n'
                       f'    <part id="{oid}" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n'
                       '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                       f'      <metadata key="extruder" value="{slot}"/>\n    </part>\n  </object>\n')
            inst.append(top_id)
            oid += 1
        plate_cfg.append(f'  <plate>\n    <metadata key="plater_id" value="{pi + 1}"/>\n'
                         f'    <metadata key="plater_name" value="{pname}"/>\n    <metadata key="locked" value="false"/>\n'
                         '    <metadata key="filament_map_mode" value="Manual"/>\n'
                         '    <metadata key="filament_maps" value="1 1 1 1"/>\n'
                         + ''.join(f'    <model_instance>\n      <metadata key="object_id" value="{t}"/>\n'
                                   '      <metadata key="instance_id" value="0"/>\n    </model_instance>\n' for t in inst)
                         + '  </plate>\n')
        print(f'plate {pi + 1} "{pname}": {len(objs)} objects')
    model = (HEAD.replace(' <metadata name="BambuStudio:3mfVersion">1</metadata>\n',
                          ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
                          ' <metadata name="Title">Beffroi de Lille, hollow light-up print</metadata>\n')
             + ' <resources>\n' + ''.join(top) + ' </resources>\n'
             + f' <build p:UUID="{uuid.uuid4()}">\n' + ''.join(items) + ' </build>\n</model>\n')
    config = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + ''.join(cfg) + ''.join(plate_cfg) + '</config>\n'
    ctypes = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
              ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
              ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
              ' <Default Extension="png" ContentType="image/png"/>\n</Types>\n')
    root_rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                 ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
                 'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    model_rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                  + ''.join(rels) + '</Relationships>\n')
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', ctypes)
        z.writestr('_rels/.rels', root_rels)
        z.writestr('3D/3dmodel.model', model)
        z.writestr('3D/_rels/3dmodel.model.rels', model_rels)
        for path, xml in sub:
            z.writestr(path.lstrip('/'), xml)
        z.writestr('Metadata/model_settings.config', config)
    print(f'wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)')
    print('stats', K.STATS)


main()
