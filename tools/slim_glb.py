"""Shrink a cad-exported GLB for the web preview: drop NORMAL (three.js then shades flat,
which suits the faceted CAD look), weld duplicate vertices, and use uint16 indices where they fit.
Usage: .venv/bin/python tools/slim_glb.py in.glb out.glb"""
import json, struct, sys
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
b = open(src, 'rb').read()
jl = struct.unpack('<I', b[12:16])[0]
j = json.loads(b[20:20 + jl])
bin0 = 20 + jl + 8
blob = b[bin0:]
CT = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}
NC = {'VEC3': 3, 'SCALAR': 1}


def read(ai):
    a = j['accessors'][ai]; bv = j['bufferViews'][a['bufferView']]
    off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    arr = np.frombuffer(blob, CT[a['componentType']], a['count'] * NC[a['type']], off)
    return arr.reshape(-1, NC[a['type']]) if NC[a['type']] > 1 else arr


out = bytearray(); views = []; accs = []


def add(arr, target, comp, typ, mm=False):
    while len(out) % 4: out.append(0)
    views.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': arr.nbytes, 'target': target})
    out.extend(arr.tobytes())
    a = {'bufferView': len(views) - 1, 'componentType': comp, 'count': len(arr), 'type': typ}
    if mm: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accs.append(a); return len(accs) - 1


for m in j['meshes']:
    for p in m['primitives']:
        pos = read(p['attributes']['POSITION']); idx = read(p['indices']).astype(np.int64)
        u, inv = np.unique(np.round(pos, 1), axis=0, return_inverse=True)
        idx = inv.reshape(-1)[idx]
        pi = add(u.astype(np.float32), 34962, 5126, 'VEC3', True)
        ii = add(idx.astype(np.uint16 if len(u) < 65536 else np.uint32), 34963, 5123 if len(u) < 65536 else 5125, 'SCALAR')
        p['attributes'] = {'POSITION': pi}; p['indices'] = ii
j['accessors'] = accs; j['bufferViews'] = views; j['buffers'] = [{'byteLength': len(out)}]
while len(out) % 4: out.append(0)
js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(out))
glb += struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + bytes(out)
open(dst, 'wb').write(glb)
print(f'{src} {len(b)/1e6:.1f} MB -> {dst} {len(glb)/1e6:.1f} MB')
