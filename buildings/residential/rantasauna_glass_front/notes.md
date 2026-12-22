# rantasauna_glass_front

## Style brief

A composite Finnish shore sauna of the 2010s and 2020s: a low volume of smooth
dark logs with flush corners under one thin sheet plane that rises toward the
water. The lounge stands forward behind a wide window; beside it the sauna and
washroom sit back behind a terrace cut into the plan, under the same roof, its
underside boarded in timber. The sauna has a picture window of its own, with
the benches showing, and an open deck runs along the whole front.

The street side is nearly closed: a high strip window and one tall light.
`huvila_glass_gable` is its villa, in the same logs, sheet, timber and colours.

## Category and secondary use

`buildings/residential/`. An outbuilding with a sauna, a washroom and a lounge;
no dwelling and no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls and terrace | 9.00 x 4.60 m |
| Terrace, cut out of that | 5.30 x 1.90 m |
| Open deck before both | 9.00 x 1.20 m, and a 0.40 m tread 3.60 m wide |
| Roof | 9.60 x 5.30 m |
| Overall, roof, deck, step and wall ladder included | 9.78 x 6.50 m |

Heights: plinth 0.22 m, floor, terrace and deck 0.36 m, the roof's top 3.10 m
at the street edge and 3.75 m at the lake edge, flues 4.50 m.

The pivot is the centre of `LOD0`'s plan bounds. The deck reaches past the roof
and the wall ladder on the west side stands 0.18 m outside it, so the centre of
the wall plan, terrace included, lies at x +0.09, z +0.65 from the pivot in the
exported frame. Every tier keeps the bounds. The terrace door's threshold is at
x -0.36, z 0.25 facing `-Z`, the lounge door's at x 0.89, z -0.49 facing `-X`.

## Story height

One storey under the sloping roof: **2.62 m** from the floor to the roof's
underside at the street wall, 3.19 m at the lounge's front. The catalog's
3.0-3.3 m is a year-round house's. The sidecar's floor area is to the walls'
outside, 31.3 m2.

## Door leaf height

**2.13 m** on both, without transoms: 0.90 m wide on the terrace, a flush leaf
of upright boards with a slim light; a glazed leaf 0.86 m wide beside a fixed
pane in the lounge's side wall.

## Window sills

Heights over the floor, 0.36 m above grade; every head on the lake side is
2.20 m over the floor.

| Window | Size | Sill |
| --- | --- | --- |
| Lounge, lake front, two panes | 2.60 x 2.20 m | 0 |
| Lounge, terrace side, a pane and the door | 1.36 x 2.20 m | 0 |
| Sauna, one pane | 2.40 x 2.00 m | 0.20 m |
| Lounge, street and east wall | 0.80 x 2.00 m | 0.10 m |
| Washroom, street, a high strip | 1.40 x 0.50 m | 1.60 m |

The washroom's sill is above the usual 1.4 m for privacy.

## Eave overhang

**0.30 m** at the street eave and both sides, **0.40 m** at the lake edge,
boarded underneath along the slope. The roof's edge is 0.16 m, thin on purpose:
a dark board, at the street eave under a 0.08 m half-round gutter.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`). The parts, the atlas layout and the
painters are `scripts/log_cabin.py`'s, the roof plane is `build.py`'s own; the
sizes are `facade_atlas.py`'s.

- **Body:** one ring of six walls round the terrace's notch, closed by a floor
  and a lid inside the roof, so the terrace has no wall behind its walls.
- **Logs** are 0.21875 m courses, 14 px, nearly flat faces with a narrow
  V-joint, V their height on every wall.
- **Corners** are flush, a 0.14 m board painted on both walls of each outer one,
  on every tier.
- **Roof:** one plane at 7 degrees, sheet on top, boarded below. Two posts,
  0.14 m square, and a beam carry its lake edge across the terrace. No post
  stands before the door; one stands before the sauna window's inner edge.
- **Terrace and deck** are one level, decking 0.14 m thick over a dark hollow,
  with one broad tread before the door: two risers of 0.18 m, no handrail.
- **Openings** are recessed 0.12 m.
- **Flues:** two round ones of black sheet, 0.25 m across, the sauna's and the
  lounge's, open, sunk 0.95 m to a sooted floor clear of the roof.

`check_layout()` asserts the openings' clearances from corners, roof, pipe and
ladder, the tread and the free way before the door, the flues' floors above the
roof, and that the roof is no steeper than 1:8.

### Roof access and rainwater

Seven degrees is 1:8.14, no steeper than 1:8, so the flues need only the wall
ladder up to the roof: no roof ladder and no walkway. It stands on the blank
west wall, out of the street's way, and passes outside the roof's side edge; it
is under 8 m and has no cage.

The low edge is the street's: a gutter along it and one downpipe by the east
corner. There are no snow guards: a roof this flat holds its snow, and no door
is under its low edge. Ladder and pipe sample a half-round strip of the
gutter's metal (`PIPE_STRIP`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 834 | 12,000 | everything; flues of ten sides |
| `LOD1` | 686 | 4,000 | a square pipe, flues of eight sides, every other rung |
| `LOD2` | 562 | 1,500 | a straight pipe, flues of six sides, every fourth rung, no brackets |
| `LOD3` | 342 | 500 | windows and doors flush with their walls; square flues, still open; posts and pipe separate solids; bare ladder rails; decking of one piece |

One storey, six walls and one roof plane need little; the count is the design's.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 9.78 m largest dimension: **18, 40 and 79 m**,
  75 degree vertical FOV.

Mean absolute difference between adjacent tiers, of 255, over frames cropped
round the sauna; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.02-0.20 at 18 m | 0.01-0.03 | 0.01-0.17 at 35 m | 0.01-0.03 |
| `LOD1`/`LOD2` | 0.01-0.18 at 40 m | 0.02-0.04 | 0.01-0.18 at 70 m | 0.02-0.04 |
| `LOD2`/`LOD3` | 0.14-0.25 at 79 m | 0.10-0.60 | 0.14-0.28 at 120 m | 0.08-0.67 |

- `LOD3` against `LOD0` at 79 m, 75 degrees: 0.15-0.33 by noon, 0.10-0.60 by night.
- The largest figure is the lit glass from the lake at `LOD2`/`LOD3`: the panes
  come forward 0.12 m when they go flush, under a pixel at 79 m.
- Terrace, posts, beam, deck, tread, flues, mullions, corner boards, pipe and
  the thin roof edge stay on every tier.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 40 of 834 | 4.8 % |
| `LOD1` | 20 of 686 | 2.9 % |
| `LOD2` | 9 of 562 | 1.6 % |
| `LOD3` | 10 of 342 | 2.9 % |

They are the flues' floors and slivers at the pipe and brackets; none of
measurable area is vertical.

## Known simplifications

- Log joints, frames, mullions, boards, the sheet's seams and the gutter are
  painted, with their relief in the normal map.
- The glass is opaque. The sauna's benches and stove and the lounge's far wall,
  window and sofa are painted and do not shift with the view.
- What carries the deck is a dark closed hollow, not joists and piers.
- `LOD3`'s posts stop 4 mm short of floor and beam, its pipe 5 mm short of the
  soffit.
- There are no lamps, hooks or benches on the terrace.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, except the roof along its slope at 32 px/m: the seams
  run up it and nothing crosses them.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, V its height from the ground, and for decking, plain boards, the
  eave with its gutter, planed timber, the soffit's boards and the sheet, and a
  region for each kind of opening, the flues, the corner board and the flat
  patches. The soffit takes its band in five strips, shifted along the boards.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The pipe strip lies between the sheet and its own metal.
- **Relief** in metres: logs 0.009, casings 0.024, sashes 0.012, gutter 0.045, decking gaps 0.006, soffit
  gaps 0.004, standing seams 0.028. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s: splash on the plinth and the
  first logs, faded stain, wear on the deck, soot at the flues' heads.
- **Mips:** stress renders of `LOD3` at 79 m with whole-atlas mips 3 and 4, in
  every variant, front, oblique and rear: courses, seams and
  decking merge into even colour; corner boards, frames, posts, flues and pipe
  hold, and no wall colour reaches them. At mip 4 the thin street edge of the roof
  takes a warm tint from the bands beside it; at 79 m the sheet is read at about
  mip 3, where it stays dark.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the sauna's pane
and the lounge's two `log_cabin.furnish()` then draws the room behind them:
benches and stove, and the lounge's far wall, window and sofa.

Over the glass mask the albedo measures sRGB 62, linear 0.044, in every
variant, 0.31-0.36 of the trim's linear value. Roughness 0.08, metallic 0.

**Frames near black.** As on the villa, the default colour is no true black, so
that the glass can stay darker than its frames: logs sRGB 68, corner boards and
trim 80-82, frames 84-86. The wide panes average 58-65, and 95 % of any window's
glass is under 78. Only the far window's brightest texels (87) reach the frames'.

## Variant list

| Variant | Meaning |
| --- | --- |
| `black` (default) | black stained logs and frames, oiled timber door |
| `warm_grey` | warm grey stain, dark frames and door |
| `natural_pine` | oiled pine logs, dark frames and door |
| `white_grey` | white grey glaze, dark frames, oiled timber door |

The dark sheet roof, timber soffit, deck and plinth stay as they are or within
a few levels in all four. `huvila_glass_gable` has the same names and palette,
so one name dresses the pair. Geometry, UVs, ORM, normal map and emission are
shared.

## Night lighting

`_emission.png` marks the glazing, the lights in both doors included, painted
neutral grey by `glazing.night_rooms()`; in the wide panes `furnish()` adds the
benches and the lounge's furniture. Every tier binds it with the emission
factor zero. The reference lit factor is linear `[1.0, 0.80, 0.56]`. One control
lights the whole sauna. `variants.png` shows each colour by day and lit at night
from the street side, camera and exposure fixed between the rows; the light
spill in it is the renderer's, and no lights are exported.

Pending in the consumer: night exposure, spill and occupancy.

## Export

```
python3 facade_atlas.py export                       # textures, first
blender --background source.blend --python build.py  # tiers, previews, sidecar
```

`build.py -- facts` rewrites the sidecar alone. Material, export options and
previews are `scripts/asset_build.py`'s. One material on every tier: base
colour from the albedo, metallic-roughness and occlusion from the ORM, normal
at scale 1, emission at factor zero, all external PNGs.

## Review status

Done here:

- the six working views, an aerial from the rear, views from eye level and
  close views of terrace, roof edge, flues and corner at `LOD0`, with a 1.8 m
  figure, and the lake side lit at night;
- the tier pairs, mip stress renders and all four colours above;
- villa, sauna and dock together on a flat lot, from the street, from over the
  water and lit at night;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, and
runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
