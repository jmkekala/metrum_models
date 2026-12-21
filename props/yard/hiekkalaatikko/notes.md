# hiekkalaatikko

## Style brief

A family sandbox: a square of two boards on edge, a broad ledge all round to
sit on, sand heaped and dug below the rim, and the slatted lid that keeps
cats and leaves out, now leaning against one side. A bucket, a turned-out
sand cake and a child's spade say what it is for. Painted like the house,
its ledge left in bare wood and worn. Generic: no manufacturer's design.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 2.18 x 1.80 m (glTF x -1.089..1.089, z
  -0.900..0.900), height 0.734 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the box, 1.76 x 1.76 m under
  its ledge. The lid's lowest slat also touches the ground, 0.32 m outside
  the ledge on the `+X` side, and is not part of it.
- **Heights:** ledge 0.28 m; the sand 0.20 m on average at the frame, about
  0.08 m below the rim, its heap level with the ledge; the lid's top 0.55 m;
  the spade's handle 0.73 m, the highest point.
- **Against the 1.8 m figure:** the ledge is mid-shin on the figure and a
  seat for a 1.1 m child.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, the leaning lid
  included, so 0.19 m from the box's middle toward the lid.
- **Front:** none. The lid leans on Blender's `+X` side.
- **Parameters** (`hiekkalaatikko_atlas.py`): ledge `R` 0.90 m outside, 0.15
  m wide, 28 mm thick with a 20 mm lip; lid six slats of 115 x 22 mm, 16 mm
  apart, on two battens, 1.70 x 0.77 m, leaning at 42°. `check_layout()`
  holds the lid's weight outside the ledge it rests on, so it stands by
  itself.
- **Method:** the sides, the ledge, the inner faces and the sand's surface
  are one closed solid, the sand's uneven edge cut into the inner faces
  (`sand_z()` gives its height on every tier). The lid's boards, bucket,
  sand cake and spade are closed solids of their own, the last three set a
  little into the sand.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 370 | 800 | six slats on two battens; the sand on a 6 x 6 grid; hollow ten-sided bucket |
| `LOD1` | 188 | 200 | the lid one slab on its battens; the sand 3 x 3; bucket and spade simpler |
| `LOD2` | 114 | — | the lid a slab alone; the ledge's lip painted; the sand 2 x 2; the bucket's mouth flat |

`LOD0` spends its triangles on the slats, which show light between them, and
the heaped sand. Bucket, cake and spade stay on every tier, as the switches
are near.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 4 m to `LOD1` and 8.7 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 4 m,
`LOD1`/`LOD2` at 8.7 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the light between the lid's slats turns to painted dark
  lines; the board count and the outline hold.
- **`LOD1`/`LOD2`:** the lip's thin shadow and the spade's cross handle go.
- **100 m:** the pale sand square in its darker frame with the red lid at
  one side reads alike on both tiers.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

Up to a tenth of a tier's triangles are hidden in the validator's sampled
test (30 of 370 on `LOD0`): the feet of the bucket, cake and spade in the
sand, and the battens' faces against the slats. They are closure faces of
separate closed solids, none vertical and large.

## Known simplifications

- **Painted, not modelled:** the joint between the two side boards, nails,
  the ledge's mitres.
- **Left out:** corner posts, the bucket's bail, a ground sheet under the
  box. The box's underside is one dark face on the ground.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `hiekkalaatikko_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the sand from above, two versions each of the side and the
  ledge (alternating round the box), the inner face, the lid's face for the
  far tiers, the bucket's wall; strips for slat, batten and spade shaft. The
  layout fills 186 of 512 rows; the class's sheet size is kept.
- **Relief** (`atlas.normal_map()`, OpenGL): side boards 14 mm in front of
  the joint between them, boards crowned with grain, the sand's lumps 3 mm.
- **Weathering** (`scripts/weathering.py`, moderate): soil splash and a
  green film at the foot, ledge bleached and worn along the grain, paint
  worn off the slats' edges; the sand darker and damp where it is dug.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 8.7 m: the lid's board
  lines soften, nothing leaks between sand and ledge.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two, in the paints of the houses it stands behind:

- `red` (default): red sides and lid (126, 54, 44), ledge (138, 112, 84).
- `brown`: dark brown sides and lid (92, 64, 47), ledge (124, 94, 66).

Sand (174, 159, 134), the blue bucket and the ochre spade are the same in
both, muted.

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `hiekkalaatikko`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `red`; `brown` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/hiekkalaatikko/hiekkalaatikko_atlas.py export
blender --background --python props/yard/hiekkalaatikko/build.py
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
- **Critique round:** the ledge was as pale as the sand and is darker; the
  sand looked like camouflage and is smoother, its heap higher; the painted
  gaps on the far tiers' lid were too heavy; the spade handle had red ends.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
