# lautapaketit_rivi

## Style brief

A sawmill's finished goods waiting on the yard: ten stacks of sawn board
packages (*lautapaketit*) lying front to rear on square bearers, two or three
high, as they stand by the drying kiln of a Finnish sawmill of the 1990s and
later. Thirteen of the twenty-five packages are wrapped in white film, open at
the ends so the boards show; the others are bare and strapped. The wrap
carries no print. The stacks stand in groups of four, three and three with
narrow aisles between, their heights uneven and their ends not quite in line.

The row is made to stand alone or in rows. Its heights and wrapped packages
follow no symmetry and its front and rear are different pictures, so two rows
end to end, the second turned round, do not repeat.

## Category and secondary use

`buildings/industrial/`, as part of a sawmill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 12.40 × 4.80 × 3.48 m |
| A package | 1.11–1.17 × 4.4–4.8 × 1.05 m, a top one 0.63–1.10 m high |

The first and the last stack set the sides, packages in several stacks the
front and the rear. Beside a 1.8 m figure a stack of three is a little under
twice its height. The pivot is at ground level on the plan's centre, on every
tier.

## Story height

n/a: stacked goods have no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door. The facts sidecar's `doors` is empty. The boards carry the scale:
0.11–0.17 m wide, 0.04–0.06 m thick.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart (`scripts/mill_build.py`),
tested on every tier with each solid's signed volume and closed edges.
`facade_atlas.py` names every package: its place, height, wrap, boards and how
far each end stands back.

- `LOD0`: a box a package, some up to 0.45° askew, on three bearers 0.12 m
  wide and 0.10 m high under each group. The first and last stacks stand
  square, on the plan's sides.
- `LOD1`: the same boxes, square and down to the ground; the bearers are gone.
- `LOD2`: one box a stack, its sides still a picture a package.
- `LOD3`: one block a group with a stepped top, the aisles between the groups
  open.

The bearers between two packages are painted on every tier. No side is
authored as the front.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 408 | 12,000 |
| `LOD1` | 300 | 4,000 |
| `LOD2` | 240 | 1,500 |
| `LOD3` | 124 | 500 |

Twelve a package and twelve a bearer on `LOD0`.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique, from the side and from behind, by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 12.4 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 22 m |
| `LOD1` → `LOD2` | 70 m | 50 m |
| `LOD2` → `LOD3` | 120 m | 99 m |

- `LOD0` → `LOD1`: the light under the packages goes; at 22 m the row is about
  430 px wide and the bearers' gap about 3 px.
- `LOD1` → `LOD2`: the ends of a stack line up, so the small shadows under a
  proud package go.
- `LOD2` → `LOD3`: the gaps inside a group are painted, and two neighbours of
  nearly one height share the lower one.
- Each step changes the mean by about 1 % or less.

Not measured in a consumer.

## Interior geometry

The validator counts 69 of `LOD0`'s 408 triangles (16.9 %) and 60 of `LOD1`'s
300 as hidden: tops and undersides of packages lying on one another, 2 mm to
0.09 m apart. They close each solid. `LOD2` and `LOD3` have none.

## Known simplifications

- Boards, straps, film and the bearers between packages are painted; the
  film's border over a wrapped package's ends is flat.
- The long sides use four pictures, two bare and two wrapped; the narrow gaps
  hide most of them.
- The top of a package below another shows the upper one's picture on the few
  centimetres that stand out.

## Texture set

- **Files:** three 1024² PNGs: the albedo, the ORM and the normal map.
- **Density:** 64 texels/m throughout.
- **Layout:** the whole front, the whole rear and the whole plan as one picture
  each, four long sides, and flat patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/sawn_timber.py`, shared with
  `puutavarakuivaamo_kolme_kammiota`, on `scripts/atlas.py` at 4 × 4 samples;
  weathering by `scripts/weathering.py`: dust on top, a little splash at the
  foot.
- **Relief:** board ends at slightly different depths, the gaps between boards,
  the film's folds of a few millimetres.
- **Mips:** levels 2, 3 and 4 rendered on `LOD2`: no leak between regions. The
  boards stay apart to mip 2, wrapped and bare packages to mip 4.

## Glazing treatment

n/a: no glass.

## Variant list

- `pale_boards` (the only one): fresh sawn spruce and pine, white film. Goods
  have no colour scheme to follow.

## Night lighting

None, and no emission map: stacked goods have no glazing and carry no lamp.
They are lit by whatever stands near them.

## Export

- One material, `lautapaketit_rivi`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the row's outline,
  which is also the plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views and raised and eye-level ones; adjacent tiers at both
sets of distances by day and night; mips 2–4; signed volume and edge winding of
every exported tier (all solids closed and facing outward); two rows end to
end, the second turned round; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
