# terassi_kaide

## Style brief

A free-standing timber deck behind a detached house, the size that takes a
table and four chairs: deck boards on a boarded base 0.30 m over the lawn,
one broad step at the open front, a board railing in an L along the back and
the left side, and a plain bench along the back railing. Stained or left to
grey, worn where people walk and sit. Generic: no manufacturer's system.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 3.60 x 3.32 m (glTF x -1.800..1.800, z
  -1.660..1.660), height 1.200 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the deck, 3.60 x 3.00 m, and
  the step, 2.40 x 0.32 m, in front of it.
- **Heights:** step 0.15 m, deck 0.30 m, seat 0.75 m (0.45 m over the deck),
  handrail 1.20 m (0.90 m over the deck).
- **Against the 1.8 m figure:** standing on the deck, the handrail meets the
  figure at the waist.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, step included,
  so 0.16 m in front of the deck's own middle.
- **Front:** authored. The open side with the step faces Blender `−Y` (glTF
  `+Z`); the railing stands on the back and on the `−X` side.
- **Parameters** (`terassi_kaide_atlas.py`): deck half sizes `DX` 1.80, `DY`
  1.50; boards 28 mm thick with a 30 mm lip over the skirt; rail boards 145
  x 28 mm at 0.395, 0.625 and 0.855 m, 85 mm apart, on the outside of 90 mm
  posts; handrail 120 x 35 mm laid flat; three 130 mm seat boards.
- **Method:** the deck and the step are one union, solid down to the ground:
  nothing shows under them and they rest on the lawn along their whole
  outline. Posts, rail boards and bench are closed solids that run a few
  millimetres into their neighbours (`yard_timber.Kit`); the gaps between
  the rail boards are real on every tier.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 336 | 800 | every board, post, bench board and leg; the deck boards' lip over the skirt |
| `LOD1` | 192 | 200 | lips painted; each rail board one L round the corner; posts and bench legs three-sided; the seat one slab |
| `LOD2` | 180 | — | bench legs and the dark between them painted on one box under the seat |

The see-through railing takes most of every tier, since its gaps carry the
prop from behind and against the lawn.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 6.5 m to `LOD1` and 14.4 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 6.5
m, `LOD1`/`LOD2` at 14.4 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the lip's thin shadow under the deck edge goes, and the
  painted line stands in for it.
- **`LOD1`/`LOD2`:** no light comes through under the bench any more; the
  painted legs keep the rhythm. The railing is unchanged.
- **100 m:** deck, step and L railing hold alike on both tiers, the rail
  boards blending into a lighter band.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

Up to about a sixth of `LOD0`'s triangles (57 of 336) are hidden in the
validator's sampled test: the ends and backs of boards where they meet
posts, handrail and seat. They are closure faces of separate closed solids,
kept so that every board stays a whole box; cutting them away would cost
more triangles than it saves.

## Known simplifications

- **Painted, not modelled:** the gaps between deck boards, screws, the
  skirt's two boards and the dark behind them.
- **No handrail on the step:** one riser each way.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `terassi_kaide_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the deck, the step's tread and riser, two skirts, the bench
  from above and its front for `LOD2`; strips for the rail board, handrail,
  post, seat board, leg and deck edge.
- **Relief** (`atlas.normal_map()`, OpenGL): 5 mm gaps between 120 mm deck
  boards, crowned boards with grain and screw heads, skirt boards 16 mm in
  front of the dark between them.
- **Weathering** (`scripts/weathering.py`, moderate): a faded path in from
  the step, dirt and a thin green film toward the back under the bench, soil
  splash on the skirt, stain worn off the deck, step and seat along the
  grain.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 14.4 m: no leaks, the
  board lines soften evenly.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two:

- `brown` (default): brown stain, the deck (122, 102, 83) paler and more
  worn than the rails (95, 69, 51).
- `grey`: untreated timber gone silver grey, deck (138, 134, 126), rails
  (124, 121, 114).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `terassi_kaide`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `brown`; `grey` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/terassi_kaide/terassi_kaide_atlas.py export
blender --background --python props/yard/terassi_kaide/build.py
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
- **Critique round:** the wear first read as pale blotches and is now thin
  streaks along the boards; the brown was too orange; the far tier's bench
  floated on a black block and lost its posts, so the posts stay and the
  legs are painted.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
