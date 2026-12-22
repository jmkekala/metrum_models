# ulkokeittio

## Style brief

An outdoor kitchen on the terrace of a new detached house: a run of dark
cabinets under a pale worktop, a sink at one end, a hooded steel grill at
the other, a boarded planter of herbs at each side and a slatted screen
behind. No roof. Used and wiped down, two summers old. Generic: no maker's
badge on the grill.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 3.00 x 0.75 m (glTF x -1.500..1.500, z
  -0.375..0.375), height 1.800 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Plan bounds:** 3.00 x 0.75 m, 1.80 m high.
- **Ground contact** (the sidecar's footprint): one rectangle round the
  planters, cabinets and screen posts, 3.00 x 0.73 m; the worktop oversails
  its front by 20 mm.
- **Heights:** worktop 0.95 m, hood 1.35 m, planters 0.60 m, screen 1.80 m.
- **Against the 1.8 m figure:** the worktop comes to the waist, the hood's
  top to the chest, the screen to the crown of the head.

## Construction

- **Pivot:** on the ground at the plan bounds' centre.
- **Front:** authored. The cook's side, doors and knobs, faces Blender `−Y`
  (glTF `+Z`); the screen stands along `+Y`. The sink is at `−X`, the grill
  at `+X`.
- **Parameters** (`ulkokeittio_atlas.py`): cabinets 2.09 m long and 0.63 m
  deep; worktop 40 mm thick; sink 0.44 x 0.34 m, 0.17 m deep; hood 0.78 m
  wide, its section seven points; planters 0.42 x 0.64 m; eight slats 145 x
  24 mm at 222 mm centres, the first 0.10 m off the ground, on four posts.
- **Method:** closed solids, each standing on the ground or running a few
  millimetres into its neighbour. On `LOD0` the worktop has a hole and the
  cabinets' top is let down under it as the basin, so the sink is a real
  recess with a floor.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 400 | 800 | the sink sunk with its tap, the hood's handle as a bar, seven-sided herbs |
| `LOD1` | 200 | 200 | sink and handle painted, no tap, slats and posts three-sided with their broad faces out, four-sided herbs |
| `LOD2` | 184 | — | as `LOD1`, the herbs one ring simpler |

`LOD2` saves only 16 triangles on `LOD1`. The slats and posts take 96 of its
184 and cannot go: the screen is a third of the outline and sky shows
between the slats at every distance where the prop is more than a few
pixels.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 5.4 m to `LOD1` and 12 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 5.4
m, `LOD1`/`LOD2` at 12 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the tap goes, a line one or two pixels wide against the
  screen; the sink turns from a recess into its painted basin; the handle's
  shadow goes.
- **`LOD1`/`LOD2`:** no difference seen but in the herbs' tops. A plainer
  hood was tried on `LOD2` and dropped: it caught the sun as one bright
  face.
- **100 m:** the pale worktop, the steel hood and the dark screen hold.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test finds 63 of `LOD0`'s 400 triangles hidden, 20
of 200 on `LOD1` and 20 of 184 on `LOD2`: the cabinets' top and the
worktop's underside where they meet, the hood's base, the herbs' undersides,
the slats' backs behind posts. Closure faces of separate closed solids.

## Known simplifications

- **Painted, not modelled:** doors, drawers, pulls, knobs, the plinth's
  recess, the hood's thermometer.
- **Left out:** the gas bottle and pipes, the grill's side shelf, the
  screen's screws.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `ulkokeittio_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips that
  wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the cabinets' front and back, the worktop, the hood unrolled
  from lip to back, the hood's end, the planters' tops; strips for the
  slats, posts, worktop edge, planter boards and herbs.
- **Relief** (`atlas.normal_map()`, OpenGL): door and drawer fronts 18 mm
  proud of the gaps, pulls 35 mm, knobs 50 mm, gaps between planter boards
  14 mm, herbs up to 18 mm.
- **Weathering** (`scripts/weathering.py`, moderate): splash at the foot of
  cabinets and planters, dirt along the worktop's back edge, two glass rings
  by the grill, heat-browning at the hood's lip.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 12 m: the pulls soften and
  stay; no worktop or leaf colour leaks into the fronts.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two:

- `black` (default): screen and planters in black-stained timber, mean sRGB
  (83, 81, 79); fronts dark grey, (81, 81, 82).
- `natural`: oiled softwood, mean (155, 126, 95), the same dark fronts.

Worktop, steel and herbs are the same in both.

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `ulkokeittio`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `black`; `natural` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/ulkokeittio/ulkokeittio_atlas.py export
blender --background --python props/yard/ulkokeittio/build.py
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
- **Critique round:** the herbs first read as cabbages, too round and too
  coarse in the leaf; they are now lower, fill the planter and have finer
  leaves. The hood's last tier was given the middle tier's section.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
