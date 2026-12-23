# romulokero_betoniharkko

## Style brief

A works' scrap bay: three walls of stacked concrete blocks, open to the front,
and in it the offcuts and torn-down steel of a machine shop or a fabricator,
waiting for the collection lorry. Plate, bent and curled sheet, angles,
channels, beams, pipe and bar lie as they were tipped, most of it rusty, some
grey, a little bright or painted. The bay is in use and kept in order: nothing
lies outside it and no block has fallen.

It suits a works without scrap bays of its own; `terassulatto_sheet_hall` has
three.

## Category and secondary use

`buildings/industrial/`, as yard equipment of a works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall, and on the ground | 8.00 × 6.40 × 2.40 m |
| Inside | 6.40 × 5.60 m |
| The heap | to 2.25 m high at the rear |

**Open side: the front, Blender `-Y` (exported `+Z`), 6.40 m clear.** The
heap's toe stays inside the front plane. Beside a 1.8 m figure the walls stand
a head and a half higher. The pivot is at ground level on the plan's centre, on
every tier.

## Story height

n/a: a yard bay has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door. The blocks carry the scale: 1.6 × 0.8 × 0.8 m.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof.

## Construction

Disjoint closed solids in one mesh (`scripts/mill_build.py`), tested on every
tier for closed edges, outward volume and contact with a neighbour.

- **Walls:** three courses in stretcher bond. The side walls step down toward
  the front, and one block of the left one's top course is left out. On `LOD0`
  each of the 31 blocks is a solid of its own, up to 14 mm inward of the line
  and with open joints; from `LOD1` the walls are one solid.
- **The heap:** a coarse closed mound, and on it 103 loose pieces. `scrap.py`
  throws them one at a time: each lies along the slope where it falls, comes
  down until it is 4 mm clear of everything under it, and keeps the closest of
  a dozen tries. Nothing touches, so nothing is cut.
- **Far tiers** keep the pieces that show most, where they lay, and raise the
  mound through the tops of the others, always under what is kept: 71 pieces
  on `LOD1`, 22 on `LOD2`, none on `LOD3`.
- There is no floor: the ground in the bay is the consumer's paving.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,876 | 12,000 |
| `LOD1` | 2,240 | 4,000 |
| `LOD2` | 716 | 1,500 |
| `LOD3` | 204 | 500 |

On `LOD0` the pieces take 2,188, the walls 372 and the mound 316. The pieces are
spent here because the heap has to read as separate steel from 3 m.

## LOD review

Perspective, 1920 × 1080, Cycles, adjacent tiers obliquely, raised, from the
side and from behind:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 8.0 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 14 m |
| `LOD1` → `LOD2` | 70 m | 32 m |
| `LOD2` → `LOD3` | 120 m | 64 m |

At the first switch the heap keeps its outline and its large pieces; thin bars
and the pieces lying in the toe go flat into the heap's picture. At the second
the outline smooths a little and the colours stay. At the third the last loose
pieces go; from eye level the heap's top loses its spikes, a few pixels at 64 m.
At 200 m `LOD3` matches `LOD0`.

Not measured in a consumer.

## Interior geometry

The validator counts 361 of `LOD0`'s triangles (12.6 %) as hidden: the blocks'
meeting faces and the undersides of pieces deep in the heap. They close each
solid. On the far tiers it is the walls' foot behind the heap (7.2–12.7 %).

## Known simplifications

- Small scrap and turnings between the pieces are painted on the mound.
- A pipe's ends are closed and painted dark.
- The walls behind the heap are plain; the lifting pockets on the blocks' tops
  are painted.
- The pieces rest by their plan, not by balance: a few would shift in life.

## Texture set

- **Files:** four 1024² PNGs: two albedos, the ORM and the normal map.
- **Density:** the walls 64 texels/m; the heap from above 80, the plates 96, the
  sections 80 (deviations: the scrap is seen close and is the subject).
- **Layout:** every side of the walls as one picture with each block at its
  place, the heap from above, nine plates, eight sections and flat cells.
  `atlas.pad()` fills the rest.
- **The heap's picture is painted from the pile itself:** the generator asks
  `scrap.py` which piece is on top at each point, so a piece that a far tier
  drops is still there in its own colour and place.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples; weathering by
  `scripts/weathering.py`: runs from the walls' tops, a green foot outside,
  rust splashed up inside.
- **Relief:** the blocks' worn edges 22 mm, chips 30 mm, burnt holes 12 mm.
- **Mips:** levels 2, 3 and 4 rendered: the joints and lifting
  pockets fade from level 3; no colour crosses between regions.

## Glazing treatment

n/a: no glass.

## Variant list

- `rusty_scrap` (default): mostly rusted steel, about a quarter grey or bright.
- `mixed_bright`: newer offcuts, mostly grey, some rust.

## Night lighting

None, and no emission map: a scrap bay has no glazing and carries no lamp.

## Export

- One material, `romulokero_betoniharkko`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
  Both steps lay the pile afresh from one seed, about half a minute.
- **Facts sidecar:** `build.py -- facts`. The footprint is the bay's whole outline, its floor
  included, which is also the plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views, raised and eye-level ones at 3 m and 15 m; adjacent
tiers at the 75° distances; 200 m; mips 2–4; both variants;
signed volume of every loose solid of every exported tier;
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
paving running into the bay.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
