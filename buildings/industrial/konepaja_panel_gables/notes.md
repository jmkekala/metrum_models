# konepaja_panel_gables

## Style brief

A Finnish machine shop of about 1990–2010: a tall crane hall with its gable
to the street, a lower nave beside it with a gable of its own, and a small
white office in front of the nave. A generic composite, not any real works.

What it has to be known by, from any side:

- **two gables of different height and depth** side by side, and the white
  flat-roofed office before the lower one;
- **smooth level sandwich panels** between dark column strips, with one pale
  course at the height of the door heads;
- **big dark sectional doors** at grade: one in the street gable, two in the
  right side wall;
- high strip windows on the long walls, a ridge vent, two roof fans and one
  slim flue;
- the sign KONEISTAMO in the street gable.

## Category and secondary use

`industrial/`. The office is part of the works, not a second use.

## Hero/landmark status

None: ordinary ceilings, one 1024 atlas.

## Footprint

**29.80 × 31.78 m** over everything, 12.00 m high (the flue). Build frame: x
from the left to the right as seen from the street, y from the front to the
rear.

| Part | x | y | Height |
| --- | --- | --- | --- |
| Crane hall | 11.0–29.0 | 0–30.0 | eaves 9.0, ridge 10.5 (soffit) |
| Low nave | 0–11.0 | 8.0–30.0 | eaves 6.0, ridge 6.92 (soffit) |
| Office | 0–11.0 | 0.5–8.0 | 6.40, deck 6.10 |
| Entrance canopy | 6.95–10.15 | −0.70–0.50 | 2.62–2.82 |

The plan bounds are set by the nave's left eave (x −0.4), the hall's right
eave (x 29.4), the canopy (y −0.70) and the wall ladder's cage (y 31.08).
Every tier keeps all four.

## Story height

Office: two storeys of 3.00 m. The hall and the nave are single tall rooms, 9.0
and 6.0 m to the eaves, for an overhead crane and for the machines beside it.

## Door leaf height

| Door | Leaf (w × h) | Opening |
| --- | --- | --- |
| Office entrance | 1.00 × 2.10 m | 2.40 × 2.45 m, with a side light and a transom above the leaf |
| Walk door in the street gable | 0.96 × 2.10 m | 1.10 × 2.20 m |
| Street gable's big door | 5.00 × 5.50 m | the same, in a 0.25 m steel frame |
| Two side doors | 4.50 × 5.00 m | the same, in a 0.23 m steel frame |

The big doors are sectional overhead doors of nine sections with a row of five
small lights in the third, about 1.5 m up.

## Window sills

- **Office:** 2.40 × 1.40 m paired windows, sill 0.90 and head 2.30 m over each
  floor, the head 0.20 m over the entrance leaf. On the street two below and
  three above, on the left two a storey.
- **Strip windows:** 1.00 m high, 4.80 m long in a 6 m bay. Sill 6.65 m in the
  hall, just over the pale course; 4.45 m in the nave, just under it.

## Eave overhang

Eaves 0.40 m, rakes 0.30 m, as one 0.30 m slab with soffit, fascia and gutter.
Departures: the nave's front rake is 0.10 m, a verge over the office's roof;
its right side has no eave but a box gutter against the hall's wall. The
office has a parapet.

## Construction

`build.py` builds the three volumes as closed boxes whose walls are plain
tiles, one a bay and zone of the atlas, cut round their openings; `heal()`
closes the T-junctions. Roof slabs, canopy, downpipes, roof ladder, walkway,
ridge vent, fans and flue are unioned with them
(`asset_build.union(snap=SNAP)`), so no wall is left between the volumes. The
caged wall ladder, snow guards and bollards touch nothing and go in after the
cleanup, checked for clashes by `roof_safety.append(check=True)`.

- **Bays:** 6 m on the long walls and the hall's rear; 5 + 8 + 5 m on the
  street gable, so the door and the sign stand in one wide bay. The two bay
  tiles alternate and mirror; a mirrored tile stops 0.07 m short of its ends
  (`MIRROR_IN`), since Blender's dissolve takes UVs closer than 0.0032 for one
  and would lose the column line.
- **Panels:** 1.10 m courses, a tone apart from one another, over a 0.40 m
  concrete plinth. The pale course is the sixth, z 5.5–6.6.
- **Office:** 0.5 m behind the street gable, so the hall's corner stays free.
- **Bollards:** a pair before each big door's frame, 0.95 m, yellow.
- **Flue:** 0.42 m across, open at the top round a sooted metre.

### The valley between the roofs

The nave's right slope ends 0.6 m short of the hall's wall over a **box
gutter**, its floor at z 6.12, under the hall's strip windows. It runs the
nave's length, is stopped at the rear rake and drains there by its own
downpipe. Two short pipes bring the hall's left gutter down onto it.

### Roof safety equipment

The roofs are 1:6. The kit is on the hall's rear and left, away from the
street and the side yard: a lean caged wall ladder on the rear gable at
x 11.95, passing outside the rake; a roof ladder just inside that rake; and a
walkway at the height of the flue and both fans. Snow guards stand over the
two side doors, which open under the eave. All take the gutter's colour.

### Downpipes

Eight full ones: four on the right wall at the corners and column lines,
three on the nave's left wall, and the box gutter's on the nave's rear wall
between the hall and the first window. The two short ones are above.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,066 | 12,000 |
| `LOD1` | 2,978 | 4,000 |
| `LOD2` | 1,200 | 1,500 |
| `LOD3` | 480 | 500 |

At `LOD0` the roof safety kit takes about 1,440 triangles, the downpipes 760,
the snow guards 160 and the bollards 168: 21 % of the tier's ceiling.

| | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | --- | --- | --- | --- |
| Openings | recessed | recessed | flush | flush |
| Downpipes | 8-sided | 4-sided | 3-sided | none: column strips stay |
| Wall ladder | all rungs, cage | every second rung, cage | every fourth, cage | bare rails |
| Roof ladder, walkway | yes | yes | yes | none |
| Snow guards | posts, two rails | thinner | one rail | none |
| Bollards | 8-sided | 5-sided | 3-sided | none |
| Fans, flue sides | 12 | 8 | 6 | 6, 4 |
| Ridge vent | box and cap | box and cap | one solid | one solid |
| Office parapet | yes | yes | yes | yes |
| Office walls | tiled | tiled | tiled | one picture a wall |

## LOD review

Perspective camera, 1920 × 1080, faces culled from behind, front, oblique and
rear views, noon sun (`scripts/review_asset.py`); and from 1.7 m eye height,
face-on and from both front corners, at 75°.

| Switch | 50° vertical FOV | 75°, by screen size (1.8, 4 and 8 × 31.8 m) |
| --- | --- | --- |
| `LOD0` → `LOD1` | 35 m | 57 m |
| `LOD1` → `LOD2` | 70 m | 127 m |
| `LOD2` → `LOD3` | 120 m | 254 m |

Mean pixel difference over the cropped frame, of 255, the largest of the three
views:

| Pair | 50° | 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0.06 | 0.07 |
| `LOD1`/`LOD2` | 0.64 | 0.32 |
| `LOD2`/`LOD3` | 0.50 | 0.18 |

- `LOD1`/`LOD2`: the reveals' shadows go from the big doors.
- `LOD2`/`LOD3`: at 120 m and 50° the bollards, the walkway and the ladder's
  cage are seen to go on a close look; nothing in the outline changes. No
  distance override.
- The nave's gable rises 0.8 m over the office. It reads from a raised camera
  and across the yard; from eye level straight in front, near by, the office
  hides it.

Consumer switching and performance are not measured here.

## Interior geometry

- The validator's hidden-surface test finds 147 of 4,066 triangles at `LOD0`
  (3.6 %, 1.6 m² of it vertical), 73 at `LOD1`, 30 at `LOD2`, 2 at `LOD3`.
- The largest are wall strips and pipe backs in the 30 mm slot behind the
  downpipes; the rest are bar ends of the kits and the stop plate in the box
  gutter's end. All are faces of closed solids and are kept.

## Known simplifications

- No interior shows: the doors are shut and the glass is opaque.
- Painted, not modelled: panel joints, column strips, flashings, gutters,
  louvres, the ridge vent's slats, roof seams, door sections and lights, the
  sign's letters (relief in the normal map).
- The hall's left wall has strip windows only over the nave; the 12 m beside
  the office are blank.
- The office's rear and right walls are the nave's and the hall's.
- The side doors show the street door's picture a tenth smaller.

## Texture set

One set of 1024 × 1024 PNGs for every tier: ORM, normal map, emission and four
albedos, seven unique textures in all.

- **Density:** 64 texels/m on the panels, windows, office, entrance, walk door
  and sign. Deviations:
  - 53–77 along the squeezed bays of 5 and 5.5 m and the stretched half bays;
  - 41.6 on the street's big door, 46 on the side doors;
  - 16 on the office's felt roof;
  - 8 along the ridge vent;
  - 10 on `LOD3`'s two office pictures.
- **Layout** (`facade_atlas.py`): two wall bays at the bottom, 6 m wide and to
  the top of the pale course; the strip-window bays above them; the roof, eave
  and plinth bands, which wrap in U every 16 m; then the single regions, floor
  slabs and flat patches. Over the pale course the walls sample the courses
  from 1.1 m up again.
- **Supersampling:** `atlas.SS` = 4.
- **Relief** in the height channel: panel joints −8 mm, stiffening lines
  2.5 mm, column strips 14 mm, door frames 14–22 mm, letters 30 mm, gutters
  70 mm in radius.
- **Padding:** 2 px round regions, then `atlas.pad()`.
- **Weathering:** moderate. The panels' feet are splashed, with tyre dirt
  beside the big doors and scrapes on their frames; faint runs under joints
  and windows. In the bay tiles nothing that follows the ground reaches over
  1.9 m.
- **Mip review** (`scripts/review_atlas_mips.py`): mip 2 on `LOD1` at 70 m,
  mip 3 on `LOD2` at 120 m and mip 4 on `LOD3` at 254 m show no wrong colour
  from a neighbour. The office pictures blur away when forced to mip 4, a
  stress case only: at 254 m and 75° their density calls for about mip 2, and
  there the windows hold.

## Glazing treatment

`scripts/glazing.py`, `rooms()` on the finished albedo, base (50, 54, 57).
The painter draws one level for a whole strip window; the strips, the entrance
and the walk door drew one under the 45–70 band, so they start from a base
1.18 times brighter (`DIM_PANES`, `DIM_BASE`).

Measured under the emission mask, the same in every variant: median sRGB
(48, 52, 55), 5th to 95th percentile 41–65, roughness 0.09, metallic 0. By
region the median runs from (45, 49, 51) in the hall's strips to (53, 57, 60)
in the office. The strip windows' frames are sRGB (96, 104, 114) in the
default colour and brighter in the others, about twice the glass.

## Variant list

| Name | Panels | Pale course | Strips, trim and doors |
| --- | --- | --- | --- |
| `blue_grey` (default) | muted blue-grey | near-white | graphite |
| `light_grey` | light grey | dark grey | graphite |
| `dull_red` | dull red | light grey | greys |
| `sand_brown` | sand | brown | dark brown |

Albedo only; the office is white in all. A works in one coherent scheme, one
to a building.

## Night lighting

Night-lit, `_emission.png` on every tier.

- **Glazing**, neutral grey through `glazing.night_rooms()`: the office's
  windows and glazed entrance, the lights in the big doors and the walk door,
  and the halls' strip windows at 0.55 of the office's level.
- The sign is not lit, and there are no lamps.
- **Default state:** factor zero. **Reference lit factor:** linear (1.0, 0.92,
  0.80).
- **Control:** one control for the whole building; shared window UVs rule out
  single windows.
- `variants.png`: day over night for the four colours, fixed exposure. No
  separate light spill was simulated.
- Checked lit on all four exported tiers, front and oblique: the same windows
  on each.
- Pending in the consumer: intensity, and off/on in its own scenes.

## Export

```
python3 facade_atlas.py export                       # the seven PNGs
blender --background source.blend --python build.py  # tiers, previews, sidecar
```

Textures first. `blender --background --python build.py` builds from an empty
scene; `-- facts` and `-- variants` do one thing alone.

GLB through `asset_build.Asset.export_all()` (`+Y` up, kept original textures,
placeholder `bufferView`s stripped, emission factor zeroed). Traced on all four
files: one opaque material; albedo to `baseColorTexture`, ORM to
`metallicRoughnessTexture` and `occlusionTexture`, normal map at scale 1,
emission with factor 0; `POSITION`, `NORMAL` and `TEXCOORD_0` only.

### Facts sidecar

The pivot is build (14.5, 15.19, 0). The footprint is the outline of the three
joined volumes. Two storeys: the ground, 825.18 m² (hall, nave and office
inside 0.2 m walls), and the office's upper floor, 75.26 m². Five doors, all
on 0.02 m floor slabs: `office` (main), `hall_street` and `hall_walk` facing
the street, `hall_side_front` and `hall_side_rear` facing the side yard.

## Review status

Checked here:

- `scripts/validate_asset.py`: no FAIL; the one WARN in a working tree is
  `source.dirty`, until the sidecar is written from a commit.
- Six orthographic views, raised three-quarter views and eye-level views of
  the doors, office, gutter and rear. Corrected after them: door frames that
  sampled past their picture, mirrored bays that lost their column lines, the
  nave's gable tips, the panels' tones and the box gutter's downpipe.
- Tier pairs at the distances above by day, all tiers lit at night, mip stress
  renders. The other three colours at `LOD0` only (`variants.png`).
- An 8 m rigid truck standing at a side door on a 50 × 40 m plot. Its turning
  path was not checked.

Pending in the consumer: tier switching, mip filtering and compression,
night intensity, frame time and memory.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Textures: system Python
3.14, numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0.
