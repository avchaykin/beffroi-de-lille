# Beffroi de l'Hôtel de Ville de Lille — 3D model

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
Preview page: `web/index.html` (three.js viewer + zoomable blueprint), published as a private
claude.ai artifact: https://claude.ai/artifact/PxRq78zB7Fqj6WiSKV5ee6
(`web/beffroi_model.js` / `web/beffroi_v2_model.js` are the GLBs as base64, because artifacts don't serve .glb files;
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
| Wikimedia Commons photos (`data/photos/`) | facade composition of the built tower (differs from 1928 drawing at the spire) |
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
