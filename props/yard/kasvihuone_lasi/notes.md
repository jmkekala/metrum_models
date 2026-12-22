# kasvihuone_lasi

## Style brief

A hobby greenhouse in the garden of a new detached house: a small gabled
glass box in a slim metal frame on a low concrete plinth, a sliding door in
the gable, one roof vent propped open, the green of plants dim behind the
lower panes. Kept clean. Generic: the common form of such houses, with no
maker's crest or badge.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 2.24 x 2.95 m (glTF x -1.120..1.120, z
  -1.475..1.475), height 2.260 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the plinth, 2.24 x 2.95 m,
  which is the plan bounds.
- **Heights:** plinth 0.12 m, eaves 1.55 m, ridge 2.26 m; the open vent
  stays under the ridge.
- **Door:** a leaf 0.74 m wide from the plinth to 1.90 m, with no transom.
  Low, as in such greenhouses, so the sidecar states no door and no consumer
  scales by it.
- **Against the 1.8 m figure:** the door just clears the head, the eave
  comes to the shoulder.

## Construction

- **Pivot:** on the ground at the plinth's middle, the plan bounds' centre.
- **Front:** authored. The door gable faces Blender `−Y` (glTF `+Z`), the
  open vent is on the `+X` slope.
- **Parameters** (`kasvihuone_lasi_atlas.py`): plinth half sizes `PX` 1.12,
  `PY` 1.475; glass sides at x 1.07, four bays of 0.72 m along each; bars 47
  mm wide (3 px) and 22 mm proud; roof 33.2°; the vent one bay wide, 0.62 m
  long, open by 17°.
- **Method:** one closed glass body, a pentagon swept along the length,
  stands 10 mm deep in the plinth. The bars, corner posts, rakes, gutters,
  ridge cap, door leaf and vent are closed solids on it. Every bar is also
  painted under its solid, in the same place and width, so a tier that drops
  the solids keeps the frame. Under the open vent the roof is painted dark:
  the opening shows no void.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 324 | 800 | every bar, corner post and rake as a square solid |
| `LOD1` | 180 | 200 | the bars of the long sides and the roof three-sided, their flat faces out; posts and rakes painted |
| `LOD2` | 84 | — | the whole frame painted; door, vent, gutters and ridge cap still solids |

The frame takes three quarters of `LOD0`: slim bars are what the prop is
made of, and close by they need their depth to catch light against the
glass.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 5.3 m to `LOD1` and 11.8 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 5.3
m, `LOD1`/`LOD2` at 11.8 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the corner posts and rakes lose their 22 mm of depth;
  the frame's lines stay where they were.
- **`LOD1`/`LOD2`:** the bars go flat, and the thin shadows beside them go.
- **100 m:** the dark glass, the gutter and ridge lines, the pale plinth and
  the open vent hold; the two tiers cannot be told apart.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test finds 137 of `LOD0`'s 324 triangles hidden, 65
of 180 on `LOD1` and 17 of 84 on `LOD2`: each bar's back against the glass
and its ends in the gutter, the ridge cap or the plinth, and the body's
foot. They are closure faces of separate closed solids; the bars are too
slim to be worth cutting into the glass. No interior is modelled.

## Known simplifications

- **Painted, not modelled:** the gables' bars, the staging's rail, the
  door's frame and pull, the plants, the opening under the vent.
- **Left out:** the vent's stay, the door's upper track beyond the leaf,
  downpipes from the gutters, the panes' clips.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `kasvihuone_lasi_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the front and back gable, one long side (both sides share
  it), the roof slope and the slope with the vent's opening, the door leaf,
  the vent; strips for the bar, gutter, ridge cap and plinth.
- **Relief** (`atlas.normal_map()`, OpenGL): painted bars 22 mm off the
  glass, the staging's rail 15 mm, the door's stiles 10 mm; glass flat.
- **Weathering** (`scripts/weathering.py`, moderate): a thin film of dirt
  and green at the frame's foot, soil splashed on the plinth. The glass
  stays clean.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 11.8 m: the painted bars
  soften and stay; no plinth or frame colour leaks into the glass.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Glazing treatment

Opaque. Not painted with `glazing.rooms()`: that puts a room's lit far wall
behind each pane, and a greenhouse has none, so its own painter gives each
bay a level of its own, a little darker toward its foot. Measured over the
glass texels: mean sRGB (54, 58, 61), range 48-64. The plants behind the
lower panes are the same glass tinted green: mean (54, 62, 51), range 44-65.
Both variants alike, and darker than either frame. Roughness 0.08, metallic
0. No reflection or sky is painted. Not night-lit: a hobby greenhouse has no
lamps, so there is no emission map.

## Variant list

Two:

- `anthracite` (default): powder-coated dark grey frame, sRGB (92, 95, 98).
- `aluminium`: plain metal, (170, 173, 175).

Glass, plants and plinth are the same in both.

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `kasvihuone_lasi`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and
`occlusionTexture`, normal to `normalTexture` at scale 1. The PNGs are
external, each image a `uri` without a `bufferView`; the validator checks
this on every tier. The tiers reference `anthracite`; `aluminium` swaps that
one file. Exported by `asset_build.export_all()`: GLB, +Y up, keep original
textures, no cameras or lights. The facts sidecar (version 4) states no
storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/yard/kasvihuone_lasi/kasvihuone_lasi_atlas.py export
blender --background --python props/yard/kasvihuone_lasi/build.py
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
- **Critique round:** the painted plants read as a hedge with a hard outline
  and now fade into the dark above them; the lit far wall of
  `glazing.rooms()` looked wrong in a house of glass (Glazing treatment);
  the first tier's three-sided bars glinted and now turn their flat faces
  out; the painted rakes showed stair steps and have a softer arris.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
