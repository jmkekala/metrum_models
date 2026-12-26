# rengaspainepiste

## Style brief

A modern tyre air station for a fuel station's forecourt: a free-standing
painted steel column on a low concrete foot, its raked head carrying a large
display and three keys, a black hose in loose loops on one side and a small
water can on the other. The sign is a tyre pictogram and the word `ILMA`. It
stands 0.6–1 m from a parked car. No brand and no other text.

## Category and secondary use

`props/shop_yard/`, a shop yard piece (CLAUDE.md, Props, Shop yard pieces),
for a fuel station; it also suits a car wash or a tyre shop.

## Footprint

- **Plan bounds** (`LOD0`): 0.60 x 0.46 m, height 1.50 m, the same on every
  tier: the foot sets them, and hose and can hang within its outline.
- **Ground contact** (the sidecar's footprint): the foot, 0.60 x 0.46 m with
  its corners cut 0.03 m.
- **Column:** 0.42 x 0.35 m, a little under the 0.45 m asked, so that hose and
  can fit within 0.60 m.
- **Against the 1.8 m figure:** the keys are at 1.09 m and the display's middle
  at 1.29 m, chest height; the column's top is at the shoulder.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds.
- **Front:** the display and the sign, toward Blender's `−Y`; the hose at
  `+X`, the can at `−X`.
- **Column:** one closed loft, its upright edges rounded to 55 mm, the front
  leaning back 0.11 m from 1.00 m up, the top edge eased.
- **Hose:** one 22 mm strand from its gland, over the hook twice and up to the
  holster, so that three loops of different length hang. Their plane is turned
  26° toward the front, and they show as loops from there. The lowest point is
  0.28 m up, 0.20 m over the foot.
- **Method:** disjoint closed solids in one mesh, each running a few
  millimetres into its neighbour; no boolean. `check_layout()` keeps the hose
  clear of the column and inside the foot's outline.
- **Parameters:** `rengaspainepiste_atlas.py` (`CX`, `CY`, `LEAN`, `HOOK`,
  `YAW`, `LOOPS`, `HOLSTER`, `CAN`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 626 | 800 | rounded edges, the display's housing, the whole hose, hooks, gland, chuck, the eight-sided can |
| `LOD1` | 200 | 200 | cut edges, a three-sided hose on the same course, holster, a square can with spout and handle |
| `LOD2` | 94 | — | front edges cut, one thick strand round the loops' outline and up to the holster, the can a box |

The hose takes 316 of `LOD0`'s triangles. `LOD2` saves 106 over `LOD1`.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the largest
dimension: 2.7 m to `LOD1`, 6 m to `LOD2`, and 12 m as a far check. Adjacent
tiers were compared there at a 75° vertical FOV and 1920x1080 pixels, face-on,
oblique from the hose's and the can's side, and raised.

- **`LOD0`/`LOD1` at 2.7 m:** the edges go from round to cut, the hose's loops
  turn angular, and the third loop, the hooks and the display's housing go.
- **`LOD1`/`LOD2` at 6 m:** the two strands become one, the holster merges
  into it, and the can loses its spout and handle.
- **`LOD2` at 12 m:** column, dark head, sign, hose outline and green can read
  as on `LOD0`.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

In the validator's sampled test 67 of 626 triangles on `LOD0`, 24 of 200 on
`LOD1` and 6 of 94 on `LOD2` are hidden: the column's bottom on the foot, the
head's face behind the display's housing, and the ends of hooks, holster,
handle and spout inside their neighbours. They are closure faces of separate
closed solids and are kept.

## Known simplifications

- **Painted, not modelled:** the keys, the display's segments, the sign, the
  service cover and its lock, the rear door with its louvres and handle.
- **Both sides share one picture,** so it carries no lettering or marks of the
  hose.
- **Left out:** the chuck's lever and gauge, and the can's opening.

## Texture set

- **Size and density:** one 512 atlas, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last, regions 6 px apart. Generator:
  `rengaspainepiste_atlas.py`, on `yard_timber.Sheet`.
- **Density deviation:** the front at 256 texels/m, sides, back and can 160,
  the rest 128, over the usual 64: the piece stands at arm's length and its
  sign and display are small.
- **Relief** (`atlas.normal_map()`, OpenGL): the display's bezel 4 mm, keys
  5 mm, sign plate 2 mm, panel joints and louvres 3 to 6 mm deep, the can's
  ribs 3 mm.
- **Display:** dark matte-gloss, sRGB (31, 35, 37), roughness 0.22, with
  unlit neutral segments; no emission and not treated as glazing.
- **Weathering** (`scripts/weathering.py`, light): dust and specks at the
  foot, faint runs, chalked paint, a little rust at the base.
- **Mips:** the whole atlas was forced to mip 1 on `LOD1` at 2.7 m and to mips
  2 and 3 on `LOD2` at 6 and 12 m. Mip 2 keeps the word readable; mip 3
  blurs it and the segments but keeps sign, display and head as clear
  fields. No colour leaks between regions.
- **Unique textures:** 5 PNGs at 512: three albedos, one ORM, one normal map.

## Variant list

Three on the same geometry. The owner approved three on 2026-12-26 as an
exception to the 1–2 rule.

- `blue_grey` (default): blue-grey paint (83, 97, 111), a light sign plate.
- `red`: muted red paint (126, 57, 50), a light sign plate.
- `light_grey`: light grey paint (156, 159, 157), a dark sign plate with light
  artwork, for contrast.

Hose, can, dark head and concrete are the same in all.

## Export

One material, `rengaspainepiste`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal to `normalTexture` at scale 1. The PNGs are external, each image a
`uri` without a `bufferView`. Exported by `asset_build.export_all()`: GLB, +Y
up, keep original textures, no cameras or lights. The facts sidecar (version
4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 props/shop_yard/rengaspainepiste/rengaspainepiste_atlas.py export
blender --background --python props/shop_yard/rengaspainepiste/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shop_yard` without a FAIL.
- **Solids:** the signed volume of every loose solid in every exported tier is
  positive, so none faces inward.
- **Bindings** traced in each GLB.
- **Views** beside the 1.8 m figure: front, back, both sides, top, raised
  corner and eye level.
- **LOD pairs and mips** as under LOD review and Texture set; the previews
  looked at.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, and how the foot meets its paving.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
