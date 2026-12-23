# vaihtolava_sekajate

## Style brief

An open hook-lift skip (*vaihtolava*) on a works yard, full of mixed waste from building and clearing work: cardboard boxes,
boards, a broken pallet, insulation, plasterboard, sacks, plastic film and a
drain pipe on a bed of smaller pieces.

The skip is a ribbed steel tub on skids and rollers, with double gates at one
end and the hook frame at the other: scraped, chipped and touched up, in
daily use.

## Category and secondary use

`buildings/industrial/`, a piece of a works yard. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 2.50 × 6.10 × 2.10 m, over the load |
| The rim | 1.75 m high |

The rim and the ribs set the sides, the gates' lock the front, the hook frame
the rear. Beside a 1.8 m figure the rim is at eye height. The pivot is at
ground level on the plan's centre, on every tier.

## Story height

n/a: no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door a person walks through; the facts sidecar's `doors` is empty. The
gates are 1.4 m high.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof overhang.

## Construction

`scripts/vaihtolava.py` builds both skips with one tub.

- **The tub** is one closed solid with a rim tube, bevelled lower corners and
  a pocket 0.63 m deep for the load.
- **The load** is a closed height field from wall to wall, 0.2–0.4 m under the
  rim along the walls and higher in the middle, carrying a picture of small
  pieces, each with its own relief and shadow; and larger loose pieces lying
  in it at all angles, each a closed solid.
- Tub, load and loose pieces are one exact union, so nothing is buried.
- **On the tub,** closed solids 2 mm clear of it: six ribs a side, hinge
  posts, the gates' stiffeners, lock bar and lever, the hook frame with its
  bar, rungs, skids and rollers.

| Tier | Load's grid | Loose pieces | Fittings |
| --- | --- | ---: | --- |
| `LOD0` | 8 × 24 | 27 | all |
| `LOD1` | 4 × 12 | 17 | no hinges or lever |
| `LOD2` | 2 × 6 | 10 | ribs, posts, lock, hook frame, skids |
| `LOD3` | 2 × 6 | 4 | hook frame and skids as blocks; ribs painted |

A coarser grid keeps nodes of the finer one, and a piece keeps its place on
every tier that has it. The gates are the front, toward `-Y`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,820 | 12,000 |
| `LOD1` | 2,338 | 4,000 |
| `LOD2` | 826 | 1,500 |
| `LOD3` | 266 | 500 |

The load and its loose pieces take about three quarters of `LOD0`.

## LOD review

Perspective, at the scale of 1920 × 1080, adjacent tiers oblique and from the
side at eye level, and raised from the front and from behind:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × the longest side) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 11 m |
| `LOD1` → `LOD2` | 70 m | 24 m |
| `LOD2` → `LOD3` | 120 m | 48 m |

- `LOD0` → `LOD1`: the smallest loose pieces go; the picture under them
  carries on.
- `LOD1` → `LOD2`: the gates' stiffeners go flat; the silhouette over the rim
  loses a few short ends.
- `LOD2` → `LOD3`: the ribs are painted and only the largest pieces stand over
  the rim.
- `LOD0` was looked at from 200 m too.

Not measured in a consumer.

## Interior geometry

The build tests that every solid is closed, faces outward and is clear of the
others. The validator counts 484 of `LOD0`'s 3,820 triangles
(12.7 %), 223 of `LOD1`'s 2,338 (9.5 %), 117 of `LOD2`'s 826 (14.2 %) and 17
of `LOD3`'s 266 (6.4 %)
as hidden. They are cuts deep between loose pieces, the fittings' faces toward the
tub, and large faces of the tub itself whose middle lies behind a rib, the hook
frame or a skid. Each closes its solid.

## Known simplifications

- The load is opaque and closed; one cannot see down between the pieces.
- Small scrap and waste is painted, with its relief in the normal map.
- No net or cover. The number on the hook end is strokes that spell nothing,
  and there is no owner's name.
- The gates do not open.

## Texture set

- **Files:** four PNGs, 1024²: two albedos, the ORM and the normal map.
- **Density:** 80 texels/m on the tub, 64 on its far pictures, 128 on the load
  and the loose pieces, against the usual 64, as one looks into the skip from
  close by.
- **Layout:** one sheet for both skips, shared with `vaihtolava_metalliromu`:
  the tub's elevations, inside and rim, the two loads from above, a tile for
  each loose material, and flat patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples; weathering by
  `scripts/weathering.py`: rust along the rim and the foot, runs under the rim,
  splash low down. The inside is scraped to rusty steel.
- **Relief:** each painted piece of the load with its own thickness and tilt, a
  few centimetres; on the far pictures the ribs' and stiffeners' 30–35 mm.
- **Mips:** levels 2, 3 and 4 rendered on `LOD1`: no leak between regions; the
  painted small pieces merge into one tone from mip 3, the loose ones still
  read at mip 4.

## Glazing treatment

n/a: no glass.

## Variant list

- `dull_green` (default): dull green tub.
- `dull_blue`: dull blue tub.

Two, the same for both skips; the load does not change.

## Night lighting

None, and no emission map: it has no glazing and carries no lamp. It is lit by
whatever stands near it.

## Export

- One material, `vaihtolava_sekajate`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 scripts/vaihtolava.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the
  plan outline, which is also the plan bounds, though only skids and rollers
  touch the ground; no doors, storeys or dwellings.

## Review status

Done here: the six views, eye-level, raised and near ones beside a 1.8 m
figure; adjacent tiers at both sets of distances; mips 2–4; both colours on
`variants.png`; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
