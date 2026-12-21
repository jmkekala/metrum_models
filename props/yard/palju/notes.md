# palju

## Style brief

A wood-fired hot tub, the round staved kind that stands on the lawn or
beside the sauna of a new Finnish detached house: a grey liner in a jacket
of upright staves with two steel hoops, a black box stove outside it with a
tall steel flue, and a two-tread step. Filled, with nobody in it: still,
dark water below the rim. Used and cared for, lightly weathered. Generic: no
maker's tub, no badge.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 2.41 x 2.15 m (glTF x -1.205..1.205, z
  -1.075..1.075), height 2.200 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the tub's round of 1.70 m,
  the stove, 0.60 x 0.45 m, 0.11 m outside it, and the step, 0.62 m wide and
  0.45 m deep, drawn as one outline.
- **Heights:** rim 1.10 m, water 0.95 m, stove 0.70 m, flue 2.20 m with its
  cap, treads 0.30 and 0.60 m.
- **Against the 1.8 m figure:** the rim comes to the waist, the flue ends
  0.40 m over the head.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, stove and step
  included; the tub's middle is 0.355 m toward `+X` and 0.225 m toward
  Blender `+Y` of it.
- **Front:** none authored. The step is on the Blender `−Y` side, the stove
  on `−X`, its door facing away from the tub.
- **Parameters** (`palju_atlas.py`): `R` 0.85, `H` 1.10, a liner lip 55 mm
  high standing 16 mm out of the staves, rim 75 mm wide, `WATER` 0.15 m
  below it; flue 0.15 m across in a 0.19 m guard up to 1.42 m; treads 0.24 m
  deep.
- **Method:** the tub and the flue are solids of revolution
  (`yard_timber.Kit.turned()`), the tub's one shell running over the rim and
  down to the water, so nothing is open. The stove is a box, the step a
  stair-shaped block with its back 50 mm inside the staves. All are closed
  solids standing on the ground.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 416 | 800 | 20 sides, the liner's lip over the staves, the flue's guard, two pipes from the stove, the treads' nosings |
| `LOD1` | 192 | 200 | 16 sides, the lip painted, the flue four-sided, no pipes, the step one block |
| `LOD2` | 152 | — | 12 sides, the flue one taper |

The tub's rings take 236 of `LOD0`'s triangles: a round this close needs its
sides. Its corners lie on both axes on every tier, so the plan bounds hold.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 4.3 m to `LOD1` and 9.6 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 4.3
m, `LOD1`/`LOD2` at 9.6 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the step in the flue and the pipes to the stove go; the
  rim's corners show a little more from close above. The painted lip keeps
  the grey line round the top.
- **`LOD1`/`LOD2`:** the rim turns from 16 to 12 sides; the shaded wall
  stays round.
- **100 m:** the dark water in its pale ring, the stove and the flue hold
  alike on both tiers.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

A few hidden triangles on each tier in the validator's sampled test: the
step's back inside the staves, the flue's foot in the stove, the undersides.
Closure faces of separate closed solids. Nothing is modelled under the
water.

## Known simplifications

- **Painted, not modelled:** staves, hoops and clasps, the stove's door,
  slots and feet, the guard's holes, the step's boards.
- **Left out:** the lid, the drain and the paddle.
- **The flue is capped,** so its mouth does not show.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `palju_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips that wrap
  in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the water, the stove's side, door and top, the step's cheek
  and riser; strips for the staves with their hoops, the rim, the liner's
  inside, the flue's guard and pipe and the tread.
- **Water:** base colour averages sRGB (46, 54, 57), roughness 0.06,
  metallic 0, flat in the normal map. A paler bench round a darker well is
  the liner seen through it; no sky or reflection is painted.
- **Relief** (`atlas.normal_map()`, OpenGL): 6 mm grooves between crowned
  staves, hoops 8 mm, their clasps 22 mm, stove door 18 mm, 12 mm between
  the step's boards.
- **Weathering** (`scripts/weathering.py`, moderate): splash runs down the
  staves, soil at the foot, a breath of rust low on the stove, soot under
  the flue's cap, sun-bleached treads.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 9.6 m: hoops and rim
  soften, no leak between rim, water and staves.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two:

- `black` (default): charcoal-stained staves (83, 82, 80) and step.
  Measured, the staves average sRGB (83, 82, 79), so the shadow under the
  rim still reads.
- `natural`: oiled softwood (163, 125, 86).

The liner, the water, the hoops, the stove and the flue are the same in
both.

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `palju`, on every tier: albedo to `baseColorTexture`, ORM to
`metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture`
at scale 1. The PNGs are external, each image a `uri` without a
`bufferView`; the validator checks this on every tier. The tiers reference
`black`; `natural` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/palju/palju_atlas.py export
blender --background --python props/yard/palju/build.py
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
- **Critique round:** the staves read brown and are now a neutral charcoal;
  the step's block showed behind its upper tread; the grey rim line vanished
  at the first switch and is now painted on the far tiers.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
