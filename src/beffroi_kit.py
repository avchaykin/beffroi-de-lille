"""Beffroi de Lille v2: low-colour-change print kit (Bambu Lab P2S, PLA). Every printed part is ONE colour.

Same scale and joints as src/beffroi_print.py (1:212.9, base 70 mm), but the colours come from separate parts:
  grey   G1 base 0-27.57 m | G2 shaft + crown corbel and glazed-band frame 27.57-67.40 m |
         G4 crown + spire 67.40-96.10 m. Railings and every other black detail too small to be a part are grey.
  black  crown inlay: the glazed-brick band 64.5-67.4 m (with its windows and frames) as a ring that drops
         over G2's centre post into the stone frame before G4 goes on (the 67.40 joint is the underside of
         the lintel band); lantern + mast (96.10 m up) on a peg; window-glass inserts.
  brick  brick-panel inserts.
Inserts are flat press-fit plates (1.2 mm brick, 0.8 mm glass) that fill pockets cut into the grey
structure, flush with the original surface, 0.08 mm clearance per side. They are found automatically:
for every outward planar face of a brick body (or the front face of a glass pane), the part not covered
by anything in front is the insert; slivers narrower than 1.6 mm, inserts under 5-6 mm2, and pockets
without solid material behind them are left grey. Inserts print face down (smooth face = visible face),
laid out per facade exactly as they sit on the building, so the plate is its own assembly map.
"""
import math

import build123d as bd
from cad import model

import beffroi_print as P
from v2_common import M, ext, octo_face

S = P.S
mm = P._p                                   # printed mm -> model mm
CUT1, CUT2, LANT = 27.57, 67.40, 96.10      # m
BAND = (64.50, 67.40)                       # glazed band (inlay) in G2
R_D, R_DIAG = 4.47, 5.41                    # inlay outline: half width, chamfer distance (m)
T_BRICK, T_GLASS = mm(1.2), mm(0.8)
FIT = mm(0.08)                              # insert clearance per side
FIT_INLAY = mm(0.15)
OPEN = mm(0.8)                              # remove insert features narrower than 2 x OPEN
MIN_AREA = {'brick': mm(1) ** 2 * 6, 'glass': mm(1) ** 2 * 5}
POST = mm(14.0)                             # centre post through the inlay (square)
POST_FIT = mm(0.3)
TENON2 = (12.0, 8.0)                        # mm, tenon on the post top into G4
PEG = (1.5, 3.0)                            # mm, lantern peg radius, height
E = mm(0.1)                                 # slab depth in front of a face when looking for occluders
THIN = mm(0.45)                             # occluders thinner than this cannot print: ignored, and removed
                                            # where they would sit in front of an insert (window bars, frames)
STATS = {}

GREY, BLACK, BRICKC = '#8A8B87', '#1E1E1E', '#8C3B27'


# ------------------------------------------------------------------ helpers
def bb_hit(a, b, tol=1.0):
    return (a.min.X - tol < b.max.X and a.max.X + tol > b.min.X and a.min.Y - tol < b.max.Y
            and a.max.Y + tol > b.min.Y and a.min.Z - tol < b.max.Z and a.max.Z + tol > b.min.Z)


def solids(x):
    if x is None:
        return []
    return [s for s in x.solids()] if hasattr(x, 'solids') else [x]


def cut_all(shape, cutters):
    bbs = shape.bounding_box()
    near = [c for c in cutters if bb_hit(bbs, c.bounding_box())]
    if not near:
        return [shape]
    try:
        return solids(shape.cut(*near))
    except Exception:
        out = [shape]
        for c in near:
            out = [p for o in out for p in solids(o - c)]
        return out


def clip_z(shape, z0, z1):
    return P._clip(shape, z0, z1)


def in_octagon(x, y, d, diag):
    return abs(x) <= d * M and abs(y) <= d * M and abs(x) + abs(y) <= diag * math.sqrt(2) * M


def compass(n):
    bearing = (47.5 - math.degrees(math.atan2(n.Y, n.X))) % 360
    names = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
    return names[int((bearing + 22.5) // 45) % 8]


def key_prism(side, height, key, z0, lead=0.0):
    return P._key_prism(side, height, key, z0, lead)


def socket_at(z0, side_mm, height_mm):
    """Same socket as beffroi_print.socket(): CLEAR per side, keyed, 45 deg roof, 0.5 mm mouth flare."""
    s = mm(side_mm + 2 * P.CLEAR)
    depth = mm(height_mm + 0.4)
    pocket = key_prism(s, depth, mm(P.KEY + (2 - 2 ** 0.5) * P.CLEAR), z0 - 1.0)
    sq = bd.Plane.XY.offset(z0 + depth - 1.0) * bd.Rectangle(s, s)
    apex = bd.Plane.XY.offset(z0 + depth - 1.0 + s / 2 - 0.01) * bd.Rectangle(0.02, 0.02)
    mouth = bd.loft([bd.Plane.XY.offset(z0 - 1.0) * bd.Rectangle(s + mm(1.0), s + mm(1.0)),
                     bd.Plane.XY.offset(z0) * bd.Rectangle(s + mm(1.0), s + mm(1.0)),
                     bd.Plane.XY.offset(z0 + mm(0.5)) * bd.Rectangle(s, s)], ruled=True)
    return pocket + bd.loft([sq, apex]) + mouth


def round_socket(z0, r_mm, depth_mm):
    r, d = mm(r_mm + P.CLEAR), mm(depth_mm + 0.3)
    cyl = bd.Pos(0, 0, z0 - 1.0) * bd.Cylinder(r, d + 1.0, align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,))
    roof = bd.Pos(0, 0, z0 + d) * bd.Cone(r, 0.01, r, align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,))
    mouth = bd.Pos(0, 0, z0 - 1.0) * bd.Cone(r + mm(0.5), r, mm(0.5) + 1.0, align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,))
    return cyl + roof + mouth


# ------------------------------------------------------------------ sorting the v2 print spec
def tagged_items():
    """[(kind, label, solid)] with kind grey / brick / glass / lantern, plus hidden cores (grey)."""
    out = []
    for label, color, shapes in P.printable_spec():
        if label == 'print_core':
            continue
        if label == 'lantern_print':
            kind = 'lantern'
        elif 'brick' in label and 'glazed' not in label:
            kind = 'brick'
        elif ('glass' in label and 'blocks' not in label) or label in ('crown_windows', 'shaft_windows'):
            kind = 'glass'
        else:
            kind = 'grey'
        out += [(kind, label, s) for s in shapes]
    cores = [bd.Pos(0, 0, 26.0 * M) * bd.Box(6.6 * M, 6.6 * M, 3.0 * M),        # under joint 1
             bd.Pos(0, 0, 61.0 * M) * bd.Box(6.6 * M, 6.6 * M, 4.4 * M),        # shaft top
             bd.Pos(0, 0, 63.85 * M) * bd.Box(6.6 * M, 6.6 * M, 1.3 * M),       # floor under the inlay
             bd.Pos(0, 0, (BAND[0] + CUT2) / 2 * M) * bd.Box(POST, POST, (CUT2 - BAND[0]) * M),   # post
             bd.Pos(0, 0, 69.0 * M) * bd.Box(6.6 * M, 6.6 * M, 3.2 * M),        # above joint 2 (socket)
             bd.Pos(0, 0, 93.5 * M) * bd.Cylinder(0.55 * M, (LANT - 93.5) * M,
                                                   align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,)),
             # backing behind the shaft's 0.13 m brick skin (3.45-3.58) and its windows (N_BACK 3.45)
             bd.Pos(0, 0, 44.6 * M) * bd.Box(6.88 * M, 6.88 * M, 28.0 * M),          # 30.6-58.6, behind panes
             # backing behind the crown window row (panes at 4.25)
             ext(octo_face(4.21, 2 * 4.21 - 5.2 * math.sqrt(2)), 68.25, 71.25)]
    out += [('grey', 'print_core', c) for c in cores]
    return out


def zones(items):
    """Split into A (0-CUT1), B (CUT1-CUT2), C (CUT2 up, but everything except the lantern), L (lantern)."""
    Z = {'A': [], 'B': [], 'C': [], 'L': []}
    for kind, label, s in items:
        if kind == 'lantern':
            Z['L'] += [(kind, label, p) for p in clip_z(s, LANT, 200.0)]
            continue
        bb = s.bounding_box()
        for zone, z0, z1 in (('A', 0.0, CUT1), ('B', CUT1, CUT2), ('C', CUT2, 200.0)):
            if bb.max.Z <= z0 * M + 1e-3 or bb.min.Z >= z1 * M - 1e-3:
                continue
            inside = bb.min.Z >= z0 * M - 1e-3 and bb.max.Z <= z1 * M + 1e-3
            Z[zone] += [(kind, label, p) for p in ([s] if inside else clip_z(s, z0, z1))]
    return Z


# ------------------------------------------------------------------ crown inlay
def extract_inlay(B):
    rface = octo_face(R_D, 2 * R_D - R_DIAG * math.sqrt(2))
    rprism = ext(rface, BAND[0], BAND[1])
    rbb = rprism.bounding_box()
    band, keep = [], []
    for it in B:
        kind, label, s = it
        bb = s.bounding_box()
        c = bb.center()
        if (label.startswith('crown') and bb.min.Z >= BAND[0] * M - 1 and bb.max.Z <= BAND[1] * M + 1
                and in_octagon(c.X, c.Y, R_D, R_DIAG)):
            band.append(s)
        else:
            keep.append(it)
    raw = [p for s in band for p in solids(s & rprism)]
    cutters = []
    for kind, label, s in keep:
        if not bb_hit(s.bounding_box(), rbb):
            continue
        if label == 'print_core':
            bb = s.bounding_box()
            if bb.size.X < POST * 1.01:                       # the post: drop-over hole with POST_FIT
                cutters.append(bd.Pos(0, 0, (BAND[0] + BAND[1]) / 2 * M)
                               * bd.Box(POST + 2 * POST_FIT, POST + 2 * POST_FIT, (BAND[1] - BAND[0]) * M + 2))
            continue
        try:
            cutters.append(bd.offset(s, FIT_INLAY, kind=bd.Kind.INTERSECTION))
        except Exception:
            cutters.append(s)
    inlay = [p for s in raw for p in cut_all(s, cutters)]
    return inlay, keep


# ------------------------------------------------------------------ inserts
def _plane_for(n, origin):
    right = bd.Vector(0, 0, 1).cross(n)
    if right.length < 1e-6:
        return None
    return bd.Plane(origin=origin, x_dir=right.normalized(), z_dir=n)


def _opened(face, r):
    out = []
    try:
        shrunk = bd.offset(face, -r, kind=bd.Kind.INTERSECTION)
    except Exception:
        return out
    for f in (shrunk.faces() if hasattr(shrunk, 'faces') else [shrunk]):
        try:
            grown = bd.offset(f, r, kind=bd.Kind.INTERSECTION)
            out += list(grown.faces()) if hasattr(grown, 'faces') else [grown]
        except Exception:
            pass
    return out


def min_dim(s):
    b = s.bounding_box()
    return min(b.size.X, b.size.Y, b.size.Z)


def find_inserts(zone_items, kind, zone_name):
    """Inserts for every item of `kind` (brick / glass) in a zone.
    Returns (inserts, consumed): inserts = [dict(kind, group, solid, pocket, local, xg, yg)], consumed =
    ids of glass panes replaced by inserts."""
    all_solids = [s for _, _, s in zone_items]
    t = T_BRICK if kind == 'brick' else T_GLASS
    inserts, consumed = [], set()
    for idx, (k, label, b) in enumerate(zone_items):
        if k != kind:
            continue
        if kind == 'glass' and min_dim(b) > T_GLASS:
            continue            # a glass VOLUME (e.g. the spire loggia drum) is structure, not a pane
        faces = []
        for f in b.faces():
            try:
                if not f.is_planar:
                    continue
                n = f.normal_at()
            except Exception:
                continue
            c = f.center()
            r = math.hypot(c.X, c.Y)
            if abs(n.Z) > 0.5 or r < 1:
                continue
            if (n.X * c.X + n.Y * c.Y) / (r * math.hypot(n.X, n.Y)) < 0.85:
                continue
            faces.append((f.area, f, n))
        if kind == 'glass':
            faces = sorted(faces, key=lambda x: -x[0])[:1]
        # thin solids cannot print and are ignored as occluders, except glass panes: they become inserts
        others = [o for j, o in enumerate(all_solids)
                  if j != idx and (min_dim(o) >= THIN or zone_items[j][0] == 'glass')]
        made = False
        for _, f, n in faces:
            if f.area < MIN_AREA[kind]:
                continue
            pl = _plane_for(n, f.center())
            if pl is None:
                continue
            try:
                slab = bd.extrude(f, amount=E, dir=(n.X, n.Y, n.Z))
            except Exception:
                continue
            vis = cut_all(slab, others)
            for v in vis:
                for g in v.faces():
                    try:
                        gn = g.normal_at()
                    except Exception:
                        continue
                    if gn.dot(n) > -0.99 or abs(n.dot(g.center() - f.center())) > 0.5:
                        continue
                    loc = pl.to_local_coords(g)
                    for h in _opened(loc, OPEN):
                        if h.area < MIN_AREA[kind]:
                            continue
                        ins_l = bd.extrude(h, amount=t, dir=(0, 0, -1))
                        try:
                            pk_face = bd.offset(h, FIT, kind=bd.Kind.INTERSECTION)
                            pk_face = pk_face.faces()[0] if hasattr(pk_face, 'faces') else pk_face
                        except Exception:
                            continue
                        pk_l = bd.Pos(0, 0, mm(0.3)) * bd.extrude(pk_face, amount=t + mm(0.3), dir=(0, 0, -1))
                        ins_w = pl.from_local_coords(ins_l)
                        # solid material must be behind (>= 75 % of the insert volume; a small void
                        # behind part of it still holds a press-fit plate)
                        mat = [o for o in all_solids if bb_hit(o.bounding_box(), ins_w.bounding_box())
                               and not (kind == 'glass' and o is b)]
                        rest = sum(x.volume for x in cut_all(ins_w, mat))
                        if rest > 0.25 * ins_w.volume:
                            continue
                        # duplicates (coplanar faces of overlapping brick bodies)
                        if any(bb_hit(ins_w.bounding_box(), q['solid'].bounding_box(), 0)
                               and sum(x.volume for x in solids(ins_w & q['solid'])) > 0.3 * ins_w.volume
                               for q in inserts):
                            continue
                        cg = ins_w.bounding_box().center()
                        front = pl.from_local_coords(bd.extrude(h, amount=mm(3), dir=(0, 0, 1)))
                        inserts.append(dict(kind=kind, group=f'{zone_name} {compass(n)}', solid=ins_w,
                                            pocket=pl.from_local_coords(pk_l), local=ins_l, n=n, front=front,
                                            xg=cg.dot(bd.Vector(0, 0, 1).cross(n).normalized()), yg=cg.Z))
                        made = True
        if made and kind == 'glass':
            consumed.add(idx)
    return inserts, consumed


# ------------------------------------------------------------------ the kit
ZONE_NAMES = {'A': 'base', 'B': 'shaft', 'C': 'crown-spire'}


def build_kit():
    """All parts in assembled position (model mm): dict with grey pieces, black parts, inserts."""
    Z = zones(tagged_items())
    inlay, Z['B'] = extract_inlay(Z['B'])
    ins_all, grey = [], {}
    for zn in ('A', 'B', 'C'):
        items = Z[zn]
        ins_b, _ = find_inserts(items, 'brick', ZONE_NAMES[zn])
        ins_g, used = find_inserts(items, 'glass', ZONE_NAMES[zn])
        pockets = [q['pocket'] for q in ins_b + ins_g]
        fronts = [q['front'] for q in ins_b + ins_g]
        body, dropped = [], 0
        for idx, (k, label, s) in enumerate(items):
            if k == 'glass' and idx in used:
                continue
            if min_dim(s) < THIN and any(bb_hit(s.bounding_box(), f.bounding_box(), 0)
                                         and solids(s & f) for f in fronts):
                dropped += 1
                continue
            body += cut_all(s, pockets)
        STATS[zn] = dict(brick=len(ins_b), glass=len(ins_g), panes_replaced=len(used), thin_dropped=dropped)
        grey[zn] = body
        ins_all += ins_b + ins_g
    # joints
    grey['A'].append(P.tenon(0))
    sock1 = P.socket(0)
    grey['B'] = [p for s in grey['B'] for p in cut_all(s, [sock1])]
    grey['B'].append(key_prism(mm(TENON2[0]), mm(TENON2[1]), mm(P.KEY), CUT2 * M, mm(P.LEAD)))
    sock2 = socket_at(CUT2 * M, *TENON2)
    grey['C'] = [p for s in grey['C'] for p in cut_all(s, [sock2])]
    peg = bd.Pos(0, 0, LANT * M) * bd.Cylinder(mm(PEG[0]), mm(PEG[1]), align=(bd.Align.CENTER,) * 2 + (bd.Align.MIN,))
    grey['C'].append(peg)
    lsock = round_socket(LANT * M, *PEG)
    lantern = [p for _, _, s in Z['L'] for p in cut_all(s, [lsock])]
    return dict(G1=grey['A'], G2=grey['B'], G4=grey['C'], inlay=inlay, lantern=lantern, inserts=ins_all)


# ------------------------------------------------------------------ print poses and plates
BED, MARGIN, GAP = 256.0, 15.0, 4.0


def posed(shapes, z0):
    return [P._scaled(bd.Pos(0, 0, -z0 * M) * s) for s in shapes]


def insert_print(q):
    """Insert -> printed mm, face down (visible face on the bed), centred on its own bbox."""
    s = P._scaled(bd.Rot(0, 180, 0) * q['local'])
    c = s.bounding_box()
    return bd.Pos(-c.center().X, -c.center().Y, -c.min.Z) * s


def group_layout(qs):
    """Place one facade's inserts as on the building (mirrored, face down). Returns (shapes, w, h)."""
    placed = []
    for q in qs:
        s = insert_print(q)
        placed.append(bd.Pos(-q['xg'] * S, q['yg'] * S, 0) * s)
    xs = [p.bounding_box() for p in placed]
    x0, y0 = min(b.min.X for b in xs), min(b.min.Y for b in xs)
    x1, y1 = max(b.max.X for b in xs), max(b.max.Y for b in xs)
    return [bd.Pos(-x0, -y0, 0) * p for p in placed], x1 - x0, y1 - y0


def pack(groups):
    """Shelf-pack (name, shapes, w, h) onto BED plates. Returns [[(name, shapes, dx, dy)], ...]."""
    plates, cur, x, y, row_h = [], [], MARGIN, MARGIN, 0.0
    for name, shapes, w, h in sorted(groups, key=lambda g: -g[3]):
        if w > BED - 2 * MARGIN:
            raise ValueError(f'group {name} too wide ({w:.0f} mm)')
        if x + w > BED - MARGIN:
            x, y, row_h = MARGIN, y + row_h + GAP, 0.0
        if y + h > BED - MARGIN:
            plates.append(cur)
            cur, x, y, row_h = [], MARGIN, MARGIN, 0.0
        cur.append((name, shapes, x, y))
        x, row_h = x + w + GAP, max(row_h, h)
    if cur:
        plates.append(cur)
    return plates


def kit_plates(kit):
    """[(plate name, colour, [(object name, [shapes in plate mm])])]"""
    grey = [('Beffroi G1 base', posed(kit['G1'], 0.0)), ('Beffroi G2 shaft', posed(kit['G2'], CUT1)),
            ('Beffroi G4 crown + spire', posed(kit['G4'], CUT2))]
    # the three tall pieces go to three corners (base front-left, crown front-right, shaft back-right):
    # organic tree supports branch out sideways and collided (Bambu G-code conflict check) when the pieces
    # stood in a row 25 mm apart; in the corners they are >100 mm apart
    row = []
    for (name, shp), (cx, cy) in zip(grey, ((0, 0), (1, 1), (1, 0))):
        bb = bd.Compound(shp).bounding_box()
        x = MARGIN if cx == 0 else BED - MARGIN - bb.size.X
        y = MARGIN if cy == 0 else BED - MARGIN - bb.size.Y
        row.append((name, [bd.Pos(x - bb.min.X, y - bb.min.Y, 0) * s for s in shp]))
    plates = [('grey structure', GREY, row)]

    blacks = [('crown inlay', posed(kit['inlay'], BAND[0])), ('lantern + mast', posed(kit['lantern'], LANT))]
    groups = []
    for name, shp in blacks:
        bb = bd.Compound(shp).bounding_box()
        groups.append((name, [bd.Pos(-bb.min.X, -bb.min.Y, 0) * s for s in shp], bb.size.X, bb.size.Y))
    by = {}
    for q in kit['inserts']:
        by.setdefault((q['kind'], q['group']), []).append(q)
    bricks = []
    for (kind, g), qs in sorted(by.items()):
        shapes, w, h = group_layout(qs)
        (groups if kind == 'glass' else bricks).append((f'{kind} {g}', shapes, w, h))
    for colour, hexc, gl in (('black', BLACK, groups), ('brick', BRICKC, bricks)):
        for i, plate in enumerate(pack(gl)):
            objs = [(name, [bd.Pos(dx, dy, 0) * s for s in shapes]) for name, shapes, dx, dy in plate]
            plates.append((f'{colour} {i + 1}', hexc, objs))
    return plates


# ------------------------------------------------------------------ preview models
_KIT = None


def kit():
    global _KIT
    if _KIT is None:
        _KIT = build_kit()
    return _KIT


def _group(shapes, label, color):
    g = bd.Compound(shapes)
    g.label, g.color = label, color
    return g


@model
def beffroi_kit_assembled():
    k = kit()
    return bd.Compound(children=[
        _group(k['G1'] + k['G2'] + k['G4'], 'grey', GREY),
        _group(k['inlay'] + k['lantern'] + [q['solid'] for q in k['inserts'] if q['kind'] == 'glass'], 'black', BLACK),
        _group([q['solid'] for q in k['inserts'] if q['kind'] == 'brick'], 'brick', BRICKC)], label='kit')


@model
def beffroi_kit_plates():
    """Every print plate side by side (plate i at x = i * 280 mm), coloured by filament."""
    kids = []
    for i, (pname, hexc, objs) in enumerate(kit_plates(kit())):
        bed = bd.Pos(i * 280 + BED / 2, BED / 2, -0.6) * bd.Box(BED, BED, 1.0)
        kids.append(_group([bed], f'bed {i + 1}', '#d8d8d8'))
        kids.append(_group([bd.Pos(i * 280, 0, 0) * s for _, shp in objs for s in shp], pname.replace(' ', '_'), hexc))
    return bd.Compound(children=kids, label='plates')


if __name__ == "__main__":
    beffroi_kit_assembled()
    beffroi_kit_plates()
