# ostoskarryt_rivi

## Style brief

Six shopping trolleys pushed together outside a food shop: galvanised wire
baskets nested nose into back, plastic handles, slanting legs on castors. Seen
from eye height at three metres, where one looks down into the open baskets.
Used daily and cared for. Generic: no chain's colours, no name on the handle.

## Category and secondary use

`props/shop_yard/`, a shop yard piece (CLAUDE.md, Props, Shop yard pieces). It
also suits a works canteen or a wholesale yard.

## Footprint

- **Plan bounds** (`LOD0`): 0.60 x 2.17 m, height 1.00 m; every tier has the
  same.
- **Ground contact** (the sidecar's footprint): the rectangle round the
  castors, 0.59 x 2.00 m.
- **Against the 1.8 m figure:** the handles stand at the hip, 0.985 m.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds.
- **Front:** the handles, toward Blender's `−Y`; the noses point to `+Y`.
- **Parameters** (`scripts/ostoskarryt.py`): each trolley 1.02 m long, the
  next 0.23 m further on (`PITCH`); six in the row (`ROW`).
- **Method:** disjoint closed solids in one mesh. The first basket and the
  last nose are open tubs of thin closed walls; between them each basket shows
  the part that the one behind leaves free. The wire is painted on both faces
  over a dim gap; handles, their arms, legs, chassis and castors are real.
- **No cutout:** the lattice is opaque, as the class requires.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 800 | 800 | open baskets, lifted flaps, six handles with arms, all legs, castors with six or eight sides |
| `LOD1` | 196 | 200 | one hull with an open well at the front, six handles, legs as four-sided slivers, no arms |
| `LOD2` | 140 | — | the hull closed, its well painted, six handles, every front leg and alternate rear ones |

`LOD0` uses its whole ceiling: about a hundred triangles a trolley, half of
them in the running gear, which is what keeps the row from reading as a block.
`LOD2` saves 56 triangles over `LOD1`.

## LOD review

The consumer switches by screen size, at about 1.8 and 4 times the largest
dimension: 3.9 m to `LOD1` and 8.7 m to `LOD2`. Adjacent tiers were compared
at those distances at a 75° vertical FOV, 1920x1080, eye height 1.6 m,
oblique, from the handle side.

- **`LOD0`/`LOD1`:** the wells between the handles close; the lattice, handles
  and legs hold.
- **`LOD1`/`LOD2`:** the front well turns from real to painted and reads
  slightly lighter; half of the rear legs go among the others.
- **`LOD2` at 17 m:** the grey row, coloured handles and thin legs still read.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

104 of 800 triangles on `LOD0` are hidden in the validator's sampled test (13
%), mostly basket faces inside the next basket and flaps under it; none on the
other tiers. They are parts of separate closed solids that nest as the real
trolleys do.

## Known simplifications

- **Painted, not modelled:** the wire, the child seat's slots.
- **Left out:** coin locks and their chains, the lower tray.

## Texture set

- **Size and density:** one 512 atlas, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last, shared by the trolley family and written into each
  piece's `export/`. Generator: `scripts/ostoskarryt.py`, on
  `yard_timber.Sheet`; 492 of 512 rows used, regions 4 px apart.
- **Density deviation:** the wire lattice needs far more than 64 texels/m:
  basket sides, noses, handles and legs 256, the flap 224, wheels 384, the far
  tiers' whole rows 160, the basket floor and the sign 128. The shelter's far
  rows are at 64 and its roof at 52.
- **Relief** (`atlas.normal_map()`, OpenGL): the wires over the gaps, the
  seat's slots, the roof's ribs.
- **Weathering** (`scripts/weathering.py`, moderate): dirt and a trace of
  rust; the gaps stay clean.
- **Mips:** the whole atlas was forced to mips 2 to 4: mip 2 on `LOD1` at 8.7
  m keeps the lattice, mips 3 and 4 on `LOD2` at 17 m fade it to an even mid
  grey without darkening the row. Flat patches map to one point and never
  leave mip 0.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the normal
  map both variants share; ORM and normal are identical in both pieces of the
  family. No emission.

## Variant list

Two, the handles' plastic; the metal is the same:

- `green_handle` (default): a muted green (62, 104, 74).
- `grey_handle`: (96, 101, 106).

`variants.png` is a day-only row of both: the piece has no light.

## Export

One material, `ostoskarryt_rivi`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1, traced in each GLB. The PNGs are external, each
image a `uri` without a `bufferView`. The tiers reference `green_handle`;
`grey_handle` swaps that one file. Exported by `asset_build.export_all()`:
GLB, +Y up, keep original textures, no cameras or lights. The facts sidecar
(version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 scripts/ostoskarryt.py export props/shop_yard/ostoskarryt_rivi
blender --background --python props/shop_yard/ostoskarryt_rivi/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shop_yard` without a FAIL.
- **Solids:** the signed volume of every loose solid in every exported tier is
  positive, so none faces inward.
- **Six views** beside the 1.8 m figure, and a raised corner.
- **LOD pairs and mips** as under LOD review and Texture set; the previews
  looked at.
- **Critique rounds:** the gaps were too dark and the seats too coloured at 3
  m; the end castors were too coarse; the far tiers' legs read as skis; the
  painted well was too light.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, and how the piece meets its paving.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
