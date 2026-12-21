# pergola_lounge

## Style brief

An outdoor room of a new detached house: a square timber deck low over the
lawn, a plain frame of four posts and four beams, and a ceiling of open
slats that casts bars of shade over a corner sofa with grey cushions and a
low table. Square timbers, no braces or curves, stained dark or brown. Worn
a little where people step in. Generic: no manufacturer's system.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 3.50 x 3.50 m (glTF x -1.750..1.750, z
  -1.750..1.750), height 2.650 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the deck, 3.50 x 3.50 m,
  solid down to the lawn.
- **Heights:** deck 0.20 m, underside of the beams 2.40 m (2.20 m over the
  deck), slats' top 2.65 m (the frame 2.45 m high); seat 0.61 m and back
  0.94 m over the ground, 0.41 and 0.74 m over the deck.
- **Frame:** 2.90 x 2.90 m over the posts; the slats run 0.15 m past it at
  both ends.
- **Against the 1.8 m figure:** standing on the deck, the beams pass 0.40 m
  over the head.

## Construction

- **Pivot:** on the ground at the deck's middle, which is the plan bounds'
  centre.
- **Front:** authored. The open side faces Blender `−Y` (glTF `+Z`); the
  sofa stands along the back and the `−X` side, so the open corner is at the
  front on the `+X` side.
- **Parameters** (`pergola_lounge_atlas.py`): deck half side `D` 1.75; frame
  half side `F` 1.45, posts 0.12 m, beams 150 x 70 mm, eight slats 45 x 120
  mm on edge, 0.37 m apart; sofa modules `MOD` 0.78 m, three along each run;
  table 0.72 m square, 0.30 m high.
- **Method:** the deck is one solid down to the ground, so nothing shows
  under it. Posts, beams, slats, sofa and table are closed solids that run a
  few millimetres into their neighbours. The openings between the slats are
  real on every tier.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 392 | 800 | the deck's lip, square posts, four beams, eight slats, every cushion |
| `LOD1` | 192 | 200 | three-sided posts and slats, the beams one frame, the sofa a seat and a back with painted cushions |
| `LOD2` | 176 | — | six slats, as much wider and deeper as they are fewer |

The slats are a quarter to a third of every tier: the open ceiling is what
the prop is known by, from above and by its shade.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 6.3 m to `LOD1` and 14 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 6.3
m, `LOD1`/`LOD2` at 14 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the shadow line under the deck's lip goes, and the gaps
  between the cushions turn into painted seams.
- **`LOD1`/`LOD2`:** two of eight slats go, seen from above if one looks for
  it; the ceiling keeps its density, as the six are wider and deeper.
- **100 m:** the open ceiling, the pale L of the sofa and the deck hold on
  both tiers.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

A share of each tier's triangles is hidden in the validator's sampled test,
most on `LOD0`: the cushions' faces against each other, the panel and the
base, and the ends of posts and beams. They are closure faces of separate
closed solids; cutting them away would cost more triangles than it saves.

## Known simplifications

- **Painted, not modelled:** gaps between deck boards, screws, cushion
  piping, the sofa's and the table's boards and the dark behind them, the
  shadow gap under the deck's skirt.
- **Left out:** post shoes and corner bolts, lights, loose cushions.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `pergola_lounge_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** the deck, the sofa from above (one L, shared by the single
  cushions and the far tiers' blocks), the table's top and side; strips for
  post, beam, slat, deck skirt, seat front, back cushions and the sofa's
  boarded back.
- **Relief** (`atlas.normal_map()`, OpenGL): 5 mm gaps between deck boards,
  cushions rising 12-20 mm from piped seams, boards 16-24 mm in front of the
  dark behind them.
- **Weathering** (`scripts/weathering.py`, moderate): the deck paler where
  people step in at the open corner, dirt and a thin green film along the
  two far edges, soil on the skirt, a little dust on the cushions.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 14 m: no leaks, cushion
  seams hold.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two:

- `black` (default): charcoal frame and sofa (81, 80, 78) over a greyed deck
  (142, 131, 116), mid-grey cushions (142, 142, 140). Measured, the frame
  averages sRGB (81, 80, 78).
- `brown`: brown stain (109, 83, 62) over a browner deck (130, 104, 80),
  warm grey cushions (158, 154, 146).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `pergola_lounge`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `black`; `brown` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/pergola_lounge/pergola_lounge_atlas.py export
blender --background --python props/yard/pergola_lounge/build.py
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
- **Critique round:** the cushion seams on the backs missed the seat's
  modules; the deck's skirt was paler than the deck; the far tier's ceiling
  of five thin slats looked bare at 14-40 m and now has six deeper ones.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
