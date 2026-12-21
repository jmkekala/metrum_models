# varasto_musta

## Style brief

A garden shed of today for the yard of a new detached house: a low box under
one thin sheet roof, clad in upright battens, half of it closed behind a
flush double door and half left open for firewood. The open end is slatted,
so the pale stacked wood shows from the front and from the side against the
dark cladding. Neat and recent, lightly weathered. Generic: no kit maker's
design.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 3.80 x 2.40 m (glTF x -1.900..1.900, z
  -1.200..1.200), height 2.450 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the body, 3.40 x 1.90 m,
  closed half and bay floor together.
- **Heights:** the roof falls from 2.45 m at the front edge to 2.15 m at the
  back (1:8), the walls 2.33 m at the front and 2.09 m at the back; the
  bay's floor and the door's foot at 0.08 m.
- **Door:** two leaves in an opening 1.36 x 2.00 m, head 2.08 m over the
  ground, no transom.
- **Wood stack:** 1.35 m wide, 1.46 m deep, 1.17-1.66 m high.
- **Against the 1.8 m figure:** the door's head is 0.28 m over the figure's,
  the roof's front edge 0.65 m.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, the roof's,
  which is the body's centre too.
- **Front:** authored. The door and the open bay face Blender `−Y` (glTF
  `+Z`), the slatted end `+X`.
- **Parameters** (`varasto_musta_atlas.py`): body `HW` 1.70, `HD` 0.95; roof
  `RX` 1.90, `RY` 1.20, 0.09 m thick; the closed half ends at `SPLIT` x
  0.12; seven slats 145 x 28 mm, 117 mm apart; posts 0.10 m; battens 70 mm
  on a 93.75 mm pitch (6 px).
- **Method:** the closed half, the bay's back wall and floor and the roof
  are closed solids unioned into one (`yard_timber.Fuse`). The slats, two
  posts, the beam over the bay's mouth and the wood are closed solids of
  their own that run a few millimetres into their neighbours. The gaps
  between the slats are real on every tier, and the bay behind them is
  modelled: wall, floor, soffit and wood.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 202 | 800 | the slats, two posts, the beam, the stack's uneven top |
| `LOD1` | 174 | 200 | slats three-sided, their flat faces out |
| `LOD2` | 150 | — | the beam gone, the stack's top one step |

Two fifths of every tier go to the slats, whose gaps light the bay. A slat's
back is a ridge below `LOD0`: eight triangles for twelve, and the outer face
the same.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 6.8 m to `LOD1` and 15.2 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 6.8
m, `LOD1`/`LOD2` at 15.2 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** no visible change but the slats' inner arrises, seen
  only through the bay.
- **`LOD1`/`LOD2`:** the beam's line under the soffit goes, in the roof's
  shadow; the stack's slope turns into one step.
- **100 m:** the pale wood in the dark box, the thin roof and the slats'
  light all hold; the two tiers cannot be told apart.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test finds a few hidden triangles on each tier: the
slats' and posts' faces against each other, the stack's back and foot
against the bay. They are closure faces of separate closed solids. The
closed half has no interior.

## Known simplifications

- **Painted, not modelled:** battens, the flush door with its lines and
  steel pulls, standing seams, rafters, the pads and the dark gap under the
  sill, the single logs.
- **No gutter,** as on most such sheds, so no downpipe. The roof is no
  steeper than 1:8 and carries nothing.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `varasto_musta_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** front, end and back walls (V is height from the ground; the
  end wall serves both ends of the closed half), the roof sheet, half the
  soffit (mirrored about the middle), the stack's face and its lengths, the
  bay's floor; strips for the fascia, the slat and the beam, the beam's
  stretched round the posts.
- **Relief** (`atlas.normal_map()`, OpenGL): 20 mm between battens, 18 mm
  lines round the door leaves, 25 mm standing seams, 50 mm painted rafters,
  up to 28 mm on the log ends; steel pulls 35 mm.
- **Weathering** (`scripts/weathering.py`, moderate): soil splash at the
  battens' feet, slightly bleached stain, dust under the eaves, runs on the
  sheet, litter on the bay's floor, the lowest wood greyer.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 15.2 m: battens soften to
  an even dark, the wood stays pale, no leaks.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two:

- `black` (default): charcoal stain, battens (82, 80, 78), door a shade
  lighter (89, 87, 85), dark grey sheet roof (80, 83, 86). Measured, the
  cladding averages sRGB (82, 79, 77), so the bay's shadow and the gaps
  still read against it.
- `natural`: oiled timber (154, 123, 90), door (162, 131, 98), the same
  sheet a little paler (92, 95, 97).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `varasto_musta`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `black`; `natural` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/varasto_musta/varasto_musta_atlas.py export
blender --background --python props/yard/varasto_musta/build.py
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
- **Critique round:** the log ends first read as round cobbles and are now
  uneven split pieces with bark rims and wider tones; the charcoal was too
  light; the post halfway down the slatted end vanished at the first switch
  and now stays on every tier.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
