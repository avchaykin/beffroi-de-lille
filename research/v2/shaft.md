# v2 survey: SHAFT (27.1 - 63.2 m)

Surveyor notes for `src/v2_shaft.py`. All sizes in metres, model frame (Z up from ground, +X = NE face normal,
-X = SW main facade, -Y = SE face, giants at W corner).

**Face-local coordinates** (as in the v1 code, which builds one face on +Y and copies it with `rot4`):
`t` = horizontal offset along the face from the face centre line, `n` = distance from the tower axis along the
face normal. A box "t ±0.27, n 3.58-3.77" on the +Y face is `B(0, (3.58+3.77)/2, z0, 0.54, 0.19, dz)`.
Unless a row says otherwise, an item is the same on all four faces (mesh and photos agree, see "Per-face differences").

## Key findings (read first)

1. **The brick panels sit much deeper than in v1.** In the MEL mesh, the face centre (brick + concrete grid) is at
   n = 3.58 (brick, median) and 3.77 (front of the concrete grid). That depth is **constant from 29 m to 60.5 m on all three stages**.
   The stage half-widths 4.33 / 4.12 / 3.94 (the fixed envelope) are reached only by the **corner ribs**, at |t| ≈ 2.5-3.4.
   v1 puts the brick at h-0.22 (4.11 / 3.90 / 3.72), which is 0.15-0.5 m too far out. The setbacks at 36.8 and 45.8 happen
   **only on the corner ribs**; the brick faces do not step back.
2. **The corners are cut back.** The radius along the diagonal is only ≈ 4.85-5.0 m (mean of 4 corners at 33-50 m;
   a square corner at 4.33 would give 6.12). Each corner is a **round column on the diagonal**, flanked by two flat stepped
   ribs, one on each face (see the pier-cluster rows below). It is not a 1.5 m square block.
3. **Each 9 m storey has ONE row of 3 windows**, not two windows per bay. Each window has a glazed upper sash and a
   white louvred lower part. The rest of the storey is brick in the side bays and a **glass-block strip** in the centre bay.
   That strip runs the full height from 30.6 to 58.4 m, behind the clock too, and concrete transoms break it at the collar heights.
4. The collar rings are spaced **≈ 3.0 m** (33.2, 36.3, 39.25, 42.3, 45.3, 48.25, 51.2), and at **54.0-54.55** there is a
   **gadrooned collar** above which the column is a **reeded bundle** up to 60.9 m. v1 uses a 3.15 m spacing from 30.3.
5. **Clock** (all 4 faces, centre z 33.2-33.3): **two concentric thin iron rings** (r ≈ 1.88 and 1.49) with 12 white
   markers on them. The markers at 12, 3, 6 and 9 are elongated hexagons (pointed bars), the other eight are rectangular bars.
   The dial also has white tapered hands, a white conical boss and small iron anchor studs. There is **no dial plate**:
   brick, the mullions and the glass-block strip show through.
6. **The shaft foot has a central balcony on every face.** The slab is at ≈ 27.35-27.55, t ±1.15, and projects to n ≈ 6.0 (mesh),
   with an ornamental iron railing on 3 sides. A brick box with concrete posts and a pendant carries it (that part is in
   the base zone). Behind it is a 2-leaf white door (0.95 x 2.7) and one window in each side bay. A concrete band runs at 30.35-30.7.
7. **The top of the shaft (58.4-61.0) is concrete, not brick.** It has 3 stepped, recessed frames with small windows. Above that
   is a frieze of **13 vertical ribs** (61.0-62.2) on a plane at n ≈ 3.85-4.0, then a plain heavy cornice band (62.2-63.2) out to n ≈ 4.3-4.45.
   Large quarter-round **corner consoles** above each column carry the crown corners out to a diagonal radius of ≈ 5.4-5.5.
   The 1928 chevron band (62.3-62.9) **is not visible on the built tower** (photos 0, 2, 3); the level V
   "vue en dessous" plan puts its triangles and roundels in the soffit. v1's octagonal loft (60.5-61.9) is ≈ 0.5 m too far out at the face centres.

## Inventory

| # | Item | Faces | z (m) | Position / size (m) | Material | Source | Conf. | v1 |
|---|------|-------|-------|---------------------|----------|--------|-------|----|
| 1 | Brick panel plane (face core) | all | 27.5-58.4 | brick face at n = 3.58 for \|t\| < 2.45; constant over all 3 stages (no setback) | BRICK | mesh slices (face median 3.53-3.72, 29-60 m) | measured | wrong (v1 n = h-0.22 = 4.11/3.90/3.72) |
| 2 | Concrete grid front plane | all | 27.5-61.0 | mullions, bands, frames project to n = 3.77 (0.19 proud of brick) | CONCRETE | mesh (max \|t\|<2 = 3.76-3.79 constant) | measured | crude (v1 pilasters R deep at 4.11-4.33) |
| 3 | Mullion pilasters (2 per face) | all | 27.5-61.0 continuous | t = ±(0.70-1.05), 0.35 wide, front n 3.77 | CONCRETE | photo 0 (370 px face/80 px/m), photo 3 (84 px/m: 0.36), drawing ±(0.75-1.0) | estimated | crude (v1 0.30 wide at ±0.85) |
| 4 | Bay layout | all | 27.5-61 | side bays t ±(1.05-2.45), 1.40 wide, centre ±0.70; centre bay 1.40 | BRICK | photos 0/3 (1.31-1.43), drawing (-2.45..-1.0) | estimated | crude (v1 bays at ±1.6) |
| 5 | Face edge strip A (inner rib step) | all | 27.5-60.9 | t ±(2.45-2.75), front n ≈ 3.95 | CONCRETE | drawing lines -2.45/-2.75 at z 42; photo 1 mid (two stepped strips) | estimated | missing |
| 6 | Corner rib B (the outermost element on each face) | all, both sides of each face | 27.5-36.8 / 36.8-45.8 / 45.8-60.9 | t ±(2.75-3.10); front n = 4.33 / 4.12 / 3.94 (= SHAFT h; mesh 4.38/4.20/4.00); back into the core at n 3.6 | CONCRETE | mesh bins \|t\| 2.5-3.0; plan II-IV quadrant arms 0.55-0.6 wide reaching ±4.4; drawing | measured | wrong (v1 solid 1.5x1.5 pier) |
| 7 | Rib B setback transitions | all | 36.55-36.8 and 45.5-45.8 | front of rib B steps back 0.21 / 0.18 with a quarter-round (R ≈ 0.2) | CONCRETE | drawing outer contour (-4.45→-4.25 at 36.55-36.75, -4.25→-4.0 at 45.5-45.75); mesh | measured | crude (v1 sharp step of the whole face) |
| 8 | Corner column (one per corner, on the diagonal) | 4 corners | 30.3-54.0 plain | centre (±3.42, ±3.42) (on the diagonal), r 0.29 (stage 1 r 0.32, stage 2 r 0.27); its front reaches a diagonal radius ≈ 5.15 | CONCRETE | drawing column t 3.1-3.75 (s1), 3.25-3.75 (s2); photo 0 t 2.94-3.5; photos 1/2 (column on the arris); mesh diagonal radius 4.6-5.4 | estimated | wrong (v1: 2 half-round flutes on each face, square block) |
| 9 | Corner core behind column | 4 corners | 27.5-60.9 | the core square at ±3.6 is chamfered/cut at the corner so the column stands free (chamfer leg ≈ 0.5); fill between rib B and the column | CONCRETE | mesh diagonal radius ≈ 4.85-5.0; plan II-IV (core corner at -3.6/3.55 with a step) | estimated | wrong |
| 10 | Column pedestal (bell) at the shaft foot | 4 corners | 27.3-30.2 (cap 30.2-30.35) | reeded/fluted tapered drum, dia ≈ 1.0 top, 1.25 bottom, centred on the column; rounded shoulder at 29.8-30.0 | CONCRETE | drawing (t 3.1-4.0, top 30.0); photo 1 foot, photo 0 (z 27.3-30.1) | estimated | missing |
| 11 | Pedestal base cushion ring | 4 corners | 27.0-27.4 | ring dia ≈ 1.6, sits on the base corner | CONCRETE | photo 1 foot | estimated | missing (boundary with base) |
| 12 | Ball knobs at column foot (1928) | 4 corners | 30.3-30.6 | ellipsoid r ≈ 0.12 x 0.18 at t 3.45 and 3.85 | CONCRETE | drawing only; not visible on photo 1 | guessed | missing (optional, drawing-only) |
| 13 | Collar rings on columns | 4 corners | 33.10-33.35, 36.20-36.45, 39.10-39.40, 42.15-42.45, 45.15-45.45, 48.10-48.40, 51.00-51.35 | ring r_col + 0.10, 0.25-0.30 tall, tied as a block to rib B (drawing collar spans t 3.0-3.95) | CONCRETE | drawing (zoom crops); photos 0/1/2 (rings with lip) | measured | wrong (v1 3.15 m spacing from 30.3, square 1.6 blocks) |
| 14 | Gadrooned collar (capital ring) | 4 corners | 54.00-54.55 | 4-5 rounded lobes around the column, dia ≈ col + 0.3; at the same height as the floor IV band | CONCRETE | drawing (t 3.1-3.85); photos 1 mid, 2 right, 0 top | measured | missing |
| 15 | Reeded column bundle (upper stage) | 4 corners | 54.55-60.75 | 5 reeds (dia ≈ 0.16 each) forming a bundle ≈ 0.75 wide on the column axis | CONCRETE | drawing (5 flutes t 3.1-3.95); photos 1/2 (reeded above the collar, plain below) | measured | missing |
| 16 | Reed top lobes (capital) | 4 corners | 60.75-60.95 | rounded ends of the reeds under the console | CONCRETE | drawing; photo 2 right | estimated | missing |
| 17 | Drop ornaments ("lozenge") under the stage setbacks | all, both ends of each face | 35.3-36.6 and 44.5-45.7 | t ±(2.55-2.95), pointed bottom, round top, ≈ 0.4 x 1.25, 0.1 proud | CONCRETE | drawing only (not clearly seen in photos) | guessed | missing |
| 18 | Small corbel blocks on strip A | all, both sides | 39.0-39.4, 42.0-42.5, 48.1-48.5, 51.0-51.4 | t ±(2.40-2.55), ≈ 0.15 w x 0.4 h, 0.12 proud | CONCRETE | drawing; photos 0 (p0_2) and 3 (small grey squares at collar heights) | measured | missing |
| 19 | Floor bands (sill bands) | all | 36.15-36.50, 45.15-45.50, 54.10-54.50 | span t ±2.45 (across the bays and mullions), front n 3.80 | CONCRETE | photos 0/1/2/3 (band directly under the windows, level with the collars); drawing | measured | crude (v1 0.4 m band at floor-0.2) |
| 20 | Lintel band above foot openings | all | 30.35-30.70 | across all 3 bays, t ±2.45 | CONCRETE | photo 0 (grey blocks above door and windows); drawing (line 30.55-30.75) | estimated | missing |
| 21 | Storey windows II/III/IV (one per bay) | all | 36.50-38.30, 45.50-47.30, 54.50-56.30 | at t = 0, ±1.75; outer frame 0.55 w x 1.80 h, white frame 0.05; set 0.10 behind the grid (n 3.67) | GLASS + CONCRETE frame | photos 0/2/3 (0.54 x 1.75-2.0); drawing (lower window + upper louvre, 36.9-38.5) | estimated | wrong (v1 two windows per bay, 0.4 x 0.6 and 0.4 x 0.9) |
| 22 | Window: upper glazed sash | all | storey + (1.05-1.75) | dark glass 0.40 x 0.65, white frame | GLASS | photos 0/2 | estimated | missing |
| 23 | Window: lower white louvre panel | all | storey + (0.05-1.0) | white horizontal blades, 0.45 x 0.95; a thin iron guard bar across at the transom | CLOCK (white) / IRON bar | photos 2/3 (white slats, black bar) | estimated | missing |
| 24 | Window lintel block | all | 38.30-38.75, 47.30-47.75, 56.30-56.75 | 0.70 w x 0.45 h, front n 3.80, above each window | CONCRETE | photos 0/2/3 | estimated | crude |
| 25 | Glass-block strip in the centre bay | all | 30.7-36.15, 38.75-45.15, 47.75-54.10, 56.75-58.4 | t ±0.27 (0.54 wide), glass face n 3.62, in a concrete frame 0.08 wide; blocks ≈ 0.18 module (3 across) | GLASSBLOCK | photos 0/1/3 (also behind the clock, p1_clock) | estimated | crude (v1 0.55 strip starting at floor+2.7) |
| 26 | Concrete transoms across the glass-block strip | all | 42.15-42.55, 48.10-48.50, 51.00-51.45 (+ thin bars ≈ every 1.2 m) | t ±0.35, 0.4 tall, front n 3.77 | CONCRETE | photo 3 (breaks at ≈ collar heights), photo 0 p0_1 | estimated | missing |
| 27 | Brick vertical relief stripes | all | 27.5-58.4 | faint vertical stripes, ≈ 3 per side bay (pitch 0.45), ≤ 0.02 relief; texture-level, optional | BRICK | photos 0/2 | guessed | missing (optional) |
| 28 | Brick top edge / concrete top zone | all | 58.4-61.0 | above 58.4 every bay is faced in concrete (no brick) | CONCRETE | photos 0/2/3 | measured | missing |
| 29 | Top framed recesses (3 per face) | all | 58.4-60.85 | one per bay, t = 0, ±1.75; outer frame = bay width 1.40; two inward steps of 0.08 deep x 0.10 wide; inner field 1.0 w | CONCRETE | drawing (frame -2.25..-1.2, 59.0-60.8, stepped); photos 0/2/3 | measured | crude (v1 0.95 x 1.8 block 59.0-60.8) |
| 30 | Top windows | all | 59.65-60.15 | 0.50 w x 0.50 h at the top of each recess; white louvre panel with a dark slit | GLASS / white | photos 0/2/3; drawing (0.45 x 0.40 at 59.7-60.1) | estimated | crude |
| 31 | Slot under each top window | all | 58.4-59.55 | 0.50 wide vertical recess, 0.08 deep; in the centre bay it continues the glass-block line | CONCRETE | photos 0/3 | estimated | missing |
| 32 | Small pendant brackets at the recess foot | all | 59.0-59.25 | 2 per recess at the inner frame corners, ≈ 0.1 x 0.25 | CONCRETE | drawing only | guessed | missing |
| 33 | Frieze base fillet | all | 60.85-61.00 | full face width t ±3.0, front n 3.85 | CONCRETE | drawing; photos | measured | crude |
| 34 | Fluted (ribbed) frieze | all | 61.00-62.20 | background plane n 3.85; 13 vertical ribs, pitch 0.45, centred on t = 0 (t = 0, ±0.45 ... ±2.7), each 0.22 w x 0.15 proud, 61.10-62.05, rounded (half-round) lower ends | CONCRETE | drawing (13 flutes 61.0-62.15); photos 2/3 (13 ribs, rounded bottoms); mesh face 3.78-4.02 | measured | crude (v1 17 thin ribs at n 4.74, 61.95-62.5) |
| 35 | Cornice band above the frieze | all | 62.20-63.20 | plain heavy fascia, front n 4.35 at 62.3 to 4.45 at 63.2, flat soffit underneath (0.4 overhang) | CONCRETE | mesh face centre 4.29 (62.5), 4.42 (63.0); photos 0/2 | measured | wrong (v1 octagonal prism at 4.72 plus chevrons) |
| 36 | Chevron / zig-zag band (1928 design) | all | 62.30-62.90 | V's with roundels; built: NOT visible on the front, possibly soffit coffers (level V plan) | CONCRETE | drawing + level V plan; absent in photos 0/2/3 | measured (drawing) | wrong (v1 models 8 rotated cubes on the front: remove or move to the soffit) |
| 37 | Corner console (main) | 4 corners | 60.95-62.95 | on the diagonal above the column, quarter-round profile R ≈ 1.1, from diagonal radius 5.0 out to ≈ 5.45; width ≈ 0.9; stepped blocks on top (0.45 x 0.9 at 62.0-62.95) | CONCRETE | drawing (corbel -4.0 → -5.1 between 61-63); photo 2 right (big rounded scroll blocks); mesh diagonal radius 5.2 (61) / 5.36 (61.5) / 5.4-5.47 (62-63) | measured | crude (v1 octagonal loft) |
| 38 | Side consoles at the frieze ends | all, both ends | 61.0-62.9 | t ±(3.0-3.3), S/scroll profile from n 3.95 to 4.6, 0.3 thick | CONCRETE | photo 0 top (scroll at the frieze ends); mesh \|t\| 2.5-3.0: 4.32 (61) / 4.52 (61.5) / 4.63 (62) / 4.79 (62.5) | estimated | missing |
| 39 | Zig-zag strip on the side console | all, both ends | 61.0-62.0 | t ±(3.05-3.3), small vertical zig-zag ornament | CONCRETE | drawing only | guessed | missing |
| 40 | Clock: outer iron ring | all 4 | centre 33.25 | flat ring r 1.88 (mid), section 0.08 x 0.08, plane n 3.88 (0.3 proud of brick, on short iron standoffs) | IRON | photos 0/1 (p1_clock), drawing (r 2.05 outer line); mesh 33-33.5 | estimated | wrong (v1 white torus r 2.05) |
| 41 | Clock: inner iron ring | all 4 | centre 33.25 | r 1.49, section 0.06 x 0.08, same plane | IRON | photo 1 clock zoom (ratio 0.73 of marker radius) | estimated | wrong (v1 white torus r 1.2) |
| 42 | Clock: hour markers 12/3/6/9 | all 4 | centre 33.25 | radial elongated hexagon (pointed ends), r 1.42-2.05, 0.24 wide, 0.05 thick, n 3.92 | CLOCK | photos 0/1 | estimated | wrong (v1 spheres) |
| 43 | Clock: other 8 markers | all 4 | centre 33.25 | radial rectangular bars r 1.45-2.03, 0.17 wide, 0.05 thick | CLOCK | photos 0/1 | estimated | wrong (v1 spheres) |
| 44 | Clock: hands | all 4 | centre 33.25 | hour hand: tapered, length 1.17, max width 0.20, pointed tip; minute hand: length 1.75 plus tail 0.55, width 0.16, flat 0.04; planes n 3.98 / 4.03 | CLOCK | photo 1 clock zoom; mesh (projection to 4.2-4.4 at z 33-33.5) | estimated | crude (v1 boxes) |
| 45 | Clock: centre boss | all 4 | 33.25 | white cone, base r 0.20, 0.35 long, pointing outward (tip n ≈ 4.35) | CLOCK | photo 1 zoom; mesh | estimated | missing |
| 46 | Clock: anchor studs | all 4 | around 33.25 | ≈ 12 dark studs r 0.04 at r 2.15, between the markers; they fix the rings to the wall | IRON | photo 1 zoom | estimated | missing |
| 47 | Mullions and glass-block strip run behind the dial | all 4 | 30.7-36.15 | the dial is open; grid, brick and glass block continue behind it | - | photo 1 clock zoom | measured | wrong (v1 has no glass block in stage 1) |
| 48 | Foot door (under the clock) | all (SW and SE confirmed) | 27.55-30.25 | t ±0.48 (0.95 w), 2 white leaves, each with a tall dark glazed panel in the upper half (0.25 x 1.0); set at n 3.65 | GLASS + white frame | photos 0/1 (p0_3, p1_foot) | estimated | crude (v1 0.9 x 2.4 glass at 28.4) |
| 49 | Foot side windows | all | 28.25-30.25 | t ±1.75, 0.50 w x 2.0 h, white frame, 2 stacked dark panes (upper 0.8, lower 0.75) | GLASS | photos 0/1 | estimated | crude (v1 0.4 x 1.25 at 29.0) |
| 50 | Foot balcony slab | all (SE abuts the wing below ≈ 28.5) | 27.35-27.55 | t ±1.15, from the face out to n 6.0 (projects ≈ 2.4 m) | CONCRETE | mesh slices 27.3/27.8/28.3 (loop from n 4.6 to 6.0, t ±1.1); photos 0/1 | measured | wrong (v1 slab 1.9 x 0.7 at 28.15) |
| 51 | Foot balcony railing | all | 27.55-28.65 | 3 sides (front at n 5.95, sides t ±1.12 from n 4.6 to 5.95); ornamental square-scroll panels, top rail 0.05 | IRON | photos 0/1; drawing (scrollwork 27.55-28.6); mesh | measured | crude (v1 flat iron plate 1.9 x 0.9) |
| 52 | Lamp bar with 2 lamps | SW (confirmed); others unknown | 28.55-28.65 | horizontal iron bar t ±2.0 at the railing top, lamp heads (≈ 0.2 cylinders) at t ±1.85 | IRON | photos 0/1 | estimated | missing |
| 53 | Balcony support box + pendant (below the slab) | all | 22.6-27.35 | brick box t ±1.15 out to n 6.0-6.3 with concrete corner posts; a central concrete pendant (0.25 w) hangs to ≈ 24.4 with a pointed end; a lightning-conductor cable below | BRICK/CONCRETE | photo 0 (p0_3), mesh 26.8/27.3 | estimated | missing (BASE zone, boundary item) |
| 54 | Stepped glacis beside the balcony box | all | ≈ 24-27.9 | between the box and the corner pedestals, t ±(1.2-2.4), dark horizontal steps/slats | CONCRETE | photos 0/1 (p0_3, p1_foot) | guessed | missing (mostly BASE zone) |
| 55 | Corner terrace railings at the shaft foot | 4 corners | 27.5-28.6 | ornamental iron railings around the base corner pinnacles (\|t\| 4.6-6) | IRON | photos 0/1; drawing | estimated | handled by BASE (`railing` at 26.5) |
| 56 | Rib B foot spur | all, both sides | 24.5-28.2 | rib B ends on a 0.6 x 0.9 block (27.3-28.2) and flares down as a sloped spur to the base | CONCRETE | photo 0 (p0_3 right) | guessed | missing (boundary) |
| 57 | Corbel / crown boundary | all | 63.2 | the cornice top at 63.2 must meet the crown floor (CROWN0) | CONCRETE | - | measured | ok |

## Per-face differences

- **SW (-X, main)**: seen frontally in photo 0 (whole shaft) and photo 2 (left face, 20° off its normal).
  Clock, foot door, balcony with lamp bar, and 3 windows per storey are all confirmed.
- **SE (-Y)**: seen obliquely in photo 1 (right face) and photo 2 (right, 70°). It has a clock, the foot door and a railing at the E end.
  In the mesh, the Hôtel de Ville wing is attached to this face up to ≈ 28.5 m, so the balcony box below 27.5 m is merged
  into the wing. From 28.8 m up, the SE face is free and identical to the others.
- **NE (+X) and NW (+Y)**: no photo shows them clearly. Photo 3 shows a face that looks identical to the others,
  but I could not tell which one it is. The mesh shows the same central balcony at 27-28.5 (projecting to n ≈ 6.0-6.2) and the same clock
  projection at z 33-33.5 (n 4.2) on all four faces, so treat all faces as identical.
- The 1928 sheet draws a single elevation (the main facade) and repeats it in plan.

## Notes on identification

- Photo 0 (`Beffroi_Hôtel_Ville_Lille_3.jpg`) faces the **SW main facade**: the base with the great window is visible and the
  Hôtel de Ville wing is on the right (-Y side). Scale: silhouette widths 681 / 661 / 615 px for stages 1/2/3 (8.66 / 8.24 / 7.88 m)
  give ≈ 78-80 px/m horizontally. Vertically, the floor bands at 36.47 and 45.47 are at y 5080 and 4400, which gives 75.6 px/m.
- Photo 1 (`Beffroi_Hôtel_Ville_Lille_4.jpg`): the left face is the SW face, almost frontal (same foot balcony and pendant as photo 0).
  The right face is the SE face (also with a clock), so the camera is SSW.
- Photo 2 (gros plan): camera at 50.630161 N, 3.069392 E, bearing to the tower ≈ 27°. It shows the SW face on the left and the
  SE face on the right, and the S corner column in close-up.
- Photo 3 (`Lille_Rathaus_Belfried_4.jpg`): a frontal view of the top of one face (54-63 m). I could not tell which face it is; it is identical to the others.
- The MEL mesh OBJ has **z in IGN69** (z_ground = 23.73) and **x/y in Lambert-93 axes (E, N)**. To get the model frame, rotate:
  X = E·sin47.5 + N·cos47.5, Y = -E·sin47.5 + N·cos47.5. A residual rotation of ≈ 1-2° remains: opposite corners give diagonal radii of
  4.6 and 5.1.
- The 1928 plan "niveaux II, III, IV" is a composite plan. Each quadrant is at a different level (II upper-left, IV upper-right,
  III lower-right) at the same 1:100 scale (77.14 px/m). Its centre is at sheet pixel (4922, 5760). Corner piers: a stepped core to ±3.6
  with two arms 0.55-0.6 wide at |t| 2.45-3.0 that reach ±4.4. At level IV, half-round ends are drawn at the arm tips.
  The front windows appear as 3 openings per face between 2 mullion piers. Level V "vue en dessous" (centre ≈ (4922, 4790)):
  7.80 between the corner axes, rounded corners with console arcs, and a soffit of triangles and roundels (the chevron band).
- Uncertainty in the corner geometry: the drawing, photo 0 and the mesh disagree by about 0.3 m on where the column sits
  (t = 3.2-3.5). Use column centre (3.42, 3.42) on the diagonal with r ≈ 0.3. Check it with analysis/compare.py: the half-width percentile
  metric is driven by rib B (n = SHAFT h), so it should stay unchanged.

## Crops used (all under the scratchpad)

`/private/tmp/claude-501/-Users-avc-Library-Mobile-Documents-com-apple-CloudDocs-avc-Projekcts-3d-beffroi/a4fce970-1442-4ea6-b479-d0e880bbc2df/scratchpad/v2/shaft/`
- Drawing elevation with metric grid: `elev_26_34.jpg`, `elev_33_41.jpg`, `elev_40_48.jpg`, `elev_47_55.jpg`, `elev_54_59.jpg`, `elev_57_65.jpg`
- Drawing zooms (2.5x, 0.25 m grid): `z_pier_29_33.jpg`, `z_pier_35_37.jpg`, `z_pier_41_44.jpg`, `z_pier_44_47.jpg`, `z_pier_53_56.jpg`, `z_top_58_64.jpg` (2x)
- Plans: `plan_II_IV.jpg`, `plan_II_IV_grid.jpg`, `plan_c_UL.jpg`, `plan_c_UR.jpg`, `plan_V.jpg`, `plan_V_grid.jpg`, `plan_variante.jpg`, `sheet_small.jpg`
- Photos: `p0_0.jpg` .. `p0_3.jpg` (photo 0, shaft top to foot), `p1_foot.jpg`, `p1_mid.jpg`, `p1_clock.jpg` (2x), `p2_left.jpg`, `p2_right.jpg`, `p3_low.jpg`, `photo0..3_small.jpg`
- Mesh: `mesh_slices_rot.png` (model frame, 29-62.5 m), `mesh_slices_foot.png` (26.8-30.5 m), `mesh_slices.png` (raw L93 axes)
- Tools: `zoom.py` (elevation crop with grid: out z0 z1 x0 x1 scale step), `pzoom.py` (plan crop with grid around a sheet-pixel centre)
