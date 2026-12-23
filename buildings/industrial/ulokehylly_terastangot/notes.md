# ulokehylly_terastangot

## Style brief

A double-sided cantilever rack (*ulokehylly*) in the yard of a metal works,
with the long steel it is made for: round bars, square tubes, pipes, angles
and flats, in strapped bundles and as loose lengths. Bolted I-section columns
with punched holes, feet and arms to both sides, flat cross braces in the end
bays. The two sides are loaded differently and one level on each stands empty,
so the rack reads as in use and the sky shows through it. No maker's mark.

## Category and secondary use

`buildings/industrial/`, as yard equipment of a works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall, steel included | 6.00 × 1.50 × 2.50 m |
| On the ground, round the feet | 5.10 × 1.50 m |

The front level's square tubes set the ends, the feet the front and the rear.
Beside a 1.8 m figure the columns are 0.7 m taller and the arms at 1.42 m are
at chest height. The pivot is at ground level on the plan's centre, on
every tier.

## Story height

n/a: a rack has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door. The facts sidecar's `doors` is empty.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof.

## Construction

Disjoint closed solids in one mesh, 2 mm apart (`scripts/mill_build.py`),
tested on every tier with each solid's signed volume and closed edges.

- **Frame:** five columns 1.25 m apart, 0.10 × 0.14 m; feet 0.14 m high; arms
  with their tops at 0.78, 1.42 and 2.06 m, tapering to an upturned stop.
- **Loads:** `facade_atlas.py`'s `STOCK` names each one: its place, material,
  ends and section. A load is its section's outline drawn along the rack, so
  each outer bar of a bundle is a ridge in the mesh, with round shading and a
  sharp crease where two bars touch.

| Level | Front | Rear |
| --- | --- | --- |
| Feet | 100 mm square tubes, five and four | flats in two stacks, a loose 70 mm bar |
| 0.78 m | bundles of 50 mm and 32 mm round bar | nested angles, a loose tube and bar |
| 1.42 m | 108 mm primed pipes, seven and one loose | empty |
| 2.06 m | empty | 50 mm square tubes, 48 mm pipes, a loose pipe |

The front, toward Blender `-Y`, is the side with the pipes; both sides are
finished.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,064 | 12,000 |
| `LOD1` | 1,516 | 4,000 |
| `LOD2` | 840 | 1,500 |
| `LOD3` | 488 | 500 |

More than a shed of its size, since it is seventy separate pieces of steel
with air between them.

- `LOD0`: I-section columns, stops on the arms, up to five corners round a bar.
- `LOD1`: box columns; fewer corners a bar, every bar still a ridge.
- `LOD2`: no stops, no thin loose bars; the thin round bars become smooth
  bundles, pipes and angles stay ridged.
- `LOD3`: arms on the two empty levels alone; each load a plain prism. The
  braces, the empty levels and the light between the levels stay.

## LOD review

Perspective, 75° vertical FOV, rendered at the pixel size a 1080p frame gives,
from the front and obliquely at eye level, from above and from behind.
Switches at 1.8, 4 and 8 times 6.0 m:

| Switch | 75° | 50° vertical FOV |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 11 m | 35 m |
| `LOD1` → `LOD2` | 24 m | 70 m |
| `LOD2` → `LOD3` | 48 m | 120 m |

The 50° distances show the rack smaller than the 75° ones do, so the pairs
were judged at the nearer switches, and again at 15 m, 120 m and 200 m, 75°.

- `LOD0` → `LOD1`: the columns' hollows go, and the lines between the thin
  bars are a little weaker.
- `LOD1` → `LOD2`: the arms' stops go, two pixels high from the front.
- `LOD2` → `LOD3`: the arms under the loads go; the thin arm ends beside them
  can be missed from below.

Not measured in a consumer.

## Interior geometry

The validator counts 176 of `LOD0`'s 2,064 triangles as hidden (8.5 %), 127 of
`LOD1`'s 1,516, 100 of `LOD2`'s 840 and 40 of `LOD3`'s 488: undersides lying on
arms and feet, faces of neighbouring loads 2 mm apart, and column feet. They
close each solid.

## Known simplifications

- Tubes and pipes are closed at the ends, their bores painted dark.
- Only the outer bars of a bundle are in the mesh; the inner ones show at the
  painted ends.
- Straps, holes, bolts and end plates are painted. No packing timbers under
  the loads, and no floor: the feet stand on the consumer's paving.

## Texture set

- **Files:** four 1024² PNGs: two albedos, the ORM and the normal map.
- **Density:** the loads 64 texels/m along the rack and **128 round the bars**,
  the frame **128**, the cut ends **192**: a bar of 32 mm is two texels at 64.
- **Layout:** each load's outline unrolled, V round it, in two columns; the
  frame's parts and one picture of each load's ends, used at both; flat
  patches; 738 of 1024 rows. Regions 6 px or more apart, the rest filled by
  `atlas.pad()`.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples, a tone for each bar.
- **Relief:** creases between bars 2.5 mm, end plates 6 mm, bolts 10 mm, holes
  4 mm deep.
- **Colours (sRGB):** mill steel 92/95/100, lightly rusted steel 124/94/76, red
  primer 108/62/52, zinc 146/149/148; nonmetallic, since mill scale, rust,
  primer and dull zinc are mineral skins.
- **Weathering:** `scripts/weathering.py`: light rust on bare steel, dust on
  upward faces, splash at the columns' feet.
- **Mips:** 2, 3 and 4 rendered on the tiers seen at them: no leak between
  regions, no change of tone.

## Glazing treatment

n/a: no glass.

## Variant list

- `blue_frame` (default): the frame in worn grey-blue paint, sRGB 56/84/116.
- `galvanised`: the frame in dull zinc, 138/141/139, the yard mast's.

The steel is the same in both. Two and not more: such racks come in few
finishes.

## Night lighting

None, and no emission map: a rack has no glazing and carries no lamp. It is lit
by whatever stands near it.

## Export

- One material, `ulokehylly_terastangot`, on every tier; base colour, ORM
  (occlusion and metallic-roughness) and normal map bound by external URI, no
  `bufferView`. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the rectangle round
  the feet, 5.10 × 1.50 m; the loads overhang it by 0.45 m at each end, inside
  the plan bounds. No doors, storeys or dwellings.

## Review status

Done here: the six views beside the 1.8 m figure; both sides from 3 m and 15 m
at eye level, the bars separate; both variants; adjacent tiers at the switches
and to 200 m; mips 2–4; bindings, signed volume and closed edges of every
exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3 with numpy,
scipy and Pillow for the textures.
