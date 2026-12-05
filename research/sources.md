# Beffroi de l'Hôtel de Ville de Lille: sources and measurements for a 3D model

Compiled 2026-12-05. Each figure has a source. Confidence labels:
- **[C]** confirmed by an official or primary source
- **[S]** stated by secondary sources (blogs, tourism sites)
- **[E]** my own estimate from photos, drawing thumbnails or OpenStreetMap geometry. Treat as approximate.

---

## 0. Key identifiers

| Item | Value | Source |
|---|---|---|
| Mérimée | PA59000078 (Hôtel de ville, classé MH 3 May 2002, whole belfry included) | https://www.pop.culture.gouv.fr/notice/merimee/PA59000078 |
| UNESCO | 943-042 (extension "Beffrois de Belgique et de France", inscribed 2005) | https://whc.unesco.org/en/list/943 |
| Wikidata | Q1996107 | https://www.wikidata.org/wiki/Q1996107 |
| OSM | way 40848253 (tower), plus building:part ways 249690333–249690407 | https://www.openstreetmap.org/way/40848253 |
| Architect | Émile Dubuisson (1873–1947). Jean Pattou completed the later closing wing (1992). | Mérimée; VPAH leaflet |
| Sculptor of giants | Carlo Sarrabezolles. Shaped by hand in fresh concrete ("taille directe dans le béton en prise"). | FR Wikipedia; VPAH leaflet |
| General contractor (gros œuvre) | **Société anonyme des Anciens Établissements Ed. Züblin et Cie**, Strasbourg (Paris office at 10 rue de Florence) [C] | Archives municipales de Lille, 1M/1/84 (lot n°1) https://archives.lille.fr/ark:/74900/549smhqf31rp ; lot 4 beacon specification PDF https://archives.lille.fr/media/4dd2a42c-6944-49a8-9619-bd488f6ed07b.pdf |

## 1. Heights

### 1a. Published figures

| Element | Value | Source and notes |
|---|---|---|
| Total height | **104 m** [C] | UNESCO nomination fiche n°42 (https://whc.unesco.org/uploads/nominations/943bis.pdf, PDF p.339); VPAH leaflet; Wikidata P2048; lille tourism |
| Total height, variants | 105 m (UNESCO nomination introduction, p.~10); 110 m (1997 exhibition catalogue quoted at histoiresdunord3.blogspot.com); 101 m "without lantern", 104 m with it (guidevoyageur.fr) | Conflicts. 104 m is the canonical figure. 101 m to the top of the concrete with the beacon cage above is consistent with OSM (below). |
| SkyscraperPage | roof 341 ft (104 m), antenna 348 ft (~106 m). Both unconfirmed. | https://skyscraperpage.com/b2024 |
| Beacon height | "placé à une hauteur d'environ 100 mètres" [C] (1931 lot 4 specification) | archives.lille.fr PDF above |
| Glazed observation room (top of the lift) | **69 m** [S] | lebonbon.fr https://www.lebonbon.fr/lille/les-tops-insolite/secrets-caches-beffroi-lille/ ; pariszigzag.fr https://www.pariszigzag.fr/lille-actu/beffroi-lille-anecdotes/ |
| Outdoor belvedere (terrace) | **73 m** [S], reached by a few steps above the 69 m room | same |
| Interior floors | **14 étages** [C] | UNESCO nomination p.339: "L'intérieur se compose de quatorze étages". The lower levels match the town-hall floors (rooms, old mayor's office). The upper levels hold only the stair and lift. |
| Level numbering on drawings | Level numbers on the 1928 section sheet run from I to about XIV. Separate façade sheets cover "niveau 1–3, 3–6, 6–9, 8–11, 10 au sommet". | Archives 1M/1/178/034-035, 186-231 |
| Steps | **~400** (most sources); **415** (pariszigzag); **109** "premières marches" to the lift and ticket desk on the 4th floor (plusaunord, lilletourism); "about 100" (zoomsurlille) | Conflicting. Visitor route: about 100–109 steps, then a lift up 6 floors, then a few more steps. |
| Lift | Central lift, first installed as the **construction hoist** and extended as the tower rose, then kept for visitors. Capacity about 18 people per group [S]. | VPAH leaflet; UNESCO p.339; zoomsurlille |
| Construction speed | 4.10 m per month [C] | VPAH leaflet |
| Planned height | Some sources say about 130 m was planned at first [S, unverified] | search snippets only |

### 1b. Stage heights: OSM community "Simple 3D" model (already exists)
OpenStreetMap has hand-modelled building:parts for the tower. The heights are contributor estimates, not survey data, but they give a usable first block-out. Raw data is saved at `research/osm_belfry_parts.json`.

| OSM way | min → max height (m) | Footprint (oriented, m) | Material tag | Interpretation |
|---|---|---|---|---|
| 249690391 | 0 → 20 | irregular, ~16.9 × 11–17 (12-gon) | brick | base block / attached ground mass |
| 249690350 | 20 → 70 | **8.74–8.81 square** | brick | shaft |
| 249690404 | 64.5 → 65 | ~8.5 square, chamfered corners ~1.1 | concrete | corbel / cornice slab |
| 249690407 | 65 → 78 | ~8.7 square, chamfered corners ~1.5 | concrete | crown / gallery stage |
| 249690387 | 78 → 85 | 5.4 × 5.8, pyramidal roof | concrete | spire base |
| 249690393 | 80 → 89 | octagon, side ~2.0 (≈4.9 m across) | brick | octagonal spire bulb |
| 249690397 | 89 → 90 | octagon, side ~1.4 (≈3.4 m across) | concrete | balcony slab |
| 249690399 | 90 → 101 | octagon, side ~1.3 (≈3.2 m across) | brick | upper lantern |
| 249690333 | 101 → 104 | 16-gon, ~1.2 m diameter | glass | beacon |
| 249690334-341 | 0 → 23 | 0.7 m circles | concrete | free-standing columns nearby (probably the Porte de Paris square, not the tower) |

OSM's 8.8 m shaft and the crown are too small compared with photos (see 2). The crown visibly corbels out beyond the shaft.

### 1c. Photo-based stage estimates [E]
Measured on the near-frontal Commons photo *Beffroi Hôtel Ville Lille 3.jpg* (960 px wide thumbnail). The figures below assume 104 m from the ground to the tip of the flagpole/mast. If 104 m is instead taken to the top of the beacon cage, multiply the heights by about 1.05. Expect about ±3 m error. The 73 m published belvedere height falls inside these ranges, which supports them.

| Feature | Approx. height above ground |
|---|---|
| Top of base block corner pinnacles | 25–27 m |
| Small balcony at the foot of the free shaft (above the base block) | 30–32 m |
| Centre of clock dial | 36–38 m |
| Start of the corbelled crown (top of the plain shaft) | 62–65 m |
| Glazed room windows (dark-brick band) | 66–70 m (published 69 m) |
| Terrace / top of crown bartizans and parapet | 73–80 m (published 73 m terrace floor) |
| Balcony of the octagonal spire | 88–90 m |
| Base of the wrought-iron beacon cage | 93–95 m |
| Top of the cage | 99–101 m |
| Flagpole / lightning-rod tip | ~104 m |

## 2. Plan and section

- **Plan type** [C]: "la tour s'élève sur un **plan carré**. Son aspect élancé est renforcé par une série de nervures verticales. La partie supérieure est entourée de **galeries en encorbellement** avec des ouvertures géométriques. Au-dessus, une **flèche** comporte une première partie **renflée** qui porte un **lanternon** puis un **phare** surmonté d'une structure et d'une pointe métallique." (UNESCO nomination fiche n°42, p.339). The nomination introduction lists the classic belfry elements: "la souche carrée, le haut chemin de ronde, une superstructure en flèche, l'horloge".
- **Plan sequence**, read from the 1928 sheet "Beffroi. Plans de coupe et des niveaux" (1M/1/178/034). It shows a section, an elevation, and plans of every level. [C, read from a low-resolution thumbnail]:
  1. Level I (base): square tower set in the base block, with massive corner piers and attached town-hall buildings on two sides ("bâtiment des finances" is labelled).
  2. Levels II–IV (shaft): square, with clustered rounded corner piers. A square central core holds the stair wrapped around the lift shaft.
  3. Level V: square with rounded corners (top of the shaft).
  4. Levels VI–VIII (crown): wider square with **rounded corner bartizans** and a ring of piers around the inner square core. These are the gallery levels.
  5. Level IX: square outer ring around an **octagonal** inner core.
  6. Upper levels (X–XIV, spire): **octagonal** with radial ribs, then a circular/octagonal lantern carrying the beacon cage.
  - The built top differs in detail from the 1928 drawing. Use photos for the spire.
- **Dimensions** [E]:
  - Shaft width, measured on the frontal photo, is about **9–10 m** including the corner piers. OSM gives 8.8 m. The shaft is almost prismatic: the corner piers step back in several stages up the height rather than tapering continuously.
  - The crown corbels out to about **10–11 m**, plus the bartizans.
  - The base block is about **15 m** wide on the main face.
  - **Not found anywhere online:** the exact width, wall thickness, or pier sizes. These are in the Züblin formwork and reinforcement drawings (see 7).
- **Structure** [C]: reinforced-concrete frame, with brick used only as infill ("la brique n'est qu'un remplissage"). About 9,000 t, carried on **270 reinforced-concrete piles** (UNESCO p.339; the VPAH leaflet says "fondation sur pieux"). Quantities [S]: 3,100 m³ reinforced concrete, 500 m³ brick masonry, 300 t reinforcing steel (plusaunord.com).
- **Dates** [C]: foundations 1930; structural work finished 1931; inaugurated 16 October 1932 (concert on 15 October). Built in two phases, 1929–1931 (VPAH).

## 3. Façade composition (from photos and drawings)

- **Base block** (0 to ~26 m): red brick with concrete frame members and pinnacle-topped corner piers. The main face has a tall central bay with stacked windows and a round motif / clock-like rose on the 1928 drawing. The giants **Lydéric and Phinaert** are carved as column-statues on the **west corner pier** ("Sur le pilier ouest de la base", UNESCO p.339). They are best seen from the west, looking east (see 6). A small balcony with a railing sits at the top of the base block where the free shaft starts.
- **Shaft** (~26–64 m), on each face:
  - Concrete corner pier clusters made of several rounded ribs, stepping back.
  - Two intermediate concrete pilasters that divide the face into **3 vertical bays**.
  - Red-brick panels between the pilasters.
  - In the two side bays, small superposed rectangular windows, one per floor.
  - In the central bay, a continuous **glass-block (pavés de verre) strip** lighting the stair.
  - Horizontal concrete bands at the floor levels.
  - The upper panels show a pattern of red bricks with darker headers.
- **Clock**: **four dials** [C]. Lot n°5 is "Installation d'une horloge à quatre cadrans" (Archives 1M/1/92). The dials sit on the shaft about 36–38 m up [E], with Roman-style bar markers on a brick background (no dial plate). The dial diameter is **not published online**. From the photo it is about 3.5–4 m [E].
- **Crown** (~64–80 m):
  - A concrete cornice band with vertical flutes (a frieze of short ribs).
  - A level of **dark blue-grey / violet glazed brick** panels with narrow windows (the glazed room).
  - Above it, galleries corbelled out on round **corner bartizans**. Each bartizan has arched openings at the top.
  - Window rows.
  - Concrete parapets with a **fish-scale (imbricated) pattern**, rows of disc ornaments, and tall concrete pier-pinnacles at the corners and mid-faces.
- **Spire** (~80–101 m):
  - An octagonal, slightly **swollen ("renflée")** brick-and-concrete stage with concrete ribs at the angles. The brick is red and brown with lighter accents.
  - A balustraded octagonal balcony.
  - An open octagonal lantern made of concrete piers.
  - On top, a **wrought-iron cage** (by Züblin) holding the glazed beacon cabin. The cabin glass is 8 mm thick and at least 1.6 m high, per the 1931 specification.
  - A flagpole/mast above. Modern radio antennas are fixed to the balcony.
- **Decoration** [C]: "plutôt sobre, … éléments moulés et ajourés: feuillages et fleurs de lys" (UNESCO).
- **Arches**: the "elongated parabolic arches" mentioned in the brief do not match the tower. The tower's arches are small round-headed openings in the crown bartizans. The town-hall façades have basket-handle (anse de panier) and mullioned openings (VPAH).

## 4. Materials and colours

- Exposed reinforced concrete is grey and left as cast. Some details were moulded to look like carved stone.
- Infill brick is local red-orange brick, laid in varied bonds. The town hall also uses glazed, salt-glazed ("grésée") and golden brick (VPAH).
- The building uses glazed dark ceramic tiles ("carreaux en grès cérame aux tonalités sombres mais brillantes", histoiresdunord3). The crown has dark blue/violet glazed brick panels (photos).
- Béthisy stone and glazed ceramic are used on the Hôtel de Ville (EN/FR Wikipedia).
- The top is a wrought-iron, painted cage and lantern, plus glass. The 1931 specification required three coats of paint and parkerised iron.
- **No copper roof is documented.** The spire is concrete and brick.
- Mérimée: "la brique traditionnelle sur une armature de béton", plus "carreaux émaillés".

## 5. Site, orientation and coordinates

- **Coordinates**:
  - Wikidata: 50.630494 N, 3.069819 E.
  - FR Wikipedia: 50°37′50″N 3°04′11″E.
  - OSM tower centroid (computed): **50.63062 N, 3.06976 E**. Use this one.
  - Commons category for the whole town hall: 50.630642, 3.070988.
  - Address: place Roger-Salengro / place Augustin-Laurent, rue du Réduit, rue Saint-Sauveur (Mérimée).
- **Orientation** [E, from OSM geometry]: the tower is **rotated about 48° from north**. The façade normals face roughly **NW (318°), NE (48°), SE (138°) and SW (228°)**, so the tower corners point to the cardinal directions. That fits the giants being on the "west pier": the west corner.
- **Relationship to the town hall** [C/E]:
  - Mérimée: "Le beffroi est situé à l'extrémité de la façade principale".
  - FR Wikipedia: "à l'angle du bâtiment".
  - The tower belongs to the "aile du beffroi" / **bâtiment des finances (recette municipale)**, which faces the **Porte de Paris**. Archive titles mention "Beffroi, contre bâtiment principal" and "Cour entre le bâtiment des finances et le beffroi".
  - The main town-hall mass lies to the **east/north-east** of the tower.
  - The 1928 section sheet includes a "Direction de la façade principale" north arrow, which needs reading at full resolution.

## 6. Drawings and photos

### 6a. Archives municipales de Lille, fonds 1M/1, series "Hôtel de Ville, plans" (1M/1/178/…). All are digitized and viewable online.
Scale notation: "0,05 m/m" = 1:20, "0,02 m/m" = 1:50, "0,01 m/m" = 1:100. The online viewer is a JavaScript app with no simple download, and the record pages only show a 480 px thumbnail. For full resolution, view in a browser or ask the archives for a reproduction.

| Drawing | Cote | Sheet / scale | Link |
|---|---|---|---|
| **Beffroi. Plans de coupe et des niveaux** (section, elevation, all level plans). **Best single sheet.** | 1M/1/178/034 | 80×110 cm | https://archives.lille.fr/ark:/74900/w8kplxrgb4t5 |
| same (second copy) | 1M/1/178/035 | 80×110 | https://archives.lille.fr/ark:/74900/n5flwct92b17 |
| Beffroi, vue de la façade, projet modifié 1 Aug 1928 (P34), full elevation | 1M/1/178/116 | 50×104, **1:100** | https://archives.lille.fr/ark:/74900/s0rwz3km42tp |
| Beffroi, partie supérieure, modif. 17 May 1928, façade + coupe | 1M/1/178/215 | 69×98, 1:50 | https://archives.lille.fr/ark:/74900/g1t2lw0nsp6k |
| Façade niveau 1–3, 12 Aug 1929 (E411) | 1M/1/178/197 | 1:20 | https://archives.lille.fr/ark:/74900/95jrslx6gnbh |
| Façade niveau 3–6, 22 Aug 1929 (E412) | 1M/1/178/199 | 1:20 | https://archives.lille.fr/ark:/74900/w8rjzvxnlqm4 |
| Façade niveau 6–9, 30 Aug 1929 (E413) | 1M/1/178/231 | 1:20 | https://archives.lille.fr/ark:/74900/vwbs3x09n46c |
| Façade niveau 8–11, 22 Sep 1929 (E414) | 1M/1/178/187 | 1:20 | https://archives.lille.fr/ark:/74900/zrk9dc5stn41 (copy: mzn02ltd471b) |
| Façade niveau 10 au sommet, 30 Sep 1929 (E415) | 1M/1/178/186 | 1:20 | https://archives.lille.fr/ark:/74900/wfms6x8091p4 |
| Façade principale, soubassement, 25 Jan 1929 (E423) | 1M/1/178/206 | 1:20 | https://archives.lille.fr/ark:/74900/plxkhd3r7vn1 |
| Contre bâtiment principal, soubassement, 19 Feb 1929 (E424) | 1M/1/178/205 | 1:20 | https://archives.lille.fr/ark:/74900/nphz21vbrktg |
| Rez-de-chaussée plan, 2 Dec 1928 (E402) | 1M/1/178/152 | 1:50 | https://archives.lille.fr/ark:/74900/p0tn8d6mlv5g |
| Entresol (E409) | – | 1:50 | https://archives.lille.fr/ark:/74900/16bmn7rjd0wc |
| 1er étage (E417) | – | – | https://archives.lille.fr/ark:/74900/dmqw9h32txcv |
| 2e étage (E417) | – | – | https://archives.lille.fr/ark:/74900/h1dpk0tgvb86 |
| 3e étage et niveau 1, 12 Jul 1929 (E410) | 1M/1/178/141 | 1:50 | https://archives.lille.fr/ark:/74900/zxl30fm7np12 |
| Lanterne et cage de fer, élévation + coupe | 1M/1/178/020 | 96×68 | https://archives.lille.fr/ark:/74900/n8t6z5sdk7pj |
| Corps, perspective, 22 May 1929 (E437) | 1M/1/178/208 | 1:20 | https://archives.lille.fr/ark:/74900/7pqtlnm5v6hw (also 4pl7nj12m3b8) |
| Balcon et corps (E438) | 1M/1/178/184 | 1:20 | https://archives.lille.fr/ark:/74900/n13bm0lhz2gf (also prj697qksmv1) |
| Balcon et corps with clock project (E436) | 1M/1/178/195 | 1:50 | https://archives.lille.fr/ark:/74900/80qps6l5mb9g (also fxv0l5ng2h14) |
| Partie flèche, perspective (E439) | 1M/1/178/183 | 1:20 | https://archives.lille.fr/ark:/74900/p1mhlxd05krc |
| Partie balcon / partie flèche, perspectives | 1M/1/178/050, 051 | – | https://archives.lille.fr/ark:/74900/b6p73l4f2mkq ; https://archives.lille.fr/ark:/74900/zn6t17wc8fhb |
| Beffroi, vue en perspective (E435) | 1M/1/178/168 | – | https://archives.lille.fr/ark:/74900/1hpvtfz0gk3m |
| Études, projet (3 sheets) | 1M/1/178/178-180 | – | https://archives.lille.fr/ark:/74900/927rzlp5msvd ; https://archives.lille.fr/ark:/74900/28kbq1hpc9lr ; https://archives.lille.fr/ark:/74900/15mh2bkgqvs7 |
| Coffrage cage d'escalier du beffroi (n°42724) | 1M/1/178/019 | – | https://archives.lille.fr/ark:/74900/7cmrgdxlht4v |
| Sondages (soil borings), 15 Mar 1923 | 1M/1/178/234 | – | https://archives.lille.fr/ark:/74900/ps0l8nt52qxk |
| Aile du beffroi floor plans (many) | – | – | see the series tree: https://archives.lille.fr/ark:/74900/15d4pvtf9zlk |

### 6b. Wikimedia Commons
- Category: https://commons.wikimedia.org/wiki/Category:Beffroi_de_Lille (about 70 files). Sub-categories: *Giants Lydéric and Phinaert of the Belfry of Lille*, *Views from the Belfry of Lille*. Parent: https://commons.wikimedia.org/wiki/Category:H%C3%B4tel_de_ville_de_Lille.
- Best full-height, near-frontal views at high resolution:
  - https://commons.wikimedia.org/wiki/File:Beffroi_H%C3%B4tel_Ville_Lille_3.jpg (3441×8426, 2018, CC BY-SA 4.0)
  - https://commons.wikimedia.org/wiki/File:Beffroi_H%C3%B4tel_Ville_Lille_4.jpg (3097×8810)
- Crown and spire close-ups:
  - https://commons.wikimedia.org/wiki/File:Lille_Rathaus_Belfried_4.jpg (1342×4230)
  - https://commons.wikimedia.org/wiki/File:Beffroi_de_Lille_(gros_plan)_en_octobre_2020.jpg (2376×4032, CC0, camera 50.630161, 3.069392, i.e. from the SSW)
- Other directions (camera position → viewing bearing):
  - From the east, looking west (285°): https://commons.wikimedia.org/wiki/File:Beffroi_de_l%27H%C3%B4tel_de_ville_de_Lille.jpg (3880×5184) ; https://commons.wikimedia.org/wiki/File:Le_Beffroi_de_l%27hotel_de_ville_29_mars_2013.JPG
  - From the NE, looking 235°: https://commons.wikimedia.org/wiki/File:Lille_Mairie_3.jpg
  - From the east, looking 268° (rear): https://commons.wikimedia.org/wiki/File:Lille_mairie_arriere.JPG
  - From the SW, looking 32–40°: https://commons.wikimedia.org/wiki/File:Lille,_Le_beffroi_et_l%27_H%C3%B4tel_de_Ville_(_PA59000078).jpg ; https://commons.wikimedia.org/wiki/File:H%C3%B4tel_de_Ville_et_beffroi_Lille_2.JPG ; https://commons.wikimedia.org/wiki/File:PanoramiquePorteParis.jpg (7020×2740)
  - From the W, looking 87° (base): https://commons.wikimedia.org/wiki/File:Lille_beffroi_hotel_de_ville.jpg (3000×4650)
  - Giants, looking 85°: https://commons.wikimedia.org/wiki/File:Lille_hotel_de_ville_geants.jpg ; https://commons.wikimedia.org/wiki/File:Lille._Lyd%C3%A9ric_et_Phinaert_g%C3%A9ants_du_beffroi.jpg
  - From the far east, looking 268°: https://commons.wikimedia.org/wiki/File:131._Lillle_%E2%80%94_Le_beffroi_%E2%80%93_La_Noble_Tour_%E2%80%93_L%27%C3%A9glise_Saint_Sauveur_-_EC.jpg
- The series *Beffroi Hôtel Ville Lille 1…19.jpg* (2018, 3456×5184) and *Lille Rathaus Belfried 1–4* cover details. Their direction is not geotagged.
- Historic aerial photos (IGN, 1933 and 1948, TIFF) in the town-hall category, useful for the footprint: File:IGNF_PVA_1-0_1933-10-31_CCF0H-2975_1933_CAF_H-297_0006.tif

### 6c. Existing 3D models
- **OpenStreetMap Simple-3D building parts** exist (see 1b). They are a crude block model, visible in F4map / OSMBuildings / Streets GL.
- **Sketchfab**: no model of the belfry found. MEL (Métropole Européenne de Lille) publishes scans at https://sketchfab.com/MEL3DDIG/models, but none of them is the belfry.
- 3D Warehouse / CGTrader / TurboSquid: nothing found (only a Lille citadel model).
- Google 3D (photogrammetry in Google Earth) covers Lille and can be used for visual cross-checks but cannot be exported.
- IGN / MEL open-data LiDAR (IGN LiDAR HD) could give the true footprint and heights to about ±0.5 m. Not checked here, but recommended: https://geoservices.ign.fr/lidarhd

### 6d. Other documents
- VPAH leaflet "Laissez-vous conter l'hôtel de ville" (2006): https://vpah-hauts-de-france.fr/wp-content/uploads/2019/04/lvc-hdv.pdf (also on Calameo: https://www.calameo.com/read/00289880511c83e67f640)
- 2012 virtual exhibition for the 80th anniversary (Archives municipales): https://www.calameo.com/read/00289880508051950cd55
- UNESCO nomination dossier 943bis (France part, fiche n°42 on Lille, PDF p.339; 92 MB): https://whc.unesco.org/uploads/nominations/943bis.pdf
- Period journal: **"Le beffroi du nouvel Hôtel de Ville de Lille", *Construction et Travaux Publics*, n°1, January 1933, pp. 28–38.** Cited by Structurae (https://structurae.net/en/structures/lille-city-hall). Structurae returned 403 to automated fetches. This article is the most likely published source for structural dimensions.
- *La Construction moderne*: the city's own file of issues is at Archives municipales 1M/1/123 (https://archives.lille.fr/ark:/74900/bq5fkj0mv4gr). Gallica (gallica.bnf.fr) blocked automated search (Cloudflare). Search it manually for "beffroi Lille" in *La Construction moderne*, *Le Génie civil*, *La Technique des Travaux* and *L'Architecture*, 1931–1933.
- 1982 brochure "1932, Un gratte-ciel en Flandre" (cinquantenaire exhibition): Archives 1M/1/128.

## 7. Archives that need an on-site visit or a reproduction request

**Archives municipales de Lille**
- Site: https://archives.lille.fr. Reading room by appointment. Plans of fonds 1M/1/178 are viewable online.
- 1M/1/129 Suivi général des travaux: plans of the beffroi, etc. (1920–27). https://archives.lille.fr/ark:/74900/6t538mnlrfz4
- 1M/1/131 Programme des travaux, cahiers des charges of all lots, devis descriptifs. https://archives.lille.fr/ark:/74900/x0t8slbm5vz7
- 1M/1/119 Plans de disposition (piliers, caves, **fondations**). https://archives.lille.fr/ark:/74900/bs5mz18kqp7f
- **1M/1/85 Aile du beffroi et beffroi: plans, calcul statique.** https://archives.lille.fr/ark:/74900/1wkj8sg069lq
- **1M/1/84 Lot n°1 gros œuvre, Züblin** (PV, marché). https://archives.lille.fr/ark:/74900/549smhqf31rp
- 1M/1/81 Armature plans (passerelle, terrasse, …). https://archives.lille.fr/ark:/74900/fcr6q74mjkp5
- **1M/1/116 Beffroi: plans of all levels, fondations, gros œuvre, soubassement vers la Porte de Paris…** https://archives.lille.fr/ark:/74900/g6s0kv5qfx7t
- **1M/1/82 Beffroi: plans de coffrage (voûtes, escalier), d'armature (planchers, poutres, piliers, dalles, parois)…** https://archives.lille.fr/ark:/74900/q4xdm9chnr0p. This is where wall thicknesses and pier sections will be.
- 1M/1/90 Lot 4, phare (1931–47). https://archives.lille.fr/ark:/74900/d78l59wq40ck
- 1M/1/92 Lot 5, **horloge à quatre cadrans**. https://archives.lille.fr/ark:/74900/9jcb2qwsvl5d
- 1M/1/99 Lot 15, force motrice; ascenseur de la tourelle. https://archives.lille.fr/ark:/74900/n0m6zpqv5td7
- 1M/1/120 Dossier documentaire. 1M/1/121 Photographies estampillées Dubuisson (4 images online, https://archives.lille.fr/ark:/74900/g46x9cvz1qts). 1M/1/126 Documentation, "Le beffroi de Lille à travers les âges".
- 1M1/127, 1M1/129, 1M1/130: inauguration programme, press and poster (https://archives.lille.fr/page/1932-l-inauguration-du-beffroi-de-l-hotel-de-ville-de-lille).
- 416W67 "Construction du beffroi et aménagement" (1928–1984): cahier des charges, plans, PV de réception. Listed in the 389W/400W/416W finding aid PDF: https://archives.lille.fr/media/12d65846-4f76-4f69-b30e-6ac5e9426ff2.pdf
- Restoration files (concrete repair, façade refurbishment, radio antennas at the top) are in the same 1M/1 tree. Modern restoration surveys may contain measured elevations.

**Other holdings**
- **Archives départementales du Nord**: hold a Dubuisson plan of the whole town hall (credited in the VPAH leaflet). Cote not found.
- **Cité de l'architecture et du patrimoine, Centre d'archives d'architecture contemporaine** (Archiwebture): document "Emile Dubuisson. Hôtel de ville, Lille (Nord)", 1927–1982. https://archiwebture.citedelarchitecture.fr/ark:/43435/924383. The site's bot protection blocked automated fetches. Consultation is on site in Paris, by appointment.
- **Médiathèque Jean Lévy (Bibliothèque municipale de Lille)**: fonds Léon Lefebvre LF12-93 "L'Hôtel de ville et le beffroi" (1 item). On-site only, needs accreditation; contact bmpatrimoine@mairie-lille.fr. https://ccfr.bnf.fr/portailccfr/ark:/16871/004a2090439
- **Inventaire général Hauts-de-France**: no dedicated dossier for the Lille town hall was found.

## 8. Conflicts and open questions
- **Height**: 104 m is canonical. Other figures are 105 m (UNESCO introduction), 110 m (1997 catalogue) and 101 m to the concrete top. Decide which element 104 m refers to. Most likely it is the top of the beacon cage or the mast.
- **Steps**: 400 vs 415 vs 109 to the lift.
- **Construction dates**: 1924–1932 is for the whole town hall. The belfry itself ran 1929–1932: works from 1929, foundations 1930, structure finished 1931, inauguration 16 Oct 1932.
- **Clock dial diameter**: unknown. Lot 5 file 1M/1/92 should have it.
- **Base and shaft dimensions and wall thickness**: not published online. Best sources are 1M/1/82, 1M/1/85 and 1M/1/116, the full-resolution sheet 1M/1/178/034 (scaled drawing), the 1933 *Construction et Travaux Publics* article, or IGN LiDAR HD.
- **UNESCO year**: 2005 is correct (the 1999 date in some infoboxes is the original Belgian inscription).
