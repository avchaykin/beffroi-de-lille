# Beffroi de Lille — parametric 3D model and 3D-print kits

![v1, v2 and the low-colour-change print kit](renders/readme_hero.png)

*Left to right: v1 (massing + main details), v2 (every detail from the 1928 drawing and photos), the printable kit.*

A parametric [build123d](https://github.com/gumyr/build123d) model of the 104 m belfry of Lille's Hôtel de Ville
(Émile Dubuisson, 1924–1932), fitted to the 2020 MEL photogrammetric mesh and LiDAR (90 % of the profile within
0.27 m) and detailed from the 1928 archive drawing. It comes with an engineering blueprint, a web viewer, and
print-ready kits for a Bambu Lab P2S in PLA (1:213, 70 × 70 mm base, 486 mm tall).

| | | |
|---|---|---|
| ![v2 base](renders/beffroi_v2_base.png) | ![v2 crown](renders/beffroi_v2_crown.png) | ![blueprint](PDF/beffroi_blueprint.png) |
| v2 base: portal, great window, giants Lydéric and Phinaert | v2 crown, spire and lantern | Blueprint, 1:200 on A1 (`PDF/beffroi_blueprint.pdf`) |
| ![three-colour print pieces](renders/print_3color.png) | ![kit plates](renders/kit_plates.png) | ![kit base with inserts](renders/kit_base.png) |
| Three-piece, three-colour print (`print/beffroi_print_3color.3mf`) | Low-colour-change kit: grey, black and brick plates | Kit base with brick and glass snap-in inserts |

## What's here

| Path | Contents |
|---|---|
| `src/` | the model: `beffroi.py` (v1), `beffroi_v2.py` + `v2_*.py` zones (v2), `beffroi_print.py` and `beffroi_kit.py` (print kits), `beffroi_drawing.py` (blueprint) |
| `STEP/`, `STL/`, `GLB/` | exports of v1 and v2 (the v2 STEP is 190 MB and not in git; regenerate it) |
| `print/` | print files: three STL pieces, the three-colour 3MF, the low-colour-change kit 3MF |
| `PDF/` | blueprint |
| `web/index.html` | three.js viewer with v1/v2 switch and zoomable blueprint; open it via any static server (`python3 -m http.server -d web`) |
| `research/` | sources, archive references, per-zone surveys of the drawing and photos |
| `analysis/`, `tools/` | fit checks against the survey mesh, plan measurement, 3MF writers, print checks |
| `data/` | the 1928 plan scan, IGN/OSM footprints, LiDAR profile; `data/scripts/` re-fetches the survey mesh and LiDAR |

Build with the [`cad`](https://pypi.org/project/cad/) CLI (text-to-cad, build123d): `cad run src/beffroi_v2.py`,
then `cad model export <id> GLB/beffroi_v2.glb`; print files with `cad run tools/make_kit_3mf.py`.

### Data and licences
The 1928 drawing (Dubuisson, *Beffroi. Plans de coupe et des niveaux*, Archives municipales de Lille 1M/1/178/034) is
published under the Etalab open licence; IGN BD TOPO under Etalab; OpenStreetMap data © OpenStreetMap contributors, ODbL.
The MEL 2020 photogrammetric mesh, the LiDAR point-cloud crop, the Wikimedia Commons photos and the archive viewer pages
were used for the work but are not redistributed here: `research/sources.md` links every one, and `data/scripts/`
downloads the survey data again.

## Model versions
Two versions:
- **v1** — `src/beffroi.py` (git tag `v1`): massing fitted to the survey plus the main details.
- **v2 (detailed)** — `src/beffroi_v2.py` assembles zone modules `src/v2_base.py`, `v2_shaft.py`,
  `v2_crown.py`, `v2_spire.py`, `v2_giants.py` (shared frame/levels/palette/helpers in `v2_common.py`).
  Every detail visible on the 1928 drawing and the photos, surveyed per zone in `research/v2/<zone>.md`.
  Each zone previews alone: `cad run src/v2_crown.py`. Exports `STEP/beffroi_v2.step` (190 MB, not in git;
  regenerate with `cad model export <id> STEP/beffroi_v2.step`), `GLB/beffroi_v2.glb`, `STL/beffroi_v2.stl`;
  renders `renders/beffroi_v2_*.png`. Options: `v2_base.SHOW_ADJOINING` (NE neighbour as a context block),
  `v2_base.DESIGN_1928` (1928 chequer band and loggia instead of the built state).
  v2 fit to the survey mesh, 23–101 m: median −0.01 m, mean |Δ| 0.10 m, 90 % < 0.27 m
  (shaft 0.06, crown 0.11, spire 0.15; base 0–27 m 0.29, where the mesh merges neighbouring buildings).

The sections below describe v1 unless noted.

Parametric build123d model (`src/beffroi.py`, run with `cad run src/beffroi.py`).
Exports: `STEP/beffroi.step`, `GLB/beffroi.glb`, `STL/beffroi.stl`; renders in `renders/`.
Blueprint (front, side, top; 1:200 on A1, black ink): `PDF/beffroi_blueprint.pdf` (+ `.png`),
built by `cad run src/beffroi_drawing.py`.
Preview page: `web/index.html` (three.js viewer + zoomable blueprint;
`web/beffroi_model.js` / `web/beffroi_v2_model.js` are the GLBs as base64, so the page needs no .glb serving;
the v2 web GLB is slimmed with `tools/slim_glb.py`, which drops normals and welds vertices). The page switches v1/v2.

## Frame
- Units mm, Z up, Z=0 = ground at tower foot (IGN69 23.73 m). Top of lightning rod 103.4 m (LiDAR).
- Origin = tower axis, Lambert-93 X 704944.36 / Y 7059295.28 (50.630618 N, 3.069764 E).
- +X faces bearing 47.5° (NE), +Y faces 317.5° (NW). Corners point N/E/S/W; giants on the W corner.

## Sources and how they were used
| Source | Used for |
|---|---|
| MEL 2020 photogrammetric 3D mesh (`data/mel/`) | stage heights & widths; final fit checked with `analysis/compare.py` |
| MEL 2020 LiDAR (`data/lidar/`) | total height (103.4 m), ground level, orientation |
| Dubuisson 1928, *Beffroi. Plans de coupe et des niveaux*, Archives municipales de Lille 1M/1/178/034 (Etalab licence) | floor levels (above ground: I 27.47, II 36.47, III 45.47, IV 54.47, VI 63.47, VII 68.27, VIII 72.47, IX 76.62, XI 86.92, XIII 93.32, XIV 95.92), plan composition (crown 10.35 m with round corner turrets around 5.40 m core, spire octagon 5.40 m), base elevation |
| Full-resolution scan of the same sheet (`data/plans/`, 1:100, ~77 px/m), measured with `analysis/plan_grid.py` | base facade (portal, rosette band 9.0-10.2 m, great window 10.2-13.4 m, octagon plaque, chequer band 17.2-18.2 m, balcony 19.8-21 m), shaft bays and windows, clock (centre 33.2 m, R 2.05 m), pier collars, crown pilasters/windows, giants on fluted columns at the W corner; main facade faces SW (-X) |
| Wikimedia Commons photos (linked in `research/sources.md`) | facade composition of the built tower (differs from 1928 drawing at the spire) |
| `research/sources.md` | full bibliography, archive cotes, conflicting figures |

## Accuracy
Horizontal half-width of model vs measured mesh, every 1 m from 23 to 100 m:
median +0.02 m, mean |Δ| 0.09 m, 90 % within 0.18 m, max < 0.25 m.
Vertical stage breaks agree with the mesh within ~0.3 m.

Not measured (modelled from photos/drawing, estimated ±0.2–0.5 m): window sizes and positions,
facade reliefs, clock dial (Ø ≈ 3.5 m), crown loggia fins, spire ribs, iron beacon cage.
The base (0–23 m) is partly hidden by the Hôtel de Ville wings in the mesh; its facades follow
the 1928 elevation. The giants Lydéric and Phinaert are simple placeholders. The attached
Hôtel de Ville is not modelled.

## Wanted to improve detail
- Archive façade sheets at 1:20 (1M/1/178, arks 95jrslx6gnbh, w8rjzvxnlqm4, vwbs3x09n46c,
  zrk9dc5stn41, wfms6x8091p4, plxkhd3r7vn1) and lantern/cage sheet n8t6z5sdk7pj.
- Photos: each base facade straight-on; corner pier clusters close-up; crown loggia and turrets;
  spire ribs and the 89 m balcony; the giants.

## 3D print kit (Bambu Lab P2S, PLA)
`src/beffroi_print.py` turns v2 into three printable pieces; files in `print/` (STL and 3MF, millimetres,
each piece standing on its cut face at z = 0).

| Piece | Model heights | Print size (mm) | Joint at top |
|---|---|---|---|
| `beffroi_print_1_base` | 0 – 27.57 m | 72 × 70 × 137.5 (incl. 8 mm tenon) | tenon 14 × 14 × 8 |
| `beffroi_print_2_shaft` | 27.57 – 63.20 m | 56 × 56 × 175.4 (incl. tenon) | tenon 12 × 12 × 8 |
| `beffroi_print_3_top` | 63.20 – 103.4 m | 47 × 47 × 188.9 | — |

- Scale 1:212.9: the base footprint (outer cornices, 14.9 m) is 70 × 70 mm; assembled height 486 mm.
  The giants stick out 2 mm at the W corner.
- Joints sit on lines the building already has, so they read as existing edges: the top of the
  level-I foot balconies where the shaft leaves the terrace (an inside corner), and the band between
  the fluted shaft frieze and the crown corbel.
- Each lower piece has a keyed square tenon (one chamfered corner: one orientation only); the piece above
  has a socket with 0.15 mm clearance per side (checked: the tenon grown by 0.12 mm still fits, by 0.18 mm
  it does not), a 0.5 mm flare at the mouth against elephant's foot, and a 45° pyramid roof so it prints
  without support. The fit is a snug slip fit; add a drop of PLA glue / CA for a permanent model.
- Printability: straight ironwork is thickened to 0.8 mm (railings print as solid fences); the beacon
  cage, crown ornament and mast are a solid lantern, onion and a 1.6 → 1.0 mm cone; antennas, guy wires,
  downpipes and the loggia netting are left out; the open clock dials get a solid backing disc; one
  0.16 mm-detached giants fragment is dropped. A connectivity check finds every piece one connected body.
- `tools/print_check.py print/*.stl` slices every 0.2 mm and lists islands that start in mid-air.

Suggested slicer settings (Bambu Studio, P2S, 0.4 mm nozzle, PLA): 0.12 mm layers (detail; 0.16 mm is
fine), 3 walls, 15 % gyroid infill, supports **on, tree (auto), threshold 30°**, "on build plate only" off
(the clock rings, spire-base fins and the giants have a few small mid-air starts), brim 5 mm for the
shaft and top pieces (tall and slim). Print each piece standing as exported; the three fit on one plate.

### Three-colour kit in one file
`print/beffroi_print_3color.3mf` (made by `cad run tools/make_color_3mf.py`) holds all three pieces on one
P2S plate, each piece split into three filament parts:

| Slot | Colour | Gets |
|---|---|---|
| 1 | brick (red-brown) | brick panels of base, shaft and spire, spire equipment |
| 2 | grey | concrete frame, stone, window joinery, clock dials, glass blocks, giants, tenons |
| 3 | black | ironwork and railings, window glass (thickened to 0.8 mm into the wall), the dark glazed brick of crown and spire, lantern and mast |

Parts are listed black, grey, brick: keep **Clip multi-part objects** on (default), so where parts overlap
the earlier one wins and frames, ironwork and glass stay visible on the brick. Open it in Bambu Studio,
set filament 1/2/3 to your brick red, grey and black PLA (AMS), and slice; the settings above apply
(prime tower on; colour changes happen on most layers, so expect a sizeable purge).
Pieces stand in three corners (base front-left, shaft back-right, crown + spire front-right; back-left is free for
the prime tower): in a row 12 mm apart their tree supports collided. Bambu Studio 2.09 CLI (P2S 0.4, 0.12 mm, tree
supports, 3x3 flush matrix) slices it completely: 1573 layers, about 4 d 7 h and 1144 g of PLA including purge
(brick 496 g, grey 479 g, black 168 g). The low-colour-change kit below needs about 43 h and 418 g.

### Low-colour-change kit (one colour per plate)
`print/beffroi_kit.3mf` (made by `cad run tools/make_kit_3mf.py`, geometry in `src/beffroi_kit.py`): every part is a
single colour, so no plate needs a filament change and there is no purge tower.

| Plate | Filament | Parts |
|---|---|---|
| 1 grey structure | 2 grey | G1 base 0–27.57 m · G2 shaft + crown corbel + glazed-band frame 27.57–67.40 m · G4 crown + spire 67.40–96.10 m |
| 2 black | 3 black | crown inlay (glazed band 64.5–67.4 m with its windows) · lantern + mast · window-glass inserts per facade |
| 3 brick | 1 brick | brick-panel inserts per facade (base, shaft, spire) |

- **Grey structure**: railings and every other black detail too small to be its own part are grey. Inserts sit in
  pockets cut into the structure (brick 1.2 mm deep, glass 0.8 mm), flush with the original surface.
- **Crown inlay**: the stone crown is split at 67.40 m (the underside of the lintel band). The black glazed band is a ring
  that drops over G2's grey centre post into the stone frame (0.15 mm clearance round the chamfer piers, 0.3 mm round the
  post); then G4 goes on — the 12 mm tenon on top of the post keys it.
- **Lantern + mast**: black, on a 3 mm peg on top of G4 (socket with 0.15 mm clearance and a cone roof).
- **Inserts** (96 brick, 48 glass): found automatically on every outward brick face / glass pane = the part not covered by
  anything in front; slivers under 1.6 mm, pieces under 5–6 mm² and pockets without solid material behind stay grey (so
  the shaft's 1.4 × 2.9 mm windows stay grey). Window bars and frames thinner than 0.45 mm (unprintable) in front of an
  insert are removed. Press fit, 0.08 mm clearance per side; a dot of glue makes it permanent.
- Fit check (exact geometry): no insert touches the grey structure or another insert, every insert lies inside its
  pocket, and the inlay and the lantern do not touch G2 / G4.
- **Inserts print face down** (the visible face gets the plate finish) and are **laid out per facade as they sit on the
  building, mirrored** (you see their backs) — each object is named e.g. `brick shaft SW`, so the plate is its own map.
- Checked by slicing all three plates in Bambu Studio 2.09 (CLI, P2S 0.4, 0.12 mm, tree supports, 3 walls): no empty layers,
  no G-code conflicts. Estimates: grey 40 h 18 min / 389 g, black 1 h 32 min / 13 g, brick 1 h 16 min / 16 g
  (0.16–0.20 mm layers cut the grey plate a lot). In that CLI, plates whose objects use only filament 2 or 3 export only
  their first layer (a filament-grouping quirk of the command line); with filament 1 they slice completely, and the GUI
  slices per plate normally — check the layer count in the preview.
- Open the file with the **P2S selected**: objects are placed on Bambu's plate grid for a 256 mm bed.

### Hollow light-up print (v1, 39 cm)
`src/beffroi_lamp.py` turns the simple version (v1) into a lamp: a hollow grey tower lit from inside, brick panels glued
on, and translucent window plugs that run through the wall into the hollow core. `print/beffroi_lamp.3mf`
(`cad run tools/make_lamp_3mf.py`) holds it as one plate per colour; the printable parts are also separate models
(`beffroi_lamp_lower`, `_upper`, `_base`, `_panels`, `_windows`, `_cover`), each laid out on a 250 × 250 mm plate.
Every plate fits a 25 × 25 cm bed (8 mm margin); in the 3MF that square sits centred on the P2S's 256 mm bed.

| | | |
|---|---|---|
| ![lamp](renders/lamp_assembled.png) | ![section](renders/lamp_section.png) | ![plates](renders/lamp_plates.png) |
| assembled (window plugs pale, cover blue) | cut through the axis | plates: grey + base, brick, windows, cover |

| Part | Filament | What |
|---|---|---|
| lower 0–61.9 m | 2 grey | 239.5 mm tall incl. a 6 mm square ring on top; open at the bottom, cable notch under the E corner |
| upper 61.9–96.6 m | 2 grey | 130.9 mm, socket takes the ring (0.15 mm clearance; any of the 4 orientations is right); LED socket on top |
| brick panels | 1 brick | 84 flat 1.0 mm panels, face down, grouped and named per facade (`base NE`, `shaft SW`, `spire N` …) |
| windows | 3 translucent / natural | 216 plugs standing on their inner end, grouped per facade |
| base plate | 2 grey | 76 × 76 × 5 mm rounded square (r 8 mm) with a 2 mm ring that locates the tower's open bottom; a 6 × 3 mm cable groove continues the E-corner notch to the plate corner |
| lighthouse cover 96.6–103.4 m | 4 clear | 27.5 mm: beacon cage, cap and mast in one hollow piece, standing on its spigot |

- Scale 1:265 (390 mm to the mast top, base 55 mm with the giants). The split at 61.9 m is the top of the corbel flare.
- **Hollow**: 2.0 mm walls behind the panels. Every narrowing inside is a 45° taper, so the inside prints without
  support; the cavity runs up to the spire, and a 4 mm bore lights the lantern-room windows at 93–95 m. The bottom is
  open (about 41 × 41 mm): put an LED light, a tea light or a USB LED strip in from below.
- **Lighthouse**: the grey spire ends at 96.6 m in a socket for a standard 5 mm LED: its 5.8 mm rim sits 3 mm down on a
  ledge, the body goes through a 5.2 mm hole into the lantern room, and the wires run straight down the axis (bore,
  spire, crown, shaft) and out at the bottom; thread them before fitting the LED. The clear cover's spigot (7.4 mm into
  a 7.6 mm seat) presses on the LED rim; its inside is 5.4 mm wide and 10 mm tall for the LED dome. A drop of glue
  holds the cover; leave it unglued to change the LED.
- **Brick panels** bring the shrunk grey brick body back to the model surface; 0.1 mm gap per side to the grey
  frames. Bits narrower than ~1 mm or under 4 mm² stay grey. Spire panels are the bulging facets unfolded flat (kinks of
  2–6°): they bend onto the facet when glued (PLA bends that much easily; CA or PLA glue).
- **Windows**: each plug runs from the window face 0.5 mm into the cavity; 0.08 mm clearance per side, a drop of glue
  (clear CA, or UV resin) holds it. Plugs narrower than 1.2 mm are widened to 1.2 mm (spire slits); the
  great window's mullions are on its plug. The 8 crown corner windows that v1 buries in the glazed brick are left out;
  the chequered tiles and clock dials are grey.
- Simplified from v1: no door balconies under the clocks, no 0.2 m slits in the base at 16–17 m, and on the shaft each
  bay's small window and the window above it are one long window in one frame (36 pairs).
- Printable fixes to v1: railings are solid 0.8 mm fences, the cover's cage has 0.9 mm rods, the mast is 1.6 → 1.0 mm;
  thin reliefs that v1 leaves floating a few cm off the wall (frames of one shaft stage over the next, crown frames,
  chevrons, medallions) get a backing block; the 27.05–27.1 m gap between terrace and shaft is closed; the giants' heads
  sit 0.1 m lower so they join the figures.
- Checks (exact geometry, `cad run` of the model): each grey piece is one solid; no panel or window touches the grey
  body or another part; every window plug reaches the cavity; the cover touches no grey piece, a dummy 5 mm LED fits
  socket and cover, and the axis is clear from the LED to the bottom. Bambu Studio 2.09 CLI (P2S 0.4, 0.12 mm, tree supports)
  slices every plate: grey (with the base plate) 1995 layers, 22 h 52 min, 204 g; panels 1 h 27 min, 17 g; windows 2 h 42 min, 26 g;
  cover 12 min, 0.8 g.
- Grey PLA lets a little light through 2 mm walls; paint the inside black (or line it with foil) for crisp windows.

#### Web viewer
`web/lamp/` is a small three.js page with every printed piece of the lamp: a slider takes it from exploded to
assembled in assembly order (window plugs, brick panels, upper piece, base plate, lighthouse cover), and a switch lights
the windows. `cad run tools/make_lamp_web.py` re-exports `web/lamp/lamp.glb` from the model;
`python3 -m http.server -d web/lamp` serves it at http://localhost:8000.
