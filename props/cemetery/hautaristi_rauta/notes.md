# hautaristi_rauta

## Style brief

An old wrought-iron cross with pointed ends on a rough stone block, black paint
rusting a little, low ground cover before it.

## Category and secondary use

`props/cemetery/`, a cemetery piece (CLAUDE.md, Props, Cemetery pieces). No
secondary use.

## Footprint

- **Plan bounds** (`LOD0`): 0.74 x 0.58 m, 1.24 m high (glTF x -0.370..0.370, z
  -0.290..0.290). Every tier has the same.
- **The sidecar's footprint** is that rectangle: beds and stones together.
- **Against the 1.8 m figure:** it reaches the lower chest.

## Construction

- **Pivot:** on the ground at the centre of `LOD0`'s plan bounds.
- **Front:** the written faces, toward Blender `-Y`, exported `+Z`.
- **What stands there:** wrought-iron cross on a stone block, 0.58 m wide; its bed: ground cover.
- **The same grave** as in the family's rows, one step finer from `LOD1` on, since a
  single stone changes tier at a few metres.
- **Base stone:** none; it stands in the lawn. **Bed:** 22 mm of soil with low plants; no ground plate.
- **Method:** closed solids that run a few millimetres into each other
  (`scripts/hautakivet.py` on `scripts/yard_timber.py`'s `Prop`), no booleans; a
  stone is a front outline stitched to a back one that may have fewer corners.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 94 | 100 | block, two bars with forged points, the bed with its plants |
| `LOD1` | 34 | 37.5 | block, two bars, the bed one low hip |
| `LOD2` | 20 | 22.5 | the block a wedge, each bar four triangles, the bed four |
| `LOD3` | 16 | 15 | as `LOD2`, the block four triangles |

The ceilings are the class's guide for a single stone, about a quarter of a row's. `LOD3`
is one over it: two bars, a block and a bed of four each.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the largest
dimension: 2.2, 5.0 and 9.9 m. Reviewed there at 75° vertical FOV at 1080p's pixel
scale, raised 38°, under one sun.

- **`LOD0`/`LOD1`, 2 m:** the cross loses its points, and the bed becomes one low
  hip.
- **`LOD1`/`LOD2`, 5 m:** the block's top falls away behind its front.
- **`LOD2`/`LOD3`, 9 m:** the block's front is two faces that take the sun a little
  differently; a faint diagonal shows on it.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

28 of `LOD0`'s 94 triangles are hidden in the validator's sampled test: the plants'
undersides in the soil. They are closure faces of separate closed solids, kept.

## Known simplifications

- **Painted, not modelled:** inscriptions as uneven strokes that form no letters, the
  small plain cross on some faces, split rims, flowers and leaves.
- **Not modelled:** lanterns, vases, edging stones, the lawn and the path.

## Texture set

- **Size and density:** one 512 atlas for the eight pieces of the family, painted by
  `scripts/hautakivet.py` and written into each piece's `export/` under its name.
  96 texels/m, not the catalog's 64: a stone's face is under a metre wide and is
  passed at arm's length, and at 64 its inscription is two rows of blots.
  Supersampled at `atlas.SS` = 4, `atlas.pad()` last, regions 7 px apart; 423 of the
  512 rows are used.
- **Regions:** a written face for each stone type, its base stone's front under it; a
  cut face for each of six granites, for backs, sides and tops; the lying stone; iron;
  five beds from above.
- **Relief** (`atlas.normal_map()`, OpenGL): polished faces flat, cut and split faces
  uneven by 1–3 mm, strokes cut 1.5 mm, a 2 mm arris round a face, leaves and
  flowers 10–16 mm.
- **Roughness:** polished granite 0.22–0.34, cut 0.78–0.84, natural 0.88, iron 0.62,
  soil 0.96, leaves about 0.8. No metal: the iron is painted.
- **Weathering** (`scripts/weathering.py`, moderate): a green film and splash at the
  foot, faint rain runs and lichen on the cut and the old faces; polished faces stay
  clean but for the splash.
- **Mips:** the whole atlas at mips 2 and 3 on the rows' `LOD2`, raised, at 16 to 27 m under a
  30° lens: no colour leaks; at mip 3 the inscriptions blend into the stone.
- **Unique textures:** 3 PNGs at 512, the same three in all eight pieces. No emission.

## Variant list

One: `mixed_granite`, grey, black, red and dark granite as each stone's own. The
mixture is the row's, so a second colouring would only shuffle it.

## Export

One material, `hautaristi_rauta`, on every tier: albedo to `baseColorTexture`, ORM to
`metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture` at scale
1. The PNGs are external, each image a `uri` without a `bufferView`. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or lights.
The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 scripts/hautakivet.py export props/cemetery/{hautarivi,hautakivi,hautaristi}_*
blender --background --python props/cemetery/hautaristi_rauta/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_cemetery` without a FAIL; its one
  WARN is the sidecar's `source.dirty`, until it is rewritten from the committed tree.
- **Solids:** every solid of every tier closed and outward, no triangle without UV area,
  every tier's plan bounds `LOD0`'s.
- **Front, rear, top and raised views** (the sides only obliquely), and the family beside a 1.8 m figure.
- **LOD pairs and mips** as under LOD review and Texture set.
- **Reimported** tiers face `-Y` in Blender and stand on `z = 0`.

Pending in the consumer: placement in the churchyard, switch and cull distances, its
own mip generation and filtering, frame time with several hundred rows.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
