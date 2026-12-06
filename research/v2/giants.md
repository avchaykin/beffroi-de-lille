# v2 survey: GIANTS zone (W corner, 0 to ~7.2 m)

Surveyor notes for `src/v2_giants.py`. Frame as in `src/v2_common.py`: metres, Z up, Z=0 ground at tower foot,
+X = NE (47.5 deg), +Y = NW (317.5 deg), W corner = (-X,+Y). Drawing calibration: 77.14 px/m, axis x=3092, ground y=8322.

## Summary of what the sources show

1. **There is ONE column, centred exactly on the W corner pier axis at (-6.20, +6.20)**, not two columns.
   In the 1928 elevation of the SW face (-X) the column is centred at h = -6.20 (= -y) with a plinth
   symmetric about it (h -7.05 .. -5.36). A column on the corner diagonal is the only position that gives h = -6.20.
   v1 places two columns at (-7.2, 5.6) and (-5.6, 7.2): wrong.
2. The two giants are a **sculpted group that forms the capital** of that column (z 3.95-6.45), standing
   left and right of the corner diagonal (one in front of the SW face, one in front of the NW face).
   Their heads carry the corner pier, which begins only above the group (~6.45 m). They act like atlantes.
3. A freehand study on the same sheet, drawn beside the elevation at h ~ -9.4 (ground label "24.08", which is the
   1928 ground altitude), shows the same column and capital **seen along the diagonal from the W**. Two pieces of evidence:
   (a) the pier above it is drawn 1.50 m wide = 1.1 m x sqrt2, the diagonal of the square pier;
   (b) the group spreads to +/-1.3 m, symmetric. In the face view the group is 1.85 m wide (h -7.08 .. -5.22),
   which is +/-0.92 = 1.3 x cos45. The two views agree.
4. Photos: in all four photos this corner is hidden by trees. Photo 3 shows the SW face (the HdV wing is at the right, the giants'
   corner at the left). The column base (torus at z ~0.4-0.6) and a lit vertical edge rising to ~4.9 m can be seen through bare branches.
   That vertical edge is most likely the side-bay jamb, which ends in the corbel at 4.4-5.0 m. The sculpture itself can't be read in any photo.
   Photos 4, gros-plan and Rathaus_4 show nothing of this zone (cedar / upper tower only).
5. Survey mesh (MEL 2020): below ~14 m the W corner is tree canopy / 2.5D fill (slices show a smooth diagonal surface at
   diag distance ~6.7 m), so the mesh cannot check this zone. Do not fit to it here.
6. The figures are therefore modelled from the drawing: heights and silhouettes are **measured**, poses and attributes are **guessed**.
   Iconography (general knowledge, not from local sources) is the Lille legend. Lydéric is the young hero with sword and shield.
   Phinaert is the bearded tyrant-giant with a club/mace. Lydéric defeated Phinaert in a duel. The local sources do not say which side each figure is on.

## Coordinates used below

- C = column axis = (-6.20, 6.20).
- d = outward diagonal unit (toward W) = (-0.707, 0.707).
- s = unit toward the S corner side (right in the diagonal view, in front of the SW face) = (-0.707, -0.707).
  -s points to the N corner side (in front of the NW face).
- A point "t along s" is C + t*s. Example: t=+0.45 gives (-6.52, 5.88); t=-0.45 gives (-5.88, 6.52).
- Face-view h (SW elevation) = -y. NW-face view h = -x, mirrored (on the NW face the column appears at the RIGHT end).

## Inventory

| # | name | faces | z range (m) | position / size (m, model frame) | material | source | confidence | v1 |
|---|---|---|---|---|---|---|---|---|
| 1 | Column axis / count | SW, NW (corner) | 0-6.45 | single column centred (-6.20, 6.20) on the corner diagonal; replaces v1's two columns at (-7.2,5.6)/(-5.6,7.2) | CONCRETE | elev SW face h=-6.20 (col_low.png) + diag sketch | measured | wrong |
| 2 | Column plinth | SW, NW | 0.00-0.33 | square 1.69 x 1.69 axis-aligned, centred C (spans x -7.05..-5.36, y 5.36..7.05); top edges rounded r~0.10 | CONCRETE | col_low.png (h -7.05..-5.36) | measured (plan shape estimated) | wrong (v1 round r0.5, 0-0.35) |
| 3 | Base lower torus/drum | SW, NW | 0.33-0.50 | round, dia 1.45, centred C | CONCRETE | col_low.png | measured | missing |
| 4 | Base upper ring (fillet + band) | SW, NW | 0.50-0.59 | round, dia 1.40; thin fillet line at 0.44-0.50 | CONCRETE | col_low.png | measured | missing |
| 5 | Shaft | SW, NW | 0.59-3.00 | round, dia 1.27 (r 0.635), centred C | CONCRETE | col_low.png edges h -6.78/-5.51 | measured | wrong (v1 r0.40, 0.35-3.8) |
| 6 | Shaft flutes | all round | 0.65-2.95 | 16 concave flutes (22.5 deg pitch; edges seen at +/-0.14, 0.37, 0.55, 0.63 from axis = R sin 11.25/33.75/56.25/78.75); flute width ~0.20, depth ~0.04, fillets ~0.04 between; stop 0.06 short of base/neck | CONCRETE | col_low.png line spacing fits 16 | measured (count), depth guessed | wrong (v1: 10 convex rods r0.05) |
| 7 | Necking astragal | all | 3.00-3.10 | ring dia 1.36 | CONCRETE | col_cap_group.png | measured | missing |
| 8 | Second neck ring | all | 3.10-3.15 | ring dia 1.40 | CONCRETE | col_cap_group.png | measured | missing |
| 9 | Capital bell/drum | all | 3.15-3.75 | drum dia 1.47 with rounded (r~0.08) lower edge; slight outward bell to dia ~1.55 at top | CONCRETE | col_cap_group.png, sketch_diag.png | measured | crude (v1 r0.55 disc 3.8-4.1) |
| 10 | Drum reeds | all | 3.20-3.75 | 16 vertical reeds/ribs continuing the flutes (lines at h -6.80,-6.71,-6.49,-6.32,-6.02,-5.80,-5.67,-5.54), rib ~0.05 wide, 0.02 proud | CONCRETE | col_cap_group.png | measured | missing |
| 11 | Drum pendant leaves / guttae | all | 3.30-3.60 | short vertical drip strokes hanging from band at 3.3 (about 16, 0.04 x 0.2-0.3 long), low relief | CONCRETE | sketch_diag.png | estimated | missing |
| 12 | Capital top band / abacus | all | 3.75-3.95 | band dia ~1.60, two lines at 3.80/3.90 | CONCRETE | col_cap_group.png, sketch_diag.png (x -10.17..-8.6 = 1.57-1.6) | measured | crude |
| 13 | Figure plinth (rocky/cloak base under feet) | SW, NW | 3.95-4.15 | irregular slab ~1.6 (along s) x 1.2 (along d), centred C; faceted edges | CONCRETE | elev + sketch (group base width 1.6 at 4.0-4.4) | estimated | missing |
| 14 | Group silhouette, face view (SW) | SW | 3.95-6.45 | about C (h=-6.2), offsets toward interior(+)/outer(-): z4.1 -0.68/+0.77; z4.6 -0.83/+0.98; z5.0 -0.73/+0.72; z5.3 -0.73/+0.60; z5.5 -0.75/+0.36; z6.0 -0.88/+0.18; z6.25 -0.77/0; top 6.45 at h -6.9..-6.7 | CONCRETE | col_cap_group.png | measured | crude |
| 15 | Group silhouette, diagonal view (from W) | W | 3.95-6.45 | half-widths along s (left=-, right=+): z4.0-4.4 +/-0.80; z4.6 -0.95/+1.25; z5.0-5.3 -1.23/+1.17; z5.6 -1.13/+1.00; z6.0-6.15 -1.33/+1.30; z6.3-6.45 +/-0.85 | CONCRETE | sketch_diag.png | measured (freehand sketch, +/-0.1) | crude |
| 16 | Group depth (along d) | W | 3.95-6.45 | figures stand on the drum: body depth ~0.55-0.7 along d, centred ~0.1 outward of C (front of drum); nothing behind the re-entrant walls | CONCRETE | geometry (drum dia 1.5) | guessed | crude |
| 17 | Figure S (in front of SW face; proposed Lydéric) body axis | SW, W | 3.95-6.45 | stands at t=+0.45 along s: foot centre (-6.52, 5.88); faces bearing ~250 deg (SW normal 227.5 turned 22.5 toward W); overall height 2.50 | CONCRETE | elev+sketch; identity guessed | estimated (pos), guessed (identity) | crude (v1 cylinder r0.35 4.1-5.8) |
| 18 | Figure N (in front of NW face; proposed Phinaert) body axis | NW, W | 3.95-6.45 | t=-0.45: foot centre (-5.88, 6.52); faces bearing ~295 deg (NW normal 317.5 turned 22.5 toward W); height 2.50 | CONCRETE | elev+sketch; identity guessed | estimated / guessed | crude |
| 19 | Figure legs + feet (each) | SW/NW | 3.95-4.95 | two tapered prisms 0.20->0.16 wide, 0.22 deep, 1.0 tall, feet 0.30 long; stance 0.30 apart, outer leg slightly forward | CONCRETE | proportions (2.5 m figure, 8 heads) | guessed | missing |
| 20 | Tunic / cloak skirt (each) | SW/NW | 4.30-5.40 | faceted loft octagon 0.60 wide x 0.45 deep at 5.4 flaring to 0.75 x 0.55 at 4.3; 6-8 flat folds (vertical facets 0.08 deep) | CONCRETE | elev hatched drapery 4.3-5.4 | estimated | missing |
| 21 | Cloak back drape (each) | W | 4.10-6.00 | faceted slab 0.70 wide x 0.12 thick hanging from shoulders to ~4.1 behind/outside the body, folds as 3-4 vertical facets; fills gap toward the corner diagonal | CONCRETE | elev dark masses between figures | estimated | missing |
| 22 | Torso (each) | SW/NW | 5.40-5.95 | tapered box 0.55 wide at chest, 0.42 at waist, 0.32 deep; belt band 0.05 at 5.40-5.45 | CONCRETE | proportions; elev | guessed | missing |
| 23 | Shoulders / shoulder cape | SW/NW | 5.85-6.05 | 0.75 wide x 0.35 deep, chamfered | CONCRETE | elev widest mass at 6.0 | estimated | missing |
| 24 | Head + neck (each) | SW/NW | 6.05-6.40 | neck r0.08 6.00-6.08; head ~0.24 wide x 0.30 tall (6.08-6.38), centred over body axis shifted 0.1 toward C | CONCRETE | elev top 6.25-6.45 | estimated | crude (v1 sphere r0.25 at 6.05) |
| 25 | Lydéric helmet (figure S) | SW | 6.30-6.45 | close cap/helmet 0.28 dia, low crest; touches pier soffit at 6.45 | CONCRETE | elev top at 6.45 on outer side; identity guessed | guessed | missing |
| 26 | Phinaert hair/beard (figure N) | NW | 5.90-6.45 | bushy head 0.32 wide; beard wedge 0.20 wide, 0.18 long, 5.90-6.10 | CONCRETE | legend | guessed | missing |
| 27 | Raised outer arms (atlas pose) (each) | W, SW/NW | 5.80-6.45 | upper arm from shoulder going outward to the elbow at t=+/-1.20..1.30, z 6.0-6.15 (the outermost points of the diag view); forearm going up to the hand under the pier soffit at 6.40-6.45; arm section 0.13 x 0.13 | CONCRETE | sketch_diag.png scroll-like ends at +/-1.3, z6.0-6.2 | estimated (extent), guessed (pose) | missing |
| 28 | Lower outward projections (shield edge / club head) | W | 5.00-5.35 | at t=-1.23 and t=+1.17: shield rim / club head reaching beyond the drum | CONCRETE | sketch_diag.png | measured (extent), guessed (object) | missing |
| 29 | Lydéric shield | SW, W | 4.55-5.40 | kite/almond shield 0.50 wide x 0.85 tall x 0.06 thick, convex, held on the outer side of figure S, outer edge at t~+1.15, face toward SW; boss r0.06 | CONCRETE | sketch: almond form 5.0-6.0; outward mass 4.6-5.3 | guessed | missing |
| 30 | Hand / paw protrusion low right | SW | 4.55-4.85 | lump 0.25 x 0.25 at t=+1.25 (face view reaches h -5.22 at z4.6, overlapping the bay frame line by ~0.15) | CONCRETE | col_cap_group.png, sketch_diag.png | measured | missing |
| 31 | Lydéric sword (vertical, centre) | W | 5.30-7.15 | blade 0.07 x 0.02 rising vertically near the diagonal plane (t ~0.0..+0.05), hilt/crossguard 0.25 wide at ~6.35, pommel knob r0.05 at 7.10-7.15 (stands proud in front of the pier above) | CONCRETE (or IRON if read as metal; keep concrete) | sketch_diag.png: single stroke x=-9.38 from 6.4 to 7.15 with knob | measured (top), guessed (object) | missing |
| 32 | Phinaert club / mace | NW, W | 4.20-5.80 | tapered cylinder r0.05 (grip) -> r0.12 (head), 1.3 long, held diagonally in the outer hand, head low at t~-1.2, z ~5.0-5.3 (matches projection #28) | CONCRETE | legend + diag silhouette | guessed | missing |
| 33 | Central almond/shield between figures | W | 5.00-6.00 | pointed oval 0.25 wide x 1.0 tall at t~-0.15 just in front of C, 0.05 proud (dark-outlined almond in sketch; could be crossed limbs or a second shield) | CONCRETE | sketch_diag.png x -9.6..-9.38 | measured (outline) | missing |
| 34 | Drapery folds deep cuts | SW, NW, W | 4.30-6.00 | 4-6 deep (0.10) vertical V-grooves per figure between cloak and body: these are the black voids in the drawing | CONCRETE | elev/sketch dark hatch | estimated | missing |
| 35 | Faceting style | all | 3.95-6.45 | Sarrabezolles carved directly in setting concrete: broad, angular planes. Build each body part as a 6-8 sided loft or a chamfered box, no smooth anatomy | CONCRETE | sources.md (taille directe dans le béton en prise) | estimated | n/a |
| 36 | Pier soffit / abacus over heads | SW, NW, W | 6.40-6.50 | slab 1.50 x 1.50 square axis-aligned centred C (under the 1.1-1.4 pier); heads and hands touch it | CONCRETE | elev pier lines start at 6.45; sketch pier lines start at 6.5 | estimated | missing |
| 37 | W corner pier above group (interface with v2_base) | SW, NW | 6.45-22.6 | the pier starts at 6.45, not 0. Drawn face width h -6.87..-5.80 (~1.07-1.39 with reeds: groove pairs at -6.85/-6.80, -6.62/-6.55, -5.95/-5.88); v2_base keeps 1.1 square (mesh) | CONCRETE | col_pier_transition.png | measured | wrong (v2_base pier runs 0-22.6 through the column) |
| 38 | Re-entrant corner behind column (interface) | SW, NW | 0-6.45 | corner of brick body + pier cut away below 6.45: recess bounded by walls x=-5.45 and y=5.45 (1.30 x 1.30 notch: x<-5.45 & y>5.45 removed); column clearance to walls ~0.11 | BRICK walls | elev: bay-frame jamb at h -5.45..-5.36 from 0.35 to 4.4 aligns with the plinth edge -5.36 | estimated | missing |
| 39 | Side-bay jamb ending at the column (interface) | SW, NW | 0.35-4.40 | jamb strip 0.10 wide at |y| (SW) / |x| (NW) = 5.36-5.45, 0.10 proud | CONCRETE | col_cap_group.png, elev_0_10.jpg | measured | missing (base zone) |
| 40 | Ogee corbel springing from the corner (interface) | SW, NW | 4.40-5.00 | curved bracket from h -5.45 to -5.10, carries the side-bay medallion panel; the S/N figure's low hand (#30) overlaps it | CONCRETE | elev_0_10.jpg / col_cap_group.png | measured | missing (base zone) |
| 41 | Plinth band conflict (interface) | SW, NW | 0-1.2 | v2_base's 12.7 m plinth slab (0-1.2) would bury the column base. Cut the plinth in the W corner notch (x<-5.36 & y>5.36) and let the column plinth (0-0.33) stand alone | CONCRETE | drawing column base 0-0.59 | measured | wrong (v2_base) |
| 42 | Ground level at corner | all | 0 | 1928 sheet: exterior ground 24.08 (sheet datum) at the giants' foot; interior ground floor +0.52 (24.60); next floor 9.47 (dimension 8.95) | - | sheet_detail_bottom.png, section_base.png | measured | ok (Z=0) |
| 43 | S corner pier (comparison: no giants) | SW | 0-22.6 | the S corner (h +6.2 on SW elevation) is a plain pier with a step at z 2.0. Only the W corner has a column + giants | CONCRETE | elev_giants_R.png | measured | ok (no giants elsewhere) |
| 44 | Per-face: SW (-X) | SW | 0-6.45 | column at LEFT end of the face (y=6.2); figure S in front, figure N seen behind on the outer side; group spans h -7.08..-5.22 | - | elev | measured | wrong |
| 45 | Per-face: NW (+Y) | NW | 0-6.45 | mirror of SW: column at RIGHT end (x=-6.2); figure N in front | - | symmetry of the diag sketch (not drawn) | estimated | wrong |
| 46 | Per-face: SE (-Y), NE (+X) | SE, NE | - | nothing of this zone visible; the giants corner is diagonally opposite / out of view | - | geometry | measured | ok |
| 47 | Photo evidence of column base | SW | 0.3-0.6 | in photo 3 a rounded torus base is seen at the left end of the SW face at z~0.4-0.6 behind the street wall; ~0.9 m visible width (partly hidden) | CONCRETE | p3_column_zoom.png, p3_column_median_eq.png | estimated | n/a |
| 48 | Photo: lit vertical to ~4.9 m | SW | 0.6-4.9 | pale vertical 0.4 wide at the inner side of the column. Probably the jamb #39 with corbel #40 (4.4-5.0), not the shaft. If it IS the shaft, the as-built column is ~1 m taller than the 1928 design. Keep the drawing values | CONCRETE | p3_column_median_eq.png | estimated (low) | n/a |
| 49 | Mesh check | - | 0-14 | not usable: canopy / 2.5D fill at W corner | - | mesh_slices_Wcorner.png, mesh_slices_all.png | measured | n/a |

## Modelling recipe (suggested, cheap geometry)

- Column: plinth box with fillet (or B + chamfer), 2 cylinders for the base, 1 cylinder for the shaft minus 16 flute
  cylinders (r~0.11, centres at r=0.70, so the cut depth is ~0.04). That is a single boolean of 16 small cylinders, or
  build the shaft as an extruded 16-lobed profile (one extrude, cheaper). Neck rings, drum, reeds (16 thin boxes rotated), abacus.
- Each figure: about 12-18 solids made of lofts between octagon/rectangle sections (legs, skirt, torso, shoulders, head),
  2 arm rods (`rod()`), attributes (shield = extruded almond face, sword = thin boxes + small sphere, club = cone via `rod`
  and a sphere). Build one figure in a local frame (origin at the foot centre, facing +X), then place it with
  `Pos(C + t*s) * Rot(0,0,heading)`. The two figures differ (Lydéric / Phinaert), so they are not mirrored copies.
  Heading in model angles: bearing b maps to the model angle atan2: +X is bearing 47.5, so model angle = 47.5 - b (deg).
  Figure S (b~250): -202.5 deg = 157.5 deg. Figure N (b~295): -247.5 deg = 112.5 deg.
  Both point roughly toward -X/+Y, i.e. outward around the W diagonal (135 deg).
- Keep everything in the CONCRETE colour (`#80827e`). The figures are cast/carved concrete like the frame.
  v1 used `#6d6a63`; the photos show nothing different.
- Coordinate with v2_base: remove the W pier for z < 6.45, notch the W corner (x<-5.45, y>5.45) for z < 6.45, and cut the 1.2 m plinth
  at that corner.

## Crops used (all under the scratchpad)

/private/tmp/claude-501/-Users-avc-Library-Mobile-Documents-com-apple-CloudDocs-avc-Projekcts-3d-beffroi/a4fce970-1442-4ea6-b479-d0e880bbc2df/scratchpad/v2/giants/
- elev_0_10.jpg (plan_grid overlay, z -0.5..10, +/-9 m)
- elev_giants_L.png, elev_giants_R.png (0.5 m grid, W and S corners)
- col_low.png (0.1 m grid, column base and shaft, 3.5x)
- col_cap_group.png (0.1 m grid, capital and giants, 3x)
- col_pier_transition.png (0.1 m grid, group to pier, 2x)
- sketch_diag.png (0.1 m grid, diagonal-view study at h~-9.4)
- sheet_detail_bottom.png (raw sheet around the study, with "24.08", 8.95, 9.47 dimensions)
- section_base.png (section, ground floor 0.52, floor 9.47)
- plan_niveauI.png (level I plan: terrace level only; no ground plan of the corner on the sheet)
- p3_giants_corner.png, p3_base_face.png, p3_column_zoom.png, p3_column_median_eq.png (photo 3, SW face, tree-obscured corner)
- p4_corner_low.png, p4_base_mid.png, bot_p4.jpg (photo 4, base hidden by cedar)
- ov_p3.jpg, ov_p4.jpg, ov_pgp.jpg, ov_prb.jpg, bot_p3.jpg, bot_pgp.jpg, bot_prb.jpg (overviews)
- mesh_slices_Wcorner.png, mesh_slices_all.png (MEL mesh slices, Z = altitude - 23.73)
- gridcrop.py (crop helper: h0 h1 z0 z1 step scale out)
