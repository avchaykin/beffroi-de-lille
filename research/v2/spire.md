# v2 survey: SPIRE zone (77.1 - 103.4 m)

Surveyor notes for `src/v2_spire.py`. Units: metres, model frame (Z up from ground, +X = NE face normal,
+Y = NW face normal, -X = SW main facade, -Y = SE). "Apothem" = distance from the axis to a flat face.
All spire octagons are **regular with flats facing +-X / +-Y**. Their vertices (and every corner rib, pier,
colonnette and cage post) sit at azimuths **22.5 + 45k deg** from +X. The vertex radius is apothem / cos 22.5 = 1.082 x apothem.

## Key findings (read first)

1. **The brick body does not swell.** The 8-sided brick prism is straight, with apothem about 2.42 from 79.4 to 85.2.
   Mesh slices give flats of 2.40-2.48 at every height. The swelling silhouette comes from the **8 corner
   ribs, which are stylised standing figures.** These are the built, abstract replacement of the 1928 caryatids. Seen face-on, each
   rib is a flat pilaster about 0.45 wide with a head block, a cross "belt" knot and a foot block. In profile it shows a
   head with a carved C-shaped ear, a cloak body that bulges about 0.55 beyond the vertex, and a vertical fold groove
   (p4_rib_right.jpg, cu_rib_left.jpg). v1 lofts the brick body itself and adds thin ribs, which is wrong.
2. **The balcony is at level XI (86.92), not 88.2.** The slab is 86.3-86.92. The balustrade (3 openings per face) is 86.92-88.2. An open
   loggia with 8 corner pinnacle piers runs 88.2-90.0, and the XII slab is about 90.0. This matches the 1928 drawing, the section and the mesh
   (bump r 2.6-2.67 at 86.25). v1 puts the slab at 88.2-88.55 and the balustrade at 88.55-89.55.
3. The upper part (neck 90-92.8, lantern 93.32-95.92, cage to 101.50) was **built as in the 1928 design**. The dimensions on the sheet are
   93.32, 95.92 and 101.50 (+5.58 m for the cage), and the mesh agrees (neck flats 1.45, lantern 1.78, cornice 1.95). The main departure is the iron cage, which is
   **wider (posts at R about 1.25, not 0.8)** and has an S-scroll frieze, an openwork dome and a crown ornament.
4. The lantern room's faces are **not windows**. Each face is a concrete frame containing an upper dark opening of about 0.45 m and a
   lower recessed red-brick panel of about 0.8 m.
5. **Mast tip:** p3, p4 and the Rathaus photo all give a mast about 1.7-1.8 x the cage width above the ornament, which puts the tip at about 105.5 m.
   The drawing shows about 104.1 and LiDAR 103.4. The mesh does not capture the rod (its top is 101.2). ROD_TOP = 103.4 is kept as instructed.
   The discrepancy is flagged for the implementer.

## Mesh profile (MEL 2020, z shifted by -23.73 to ground)

The OBJ is in IGN69 heights. Subtract 23.73 before slicing. analysis/compare.py does not do this shift; it only compares half-widths.

| z | half-width x / y | note |
|---|---|---|
| 77.00 | 4.0-4.15 | crown top |
| 77.25-78.5 | 3.30 -> 2.51 | sloped plinth |
| 78.75-79.25 | 2.44-2.51 | waist (band + rib feet) |
| 79.75-85.0 | 2.60-2.89 (rmax 2.9-3.06) | brick flats 2.42 plus figure ribs |
| 85.25-86.0 | 2.45-2.56 | capital ring + glazed band |
| 86.25 | 2.55-2.67 | balcony slab edge |
| 86.5-88.0 | 2.43-2.53 | balustrade |
| 88.25-90.25 | 2.1-2.4 (rmin 0.9-1.2: hollow) | open loggia + piers, XII slab |
| 90.5-92.5 | 1.39-1.48 | neck |
| 92.75-93.25 | 1.5 -> 1.7 | corbel flare |
| 93.5-95.0 | 1.70-1.84 | lantern room |
| 95.25-95.5 | 1.86-1.98 | cornice |
| 95.75-96.5 | 1.70-1.76, holes | parapet posts |
| 96.75-100.0 | 0.8-1.3 | iron cage (noisy) |
| 100.25-101.0 | 0.5 -> 0.25 | crown ornament |

## Photos: which face

- `Beffroi_Hôtel_Ville_Lille_3.jpg` (p3): frontal view of the **SW main facade (-X)**. The clock is on that face and the HdV wing is on the right (-Y). Left in the image is +Y (NW).
  The spire is seen with a flat face toward the camera.
- `Lille_Rathaus_Belfried_4.jpg`: also frontal, on the same side as p3, with the same antenna layout (left whip higher than right).
- `Beffroi_Hôtel_Ville_Lille_4.jpg` (p4): a corner view looking along a spire vertex direction, probably from the W (left = NW face, right = SW face).
  It is sunlit, which makes it the best source for the glazed-brick frames and the figure ribs.
- `..._gros_plan_..._2020.jpg` (close-up): steep oblique from below, with a vertex rib at the image centre. It is the best source for the cage, dome lattice, guys,
  balustrade and figure profile.
- Calibration: horizontal about 72 px/m (p3) and about 78 px/m (p4) near the spire. These are stitched, keystone-corrected panoramas, so the
  vertical scale varies (about 57-62 px/m in 77-90, about 72-77 px/m in 95-102). Points closer to the camera also appear higher. All absolute
  levels below come from **mesh + 1928 dimensions**. Photos give only proportions inside a stage, interpolated between anchors.

## Inventory

conf: M = measured (drawing/mesh), E = estimated (photo proportion), G = guessed. v1: missing/wrong/crude/ok.

| # | item | faces | z (m) | position / size (m) | material | source | conf | v1 |
|---|---|---|---|---|---|---|---|---|
| 1 | Plinth sloped skirt | all 8 | 77.10-78.30 | loft regular oct apothem 3.10 (z 77.1) -> 2.60 (78.3) | CONCRETE | mesh 77.25-78.5, p3/p4 | M | wrong (flat oct 2.55 slab 76.5-77.5) |
| 2 | Plinth glazed band | all 8 | 78.30-79.00 | oct apothem 2.48 | GLAZED | p4_low y890-935, p3 | E | missing |
| 3 | Plinth band small windows | 1 per face, centred | 78.45-78.80 | 0.60 w x 0.35 h, recess 0.12, cross glazing bar 0.03 | GLASS + IRON | p3g_bulge (y2080-2120), p4_low | E | missing |
| 4 | Rib-foot / sill moulding ring | all 8 | 79.00-79.40 | oct apothem 2.55, top edge chamfer 0.08 | CONCRETE | p4_low y860-890, mesh waist | E | missing |
| 5 | Brick prism body (straight) | all 8 | 79.40-85.20 | regular oct apothem 2.42 (side 2.0) | BRICK | mesh flats 2.40-2.48 at every z; p3/p4 face edges vertical | M | wrong (swelling loft 2.25->2.55->2.15) |
| 6 | Slit windows | 1 per face (8) centred | 80.45-84.50 | 0.16 w x 4.05 h, recess 0.20, glass at back | GLASS | p4_low y545-790, p3 y1730-1950 | E | crude (0.22 x 5.6, 80.2-85.8) |
| 7 | Glazed-brick slit frame ("ladder") | all 8 | 80.20-84.70 | rectangle outer 0.75 w x 4.5 h, band 0.12, 6 stubs per side 0.15 x 0.12, pitch 0.65; proud 0.01 | GLAZED | p4_low (dark on shaded face, glare on lit face), p4_rib_front | E | missing |
| 8 | Capital / lintel ring | all 8 | 85.20-85.55 | oct apothem 2.55 | CONCRETE | p4_low y480-500, mesh 85.25 | E | missing |
| 9 | Corner figure-rib: body | 8 vertices (az 22.5+45k) | 79.10-85.55 | front width 0.45; radial projection beyond brick vertex (r 2.62): 0.25 at 79.3, 0.55 max at 82.3, 0.35 at 85.0. Loft of 5-6 rectangles 0.45 x (0.25..0.55) | CONCRETE | p4_rib_right, cu_rib_left, mesh rmax 3.06 at 82.5 | E | crude (0.36x0.30 loft) |
| 10 | Figure head block + carved C ear | 8 vertices | 84.70-85.55 | 0.50 w x 0.40 projection; C-shaped groove 0.25 dia, 0.04 deep on both side faces | CONCRETE | p4_rib_right (head at top), p4_rib_front | E | missing |
| 11 | Figure belt / cross knot | 8 vertices | 82.10-82.90 | band 0.60 wide (0.08 each side beyond rib), proud 0.06 on front | CONCRETE | p4_rib_front, cu_bulge centre rib (notch y1245-1275) | E | missing |
| 12 | Figure foot block | 8 vertices | 79.10-79.95 | 0.55 w x 0.30 projection | CONCRETE | p4_rib_front base block | E | missing |
| 13 | Figure side fold groove | 8 vertices, both sides | 80.00-84.30 | vertical slot 0.06 w x 0.08 deep, 0.15 behind front face | CONCRETE (cut) | p4_rib_right (dark slot), cu_rib_left | E | missing |
| 14 | Rib-top consoles | 8 vertices | 85.55-86.30 | 0.45 w, project 0.30 beyond vertex (r about 2.95), stepped underside | CONCRETE | p3_low silhouette stubs, p4 y445-470 | E | missing |
| 15 | Upper glazed band | all 8 | 85.55-86.30 | oct apothem 2.45 | GLAZED | p4_low y420-480, mesh 85.75 | E | missing |
| 16 | Upper band small windows | 1 per face, centred | 85.70-86.10 | 0.20 w x 0.40 h, recess 0.15 | GLASS | p4_low (x395-410, y440-475), p3 | E | missing |
| 17 | Balcony slab (level XI) | all 8 | 86.30-86.92 | oct apothem 2.65, bull-nose edge (rounded profile 86.55-86.75) | CONCRETE | drawing +-2.68, section, mesh 86.25 r 2.6-2.67 | M | wrong (at 88.2-88.55, apothem 2.4) |
| 18 | Central console / spout under slab | 1 per face, centred | 86.00-86.30 | 0.25 w x 0.30 h x 0.25 projection beyond slab face line | CONCRETE | drawing (keystone under XI), p4_low y395-420, cu_balc | E | missing |
| 19 | Balustrade panels | all 8 faces, between piers | 86.92-88.20 | outer face apothem 2.48, thickness 0.15; bottom rail 86.92-87.10; top rail 88.02-88.20, 0.22 wide with chamfer | CONCRETE | drawing elev 85.5-91, mesh 86.5-88 (2.47), cu_balc, p4 | M | wrong (z 88.55-89.55) |
| 20 | Balustrade openings | 3 per face | 87.15-87.90 | 0.25 w x 0.75 h each, pitch 0.42, through, with double frame line (0.03 recess) | (void) | drawing (3 per face), p4 (3 per face), cu_balc | M | missing |
| 21 | Vertex pinnacle piers | 8 vertices of balcony | 86.92-90.20 | at r_vertex 2.68; 0.40 sq to 88.20, then 0.30 sq to 90.20 (set-back step at 88.2) | CONCRETE | drawing, p3 (tops y1395), p4 tops y160-215 | M | crude (round cyl r0.13 at r 2.37) |
| 22 | Pinnacle finials | 8 | 90.20-90.55 | ball/knob r 0.15 on a short neck (0.20 sq, 90.2-90.3) | CONCRETE | drawing (knobs 90.2-90.55), p3 rounded tops | M | wrong (cones 0.16 r, 0.4 h) |
| 23 | Loggia inner wall (core) | all 8 | 86.92-89.65 | oct apothem 1.95 (section +-2.0), thickness 0.25; per face a large opening 0.90 w x 1.20 h at 88.20-89.40, dark | BRICK | section, mesh rmin about 1.05 (hollow), p3/p4 dark voids | E | crude (solid oct 1.9, concrete) |
| 24 | Brackets under XII slab | 8 (at piers) | 89.60-90.00 | curved console 0.25 w x 0.40 h x 0.35 proj, from inner wall to pier | CONCRETE | drawing elev (curved consoles), p4 y175-200 | E | missing |
| 25 | XII slab (loggia roof) | all 8 | 89.65-90.05 | oct apothem 2.20 | CONCRETE | section 89.85-90.05, mesh 90.0 r 2.2 | M | wrong (90.3-90.6, apothem 1.6) |
| 26 | Neck core | all 8 | 90.05-92.80 | oct apothem 0.95 | BRICK | plan XII (core flat 0.95), drawing | M | crude (oct 1.05 concrete) |
| 27 | Neck core slit windows | 1 per face | 90.70-92.50 | 0.20 w x 1.80 h, recess 0.15 | GLASS | drawing elev (dark slit 90.6-92.8), p3_low | E | missing |
| 28 | Neck colonnettes / piers | 8 at r 1.30, az 22.5+45k | 90.05-92.80 | square 0.25 (photos; drawing round dia 0.40); base block 0.32 sq 90.05-90.25 | CONCRETE | plan XII, p3g_lantern, p4_top | E | crude (round r 0.12 at r 1.35) |
| 29 | Lantern corbel flare | all 8 + capitals over colonnettes | 92.80-93.30 | inverted loft oct apothem 1.45 -> 1.80; at each vertex a stepped corbel 0.30 w | CONCRETE | mesh 92.75-93.25, drawing elev 92.75-93.3 | M | crude (flat oct 1.75 slab) |
| 30 | Lantern room wall | all 8 | 93.30-95.40 | regular oct apothem 1.78 (side 1.47), wall 0.20 | CONCRETE | plan XIII, mesh 93.5-95.0 | M | ok (1.62 brick; enlarge) |
| 31 | Lantern vertex pilasters | 8 vertices | 93.30-95.40 | 0.25 w, proud 0.05 | CONCRETE | p4_top, plan XIII (vertex piers 0.45 in plan) | E | missing |
| 32 | Lantern face frame + transom + sill | all 8 | 93.55-95.40 | architrave 0.12 wide around 0.85 x 1.6 field; transom 94.60-94.75; sill 93.55-93.80 | CONCRETE | p4_top y800-945, p3g_lantern | E | missing |
| 33 | Lantern upper openings | all 8 | 94.75-95.20 | 0.85 w x 0.45 h, recess 0.30, dark | GLASS | drawing (dark panel 94.75-95.15), photos | M | wrong (0.75 x 1.5 window 93.7-95.2) |
| 34 | Lantern brick spandrels | all 8 | 93.80-94.60 | 0.85 w x 0.80 h, recessed 0.08 in frame | BRICK | p3/p4/close-up (red panels), drawing hatching | E | missing |
| 35 | Lantern cornice | all 8 | 95.40-95.92 | oct apothem 1.95; 95.40-95.60 chamfered under-band (1.85->1.95), 95.60-95.92 slab | CONCRETE | sheet 95.92, mesh 95.25-95.5, drawing | M | ok (95.6-96.2, 1.9; lower by 0.2-0.3) |
| 36 | Platform parapet posts (level XIV) | 8 vertices, r 1.70 | 95.92-96.75 | square 0.25 x 0.25 | CONCRETE | plan XIV (posts r 1.6-1.66), drawing 95.9-96.95, mesh 96-96.5, photos | M | wrong (solid oct 1.4 slab 96.2-96.6) |
| 37 | Platform iron railing | 8 bays between posts | 96.35 / 96.70 | 2 rails dia 0.03 on oct apothem 1.58 | IRON | drawing (rail line 96.7), p4_top | E | missing |
| 38 | Beacon base / inner ring beam | centre | 95.92-96.10 | oct apothem 0.75 + 8 radial beams 0.15 w to posts | CONCRETE | plan XIV | M | missing |
| 39 | Cage-to-parapet struts | 8 | 96.75 -> 97.10 | rod dia 0.03 from post top (r 1.70) to cage post (R 1.25) | IRON | drawing (sloping lines 96.85-97.15), p3 cage crop | E | missing |
| 40 | Cage vertical posts | 8 at R 1.25, az 22.5+45k | 95.92-99.00 | flat bar 0.06 x 0.10 | IRON | p3 (width 172 px = 2.33 m, front posts +-0.48), p4, mesh 99.75 r 1.28 | E | wrong (R 0.95-1.0) |
| 41 | Cage horizontal rings | - | 96.00, 97.00, 98.00 | R 1.25, section 0.04 x 0.04 | IRON | p3g_cage, drawing rings 97/98 | E | crude (2 tori 97.8/99.5) |
| 42 | Cage X-bracing | 8 bays, 2 tiers | 96.00-98.00 | crossed diagonals dia 0.03 per tier (96-97, 97-98) | IRON | p3g_cage (lattice y 940-1040), Rathaus | E | missing |
| 43 | Scroll frieze band (dome springing) | full ring | 99.00-99.55 | 2 flat rings R 1.25 (0.05 x 0.04) at 99.0 and 99.55; between, 2 S-spirals per bay dia 0.22 (or a 0.02 band with round holes) | IRON | p3g_cage y790-860, p4_top y480-530, drawing ring 99.3 | E | missing |
| 44 | Dome ribs (openwork) | 8 | 99.55-100.30 | quarter-ellipse from R 1.25 to R 0.32; each a double flat bar 0.12 deep with round holes (lattice girder) | IRON | close-up cu_lant/cu_cage, p3, drawing dome 99.3-100.4 | E | crude (straight rods to 100.5) |
| 45 | Dome top ring | - | 100.25-100.35 | R 0.32, 0.05 bar | IRON | p3g_cage y745, drawing 100.4 | E | ok (CYL 0.33 at 100.4) |
| 46 | Crown ornament (couronnement) | 8 scrolls | 100.30-101.60 | 8 vertical bars from top ring curling out into C-loops reaching R 0.60 at 100.7-101.0; small top ring R 0.15 at 101.4; boss r 0.08 101.45-101.60 | IRON | drawing 101.50 (sheet), p3g_cage y640-745, cu_cage, mesh 100.25-101.0 | M | missing |
| 47 | Beacon pedestal | centre | 96.10-97.50 | cylinder R 0.55, dark | IRON | p4_top y640-740, p3 | E | missing |
| 48 | Beacon glass drum | centre | 97.50-99.10 | cylinder R 0.75 (1.6 m high, 1931 spec >= 1.6 m glass) | GLASS | p4_top y520-640, p3 | E | crude (R 0.42, 96.7-98.0) |
| 49 | Beacon glazing bars | centre | 97.50-99.10 | 8 vertical mullions 0.04 + 2 horizontal bars at 98.0, 98.6 | IRON | p3g_cage, p4_top | E | crude (single torus 98.0) |
| 50 | Beacon roof + vent ball | centre | 99.10-99.90 | dome R 0.75 -> 0.15 (99.1-99.7), ball r 0.10 at 99.8 | IRON | p3g_cage y770-850, p4_top y470-520 | E | missing |
| 51 | Mast | axis | 101.60-103.40 | dia 0.10 at base tapering to 0.04; spike tip; (photos suggest tip about 105.5) | IRON | p3, p4, Rathaus, cu_cage; LiDAR 103.4 | E | crude (cone from 100.52) |
| 52 | Mast collar | axis | about 103.0 | ring dia 0.12, h 0.08, at about 0.2 x mast length below tip (guy anchor) | IRON | cu_cage (collar y250), p3 (y385) | E | missing |
| 53 | Guy wires | 4, in +-X / +-Y planes | collar -> 99.55 | dia 0.012 from collar to frieze top ring R 1.25 | IRON | p3/p4/Rathaus (2 wires each side in profile), cu_cage | E | missing |
| 54 | Antenna A1 (NW, +Y side) | NW | 88.8-90.3 | horizontal arm dia 0.05 from pier (about x -1.0, y +2.6) out to y +3.3 at z 88.8; vertical whip dia 0.03 at y +3.3 from 88.8 up to 90.3 | IRON | p3 (whip at 3.2 m left), p4 left, Rathaus | E | missing |
| 55 | Antenna A2 (SE, -Y side) | SE | 88.3-90.0 | arm z 88.3 from y -2.6 to -3.1; whip at y -3.1 from 88.3 up to 90.0 | IRON | p3 right (3.0 m), Rathaus right | E | missing |
| 56 | Antenna A3 (second whip, S/SW) | S corner | 88.3-90.5 | whip dia 0.03 at about r 2.9, az about -67.5 (SW-SE), on a short arm | IRON | p4 right (two whips) | G | missing |
| 57 | Antenna A4 slanted pole + crossed dipole | NW | 90.05-94.3 | pole dia 0.05 from (y +1.9, z 90.05) to (y +2.4, z 94.3), X dipole 0.6 m at top | IRON | close-up (closeup_top x160-240), p3g_lantern (white pole x 1612) | G | missing |
| 58 | Equipment cabinets | loggia + neck, mostly SW/S/SE | 88.3-89.5, 90.8-92.0 | about 6 boxes 0.35 x 0.25 x 0.55, rust red | BRICK (colour only) | p3_low, p4_low (red boxes) | E | missing (optional) |
| 59 | Small white signal box | neck pier facing SW (az 202.5) | 90.10-90.35 | 0.30 x 0.15 x 0.15 | CLOCK (white) | cu_balc (plaque with black triangle), p4 | G | missing (optional) |

## Per-face notes

- All 8 spire faces (cardinal and diagonal) are architecturally **identical** at every stage. The octagons are regular, and the faces show the same slit, frame,
  small windows, balustrade and lantern panel. This differs from the 1928 plan X, which has a 5.40 square with 1.80 chamfer thirds (cardinal side 1.8 < diagonal 2.55);
  the mesh and p3 show the built body is regular.
- The only per-face differences are later additions: antennas A1 (NW), A2 (SE), A3 (S/SW) and A4 (NW, slanted), red cabinets (mostly on the
  south side in p3/p4), and the white signal box on the SW-facing neck pier.
- The 8 corner figures look identical in all photos, with the same profile at every vertex seen.
- Brick faces have scattered lighter headers (diaper texture). This is texture only and does not need modelling.
- The base of the diagonal faces is partly masked from street level by the crown's merlons and turret tops (crown zone, z < 77.7).

## 1928 design elements NOT built (do not model)

- Caryatid statues at 80-85 (8 standing figures with drapery), replaced by the abstract figure-ribs (items 9-13).
- The 77-80 stage with sloped struts and volutes (scrolls at 77-79.5 in the elevation) belongs to the crown/spire junction design. The built plinth is a simple slope plus glazed band.
- The 85-86.9 band with windows and "briques d'or" (golden brick) panels. The built version is a glazed band with one small window per face.
- Plan XI's large radial vertex pedestals at r about 3.0. Built consoles are smaller (r about 2.95, item 14).
- Small square windows in the lantern wall (section 94.2-94.6). The built version uses frame, opening and brick panels.

## Crop files used

All are in `/private/tmp/claude-501/-Users-avc-Library-Mobile-Documents-com-apple-CloudDocs-avc-Projekcts-3d-beffroi/a4fce970-1442-4ea6-b479-d0e880bbc2df/scratchpad/v2/spire/`:

- Drawing: `sheet_overview.jpg`, `elev_76_90.jpg`, `elev_88_104.jpg`, `elev_855_91.jpg`, `elev_91_975.jpg`, `elev_tip.jpg`,
  `sect_76_104.jpg`, `sect_labels_top.jpg` (95.92 / 101.50 / 5.58 / 2.60 dims), `plans_col.jpg`, `plan_X.jpg`, `plan_XI.jpg`,
  `plan_XII.jpg`, `plan_XIII.jpg`, `plan_XIV.jpg`, `plan_XIII_XIV.jpg`
- Mesh: `mesh_slices_a.png` (wrong datum, ignore), `mesh_sl1.png`, `mesh_sl2.png`, `mesh_ground.ply` (mesh shifted to ground), scripts `mslice.py`, `silh.py`, `pgrid.py`, `plangrid.py`
- p3: `p3_overview.jpg`, `p3_top.jpg`, `p3_low.jpg`, `p3g_cage.jpg`, `p3g_lantern.jpg`, `p3g_balcony.jpg`, `p3g_bulge.jpg`
- p4: `p4_overview.jpg`, `p4_top.jpg`, `p4_low.jpg`, `p4_rib_right.jpg`, `p4_rib_front.jpg`
- close-up: `closeup_overview.jpg`, `closeup_top.jpg`, `closeup_mid.jpg`, `cu_bulge.jpg`, `cu_balc.jpg`, `cu_lant.jpg`, `cu_cage.jpg`, `cu_rib_left.jpg`
- Rathaus: `p_rathaus_overview.jpg`, `rh_spire.jpg`

## Implementation hints

- Body: `ext(oct_reg(2.42), 79.4, 85.2)` minus slit recesses. Use `rot8` for everything per-face (face centre on +X at apothem r, rotated 45k).
  Use `rot8` with an initial 22.5 deg rotation for vertex items.
- Figure rib: loft 6 rectangles (front width 0.45, radial depth d(z)) placed at the vertex direction, with d = 0.25/0.40/0.55/0.50/0.40/0.35 at
  z = 79.1/80.5/82.3/83.5/84.5/85.5. Add head, belt and foot boxes, and cut 2 side slots. Build one and copy it 8 times.
- Cage: 8 posts plus 3 rings plus 16 diagonals per tier, and the dome ribs as swept arcs. Keep frieze spirals as one ring band with 16 round holes (or tori) to limit booleans.
- Keep ROD_TOP 103.4 unless the user accepts the photo estimate (about 105.5).
