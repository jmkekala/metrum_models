# hautarivi_uurna

## Style brief

Five urn graves side by side in a Finnish churchyard: small low stones, one a
natural stone and one lying, closer together than coffin graves, each with a
small planted bed. Weathered and cared for.

## Category and secondary use

`props/cemetery/`, a cemetery piece (CLAUDE.md, Props, Cemetery pieces). No
secondary use.

## Footprint

- **Plan bounds** (`LOD0`): 4.22 x 0.74 m, 0.61 m high (glTF x -2.110..2.110, z
  -0.370..0.370). Every tier has the same.
- **The sidecar's footprint** is that rectangle: beds and stones together.
- **Against the 1.8 m figure:** the stones end at the knee, the highest at 0.61 m.

## Construction

- **Pivot:** on the ground at the centre of `LOD0`'s plan bounds.
- **Front:** the written faces, toward Blender `-Y`, exported `+Z`.
- **Placement pitch: 4.50 m** along `X`, five graves of 0.90 m. The plan ends 0.140 m
  short of half of it at both ends, so rows laid at the pitch continue each other.
- **Depth:** 0.74 m; the lying stone sets the rear edge.
- **Graves,** left to right seen from the front:

| x (m) | Stands there | Height (m) | Bed |
| ---: | --- | ---: | --- |
| -1.79 | black urn stone, flat arch, base stone | 0.54 | red summer flowers |
| -0.88 | small natural stone | 0.46 | ground cover |
| -0.02 | lying dark stone, its written face sloping up from 0.12 to 0.26 m | 0.26 | silver-leaved plants |
| 0.91 | red urn stone, shallow peak, base stone | 0.58 | two clipped evergreen cushions |
| 1.81 | grey urn stone, sawn top, base stone | 0.61 | heather |

- **Base stone:** 0.12 m high and 0.10 m wider and deeper than its stone; an upright
  without one stands in the lawn. **Bed:** 22 mm of soil with plants to 0.05–0.19 m;
  no ground plate.
- **Method:** closed solids that run a few millimetres into each other
  (`scripts/hautakivet.py` on `scripts/yard_timber.py`'s `Prop`), no booleans; a
  stone is a front outline stitched to a back one that may have fewer corners.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 286 | 400 | every stone's outline on both faces, base stones, beds with their plants |
| `LOD1` | 90 | 150 | outlines on the front, a whole top and an upright back; base stones painted on the foot; beds four triangles each |
| `LOD2` | 68 | 90 | front and top whole, the back falling from the top's rear edge to the front's foot; outlines one corner simpler |
| `LOD3` | 60 | 60 | as `LOD2` with four-cornered outlines; beds of plain green gone; five separate stones |

Kept well under the ceilings on `LOD0` to `LOD2`, since several hundred rows may
stand in one view. On `LOD0` about half the triangles are the beds'; keeping the base
stones' ledges on `LOD1` would cost eight triangles a stone.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the largest
dimension: 7.6, 16.9 and 33.8 m. Reviewed there at 75° vertical FOV at 1080p's pixel
scale, from eye level (1.6 m), raised 38° and raised 25° from behind, under one sun.

- **`LOD0`/`LOD1`, 7.6 m:** the base stones' 5 cm ledge goes, so three stones stand
  about 5 px narrower a side at the foot, their colour kept; the evergreen cushions
  go flat. The most visible change of the four tiers.
- **`LOD1`/`LOD2`, 17 m:** arch and boulder become shallow peaks; hardly visible.
- **`LOD2`/`LOD3`, 34 m:** the natural stone's plain green bed goes into the lawn's
  colour.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

59 of `LOD0`'s 286 triangles are hidden in the validator's sampled test: the plants'
undersides in the soil, the stones' feet in their base stones. They are closure faces of separate closed solids, kept.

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

One material, `hautarivi_uurna`, on every tier: albedo to `baseColorTexture`, ORM to
`metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture` at scale
1. The PNGs are external, each image a `uri` without a `bufferView`. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or lights.
The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 scripts/hautakivet.py export props/cemetery/{hautarivi,hautakivi,hautaristi}_*
blender --background --python props/cemetery/hautarivi_uurna/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_cemetery` without a FAIL; its one
  WARN is the sidecar's `source.dirty`, until it is rewritten from the committed tree.
- **Solids:** every solid of every tier closed and outward, no triangle without UV area,
  every tier's plan bounds `LOD0`'s.
- **Six views,** and the family beside a 1.8 m figure.
- **LOD pairs, field and mips** as under LOD review and Texture set.
- **Reimported** tiers face `-Y` in Blender and stand on `z = 0`.

Pending in the consumer: placement in the churchyard, switch and cull distances, its
own mip generation and filtering, frame time with several hundred rows.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
