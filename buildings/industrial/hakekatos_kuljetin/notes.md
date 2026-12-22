# hakekatos_kuljetin

## Style brief

A sawmill's by-products: three open bays side by side for chips, sawdust and
bark, and the conveyor that fills them. Concrete walls with weathered boards
over them in steel posts, a slab in front where the loader turns, and over the
bays' rear part a conveyor in a casing of the mill's ribbed sheet, on steel
trestles that stand on the walls. Its drive sits at the outer end, on a
platform with a ladder. The three heaps, cream, yellow and red-brown, are the
first thing seen: each slopes to the front from a crest under its spout and
runs out over the slab.

Finnish and Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a sawmill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 13.00 × 17.00 × 8.86 m, the drive's motor the highest |
| Bays, walls included | 11.60 × 11.20 × 5.00 m |
| Slab | the whole plan, its top 0.02 m over the ground |

The slab sets all four sides on every tier. The pivot is at ground level on the
plan's centre.

## Story height

n/a: no floors. The concrete is 3.0 m high, the boards end at 5.0 m, the posts
at the mouths at 5.12 m.

## Door leaf height

n/a: no doors. The bays are 3.47 m wide and open to the front and to the sky.

## Window sills

n/a: no glazing.

## Eave overhang

n/a: no roof. The conveyor passes over the bays' rear part.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart (`scripts/mill_build.py`),
tested on every tier with each solid's signed volume and closed edges.

- **Bays and heaps:** the walls, the boards, their posts, the trestles' legs
  and the heaps are one solid, fused by the exact boolean, so no wall is left
  behind a heap. Four walls 0.30 m thick and one at the rear; the boards are
  0.14 m, set in the middle of the walls, and as thick as the walls on `LOD3`.
- **Heaps:** a grid over each bay, from an uneven foot up a slope of about 37°
  to a crest under the spout, 4.5, 4.1 and 3.6 m high, then falling to the
  rear wall. The unevenness is one function of the place, so every tier has the
  same heap with fewer points. What has run out over the slab is painted on
  its top.
- **Slab:** one slab under everything, its top 0.02 m over the ground, so the
  bays' floor needs no other.
- **Conveyor:** a closed casing 1.2 × 1.4 m that begins on the plane
  `x = -6.5`, z −6.2 to −7.4, y 6.5 to 7.9 in the exported frame, where it
  meets the building it comes from. Three spouts under it, a lamp before each.
  Three trestles, the walls' own legs with a beam between.
- **Outer end:** the drive's housing with its motor, a platform at 6.34 m on
  two legs of 0.22 m, a railing 1.1 m high and a wall ladder
  (`scripts/roof_safety.py`) to the platform's front edge. It is under 8 m, so
  it has no cage.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,170 | 12,000 |
| `LOD1` | 1,430 | 4,000 |
| `LOD2` | 1,038 | 1,500 |
| `LOD3` | 458 | 500 |

More than half of `LOD0` is the heaps.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique and from behind, by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 17 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 31 m |
| `LOD1` → `LOD2` | 70 m | 68 m |
| `LOD2` → `LOD3` | 120 m | 136 m |

- `LOD0` → `LOD1` and `LOD1` → `LOD2`: the heaps lose their small folds, the
  ladder some of its rungs, the railing its middle rail.
- `LOD2` → `LOD3` is the most visible step: the crests go level, the railing
  and the platform's brace go, the ladder keeps its rails, and each trestle
  becomes one panel. The mean changes by less than 1 %.
- The three colours, the conveyor, the spouts and the lamps stay on every
  tier.

Not measured in a consumer.

## Interior geometry

The validator counts 120 of `LOD0`'s 2,170 triangles (5.5 %) as hidden. They
are the bays' underside on the slab, and closure faces between solids 2 mm
apart: the trestles' beams, the spouts' tops and the drive on its platform.
They are kept because they close each solid.

## Known simplifications

- The conveyor's chain and the spouts' flaps are not modelled; the casing's
  open end is a dark face on the plane where it meets the next building.
- The boards' posts between the mouth and the trestles are painted.
- No steps from the platform into the casing; its hatches are painted.
- No loader and no tracks in the heaps; the slab has faint wheel marks.

## Texture set

- **Files:** six 1024² PNGs: three albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the concrete, the boards, the casing and the
  drive. Deviations: the heaps 34, the slab's top 26, both loose or plain
  surfaces.
- **Layout:** three full-width bands that wrap in U (concrete, boards,
  casing), the slab, the three heaps, the drive's side, the motor, flat patches
  and, on rows of its own, the ladder's and the railing's paint. `atlas.pad()`
  fills the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples;
  weathering by `scripts/weathering.py`. Heaps and spill stay clean of it.
- **Relief:** ribs, flashings and hatches, the boards' gaps and posts, the
  formwork's joints, and a little grain on the heaps.
- **Mips:** levels 2, 3 and 4 rendered on `LOD0` and `LOD2` in all three
  colours: no leak between regions.

## Glazing treatment

n/a: no glazing.

## Variant list

The sawmill's colours, on the conveyor's casing, its trim and the ladder. The
concrete, the boards, the steel and the heaps stay.

- `red_sheet` (default): dark red sheet, off-white trim.
- `dark_green_sheet`: dark green, off-white trim.
- `grey_blue_sheet`: grey-blue, light grey trim.

## Night lighting

- **Mask:** `_emission.png` holds only luminous fixtures: three lamps under the
  conveyor's front edge, one over each bay, warm white (255, 206, 140), in one
  patch. Bound on every tier with the factor zero.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the three together.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `hakekatos_kuljetin`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the bays' outline;
  the slab before them, the platform and its legs lie outside it, within the
  bounds. No storeys, dwellings or doors.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both
sets of distances by day and night; mips 2–4 in all three colours; signed
volume and edge winding of every exported tier (all solids closed and facing
outward); the conveyor's plane measured in every exported tier;
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
