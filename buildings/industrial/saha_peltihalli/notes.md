# saha_peltihalli

## Style brief

The saw hall (*saha*) of a Finnish sawmill of the 1990s and later: one long,
tall hall in dark ribbed sheet on a concrete foot, its machines on an upper
floor with the waste falling below them. That is what the front shows: a
pale band at mid-height, ordinary windows of the saw level under it, a strip
of high windows over it, and, in the strip's place on one stretch, the sign
`SAHA` in letters 1.45 m high. The roof is almost flat, with four fans. The
debarked wood enters through a dark opening in a box on the front; a covered
conveyor leaves the right gable near the rear corner. The staff rooms fill the
left end on two floors, with the entrance in the gable.

Finnish and Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a sawmill. No secondary use; the staff
rooms belong to the hall.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 38.00 × 17.20 × 10.50 m, the fans' hoods the highest |
| Outer walls | 36.70 × 15.57 m |
| Roof | eaves 9.00 m, ridge 9.67 m |

Four parts set the four sides, on every tier: the entrance's canopy (left),
the roof's rake and the conveyor's collar (right), the wood inlet's box
(front) and the wall ladder's cage (rear). The pivot is at ground level on the
plan's centre.

## Story height

The ground floor is 3.30 m, floor to floor. The saw level lies at 3.30 m,
from the left gable, where it is the staff rooms' upper floor, to the goods
bay, and is open to the roof about 5.4 m above it, as the saw line needs. The
goods bay, the last 8.35 m on the right, is open from the ground to the roof.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, left gable, centred, under a small canopy; a
  light in the leaf, no fanlight.
- **Exit:** 1.0 × 2.1 m, rear, no light.
- **Goods door:** 4.0 × 4.2 m, a sectional door with a row of four lights, at
  the front's right end.

All are recessed on `LOD0`/`LOD1` (0.25, 0.25 and 0.40 m) on concrete floor
slabs 0.02 m high (`scripts/door_floor.py`) and painted flat after that.

## Window sills

- Ground floor: sill 1.10 m, head 2.30 m, a little over the doors' heads.
- Saw level and the staff rooms' upper floor: sill 4.20 m, head 5.40 m, so
  0.90 and 2.10 m over their floor.
- High strips: 6.70 to 7.90 m, light for the hall and no outlook.

## Eave overhang

Eaves 0.25 m, rakes 0.30 m, with fascia and soffit. The eaves are 0.05 m under
the usual 0.3 m: the ladder's cage and the inlet's box stand outside them
within the plan.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart (`scripts/mill_build.py`),
tested on every tier with each solid's signed volume and closed edges. The
walls are one solid with the recesses, the roof slab a second; nothing is
unioned.

- **Module:** the sheet comes in 4.0 m panels with a joint between them. The
  walls are 36.7 m long, so nine panels stand centred on the front and the
  rear, with a closing strip of 0.35 m at each end behind the corner flashing.
  The gables' joints lie 2 and 6 m either side of the ridge. Windows, sign and
  strips are centred on panels or on joints; the goods door is set by the
  corner.
- **Roof:** a gable of 1:12, felt, 0.28 m at its edge. Too flat to need a roof
  ladder; the wall ladder with its cage reaches it at the rear.
- **Inlet:** a closed box from the wall to the front plane `z = 8.6`, 0.6 m
  deep. On that plane a dark opening, x −10.05 to −5.95, y 2.55 to 5.25 in the
  exported frame, in a pale frame 0.28 m wide. It takes an opening of
  4.0 × 2.6 m with 0.05 m to spare on every side.
- **Conveyor's collar:** the same on the plane `x = 19`, z −6.3 to −7.5,
  y 6.5 to 7.9, for a casing 1.2 × 1.4 m.
- **Downpipes:** six, `scripts/downpipes.py`, as separate solids: near both
  corners and at the middle, front and rear.
- **Fans:** four on kerbs along the rear slope just past the ridge.
- **Lamp:** one over the goods door.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,288 | 12,000 |
| `LOD1` | 1,628 | 4,000 |
| `LOD2` | 848 | 1,500 |
| `LOD3` | 476 | 500 |

The walls with their recessed windows and doors take the most, then the ladder
with its cage, the downpipes and the fans. The count is low for the size
because the hall is a plain box; its rhythm is painted.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique and from behind, by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 38 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 68 m |
| `LOD1` → `LOD2` | 70 m | 152 m |
| `LOD2` → `LOD3` | 120 m | 304 m |

- `LOD0` → `LOD1`: fewer rungs and hoops, rounder parts with fewer sides.
- `LOD1` → `LOD2` is the most visible step: the windows and doors go flat, so
  the strips lose the shadow under their heads. The mean changes by less than
  1 %.
- `LOD2` → `LOD3`: the fans become boxes, the ladder keeps its rails, the
  downpipes three sides.
- Sign, band, strips, inlet, collar and the lit windows keep their places on
  every tier.

Not measured in a consumer.

## Interior geometry

The validator counts 184 of `LOD0`'s 2,288 triangles (8.0 %) as hidden. They
are closure faces between solids 2 mm apart: the walls' lid under the roof
slab, the backs of the inlet's box, the collar and the lamp, and the fans'
undersides. They are kept because they close each solid.

## Known simplifications

- The inlet and the collar end in dark faces; no hall is modelled behind them.
- The gutters are the fascia's own; the pipes start under the soffit.
- The canopy has no brackets.
- The sheet's ribs are texture, so the silhouette of a corner is straight.

## Texture set

- **Files:** six 1024² PNGs: three albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the concrete, the openings and the sign.
  Deviations: the sheet 64 across its ribs and 40 along them, the roof 64 along
  the eave and 20 up the slope.
- **Layout:** three full-width bands that wrap in U (concrete, sheet, felt),
  then the goods door, a strip, a window, the sign, the two doors, three floor
  slabs, a fan's side, flat patches and, on rows of its own, the pipes' and
  the ladder's paint. The felt runs 22 px past the ridge. `atlas.pad()` fills
  the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples;
  the sign by `scripts/lettering.py`; weathering by `scripts/weathering.py`.
- **Relief:** the sheet's ribs and joints, the band, casings and flashings, the
  doors' panels and the formwork's joints; the glass is flat.
- **Mips:** levels 2, 3 and 4 rendered on `LOD0` and `LOD2` in all three
  colours: no leak between regions. The sign blurs at mip 4 but reads at mip 3.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Mean base colour sRGB 48, 52,
54; mean roughness 0.10, metallic 0; about a quarter of the trim's luminance in
every colour.

## Variant list

The sawmill's colours, on the sheet, trim, sign and doors. Concrete, felt and
steel stay.

- `red_sheet` (default): dark red sheet, off-white trim.
- `dark_green_sheet`: dark green, off-white trim.
- `grey_blue_sheet`: grey-blue, light grey trim.

One uniform colour a hall: it is large and plain, and matches the mill's other
buildings of the same variant name.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the windows, the strips and the doors' lights; bound on every tier with the
  factor zero.
- **Luminous fixture:** one lamp over the goods door, warm white
  (255, 206, 140), in its own patch. It shares the mask's one control. The
  sign is not lit.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; all strips share one picture, and all
  windows another.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `saha_peltihalli`, on every tier; base colour, ORM (occlusion
  and metallic-roughness), normal map and emission bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls.
  Two storeys: the ground floor, 551 m², and the saw level at 3.30 m, 427 m²,
  without the goods bay.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both
sets of distances by day and night; mips 2–4 in all three colours; signed
volume and edge winding of every exported tier (all solids closed and facing
outward); the inlet's and the collar's planes measured in every exported tier;
the sign seen past a crane and log heaps in front of the hall;
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
