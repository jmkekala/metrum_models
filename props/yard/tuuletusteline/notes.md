# tuuletusteline

## Style brief

The airing frame of a Finnish back yard, where rag rugs are hung out and
beaten and the washing dries: two bent-tube hoops with washing lines between
them, a second bar under each top, and a slatted shelf for the basket
outside one. Two striped rag rugs hang over the hoops and one sheet on a
line, since the textiles are what the eye finds at a distance. Galvanised or
painted tube, used all year. Generic: no manufacturer's design.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 2.00 x 3.96 m (glTF x -1.000..1.000, z
  -1.978..1.978), height 1.819 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the hull of the hoops' four
  feet, 2.00 x 3.65 m. The lawn between them is open.
- **Heights:** hoops 1.80 m, the rug over them 1.82 m; second bars 1.50 m;
  shelf 0.78 m; the sheet's hem about 0.85 m.
- **Against the 1.8 m figure:** the lines hang at the top of the figure's
  head, in easy reach.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, the shelf
  included, so 0.12 m from the hoops' middle toward it.
- **Front:** none. The lines run along Blender's Y; the shelf is outside the
  `−Y` hoop.
- **Parameters** (`tuuletusteline_atlas.py`): hoops 3.60 m apart, tubes 48
  mm, bars 34 mm, five lines 0.40 m apart sagging 50 mm; shelf 1.40 x 0.27 m
  of four slats; rugs 0.72 and 0.66 m wide; a sheet 1.70 x 0.88 m, folded
  over its line.
- **Method:** closed solids from `yard_timber.Kit`: bars swept along bent
  paths, the rugs a folded section drawn across their width, the sheet a
  thin wedge in waves. The bars' ends run inside the legs, the lines' ends
  inside the top bars; two lines pass through the rugs that cover them.
- **Outline across tiers:** a six-sided and a three-sided tube are turned so
  that a corner always lies on the outside and on top, which keeps the plan
  bounds the same.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 572 | 800 | six-sided tubes bent in two steps, five lines, four slats on two arms, hollow rugs |
| `LOD1` | 198 | 200 | three-sided tubes, one bend step, the sheet's line alone, the shelf one board, hollow rugs |
| `LOD2` | 136 | — | square-cornered hoops, no lines, the rugs solid |

The two hoops with their bars take a little under half of `LOD0`, the lines
90. Both rugs, the sheet, the hoops, bars and shelf stay on every tier.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 7.1 m to `LOD1` and 15.8 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 7.1
m, `LOD1`/`LOD2` at 15.8 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** four of the five lines go; at 7 m each is under a
  pixel, a faint thread, and its shadow goes with it. The hoops' corners
  lose one bend step.
- **`LOD1`/`LOD2`:** the corners turn square, seen only face-on; the last
  line goes.
- **100 m:** rugs and sheet carry the prop, the tubes a faint outline, alike
  on both tiers.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

Up to a sixth of a tier's triangles are hidden in the validator's sampled
test (64 of 572 on `LOD0`, 22 of 136 on `LOD2`): bar ends inside the legs,
the tube under each rug, the rugs' inner folds and the shelf arms' tops.
They are parts and closure faces of separate closed solids.

## Known simplifications

- **Painted, not modelled:** the rugs' fringe and weave.
- **Left out:** pegs, line hooks, the feet's sockets in the ground.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `tuuletusteline_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the two rugs along their whole length, the sheet, the shelf
  from above; strips for the tube and the slat; patches for hems, cords and
  sawn ends. The layout fills 110 of 512 rows; the class's sheet size is
  kept.
- **Relief** (`atlas.normal_map()`, OpenGL): the rugs' ribs 2.5 mm; slats
  crowned.
- **Weathering** (`scripts/weathering.py`, moderate): dirt and a trace of
  rust on the tubes, slats greyed. The textiles are clean, just hung.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 15.8 m: the rugs' broad
  stripes hold, narrow ones blend.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two, the frame's finish; the textiles are the same:

- `galvanised` (default): weathered zinc, a dull light grey (138, 141, 139),
  nonmetallic as on the catalog's chain-link fence.
- `green`: painted tube (56, 78, 62).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `tuuletusteline`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `galvanised`; `green` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/tuuletusteline/tuuletusteline_atlas.py export
blender --background --python props/yard/tuuletusteline/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` without a FAIL or
  WARN, the sidecar written from a clean tree.
- **Six views,** both raised corners and eye level with the 1.8 m figure.
- **LOD pairs, distance and mips** as under LOD review and Texture set;
  `preview.png` and `variants.png` looked at.
- **Critique round:** the rugs' red and blue were too strong and are muted;
  the far tiers' rug was a thick block at the first switch, so it stays
  hollow on `LOD1`.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
