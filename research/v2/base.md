# v2 survey: BASE zone (0 to ~28.5 m, ground to level-I terrace railing)

Surveyor notes for the implementer of `src/v2_base.py`. All values in metres, model frame.

## Conventions used in the table

- **Face-local coordinates**: `h` = horizontal offset from the face's centre line, positive to the viewer's right
  when standing outside looking at the face; `d` = outward distance from the tower axis (front plane of the item);
  `z` = height above ground. Every item is symmetric in `h` unless stated, so a template on one face + `rot4` works.
- Mapping to model XY: SW (-X, main): X=-d, Y=-h. NW (+Y): X=-h, Y=+d. NE (+X): X=+d, Y=+h. SE (-Y): X=+h, Y=-d.
- v1 brick body face plane: d = 6.2 (`H`); corner piers reach d = 6.75 (mesh). Keep these.
- Drawing: `1M 1 178 034` scan, 77.14 px/m, elevation axis x=3092, ground y=8322. The elevation is the **SW main face**
  (giants on the left = W corner, Hôtel de Ville wing on the right = S corner side). Its centre line sits ~0.05 m
  left of the calibrated axis (portal centred at h=-0.05); values below are re-centred.
- Photo `Beffroi_Hôtel_Ville_Lille_3.jpg` = **SW face**, near face-on (giant column at lower-left, HdV mansard wing at
  right). Calibrated: X_px = 1637 + 82.6*h, Y_px = 8000 - 82.6*z (full-res pixels); checked on pier width
  (13.5 m = 1115 px), pinnacle top (23.8 m) and loggia lintel (22.1 m). Photo heights ±0.4 m.
- Photo `Beffroi_Hôtel_Ville_Lille_4.jpg` = taken from the **W**: left face = NW, middle = W corner turret,
  right = SW face. Only 22-29 m is visible (cedar hides the rest).
- `Beffroi_de_Lille_(gros_plan)...` and `Lille_Rathaus_Belfried_4.jpg` do not show this zone.
- Mesh (`data/mel/...obj`): **z in the OBJ is IGN69, ground = 23.73** (subtract it). Below ~21.5 m the mesh is
  merged with trees and the HdV; at 22 m it is the ±6.7 square, 23 m octagon ±6.1, 25.5 m ±5.3, 26.8 m lobed ±5.5
  (balconies/turrets) - consistent with a battered gallery stage.
- Section levels (drawing): floors +0.52 (ground hall), +9.47, +18.47, +27.47 (level I terrace); ground-hall
  mezzanine at ~5.8. Facade bands line up with these floors.

## Important discrepancy (built vs 1928 drawing) on the SW face

Between 17.1 and 22 m in the **central bay**, the drawing shows a chequer band (17.25-18.3) and a recessed balustrade
(19.6-21.0). The photo of the built SW face shows **plain brick 17.1-19.85** and a **triple window with a shouldered
stone lintel (19.85-21.75)**, no chequer and no balustrade. Everything else on the SW face (portal zone hidden by
trees aside) matches the drawing within ~0.5 m. Recommendation: model the built version (photo) on the SW face;
keep the chequer/balustrade only as an option, or on faces with no photo evidence, flagged as "1928 design".

## Inventory

| # | Item | Faces | z (m) | Position / size (m) | Material | Source | Conf. | v1 |
|---|------|-------|-------|---------------------|----------|--------|-------|----|
| 1 | Brick body (field walls of side bays and central bay) | all | 0-22.6 | square, face plane d=6.2 (keep) | BRICK | mesh / v1 | measured | ok |
| 2 | Plinth / socle: dark stone band below the portal sill; plain wall, top line at 0.2 and ledge at 1.95-2.05 | all (SE hidden) | 0-2.05 | full face between piers; projects ~0.1 beyond brick; drawing plinth line z 0.2, sill ledge 1.95-2.05 spanning h -2.55..+2.45; photo: dark grey stone to ~2.0-2.3 | CONCRETE (darker stone in photo; optional new group) | drawing e_portal, photo p3_low | measured | crude (v1: 12.7 sq x 1.2 slab) |
| 3 | Basement light (soupirail) in plinth, centred under portal | SW (all, from drawing) | 0-0.35 (surround 0-0.6) | opening h -0.55..+0.5 (1.05 w); stone surround h -0.85..+0.7 | GLASS + CONCRETE | drawing e_portal | measured | missing |
| 4 | Entrance steps in front of portal (ground hall floor +0.52) | SW | 0-0.52 | 3 steps ~0.17, across portal width ~5 m, depth ~1 m; photo shows grey steps at the portal foot | CONCRETE | section_base, photo p3_low | estimated | missing |
| 5 | Corner piers, shaft: stepped-fascia (fluted) clustered pier | all 4 corners | 0.5-22.2 | front width 1.0 (h ±5.75..±6.75) on each face, plan ~1.1x1.1 centred (±6.2,±6.2); front shows 4 fasciae: 0.11 / 0.26 / groove 0.08 / 0.41 / 0.15 (from outer edge in), each step ~0.05-0.08 deep; photo: 3 vertical rounded flutes per face | CONCRETE | drawing e_pier_left, photo p3_leftcorner | measured | crude (plain 1.1 box) |
| 6 | Corner pier base (plinth + torus) | all corners | 0-0.55 | 0-0.47 block widened by ~0.1 each side (h ±5.25..±6.95 at W corner incl. giant column), torus 0.45-0.55 | CONCRETE | drawing e_pier_left | measured | missing |
| 7 | Corner pier top: rounded shoulders + stepped head | all corners | 21.7-22.45 | outer strip widens to h ±7.0 at 21.7-22.2 with a quarter-round shoulder; inner fascia rises to 22.45 under the cap | CONCRETE | drawing e_gal_left, photo p3g_upper | measured | missing |
| 8 | Bell cap pinnacle on each corner pier: collar ring with zig-zag band, lobed dome, knob | all corners | collar 22.45-22.65; dome 22.65-23.75; knob to 23.9 | centre (±6.2,±6.2); collar D 0.9 (drawing 0.9 w); dome D 0.75-0.9 at base, ogive; 3-4 pointed lobes ("draped" lappets) hanging from the crown; knob r 0.1. Photo: neck D 0.4 at 22.4-22.9, cap D 1.0, 22.9-23.75 | CONCRETE | drawing e_gal_left, photo p3_leftcorner, plan_I_grid (quatrefoil roundels D 1.3 at corners) | measured | crude (cyl + cone) |
| 9 | Giants' fluted column at W corner (context for v2_giants) | W corner (SW & NW) | base 0-0.55, shaft 0.55-3.1, capital rings 3.0-4.0, statue group 4.0-6.5 | in front of W pier, centre h≈-6.15 on SW elevation, D ≈1.5; ~10 flutes | CONCRETE | drawing e_pier_left | measured | see giants.md |
| 10 | Central bay pilasters: stepped jambs (3 fasciae) | all | 0.2-22.6 | h ±2.35..±2.95 (fasciae 0.19/0.17/0.23 wide, each ~0.08 deeper inward); photo h ±2.25..±3.05; front d≈6.5 (project ~0.3 from brick) | CONCRETE | drawing elev_9_19, photo p3g_upper | measured | crude (one 0.5 box + one 0.3 box) |
| 11 | Pilaster heads (stepped capitals) | all | 22.2-22.6 | top of item 10, outer fascia rises highest; photo shows 3 stepped tops | CONCRETE | photo p3g_upper | estimated | missing |
| 12 | Portal outer reveal frame (five-light portal) | SW (drawing: all) | 2.0-8.75 | h -2.5..+2.5 (4.95 w); 0.15 frame band, portal set back ~0.25 from pilaster face | CONCRETE | drawing e_portal | measured | crude |
| 13 | Portal mullion posts between the five bays | SW | 2.05-8.75 | 4 posts at h -1.5, -0.5, +0.5, +1.5; 0.15 w; project 0.1 | CONCRETE | drawing e_portal | measured | wrong (v1: 6 posts at ±0.5,±1.5,±2.5, 0.6-8.8) |
| 14 | Portal lower lights: 5 narrow lancet windows with deep splayed reveals | SW | splayed sill 2.05-2.5; glass 2.5-4.0; splayed head 4.0-4.25 | bay centres h -2.0,-1.0,0,+1.0,+2.0; reveal opening 0.7 w at face narrowing to glass 0.25 w; reveal depth ~0.3; sill/head drawn as trapezoids (V-shapes) | CONCRETE + GLASS | drawing e_portal, section_base (5 panels with trapezoid ends inside hall) | measured | wrong (v1: 0.55 glass slabs 0.9-5.3) |
| 15 | Portal capital blocks with 4 vertical flutes | SW | band 4.25-4.5; fluted block 4.5-5.0 | one per bay, 0.7 w, 4 sunk flutes 0.08 w; project ~0.05 | CONCRETE | drawing e_portal | measured | crude (v1 block at 5.3-5.9) |
| 16 | Portal louvre/fascia band (horizontal grooves) | SW | 5.0-5.6 | each bay, 0.7 w, 4-5 horizontal grooves | CONCRETE | drawing e_portal | measured | missing |
| 17 | Portal upper lights (central three bays only) | SW | glass 6.6-8.5 (frame 6.5-8.55) | h -1.0, 0, +1.0; 0.7 w; recessed ~0.15 | GLASS | drawing e_portal | measured | wrong (v1: all five 6.0-8.4) |
| 18 | Portal outer two bays above capitals: brick panels | SW | 5.6-8.6 | h ±2.0, 0.7 w, recessed 0.1 | BRICK | drawing e_portal | measured | wrong (glass in v1) |
| 19 | Portal head blocks (small caps over each bay) | SW | 8.6-8.85 | 0.7 w x 0.25 h, one per bay | CONCRETE | drawing e_portal | measured | missing |
| 20 | Portal lintel / cornice | SW | 8.85-9.05 | h -2.95..+2.85, projects 0.15 | CONCRETE | drawing e_portal | measured | ok (v1 8.8-9.0, 5.0 w) |
| 21 | Rosette balcony parapet (1st-floor balcony, level +9.47) | SW (drawing; photo hidden) | parapet 9.1-10.1, coping 10.1-10.3 | panels h -2.45..+2.45, coping h -2.95..+2.85 projecting ~0.45; balcony slab at 9.05-9.15 projects ~0.4 (section) | CONCRETE | drawing elev_9_19, section_base | measured | crude |
| 22 | Rosette roundels (fleur-de-lis relief) in square panels | SW | centres z 9.6 | 5 at h -2.0,-1.0,0,+1.0,+2.0, D 0.62, relief 0.05-0.08; square panel 0.85 between posts 0.12 w | CONCRETE | drawing elev_9_19 | measured | crude (plain discs r 0.35) |
| 23 | Great window opening and frame | SW (also photo) | 10.3-13.8 | h -1.6..+1.6 (3.2 w); photo -1.5..+1.5, 10.6-13.7; recess 0.25 | CONCRETE + GLASS | drawing elev_9_19, photo p3g_mid | measured | crude |
| 24 | Great window mullions | SW | 10.3-13.8 | 2 main mullions at h ±0.95 (0.2 w) giving lights 0.55 / 1.7 / 0.55; thin central mullion h 0 (0.06 w) | CONCRETE | drawing elev_9_19 | measured | wrong (v1 at ±0.55) |
| 25 | Great window transom | SW | 12.45-12.55 | across full window | CONCRETE | drawing elev_9_19 (photo ~12.4) | measured | missing |
| 26 | Scroll-ended lintel above great window | SW | 13.8-14.1 | h ±1.2, volute ends r 0.12 at h ±1.15 | CONCRETE | drawing elev_9_19 | measured | missing |
| 27 | Octagonal plaque panel (frame with crossette shoulders) | SW | 13.9-15.95 | h -1.0..+1.0; shoulders widen to ±1.05 at 15.4-15.6; relief 0.08 | CONCRETE | drawing elev_9_19, photo p3g_mid | measured | crude |
| 28 | Octagon medallion with 3 vertical bars (Lille arms style) + 4 studs | SW | 14.0-15.4 (centre 14.7) | regular octagon ~1.35 across flats; 3 raised bars 0.12 w x 1.0 h inside; 4 studs r 0.05 at the diagonal corners; photo reads as a ring D ~1.3 at 14.2-15.6 | CONCRETE | drawing elev_9_19, photo p3g_mid | measured | crude (plain octagon r 0.6) |
| 29 | Narrow carved side panels flanking plaque (interlace relief) | SW | 13.75-15.5 | h ±1.15..±1.6 (0.45 w), relief panel 0.05 | CONCRETE | drawing elev_9_19, photo | measured | ok (v1 ±1.3, 0.45 w, 13.5-15.5) |
| 30 | Frieze panel with 3 carved motifs (birds/leaves) | SW | 15.95-16.4 | h -0.8..+0.8 | CONCRETE | drawing elev_9_19, photo (row of 3 panels 15.9-16.4) | measured | crude (v1 one 2.6 w block 15.9-16.7) |
| 31 | Two small square panels beside frieze | SW | 15.85-16.35 | 0.45 sq at h ±1.35 | CONCRETE | drawing elev_9_19 | measured | missing |
| 32 | Central composition outer frame (stone surround) with shaped head | SW | 10.3-16.9 | h -1.95..+1.95, head 16.7-16.9 with stepped corners; photo -2.0..+1.8, top 16.75; 0.15 band, projects 0.1 | CONCRETE | drawing elev_9_19, photo p3g_mid | measured | missing |
| 33 | String course over central bay | SW | 17.1-17.25 | h -2.3..+2.3, projects 0.1 | CONCRETE | drawing elev_9_19 | measured | missing |
| 34 | Chequer band (1928 DESIGN ONLY) | drawing SW; NOT built on SW per photo | 17.25-18.3 | 3 panels between posts at h ±1.0 (0.15 w); true chequer of squares ~0.2 (5 rows x ~6 per panel), alternate squares sunk 0.03 or contrasting | CONCRETE / GLAZED | drawing elev_9_19; photo p3_center_17_22 shows plain brick | measured (drawing) | wrong for built SW |
| 35 | Central balustrade loggia (1928 DESIGN ONLY) | drawing SW; NOT built on SW | 19.6-21.0 | h -2.2..+2.1; top rail 20.85-21.0, bottom rail 19.6-19.8 on 6 small corbels, ~9 bulbous balusters D 0.18; recess behind 0.3 | CONCRETE | drawing elev_18_28; photo shows triple window | measured (drawing) | wrong for built SW |
| 36 | Built triple window (replaces 34-35) | SW (built) | sills 19.85-20.0; lights 20.0-21.3 (centre to 21.4); transom ~20.9 | centre light h -0.35..+0.45 (0.8 w), side lights h ±(0.8..1.3) (0.5 w); white frames; dark stone sill block under each light | GLASS + CONCRETE | photo p3_center_17_22, p3g_upper | estimated | missing |
| 37 | Shouldered stone lintel over triple window | SW (built) | wings 21.35-21.55; raised centre 21.35-21.75 | wings h -1.45..+1.5; centre part h -0.75..+0.8 | CONCRETE | photo p3g_upper | estimated | missing |
| 38 | Posts at h ±1.0 framing central brick panel | drawing: 17-24.3; photo: only above 24.0 | see z | 0.15-0.2 w, project 0.1 | CONCRETE | drawing elev_18_28, photo | measured | missing |
| 39 | Side bay ground doorway (large opening with shaped head) | SW (drawing; photo hidden) | 0-4.5 opening; consoles 4.45-4.9 | h ±3.35..±5.55 (2.2 w); curved shoulder consoles at the head (0.25 x 0.45); reveal 0.3 | GLASS (door) | drawing e_side_left_lo | measured | wrong (v1: window 1.3-5.4) |
| 40 | Side bay doorway frame (outer + inner) | SW | 0-8.27 | outer h ±3.3..±5.55, inner ±3.45..±5.4; 0.15 bands | CONCRETE | drawing e_side_left_lo | measured | crude (v1 panel 1.0-8.3) |
| 41 | Side bay medallion (concentric rings) | SW | centre 5.65 | centre h ±4.5; rings D 1.0 / 0.75 / 0.5, stepped relief 0.05 each | CONCRETE | drawing e_side_left_lo; photo hidden | measured | crude (v1 disc D0.9 at 6.0) |
| 42 | Fluted plaques flanking medallion (3 slots each) | SW | 5.3-6.0 | h ±(3.6..3.9) and ±(5.1..5.4), 0.3 w | CONCRETE | drawing e_side_left_lo | measured | missing |
| 43 | Side bay small window above medallion | SW (photo confirms glass ~6.9-7.5 right bay) | 6.85-7.55 | h ±4.0..±4.95 (0.95 w) inside panel 6.3-8.1 | GLASS | drawing, photo p3_mid | measured | crude (v1 6.6-7.9, 0.9 w) |
| 44 | Side bay string course | all | 8.85-9.05 (photo 9.0-9.5) | across side bay h ±3.0..±5.9, projects 0.15 | CONCRETE | drawing e_side_left_lo, photo p3g_mid | measured | missing |
| 45 | Side bay upper window with relief panel | SW + NW (photo 4) | sill 10.0-10.2; glass 10.4-12.9; relief 12.9-13.7; frame to 13.75 | frame h ±3.85..±4.95 (1.1 w), glass ±4.15..±4.75; sill h ±3.8..±5.2; photo frame 3.55-4.95 | CONCRETE + GLASS | drawing elev_9_19, photo p3g_mid | measured | ok |
| 46 | Side bay vertical slit with cap/base blocks | SW + NW | 15.55-16.85 | h ±4.48, 0.3 w; cap and base blocks 0.4 w x 0.15 | GLASS + CONCRETE | drawing elev_9_19, photo p3g_mid, p4_base | measured | ok (v1 16.0-17.0) |
| 47 | Side bay fan-bracket corbel band | all | 17.2-18.3 (photo ~18.2-18.6) | 2 fan corbels per bay at h ±3.9 and ±5.2 (0.5 w, fan of 4 rays); small square block at h ±3.05 and ±5.95, z 17.0-17.2 | CONCRETE | drawing elev_9_19, photo p3_leftcorner | measured | crude (v1 box 17.4-18.3) |
| 48 | Pendant drops (stacked trapezoids) on pilaster/pier edges | all | 17.3-18.3 | at h ±(3.1..3.3) and ±(5.9..6.1), 0.2 w, 5 stacked chevrons | CONCRETE | drawing elev_9_19 | measured | missing |
| 49 | Pierced balustrade blocks ("mask" blocks) | all | 18.2-19.6 (photo 19.1-20.0) | 2 per side bay, under each loggia opening: h ±(3.1..4.1) and ±(4.6..5.6); rounded front, projects ~0.3; drawing: 5 rectangular holes (2-1-2); photo: 2 square holes 0.15 at top corners + central vertical fluting | CONCRETE | drawing elev_18_28, photo p3_leftcorner | measured | crude (solid box) |
| 50 | Side loggia: OPEN openings (not glazed) with stepped central post | all | 19.6-21.85 (photo 20.0-21.8) | openings h ±(3.05..4.1) and ±(4.55..5.55); post h ±(4.1..4.55) stepped; loggia depth ≥1.0 (dark void behind) | void + CONCRETE | drawing elev_18_28, photo p3_leftcorner | measured | wrong (v1 glass slabs) |
| 51 | Loggia lintel / top entablature band | all | 21.85-22.2 (v1 top band 22.3-22.6) | from pier to central pilaster; top of base at 22.6 (mesh) | CONCRETE | drawing, photo p3g_upper | measured | ok-ish |
| 52 | Gallery stage: central projecting brick bay, lower part | all | 22.6-23.75 | h ±2.3 (between pilaster heads), front plane d≈6.2 | BRICK | photo p3g_upper, drawing e_gal_left | measured | wrong (v1 solid octagon) |
| 53 | Gallery cornice blocks over central bay ("ears") | all | 23.75-24.0 (drawing 23.5-24.2) | h ±(0.6..3.1), project 0.25, stepped ends | CONCRETE | photo p3g_upper, drawing e_gal_left | measured | missing |
| 54 | Gallery central bay, upper narrow part with stone edge pilasters | all | 24.0-27.0 | h ±1.05 (pilasters 0.25 w at edges), front plane d≈5.3 (photo profile of NW/SE bays) | BRICK + CONCRETE | photo p3g_upper, p4_gallery | estimated | missing |
| 55 | Slit window with semicircular arched hood | all | sill 22.5-22.65; slit 22.65-24.4; hood 24.2-24.6 | slit 0.25-0.3 w at h 0 (photo h +0.1); hood R 0.42; sill block 0.6 w | GLASS + CONCRETE | drawing e_gal_left, photo | measured | missing |
| 56 | Pendant console under central balcony (long drop with ring) | all | 24.6-27.1 | h 0, 0.25 w, ring at 26.5 (D 0.3), fan-shaped bracket head 26.8-27.2 widening to 1.8 | CONCRETE | drawing e_gal_left, photo p3g_upper, p4_gallery | measured | missing |
| 57 | Central balcony (one per face) on corbel | all | slab 27.2-27.47 (corbel 26.9-27.2) | plan: rounded rectangle, h ±1.05..±1.1, from bay face to d≈6.1, corner radius ~0.45 | CONCRETE | plan_I_grid, photo p3g_upper, p4_gallery | measured | missing |
| 58 | Central balcony iron railing (art-deco scrolls) | all | 27.47-28.45 | follows item 57 outline; top rail + bottom rail, panels of C-scrolls / geometric bars, posts ~0.45 | IRON | drawing e_gal_left, photos | measured | missing |
| 59 | Gallery side recesses with open external stair flights | all (2 per face) | 22.6-27.47 | between central bay and corner turret: h ±(1.1..3.0), recess back to the shaft wall (~d 4.3); stair flights 1.0 w rising from base roof 22.6 to terrace 27.47 (plan I arrows); photo: dark voids with stepped soffits 24.6-27.3, stone sill at 24.4-24.6 | void + CONCRETE | plan_I_grid, photo p3g_upper, p4_gallery | measured | wrong (v1 3 glazed windows per face) |
| 60 | Corner turrets: fluted cylinders at the 4 diagonal corners of the gallery | 4 corners | 23.6-27.2 | centre (±3.65, ±3.65) i.e. 5.2 m from axis on the diagonal; R 0.58; ~12 flutes; plan: dark ring R 0.55 with hollow R 0.3 | CONCRETE | plan_I_grid, photo p3g_upper, p4_gallery | measured | missing |
| 61 | Turret conical skirt (funnel foot) | 4 corners | 22.3-23.6 | flares from R 0.58 at 23.6 to R ~1.0 at 22.3 (plan thin circle R 0.85) | CONCRETE | photo p3g_upper, p4_gallery, plan_I_grid | estimated | missing |
| 62 | Turret cushion collar (fluted torus) | 4 corners | 26.6-27.2 | R 0.68, fluted; turret continues up as shaft corner pier | CONCRETE | photo p4_gallery, drawing e_gal_left (27.4-26.8 rounded caps) | estimated | missing |
| 63 | Battered (sloping) gallery walls / corner masses flanking turrets | all | 22.6-27.3 | outer face slopes from d≈5.3 at 24.0 to d≈4.75 at 26.1 (photo profile), drawing batter -4.9@23.5 to -4.55@27.3; flat buttresses 0.6-0.9 w either side of each turret | CONCRETE (darker, weathered) | photo p3g_upper, p4_gallery, drawing, mesh slices 23-26.8 | measured | crude (v1 vertical octagon 5.8) |
| 64 | Terrace (level I) floor slab edge | all | top 27.47 (drawing) | slab edge visible only at balconies; v1 slab 26.5-27.05 sits ~0.4 low vs drawing floor 27.47 (check mesh before moving) | CONCRETE | section_base, drawing | measured | wrong z (massing: verify) |
| 65 | Terrace railing between balconies | all | 27.47-28.45 | along terrace edge behind turrets; iron, same pattern as 58 | IRON | drawing e_gal_left | estimated | crude (v1 generic balusters at 26.5+0.55) |
| 66 | Verdigris copper downpipes | SW (seen), likely all | 19.5-23.5 | at h ≈ -5.0, +3.0, +5.25; D 0.12 | IRON (or green) | photo p3g_upper | estimated | missing |
| 67 | Floodlights clamped on balcony railings | SW, NW | ~28.3 | 2 per balcony at the ends | IRON | photo p4_gallery | estimated | missing (optional) |
| 68 | SE face (-Y): HdV wing abutting at the S corner | SE | 0-22 | elevation right side: attached block from h 6.9 outward with continued rosette band (9.1-10.3), windows, light-court ("VIDE") 10.3-17, gallery link 18-22.5; plan: "bâtiment des finances" at d≥8 with a bridge from the terrace at X -2.0..-2.6 | (not modelled) | drawing elev_0_28, plan_I_grid, photo p3_base right edge | measured | n/a - keep face composition, hide below 22 |
| 69 | NE face (+X): plan shows walls/corridor attached to the terrace edge | NE | ? | plan_I double lines at Y≈+2.3..+3.0 and dashed Y≈+1..+2 running outward from d 5.5 | (unknown) | plan_I_grid | guessed | n/a |

## Per-face summary

- **SW (-X, main)**: items 1-67 as tabulated; built central bay 17-22 = triple window (36-37), not chequer/balustrade.
  Giants' column at the W (left) corner.
- **NW (+Y)**: photo 4 (left face) confirms the gallery stage (52-63), central balcony with straight front and
  rounded ends, side-bay slit (46) and upper window (45). Below 13 m not visible: assume same as SW from drawing.
  Giants' column at its right (W) corner.
- **NE (+X)**: no photo of the base; plan I symmetric for the gallery stage. Assume SW composition (portal etc. as in
  drawing). Possible attachment (69).
- **SE (-Y)**: abutting HdV wing; model the same composition (gallery stage is fully visible above 22.6, photo 4 right
  side and photo 3 profile at h +4.4..+6.5). Below 22 m it is mostly hidden.
- Gallery stage and terrace (22.6-28.5) are 4-fold symmetric (plan I).

## Relief depths (estimates where not measured)

Brick field = 0. Stone frames/pilasters +0.1 to +0.3; corner piers +0.55 (to d 6.75); portal recessed -0.25 from
pilaster face; window glass -0.25; carved panels +0.05; roundels +0.08; balconies project ~0.8-1.0 from the gallery
bay face.

## Crops used (scratchpad)

All under `/private/tmp/claude-501/-Users-avc-Library-Mobile-Documents-com-apple-CloudDocs-avc-Projekcts-3d-beffroi/a4fce970-1442-4ea6-b479-d0e880bbc2df/scratchpad/v2/base/`:
- Drawing: `sheet.jpg` (overview), `elev_0_28.jpg`, `elev_0_10.jpg`, `elev_9_19.jpg`, `elev_18_28.jpg`
  (plan_grid.py), `e_portal.jpg`, `e_side_left_lo.jpg`, `e_pier_left.jpg`, `e_gal_left.jpg` (crop.py, finer grid),
  `plan_I.jpg`, `plan_I_grid.jpg` (pcrop.py, plan centre px 4913,7013), `plan_II.jpg`, `compass.jpg`,
  `section_base.jpg`.
- Photos: `p3_base.jpg`, `p3_upper.jpg`, `p3_mid.jpg`, `p3_low.jpg`, `p3_center_17_22.jpg`, `p3_leftcorner.jpg`,
  `p3g_upper.jpg`, `p3g_mid.jpg` (gridded, calibration above), `p4_base.jpg`, `p4_gallery.jpg`, `ph0-3.jpg`.
- Mesh: `mesh_slices.png` (z relative to ground, red square = ±6.75).
- Tools: `crop.py` (elevation crop with grid), `pcrop.py` (plan crop with grid).

## Open questions

- The "façade principale" caption on the sheet is written along the left edge of the level II-IV plan, while the
  compass places plan-left at NW. The frame (main = SW) is kept as given; the elevation and photo 3 agree with it
  (giants on the left corner, HdV wing on the right).
- Ground-floor portal and side doorways (0-9 m) are hidden by trees in every photo: drawing only.
- Terrace slab top: drawing says 27.47, v1 has 27.05; check `analysis/compare.py` before changing.
