# pihapoyta

## Style brief

The timber picnic table of every other back yard: five broad boards for the
top, two for each bench, all on a pair of A-frames that carry both, so table
and seats are one piece. Simple sawn timber, stained brown or left
pressure-treated, worn along the grain where arms and trousers rub. Generic:
the common carpenter's pattern, no manufacturer's design.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 1.80 x 1.50 m (glTF x -0.900..0.900, z
  -0.750..0.750), height 0.750 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the hull of the four feet,
  1.29 x 1.31 m.
- **Heights:** top 0.75 m, seats 0.45 m. Top 1.80 x 0.73 m, seats 0.29 m
  deep with 0.10 m of open air between seat and top in plan.
- **Against the 1.8 m figure:** the top is just over mid-thigh, the seat at
  the knee.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, which is the
  table's middle.
- **Front:** none. The length runs along Blender's X.
- **Parameters** (`pihapoyta_atlas.py`): boards 138 x 40 mm, 10 mm apart;
  legs and bearers 95 x 45 mm; A-frames at `x` ±0.62 m, a leg's axis from
  0.60 m out at the ground to 0.25 m under the top.
- **Method:** every board is a closed solid (`yard_timber.Kit.board()`). The
  legs stand in one plane of each frame and the bearers beside them on the
  inside, overlapping by 2 mm, so no two faces lie in one plane; bearers and
  legs run 3 mm into the boards they carry. The feet are cut level at the
  ground.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 228 | 800 | every board, leg, bearer and brace |
| `LOD1` | 156 | 200 | the top and each seat one slab, its gaps painted |
| `LOD2` | 132 | — | the two diagonal braces gone |

The tiers are close together because the table is little more than its
boards: the open air between top and benches and under the seats is what
makes it read, and it stays open on every tier.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 3.3 m to `LOD1` and 7.2 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 3.3
m, `LOD1`/`LOD2` at 7.2 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the 10 mm gaps turn from slits into painted lines,
  slightly heavier in reverse sun.
- **`LOD1`/`LOD2`:** the braces under the top go; they lie in its shadow and
  are missed only from low in front.
- **100 m:** top, benches and the dark between them hold on both tiers.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

Up to a tenth of a tier's triangles (16 of 228 on `LOD0`) are hidden in the
validator's sampled test: the ends of legs, bearers and braces where they
enter the boards above them. They are closure faces of separate closed
solids.

## Known simplifications

- **Painted or left out:** the bolts through the frames are dark specks on
  the far tiers' slabs only; no parasol hole.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `pihapoyta_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips that
  wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the top and the seat from above for the far tiers' slabs;
  strips for two top boards, the seat board, the leg and the bearer. The
  layout fills 199 of 512 rows; the class's sheet size is kept.
- **Relief** (`atlas.normal_map()`, OpenGL): board arrises and crowns 3 mm,
  the painted gaps 2 mm.
- **Weathering** (`scripts/weathering.py`, moderate): upper faces bleached
  and a little dirty, stain worn off along the grain, a thin green film on
  legs and bearers.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 7.2 m: the board lines
  fade, nothing leaks.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two:

- `brown` (default): brown stain, boards (106, 80, 61) over darker frames
  (88, 66, 51).
- `green_treated`: pressure-treated timber, its green fading, boards (132,
  125, 98), frames (116, 112, 88).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `pihapoyta`, on every tier: albedo to `baseColorTexture`, ORM
to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `brown`; `green_treated` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/pihapoyta/pihapoyta_atlas.py export
blender --background --python props/yard/pihapoyta/build.py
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
- **Critique round:** the wear was too strong and pale on the boards; the
  brown was too orange and the treated green too yellow.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
