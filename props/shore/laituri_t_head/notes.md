# laituri_t_head

## Style brief

The ready-made dock of a 1970s–90s lakeside cottage: a narrow walkway out to
a broader head to sit and swim from, boards on a framed underside, the head
on four galvanised pipes that stand up through its corners with dark caps,
and a steel ladder with tall hoops on the lake edge. Treated timber, worn
along the walkway and towards the ladder. Generic: no manufacturer's system.

## Category and secondary use

`props/shore/`, a shore piece (CLAUDE.md, Props, Shore pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 3.00 x 7.20 m (glTF x -1.500..1.500, z
  -7.200..0.000), y -1.850..1.070. The ladder sets the outer 0.10 m. Every
  tier has the same plan bounds.
- **Deck outline** (the sidecar's footprint): a T, the walkway 1.20 x 4.90 m
  and the head 3.00 x 2.20 m, ending 7.10 m out.
- **Against the 1.8 m figure:** the hoops reach the hip, 0.92 m over the
  deck; the pipes the shin; the head seats two or three.

## Construction

- **Pivot:** on the shore line at the middle of the root, on the ground at
  the shore edge. In Blender the dock runs toward `+Y`; nothing lies behind
  `y = 0`.
- **Front:** none authored; the class's frame alone gives its direction.
- **Deck height:** top 0.150 m over the ground at the shore edge, level, no
  step. The consumer sets the height over its own water.
- **Piles:** four pipes, 0.10 m round, at x ±1.43 and 5.00 and 7.02 m out;
  feet at y -1.850, tops 0.30 m over the deck. The walkway is a framed panel
  hung between the bank and the head, without piles of its own.
- **Ladder:** x 0.55, 0.44 m wide, 40 mm rails standing 60 mm off the lake
  edge, down to y -1.250 (1.0 m under a water 0.40 m below the deck); five
  flat steps from y -0.10, 0.27 m apart.
- **Parameters** (`laituri_t_head_atlas.py`): boards 117 x 28 mm on a 125 mm
  pitch, 8 mm gaps, 20 mm over the frame; frame timbers 148 x 48 mm; an open
  joint of 12 mm between walkway and head.
- **Method:** closed solids that run a few millimetres into each other
  (`scripts/laituri.py` on `scripts/yard_timber.py`'s `Kit`), no booleans.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 576 | 600 | boards as two slabs, eleven frame timbers, pipes eight-sided with broken arrises, round hoops, five steps |
| `LOD1` | 224 | 250 | each frame one solid, pipes five-sided, rails three-sided with cut corners, four steps |
| `LOD2` | 120 | 120 | pipes three-sided, the hoops square, no steps |
| `LOD3` | 48 | 48 | each deck one solid with its frame painted; each pipe and each ladder rail four triangles |

The ladder takes 244 of `LOD0`'s triangles: it is the one part that stands
against the sky. On `LOD3` a pipe or rail is a three-sided bar that runs out
to a point at its foot; its top and foot stay.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the
largest dimension: 13.0, 28.8 and 57.6 m. Reviewed there at 75° vertical FOV,
1920x1080, faces culled from behind, with a water plane 0.40 m under the
deck: from over the water at 1.35 m height oblique, from the side and end-on,
raised 30°, from the shore at 1.6 m and raised over the shore, under two sun
directions.

- **`LOD0`/`LOD1`, 13 m:** the hoops' bends coarsen and the lowest step, a
  metre under water, goes.
- **`LOD1`/`LOD2`, 29 m:** the steps go; one of them shows over the water, a
  line under a pixel thick.
- **`LOD2`/`LOD3`, 58 m:** a hoop's landward leg goes, about half a pixel
  wide; the outer leg is widened to 60 mm to stand in for both. Pipes, caps,
  joint and frame hold.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

68 of `LOD0`'s 576 triangles are hidden in the validator's sampled test: the
frame timbers' tops against the boards and the ends of steps in the rails.
They are closure faces of separate closed solids, kept.

## Known simplifications

- **Painted, not modelled:** the gaps between the boards and their ends along
  the sides, screws, knots, the pipes' caps.
- **Not modelled:** the brackets between pipes and frame, foot plates on the
  bed. The pipes pass through the deck's corners.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last, regions 5 px apart.
  Generator: `laituri_t_head_atlas.py` on `scripts/laituri.py`.
- **Regions:** the deck from above, a strip that wraps in U on 64 boards in 8
  m; the board ends and the far tier's side on the same pitch, so gaps run
  on down the edge; the frame timber; two pipes opened out, foot to top; the
  ladder's steel; flat patches for sawn ends.
- **Relief** (`atlas.normal_map()`, OpenGL): 8 mm gaps between boards,
  crowned boards; steel is flat.
- **Weathering** (`scripts/weathering.py`, moderate): boards bleached and
  their stain worn off along the walkway and towards the ladder, a little dirt
  and green toward the edges. A pipe darkens from y -0.08 to -0.32 and carries
  a thin green film about y -0.24, 0.23 to 0.47 m under the deck, soft enough
  for the consumer's own water level.
- **Mips:** the whole atlas at mips 2 and 3 on `LOD1` at 29 m and `LOD3` at
  58 m: no leaks, the board lines blend evenly.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two, in the timber of a round-log cottage and its sauna; pipes and ladder are
the same on both:

- `brown_treated` (default): brown pressure-treated timber, deck (114, 94,
  71), worn (134, 119, 98), frame (96, 78, 57).
- `silvered`: the same left to go silver grey, deck (139, 136, 128).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `laituri_t_head`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri` without
a `bufferView`; the validator checks this on every tier. The tiers reference
`brown_treated`; `silvered` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or
lights. The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/shore/laituri_t_head/laituri_t_head_atlas.py export
blender --background --python props/shore/laituri_t_head/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone. In `preview.png` and `variants.png` the studio floor
lies at the piles' feet, since a floor at the pivot would hide them.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shore` without a FAIL or
  WARN, the sidecar written from a clean tree.
- **Six views** and both raised corners; the dock at a shore with a water
  plane 0.40 m under the deck and the 1.8 m figure on it, both variants.
- **LOD pairs and mips** as under LOD review and Texture set.
- **Critique round:** the timber was too orange; `LOD2`'s hoops had folded
  into tall points and are square now; `LOD3`'s painted frame was darker than
  the modelled one.

Pending in the consumer: the dock's height over its water, the lake bed's cut
through the piles, how the bank meets the root, switch and cull distances,
its own mip generation and filtering.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
