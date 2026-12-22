# osatehdas_punaharmaa_pelti

## Style brief

A small Finnish components factory of about 1990–2015: a long, low sheet hall
with its eave to the street, a low office on its left end and a cold store on
its right. A generic composite, not any real works.

What it has to be known by, from any side:

- **a red standing-seam roof** of low pitch over all three volumes;
- **bays in two colours**, red and pale grey, of level corrugated sheet between
  dark cover strips;
- **one raised loading dock** facing the street, a small house of its own with
  a black shelter, beside a big door at grade;
- two slim galvanised ducts up the left gable, over the office's roof;
- the sign KOMPONENTIT on a dark board under the eave.

## Category and secondary use

`industrial/`. The office is part of the works, not a second use.

## Hero/landmark status

None: ordinary ceilings, one 1024 atlas.

## Footprint

**43.90 × 19.93 m** over everything, 8.77 m high (the ducts' cowls). Build
frame: x from the left to the right as seen from the street, y from the front
to the rear, the hall's front left corner at the origin.

| Part | x | y | Height |
| --- | --- | --- | --- |
| Hall | 0–32.4 | 0–17.6 | eaves 6.6, ridge 7.48 (soffit) |
| Dock house | 22.2–26.4 | −1.6–0 | 4.95–5.10, its floor 1.20 |
| Office | −5.8–0 | 0.6–12.6 | 3.3 at the left, 4.8 at the hall |
| Cold store | 32.4–37.5 | 5.9–17.6 | 3.5 at the right, 4.4 at the hall |
| Dock stair | 19.53–22.2 | −1.5–0 | landing 1.20 |
| Skip, bins | 32.75–35.35 | 0.15–5.55 | 2.10, 1.20 |

The plan bounds are set by the office's left eave (x −6.1), the store's right
eave (x 37.8), the dock's shelter (y −1.85) and the wall ladder (y 18.08).
Every tier keeps all four.

## Story height

One storey. The hall is a single room 6.6 m to the eaves, for machines and a
small crane; the office is a single storey under a sloping ceiling, the store
one low room.

## Door leaf height

| Door | Leaf (w × h) | Opening |
| --- | --- | --- |
| Office entrance | 1.00 × 2.20 m, glazed | 1.80 × 2.60 m, with a side light and a transom above the leaf |
| Personnel door, dock's side door, cold store's door | 0.96 × 2.10 m | 1.10 × 2.20 m |
| Goods door | 3.60 × 4.00 m | the same, in a 0.20 m steel frame |
| Dock door | 2.60 × 2.80 m, from the dock's floor | the same, inside the shelter |

The goods door is a sectional door of seven sections, with four small lights in
the third.

## Window sills

- **Office:** 1.80 × 1.30 m paired windows, sill 0.90 and head 2.20 m, level
  with the entrance leaf: one on the street, three on the long left wall.
- **Hall:** 2.00 × 0.80 m high windows, sill 4.30 and head 5.10 m, over the
  machines and under the sign: two in bays 1 and 4, one in bay 3, and one in
  each of the three grey bays at the rear.

## Eave overhang

Eaves and rakes 0.30 m, as one 0.22 m slab with soffit, fascia and gutter. The
dock house's own roof reaches 0.10 m past its walls.

## Construction

`build.py` builds hall, office, cold store and dock house as closed boxes whose
walls are one atlas tile a bay, cut round their openings. The roof slabs,
canopy, sign board, dock fittings, stair, downpipes, ducts, fans and vents are
unioned with them (`asset_build.union(snap=SNAP)`), so no wall is left between
the volumes. The wall ladder, snow guard, stair rail, skip and bins touch
nothing and go in after the cleanup, checked for clashes by
`roof_safety.append(check=True)`.

- **Bays:** six of 5.4 m. From the left: red (two high windows), grey (goods
  door), grey (personnel door, one high window), red (two high windows), grey
  (dock), red (blank). The rear shows each bay's own colour. The gables are
  three bays, red, grey, red.
- **Sheet:** corrugations 0.15 m apart, level, over a 0.40 m concrete plinth.
  Level ribs let a 5.4 m tile stretch over the 5.8 and 5.87 m bays unseen.
- **Roof:** 1:10, ridge along the street. The office's falls 1:3.9 and the
  store's 1:5.7 away from the hall.
- **Office:** 0.6 m behind the hall's front, so the hall's corner stays free. A
  canopy of 2.55 × 1.15 m on one post stands over its entrance.
- **Sign:** letters 0.80 m high on a 9.00 × 1.10 m board across the line
  between bays 3 and 4. The board is there because pale letters would not show
  on the grey bay.

### The dock

A raised box on a hall that stands at grade: concrete to its floor at 1.20 m,
the bay's sheet above. The door is centred on bay 5, inside a black shelter of
3.4 × 3.6 m, 0.25 m proud, with a pale edge and guide marks, over two bumpers
and a leveller's lip. Seven risers of 0.171 m climb to a side door on its left,
with one rail on the right going up, on the open side; the stair's other side
stands against the hall. Nothing stands in front of the dock over 6 m, nor
before the goods door.

### Roof safety equipment

The hall's roof is 1:10, so its three fans need only the wall ladder up to it:
lean, on the rear wall in blank bay 6, 7.8 m tall and therefore without a cage.
One snow guard runs along the street eave over bays 2 to 5, above the goods
door, the personnel door, the stair and the dock. All take the gutter's colour.

### Downpipes

Ten: three on the hall's front (both corners and the line between bays 2 and
3), four on its rear, two on the office's left wall, one on the cold store's
right wall.

### Skip and bins

An open blue roll-off skip of 2.3 × 4.4 × 2.1 m, part full, and two wheeled
bins stand in the recess before the cold store, behind the hall's front line.
The way to the store's door stays free on their right.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,914 | 12,000 |
| `LOD1` | 2,106 | 4,000 |
| `LOD2` | 1,232 | 1,500 |
| `LOD3` | 468 | 500 |

At `LOD0` the ladder, snow guard, stair rail, skip and bins take 624.

| | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | --- | --- | --- | --- |
| Openings | recessed | recessed | flush | one picture a bay |
| Downpipes | 8-sided | 4-sided | 3-sided | three bars on the street front |
| Wall ladder | all rungs | every second rung | every fourth | bare rails |
| Snow guard | posts, two rails | thinner | one rail | none |
| Stair rail | yes | yes | none | none |
| Dock stair | treads | treads | treads | one slope |
| Shelter | pads round the door | the same | the same | a box, the door painted on it |
| Bumpers, lip | yes | yes | none | none |
| Ducts, fans, sides | 12 | 8 | 6 | 4 |
| Vents | 8-sided | 5-sided | 3-sided | none |
| Canopy post | yes | yes | yes | none |
| Skip, bins, sign | yes | yes | yes | yes |

`LOD3`'s attached parts stand 2 mm clear of the walls and the roof, which saves
the cuts they would make there.

## LOD review

Perspective camera, 1920 × 1080, faces culled from behind: front, oblique, rear
and side views under noon sun and at night, lit (`scripts/review_asset.py`);
the two later switches at 50° also with the sun behind; and from 1.7 m eye
height off a front and a rear corner at 75°.

| Switch | 50° vertical FOV | 75°, by screen size (1.8, 4 and 8 × 43.9 m) |
| --- | --- | --- |
| `LOD0` → `LOD1` | 35 m | 79 m |
| `LOD1` → `LOD2` | 70 m | 176 m |
| `LOD2` → `LOD3` | 120 m | 351 m |

Mean pixel difference over the cropped frame, of 255, the largest of the views:

| Pair | 50°, day | 75°, day | Night, either |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 0.34 | 0.22 | 0.02 |
| `LOD1`/`LOD2` | 1.18 | 0.64 | 0.58 |
| `LOD2`/`LOD3` | 2.47 | 0.84 | 0.25 |

- `LOD1`/`LOD2`: the reveals' shadows and the stair's rail go.
- `LOD2`/`LOD3`: at 120 m and 50° the canopy's post, the snow guard and the two
  vents are seen to go on a close look, and the fans turn into plain grey
  blocks without their red curbs. The largest difference, on the left side, is
  the office's two downpipes going. The outline, the bays, the sign, the doors,
  the dock and the ducts stay. No distance override.

Consumer switching and performance are not measured here.

## Interior geometry

- The validator's hidden-surface test finds 117 of 2,914 triangles at `LOD0`
  (4.0 %, 1.2 m² of it vertical), 46 at `LOD1` and 11 at `LOD2`: pipe backs,
  wall strips behind the pipes and bar ends of the kits.
- `LOD3` has 44 of 468 (9.4 %, 51 m² vertical): the 2 mm slots behind the sign,
  the shelter and the stair. These are faces of closed solids and are kept;
  joining the parts to the walls costs more triangles than it removes.

## Known simplifications

- No interior shows: the doors are shut and the glass is opaque.
- Painted, not modelled: the sheet's corrugation, cover strips, flashings,
  gutters, roof seams, door sections and lights, the sign's letters (relief in
  the normal map), the leveller's pit, the skip's ribs.
- The office has no inner detail behind its rear and right walls: they are the
  hall's.
- The bins have no wheels, the skip no hook.

## Texture set

One set of 1024 × 1024 PNGs for every tier: ORM, normal map, emission and three
albedos, six unique textures in all.

- **Density:** 64 texels/m on the walls, windows, doors, dock and sign.
  Deviations:
  - 58–60 along the stretched bays of the gables and the office, 69 on the
    cold store's front and 60 on its long wall;
  - 48 on the skip and bins, 40 and 32 on the fans, 32 on the ducts;
  - the roof band 64 along the eave, 14 up the slope, where only the ridge's
    flashing and soft weather lie;
  - 12–16 on `LOD3`'s seven wall pictures.
- **Layout** (`facade_atlas.py`): the red and the grey bay at the bottom, V the
  height from the ground; doors and windows beside them; the cold store's
  sheet, shelter, entrance, dock base, skip and sign above; then the roof and
  eave bands, which wrap in U every 16 m; floor slabs, flat patches and
  `LOD3`'s wall pictures at the top. A gable's tip over 6 m samples the sheet
  3 m lower, twenty corrugations.
- **`LOD3`'s pictures** (`far()`) are composed from the finished maps, filtered
  in linear values: a whole bay with its openings for two triangles.
- **Supersampling:** `atlas.SS` = 4.
- **Relief** in the height channel: corrugation ±6 mm, cover strips and door
  frames 20 mm, roof seams 32 mm, letters 40 mm, the skip's ribs 50 mm, gutters
  70 mm in radius.
- **Padding:** 2 px round regions, then `atlas.pad()`.
- **Weathering:** moderate. Splashed plinths and wall feet, faint runs and
  faded paint on the sheet, tyre dirt on the goods door and the dock, some rust
  on the skip.
- **Mip review** (`scripts/review_atlas_mips.py`), every colour by day and the
  default at night: mip 2 on `LOD1` at 70 m, mip 3 on `LOD2` at 120 m
  and mip 4 on `LOD3` at 240 m show no wrong colour from a neighbour. `LOD3`'s
  wall pictures blur when forced to mip 4, a stress case only: at 240 m and 50°
  their density calls for about mip 2.

## Glazing treatment

`scripts/glazing.py`, `rooms()` on the finished albedo, base (50, 54, 57). The
hall's windows and the entrance drew a level under the 45–70 band, so they
start from a base 1.16 times brighter (`DIM_PANES`, `DIM_BASE`).

Measured under the emission mask, the same in every variant: median sRGB
(52, 56, 58), 5th to 95th percentile 39–74, roughness 0.08, metallic 0. The
darkest pane is one light of the goods door, (36, 39, 41). The window frames
are sRGB (96, 97, 99) in the default colour, over the glass in every variant.

## Variant list

| Name | Bays | Roof | Trim, sign board | Goods and walk doors' frames |
| --- | --- | --- | --- | --- |
| `red_grey` (default) | oxide red, pale grey | oxide red | graphite | graphite |
| `graphite_yellow` | graphite, sand | near-black | near-black | dull yellow |
| `green_grey` | dark green, pale grey | dark green | green-black | green-black |

Albedo only. The cold store is dark sheet in all; the skip is blue, the bins
green. A works in one coherent scheme, one to a building.

## Night lighting

Night-lit, `_emission.png` on every tier.

- **Glazing**, neutral grey through `glazing.night_rooms()`: the office's
  windows and glazed entrance; and at 0.70 of their level the hall's high
  windows and the lights in the goods, dock and walk doors.
- **The sign:** the letters alone, an even warm white, sRGB (255, 218, 160);
  the board stays dark. They are the mask's only coloured pixels.
- **Default state:** factor zero. **Reference lit factor:** linear (1.0, 0.92,
  0.80).
- **Control:** one control for the whole building, sign and windows together;
  shared window UVs rule out single windows.
- `variants.png`: day over night for the three colours, fixed exposure. No
  separate light spill was simulated.
- Checked lit on all four exported tiers: the same windows and sign on each.
- Pending in the consumer: intensity, and off/on in its own scenes.

## Export

```
python3 facade_atlas.py export                       # the six PNGs
blender --background source.blend --python build.py  # tiers, previews, sidecar
```

Textures first. `blender --background --python build.py` builds from an empty
scene; `-- facts` and `-- variants` do one thing alone.

GLB through `asset_build.Asset.export_all()` (`+Y` up, kept original textures,
placeholder `bufferView`s stripped, emission factor zeroed). Traced on all four
files: one opaque material; albedo to `baseColorTexture`, ORM to
`metallicRoughnessTexture` and `occlusionTexture`, normal map at scale 1,
emission with factor 0.

### Facts sidecar

The pivot is build (15.85, 8.115, 0). The footprint is the outline of the four
joined volumes, the dock house included. One storey of 666.15 m² (hall, office
and cold store inside 0.2 m walls). Six doors: `office` (main), `goods`, `hall`
and `cold_store` on 0.02 m floor slabs; `dock` and `dock_side` at the dock's
floor, 1.20 m, which is no listed storey, so their `storey` is null.

## Review status

Checked here:

- `scripts/validate_asset.py`: no FAIL; the one WARN in a working tree is
  `source.dirty`, until the sidecar is written from a commit.
- Six orthographic views, raised three-quarter views and close views of the
  dock, office, recess, ducts and goods door. Corrected after them: missing
  cover strips on two bay lines, the leveller's pit repeating on the dock's
  side, too strong a corrugation, too bright fan curbs and reds, and a sliver
  of grey sheet beside the cold store.
- Tier pairs at the distances above by day and night, mip stress renders in
  every colour.
- Every solid of every exported tier: closed, wound one way, positive volume.
- Beside two other factories of the catalog at 120 and 300 m.

Pending in the consumer: tier switching, mip filtering and compression, night
intensity, frame time and memory.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Textures: system Python
3.14, numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0.
