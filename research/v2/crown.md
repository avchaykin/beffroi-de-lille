# Crown survey (v2), 61 m to 77.8 m

Surveyor notes for `src/v2_crown.py`. All values are in metres in the model frame (Z up from the tower foot).

## Conventions used in the table

- Each face is described in a **face frame**: `h` is the horizontal offset along the face (−5…+5, left to right seen from outside) and `d` is the outward distance of a surface from the tower axis along the face normal. A detail given in this frame is copied to the 4 faces with `rot4`.
- **Corner / chamfer** items are described on the diagonal. `diag` is the distance from the axis along the 45° direction. A corner centre written `(±c, ±c)` means the 4 corners.
- **Per-face differences:** none found. The SW face (−X) and SE face (−Y) are both seen in the close-up photo `gros_plan`. Photos Lille_3 and Rathaus_4 are frontal, and Lille_4 shows a corner and two faces. On all of them the crown is identical on every face and every corner. The crown has no clock and no giants. The Hôtel de Ville wing does not reach this height, so nothing is hidden.
- **Photo faces:** `gros_plan` was taken from the SSW (camera 50.630161 N 3.069392 E, about 207° from the tower). Its large left face is SW (−X, the main facade), the foreshortened right face is SE (−Y), the left turret is the W corner and the central turret is the S corner. The other photos cannot be tied to a face from the crown alone, and that does not matter because all faces are the same.

## Method and scale

- **Mesh.** The MEL mesh `data/mel/beffroi_mel2020_mesh_local.obj` is **not** in the model frame. Its axes are E/N and its Z is IGN69. I transformed it with `x = sin47.5·E + cos47.5·N`, `y = −cos47.5·E + sin47.5·N`, `z = Z − 23.73`. The result is in the scratch folder as `mesh_model_frame.ply`.
  - I then built outward depth maps of each face from it (`depth.py`, `mesh_depth_*.npy`), plus slices (`mesh_slices2.png`) and depth profiles.
  - The mesh is smoothed by about 0.15–0.25 m. Edges in it are mid-transition values.
- **Drawing.** The 1928 elevation was cropped at 77.14 px/m with half-metre grids: `el_*.jpg` and `elev_62_79.jpg`. The plans VI, VII, VIII and IX were cropped with metric grids (`pg_*.jpg`), using the plan scale of about 77–78 px/m from the "180/180/180" dimensions. The plan drawings come out about 1.5 % large compared with the mesh.
  - **Important:** the upper crown as built (above about 72 m) differs from the 1928 drawing. The drawing shows a face-wide balcony slab, quatrefoil panels, louvres and scroll pinnacles. The photos and the mesh show ball friezes, diamond-point panels, an open loggia and stepped merlons. Below 71 m the drawing matches the building well.
- **Photos.** I scaled them horizontally from the big-pier centres at h = ±2.70 (5.40 m apart). For the vertical scale I fitted mesh anchors: the bottom of the glazed panel at 64.5, the window-row sill at 69.55, the top of the diamond parapet at 73.5 and the top of the loggia beam at 76.5. The Rathaus_4 photo needs a scale that decreases with height because of perspective: 145 px/m at the bottom down to 123 px/m at the top on the 2× crop.

## Inventory

Confidence and status codes in the table:
- **M** = measured on the drawing or mesh.
- **E** = estimated from photo proportions.
- **G** = guessed.
- **v1** = the state of the current `v2_crown.py`.

| # | Item | Faces | z (m) | Position / size (m) | Material | Source | Conf | v1 |
|---|---|---|---|---|---|---|---|---|
| 1 | Corbel flute frieze (top of shaft, boundary item) | 4 faces | 61.3–62.6 | Between the big piers (h −2.3…+2.3). 11 vertical flutes, 0.30 wide, pitch 0.42, rounded bottoms. They rise from shaft face d 3.83 to d 4.30. | CONCRETE | drawing el_corbel, rb_low, p3 | M | missing (the shaft module may own it; check) |
| 2 | Corbel cornice | 4 faces | 62.6–63.26 | Two-step cornice. The lower step projects to d 4.40, the upper to d 4.48, full width between the big piers. | CONCRETE | drawing, mesh, rb_low | M | crude (v1 only has a 0.9 m band at 63.2) |
| 3 | Big-pier scroll consoles | 4 faces × 2 (h = ±2.70) | 61.0–63.3 | Under each big pier. The pier front is carried from shaft d 3.9 out to d 4.95 by 2–3 rounded rolls (quarter-round profile, R ≈ 1.0), 0.75 wide. | CONCRETE | drawing el_corbel (console out to 5.4 on the drawing), gp_mid, p3 | M | missing |
| 4 | Chamfer pendant "cross" with console | 4 corners | 62.0–64.5 | Centred on the chamfer face (diag 5.45). A vertical strip 0.50 wide × 0.15 proud. A crossbar 1.3 wide × 0.35 high at 63.9–64.25. The foot is a scroll console 0.6 high at 62.0–62.6. | CONCRETE | p4_crown (centre), gp_Sturret | E | missing |
| 5 | Lower-crown plan: square with large 45° chamfers | all | 63.2–67.4 | The face wall is at d 4.45 (band) and runs straight to h = ±2.95. A 45° chamfer face at diag 5.45 (legs about 2.05, chamfer width about 2.85) joins the two faces. Plan VI shows the same octagon. | CONCRETE | mesh slices 63.5/65.5 (diag 5.47), pg_VI | M | **wrong** (v1 uses a rounded square, r = 1.25, diag about 6.5) |
| 6 | Base band of the crown | 4 faces + chamfers | 63.26–64.5 | Plain band at d 4.48. A lower fascia at 63.26–63.6 projects 0.04. Weathered top slope 0.05. | CONCRETE | mesh, rb_low, p3 | M | crude (v1 band 63.2–64.1) |
| 7 | Big piers (main fins) at the face/turret junction | 4 faces × 2 | 61.0 (console) to 77.8 | h = ±2.70, 0.75 wide, front at d 4.95–5.00, continuous to the top. Each is made of a main strip 0.50 wide plus a secondary strip 0.25 wide on the chamfer side, set back 0.08. Stepped head: an outer shoulder at 77.2–77.3, top at 77.8. | CONCRETE | mesh (h ±2.6–2.8 at 4.93–5.0; islands at 77.4–77.7), p3, rb_crest | M | **wrong** (v1 pilasters at ±0.75 and ±2.2 stop at 68.3; v1 fins ±2.55 from 72.9) |
| 8 | Glazed-brick panel, faces | 4 faces | 64.5–67.4 | h −2.45…+2.45 between the big piers. Surface at d 4.40. Running bond in dark violet-blue glazed brick, mottled. | GLAZED | p3, rb_low, gp_mid, mesh 65.8 (4.43) | M/E | crude (v1 uses one rounded block at d 4.85) |
| 9 | Lower tall windows, faces | 4 faces × 3 | 64.55–67.20 | h = 0, ±1.72. Glass 0.38 wide, set back to d 4.10 (reveal 0.30 deep). | GLASS | mesh 65.8 (recesses at −1.6, 0, +1.8), p3 (spacing 1.75), rb_low (±1.70); the drawing says ±1.5 | M | **wrong** (v1: x 0, ±1.5, 0.5 wide, 64.9–67.3) |
| 10 | Window surrounds (lower windows) | 16 (faces + chamfers) | 64.50–67.30 | Concrete frame 0.64 wide, 0.06 proud of the brick. Head lintel 0.10. The reveal is dark. | CONCRETE | p3, rb_low, drawing el_lower (frame −2.0…−1.0) | E | crude (v1 sills only, 0.7 × 0.2) |
| 11 | Lower window frames, transoms | 16 | at 64.95, 65.9, 66.8 | 4 panes stacked (small, tall, tall, small). White frame bars 0.05. | GLASS (cream frames; could use CLOCK white) | rb_low, p3, drawing (transoms at 65.3/66.45) | E | missing |
| 12 | Glazed-brick panel, chamfers | 4 corners | 64.5–67.4 | Fills the chamfer face (about 2.6 wide) at diag 5.40. | GLAZED | p4 (centre), gp_Sturret | E | **wrong** (rounded) |
| 13 | Chamfer tall window | 4 corners × 1 | 64.6–67.3 | Centred on the diagonal. Glass 0.38 wide, recess 0.30. Surround as in #10, with a hood block 0.35 high above it at 67.3–67.6. | GLASS | p4, gp_mid/gp_Sturret, drawing elevation (window drawn at h ±3.85 = diag 5.45) | M | crude (v1 places the window at x ±3.9 on the face) |
| 14 | Fin drops ("cushion" knobs) | 4 faces × 2 | 67.3–67.8 | Lower end of the intermediate fins (h = ±0.88). Rounded block 0.45 wide × 0.45 deep × 0.5 high, half-cylinder bottom, front d 4.82. | CONCRETE | rb_low, gp_mid, drawing el_mid (rounded ends at 67.45) | M | missing |
| 15 | Lintel band over the glazed zone | 4 faces | 67.4–67.9 | Recessed panels between the fins at d 4.45, height 0.5. | CONCRETE | rb_low, mesh 67.4–67.8 | E | crude (v1 rrect band 68.3–68.9) |
| 16 | Corbel ledge under the fluted spandrel | 4 faces | 67.9–68.2 | Projecting ledge at d 4.78 (shadow line), full width between the big piers. | CONCRETE | rb_low, mesh 68.0 | E | missing |
| 17 | Fluted spandrel / parapet band | 4 faces (3 bays each) | 68.2–69.35 | Panels between the fins, front d 4.75. Vertical flutes 0.10 wide, pitch 0.25, 0.04 deep, about 5 per bay. | CONCRETE | p3, rb_top, drawing el_mid (bands 68.1/68.3) | E | missing |
| 18 | Sill band of the window row | 4 faces | 69.35–69.6 | d 4.80, full width between the big piers. | CONCRETE | mesh 69.4, p3 | M | missing |
| 19 | Upper window row (lift-landing room, about 69 m) | 4 faces × 3 | 69.6–71.0 | Bays at h = 0 (−0.67…+0.67) and ±1.75 (±1.10…±2.33). Opening about 1.2 wide. Glass set back to d 4.25 (reveal 0.5). Two-light casement with a central mullion and white frames. | GLASS | mesh 70.1, rb_top, p3, drawing el_mid (69.6–71.05) | M | **wrong** (v1: 5 windows at 0, ±1.1, ±2.75) |
| 20 | Lintel over the window row | 4 faces | 71.0–71.25 | d 4.78, between the fins. | CONCRETE | rb_top, drawing | E | crude |
| 21 | Ball frieze, faces | 4 faces × 3 bays | 71.25–72.45 | A band at 71.25–71.55 (d 4.78). A recessed channel at 71.55–72.15 (back at d 4.55) holding **3 spheres Ø 0.36 per bay** at bay centre ±0.38, front d 4.75. A cap band at 72.15–72.45. | CONCRETE | rb_top, p3, gp_top | E | **missing** (v1 has a 71.3 slab instead) |
| 22 | Diamond-point parapet panels, faces | 4 faces × 3 bays | 72.45–73.5 (+0.1 arched top at centre) | Fills the bay width (about 1.2), thickness about 0.2, slight convex bulge 0.1 in plan, front d 4.78. Relief of 3 columns × 3 rows of pyramidal lozenges (each about 0.40 wide × 0.30 high, raised 0.08). Small holes Ø 0.04 at the lozenge vertices. It is **not** true openwork. | CONCRETE | rb_top (clearest), p3 (raking sun shows the pyramids), p4, gp_top | E | **wrong** (v1: a continuous rrect ring 71.7–72.9 with 5 rotated boxes) |
| 23 | Loggia (73 m belvedere) openings | 4 faces × 3 bays | 73.5–75.8 | Fully open bays between the fins, with no glazing and with pigeon netting. Depth from the fin face to the core is about 2.0. | (void) | rb_top, p3, p4, gp_top; mesh shows recesses at h 0/±1.6 | M/E | crude |
| 24 | Intermediate fins | 4 faces × 2 | 67.3–77.2 | h = ±0.88, 0.42 wide, about 0.5 deep (d 4.32–4.82). Flat top at 77.2 with a 0.15 step at 77.0. | CONCRETE | mesh (4.79 at h ±0.9; top between 77.0 and 77.5), p3, rb_crest | M | **wrong** (v1 has 5 fins at 0, ±1.3, ±2.55 from 72.9 to 77.7) |
| 25 | Loggia top beam / entablature | 4 faces | 75.8–76.5 | Between the big piers, front d 4.76. Three stacked horizontal courses of about 0.15 each, stepping out 0.04 each upwards, plus a 0.2 top slab. | CONCRETE | rb_crest, rb_top, mesh 75.8–76.5 | M/E | crude (v1 top beam 76.5–77.1) |
| 26 | Inclined beams / slanted slabs inside the loggia | 4 faces, 2 per bay | about 75.0–76.5 | Concrete beams 0.25 × 0.35 sloping from the top beam inwards to the core, like ceiling rafters. gros_plan shows tilted grooved slabs. | CONCRETE | p4 (dark diagonal members), gp_top, rb_crest | G | missing |
| 27 | Loggia roof slab | all | 76.3–76.5 | Slab spanning from the top beam to the core, about 0.2 thick. | CONCRETE | mesh (h = 0 drops to the core at 76.6) | E | crude (v1 slab at 76.1–76.45, 7.8 wide) |
| 28 | Inner core (loggia back wall) | all | 72.47–77.1 | Square, outer face at ±2.75 (plan VIII ±2.7–2.85). Per face, one central door about 0.8 wide × 2.1 high (plan VIII gap at h −0.3…+0.4). | CONCRETE | pg_VIII, mesh 76.9 (±2.88) | M | **wrong** (v1 core is ±3.5) |
| 29 | Loggia floor / terrace slab (level VIII) | all | 72.47 (top at about 72.5) | Ring between the core (±2.75) and the outer wall. The published belvedere height is 73 m. | CONCRETE | drawing level VIII 72.47; sources.md | M | missing (v1 has no floor) |
| 30 | Turret balcony 1: corbelled soffit | 4 corners | 67.4–68.2 | Quarter-round about the corner centre (±2.85, ±2.85). 3 stepped courses with R growing from 1.6 to 2.05. Ends on the big piers. | CONCRETE | mesh 67.6–68.0 (diag 5.8 → 6.1), p3, p4, gp_Sturret | M/E | missing |
| 31 | Turret balcony 1: fluted curved parapet | 4 corners | 68.2–69.35 | Quarter-round, R 2.05 about (±2.85, ±2.85), so the diagonal tip is at diag 6.07. About 0.15 thick. Vertical flutes pitch 0.25. Top rim 0.05. | CONCRETE | mesh 68.8 (circle fit), p3, p4 | M | missing |
| 32 | Turret window band | 4 corners × 1 | 69.6–71.0 | A curved 3-light window on the turret wall (chamfer, diag about 5.6, curvature R about 1.6). Width about 1.6. White frames with 2 mullions. | GLASS | rb_top, p3, p4, gp_top | E | missing |
| 33 | Turret hood slab | 4 corners | 71.0–71.3 | Curved slab over the turret window, R about 2.2. | CONCRETE | p4, gp_Sturret | E | missing |
| 34 | Turret ball frieze | 4 corners | 71.55–72.15 | Curved channel, R about 2.3, with **5 spheres Ø 0.36** spaced along the arc. | CONCRETE | p4, gp_Sturret, rb_top | E | missing |
| 35 | Turret balcony 2 slab | 4 corners | 72.0–72.4 | Quarter-round slab, R about 2.55 about (±2.85, ±2.85), diagonal tip at diag about 6.6. Thickness 0.25–0.4. | CONCRETE | mesh 71.6–72.0 (diag 6.6), drawing (slab 71.5–72.2 drawn as a continuous ±6.05 cornice, **not built on the faces**) | M | crude (v1 slab is a continuous rrect ring at 71.3–71.7 around all faces) |
| 36 | Diagonal "beak" consoles | 4 corners × 1 | 72.1–72.35 | On the diagonal, projecting from the balcony 2 edge (diag about 6.0) to diag about 7.0. A pointed horizontal wedge: width 0.5 at the root down to 0.1 at the tip, thickness 0.25 at the root down to 0.1. | CONCRETE | p3 (left and right silhouette), p4 (both side corners), gp_top (W corner long, S corner foreshortened) | E | missing |
| 37 | Turret diamond-point parapet | 4 corners | 72.45–73.5 | Curved, R about 1.9 about (±2.85, ±2.85). Same diamond-point relief as #22, with 4–5 columns along the arc. Arched top. | CONCRETE | rb_top, p3, p4 | E | missing |
| 38 | Turret upper wall | 4 corners | 73.5–76.5 | A flat chamfer face at diag 5.45, about 2.6 wide between the big piers. Plain concrete panel framed by the pier strips. | CONCRETE | mesh 74.8 (diag 5.4–5.5), p4 (flat framed panel) | M | **wrong** (v1 uses cylinders r 1.35 at (±3.6, ±3.6)) |
| 39 | Turret arched opening | 4 corners × 1 (diagonal only) | 73.5–75.7 | Width 1.35. Round head R 0.68, springing at 75.0, apex 75.7. Goes through to the loggia. | (void) | p3, rb_top, p4, gp_top | E | **wrong** (v1 cuts 2 orthogonal arches per turret at 73.4–76.15, 0.7 wide) |
| 40 | Arch infill | 4 corners | 73.9–74.6 | 2 horizontal concrete bars 0.12 thick at about 74.0 and 74.5, plus pigeon netting (fine mesh, optionally a thin IRON plane). | CONCRETE / IRON | rb_top (right arch), p3 (left arch) | E | missing |
| 41 | Turret crest: stepped merlons | 4 corners | parapet base 76.5; tops 76.6–77.4 | Per corner: a central diagonal merlon 0.5 × 0.5, top 77.4, at diag 5.45. Between it and each big pier, one stepped merlon about 0.35 wide with top 77.0–77.1 and a lower step at 76.6–76.8, so the crest rises in steps towards the big piers (77.8). | CONCRETE | rb_crest, p3, p4, mesh islands at 77.0–77.4 (diagonal (±3.85, ±3.9)) | M/E | **wrong** (v1 has a ring of 6 blocks on a cylinder cap at 77.4–77.9) |
| 42 | Crown top / skyline | all | 77.8 max | Only the big-pier heads reach 77.8. The intermediate fins stop at 77.2. No merlons on the face beam. | CONCRETE | mesh (77.5: only h ±2.7 remains) | M | **wrong** (v1 has 4 merlons per face at ±0.65 and ±1.95) |
| 43 | Spire plinth transition | all | 76.5–77.1 (crown part) | The core rises above the roof slab as a square of ±2.88 at 76.9, ±2.76 at 77.5 and ±2.65 at 78.0, then becomes an octagon (±2.55) at 78.4. This belongs to the spire zone above 77.1. | CONCRETE | mesh slices | M | ok (spire module) |
| 44 | Window frames colour | all | — | The crown windows have cream/white frames, clearly visible on every photo. | — | photos | E | missing |
| 45 | 1928 features not built (do **not** model) | — | 71.5–79 | Continuous face balcony slab to ±6.05 with a sloped top; quatrefoil panels at 72.5–73.9; louvre slats at 74–77; scroll/dragon pinnacles and a turret dome to 78+; vertical bar grilles beside the turrets at 69.6–71.1 | — | drawing el_up/el_mid compared with photos | M | v1 partly follows this (slab) |
| 46 | Big-pier secondary strip / chamfer framing | 4 corners × 2 | 63.2–77.3 | A strip 0.25 wide on the chamfer side of each big pier, at d 4.85 (0.1 behind the main strip). It frames the chamfer panels and arch, and its head is the shoulder step at 77.2–77.3. | CONCRETE | p4, gp_Sturret, drawing (lines at h ±2.88…±3.05) | E | missing |

## Notes for the implementer

1. **Do not move the fixed envelope.** The faces of the big piers are at d 4.95–5.0 and the faces of the bands at d 4.75–4.80. The lower glazed zone is recessed at about d 4.40. The whole crown body is a **square with 45° chamfers**, not a rounded square. The chamfer is at diag 5.45 at 63.2–67.4 and again at 72.4–76.5. Rounded parts are only the two balcony levels (67.4–69.35 with R 2.05, and 71.0–72.4 with R 2.2–2.55, both centred at (±2.85, ±2.85)) and the curved diamond parapet at 72.45–73.5.
2. **Vertical rhythm on each face, from the bottom:**
   - corbel frieze 61.3–62.6
   - cornice 62.6–63.26
   - base band 63.26–64.5
   - glazed brick with 3 tall windows 64.5–67.4
   - lintel 67.4–67.9 and ledge 67.9–68.2
   - fluted spandrel 68.2–69.35 and sill 69.35–69.6
   - window row 69.6–71.0
   - lintel and band 71.0–71.55
   - ball frieze 71.55–72.15 and cap 72.15–72.45
   - diamond parapet 72.45–73.5
   - open loggia 73.5–75.8
   - beam 75.8–76.5
   - fin tops 77.2 and big-pier heads 77.8
3. **Vertical structure:** 2 big piers (h ±2.70) and 2 intermediate fins (h ±0.88), which give 3 bays of about 1.2 m clear width. The 1928 plan has the same 180 cm module (pier axes at 0.9 m and 2.7 m from the centre).
4. **Window count:**
   - Lower zone: 3 tall windows per face plus 1 per chamfer, 16 in total.
   - Upper row: 3 two-light windows per face plus 1 curved 3-light window per turret, 16 in total.
   - Turret arches: 1 per corner, on the diagonal only, 4 in total.
5. **Repeats.** Each detail can be built once for one face or one corner and copied with `rot4`. The balls (12 per face plus 5 per corner, 68 in total) and the lozenge pyramids (about 9 per panel, 16 panels) are the only high-count items. Build one panel as a single solid (for example a loft or extrude of a lozenge grid) and place copies of it, rather than doing booleans for each pyramid.
6. The **v1 core box of ±3.5** should shrink to ±2.75. It currently fills the loggia, so the open gallery cannot be read.
7. The mesh was transformed to the model frame for this survey. `analysis/compare.py` expects `tmp/tower_mesh.stl` in mm, already aligned. The transform used here is given under "Method and scale".

## Crops used

All crops are in `/private/tmp/claude-501/-Users-avc-Library-Mobile-Documents-com-apple-CloudDocs-avc-Projekcts-3d-beffroi/a4fce970-1442-4ea6-b479-d0e880bbc2df/scratchpad/v2/crown/`.

- **Drawing elevation, half-metre grid:**
  - `elev_62_79.jpg`
  - `el_corbel_58_65.jpg`
  - `el_lower_64_68.jpg`
  - `el_mid_67_72.jpg`
  - `el_up_72_78.jpg`
- **Plans with metric grid:**
  - `pg_VI.jpg` (63.47)
  - `pg_VII.jpg` (68.27)
  - `pg_VIII.jpg` (72.47)
  - `pg_IX.jpg` (76.62)
  - Raw crops: `plan_*.jpg`
- **Photos:**
  - `rb_top.jpg`, `rb_low.jpg` and `rb_crest.jpg`: Lille_Rathaus_Belfried_4, frontal, 2×/3×. These are the best for the parapet, balls and merlons.
  - `p3_crown.jpg`: Beffroi_Hôtel_Ville_Lille_3, frontal, raking sun.
  - `p4_crown.jpg`: Beffroi_Hôtel_Ville_Lille_4, corner view showing the chamfer, pendant cross and beaks.
  - `gp_top.jpg`, `gp_mid.jpg`, `gp_Sturret.jpg` and `gp_Wturret.jpg`: Beffroi_de_Lille_(gros_plan), SW and SE faces.
- **Mesh:**
  - `mesh_model_frame.ply`
  - `mesh_slices2.png`
  - `mesh_depth_{+X,-X,+Y,-Y}.npy` (0.1 m grid, h −6.5…6.5, z 56…82)
- **Scripts:** `zoom.py`, `plangrid.py`, `depth.py`, `prof.py`, `sl.py`.
