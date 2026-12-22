# huvila_glass_gable

## Style brief

A composite Finnish lakeside villa of the 2010s and 2020s: one long, crisp
volume of smooth dark logs with flush corners under a seamed sheet gable, its
ridge running from the street to the water. The street gable is closed and
plain: an oiled timber door with a side light, one window, and the roof
carried a metre out over both. The lake gable is the show side: glass from the
floor to the rafters behind slim dark mullions, set back under a deep hood of
roof on four posts, with a boarded timber soffit over a wide timber deck.

The dark shell against the warm soffit, and at night the lit great room under
the hood, carry the look. `rantasauna_glass_front` is its shore sauna, in the
same logs, sheet, timber and colours.

## Category and secondary use

`buildings/residential/`. One dwelling, a holiday home; no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls | 8.40 x 13.20 m |
| Deck, before the lake gable | 8.40 x 3.00 m, and a 0.42 m tread 5.50 m wide |
| Roof | 9.60 x 16.60 m |
| Overall, roof, deck, steps and wall ladder included | 9.78 x 17.62 m |

Heights: plinth 0.22 m, floor and deck 0.36 m, eave wall top 3.06 m, ridge
5.36 m, flue 6.30 m.

The pivot is the centre of `LOD0`'s plan bounds. The deck reaches past the
hood and the wall ladder on the west side stands 0.18 m outside the eave, so
the centre of the wall plan lies at x +0.09, z +1.21 from the pivot in the
exported frame. Every tier keeps the bounds. The front door's threshold is at
x 1.29, z 7.81 facing `+Z`, the deck door's at x -0.46, z -5.39 facing `-Z`.

## Story height

One storey, **2.70 m** from the floor to the eave walls' top, with an open
ceiling to the ridge, 4.7 m over the floor at its underside. The catalog's
3.0-3.3 m is floor to floor; there is no floor above. The sidecar's floor area
is to the walls' outside, 110.9 m2.

## Door leaf height

- Front door **2.10 m**, 1.00 m wide, a flush leaf of upright boards; the
  0.53 m side light has the same height.
- Deck door, a glazed leaf in the glass gable's fourth bay, **2.20 m** clear in
  a bay 1.10 m wide and 2.26 m high.

The raked panes over the glass gable are parted from the leaf by a log course
0.22 m high, which reads as the transom.

## Window sills

Heights over the floor, 0.36 m above grade.

| Window | Size | Sill | Head |
| --- | --- | --- | --- |
| Glass gable, six bays | 6.60 x 2.26 m | 0 | 2.26 m |
| Raked panes over it | 6.60 m wide, 0.36 m high at the ends, 1.97 m in the middle | 2.48 m | to 0.30 m under the soffit |
| Street, a fixed light and a vent | 1.60 x 1.20 m | 0.90 m | 2.10 m |
| Sides, three east and two west | 0.80 x 2.00 m | 0.10 m | 2.10 m |

## Eave overhang

- **Eaves 0.60 m**, boarded underneath along the slope.
- **Street gable 1.00 m**, more than the usual 0.3-0.6 m: it is the front
  door's canopy.
- **Lake gable 2.40 m**: the hood, a roofed terrace on posts.

The roof's edge is 0.25 m, a dark board, whole at the gables, over it at the
eaves a 0.09 m half-round gutter.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`). The parts, the atlas layout and the
painters are `scripts/log_cabin.py`'s; the sizes are `facade_atlas.py`'s.

- **Body:** one ring of four walls closed by a floor and a lid inside the roof.
- **Logs** are 0.21875 m courses, 14 px, nearly flat faces with a narrow
  V-joint. Every log surface takes its V from height, so courses meet at the
  corners. Over the transom's joint the gables sample the band nine courses
  lower, joints aligned.
- **Corners** are flush: a 0.14 m board painted on both walls of each, a shade
  lighter than the logs, on every tier.
- **The glass gable** is two openings, the low bays and the raked panes, 0.12 m
  deep. It lies 2.40 m behind the hood's edge on every tier.
- **Hood:** four posts, 0.16 m square, 0.24 m inside the roof's edge. The outer
  pair stands by the corners, the inner pair at x +/-2.20 on two of the glass's
  mullion lines, so from straight ahead they cover no pane. Five beams run from
  the gable to the posts and past them, one at the ridge.
- **Deck:** decking 0.14 m thick over a dark hollow set back from its edge, and
  one broad tread. At the street a concrete landing. Both are two risers of
  0.18 m, so there is no handrail.
- **Flue:** 0.50 x 0.50 m, black sheet, open, sunk 1.08 m to a sooted floor
  clear of the roof.

`check_layout()` asserts the openings' clearances from corners, pipes and
ladder, the beams clear of the raked panes, the landing before the door and
under the roof, and the flue's floor above the roof.

### Roof access and rainwater

The roof is 26 degrees, steeper than 1:8, and the flue is serviced from it. The
gables take both entrances, so the wall ladder goes up the west eave on the
lake half, level with the flue, and the roof ladder runs from the eave straight
up to it; no walkway is needed. The ladder is under 8 m and has no cage.

Each eave has a gutter and two downpipes, 0.42 m from the corners. Two-rail
snow guards run along both eaves, broken at the ladder. The street door is in
the gable and no eave drains or sheds over it. Ladder, guards and pipes sample
a half-round strip of the gutter's metal (`PIPE_STRIP`).

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1,860 | 12,000 | everything |
| `LOD1` | 1,360 | 4,000 | square pipes, every other rung, plainer snow guard brackets |
| `LOD2` | 856 | 1,500 | straight pipes, every fourth rung, no ladder or guard brackets |
| `LOD3` | 482 | 500 | windows and glass flush with their wall; one snow guard rail of the pair's height; posts and pipes separate solids; bare ladder rails; decking of one piece |

About 700 of `LOD0`'s triangles are pipes, ladders and snow guards.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 17.62 m largest dimension: **32, 71 and 141 m**,
  75 degree vertical FOV.

Mean absolute difference between adjacent tiers, of 255, over frames cropped
round the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.08-0.18 at 32 m | 0.02-0.03 | 0.10-0.22 at 35 m | 0.02-0.02 |
| `LOD1`/`LOD2` | 0.03-0.10 at 71 m | 0.02-0.04 | 0.04-0.13 at 70 m | 0.02-0.03 |
| `LOD2`/`LOD3` | 0.13-0.18 at 141 m | 0.05-0.28 | 0.26-0.32 at 120 m | 0.08-0.49 |

- `LOD3` against `LOD0` at 141 m, 75 degrees: 0.11-0.16 by noon, 0.05-0.28 by night.
- The night figures of `LOD2`/`LOD3` are the glass coming forward 0.12 m when
  it goes flush, well under a pixel at either distance.
- Posts, beams, deck, tread, landing, mullions, transom, corner boards, flue,
  pipes and snow guards stay on every tier.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 149 of 1,860 | 8.0 % |
| `LOD1` | 57 of 1,360 | 4.2 % |
| `LOD2` | 19 of 856 | 2.2 % |
| `LOD3` | 30 of 482 | 6.2 % |

They are the flue's floor, the pipes' backs 3 cm off the wall and slivers
round the ladder's and guards' brackets; at most 1.0 m2 is vertical.

## Known simplifications

- Log joints, frames, mullions, boards, the sheet's seams and the gutters are
  painted, with their relief in the normal map.
- The glass is opaque. The great room seen through it (far wall, windows,
  fireplace, a sofa and a table) is painted and does not shift with the view.
- What carries the deck is a dark closed hollow, not joists and piers.
- `LOD3`'s posts stop 4 mm short of deck and beam, its pipes 5 mm short of the
  soffit.
- There are no lamps and no furniture on the deck.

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
  its plinth, V its height from the ground, and for decking, gable boards,
  eaves with their gutter, planed timber, the soffit's boards and the sheet,
  and a region for each kind of opening, the flue, the corner board, the
  landing and the flat patches. Soffit and decking are deeper than their bands
  and take them in strips, shifted along the boards.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The pipe strip lies between the sheet and its own metal.
- **Relief** in metres: logs 0.009, casings 0.024, sashes 0.012, gutter 0.045, decking gaps
  0.006, soffit gaps 0.004, standing seams 0.028. Glass
  is flat.
- **Weathering** is `scripts/weathering.py`'s: splash on the plinth and the
  first logs, faded stain, wear on the deck, soot at the flue's head.
- **Mips:** stress renders of `LOD3` at 141 m with whole-atlas mips 3 and 4, in
  every variant, front, oblique and rear: courses, seams and
  decking merge into even colour; corner boards, frames, posts, flue, pipes and
  guards hold, and no wall colour reaches them. At mip 4 the eave's edge takes a
  faint warm tint from its neighbours.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo, each pane of the small
windows on its own. Over the two halves of the glass gable `log_cabin.furnish()`
then draws one room behind all twelve panes, so they belong together and are
neither one flat field nor twelve rooms.

Over the glass mask the albedo measures sRGB 59, linear 0.041, in every
variant, 0.30-0.34 of the trim's linear value. Roughness 0.08, metallic 0.

**Frames near black.** Glass has to stay darker than its frame, and the frames
of the default colour are black. So no part of that house is a true black: logs
sRGB 68, corner boards and trim 80-82, frames 84-86. The glass gable's panes
average 58 below and 64 above, 0.45-0.55 of the frames' linear value, and 95 %
of any window's glass is under 81. Only the brightest texels, a lit far wall in
the street window (91) and the far window in the gable (86), reach the frames'.

## Variant list

| Variant | Meaning |
| --- | --- |
| `black` (default) | black stained logs and frames, oiled timber door |
| `warm_grey` | warm grey stain, dark frames and door |
| `natural_pine` | oiled pine logs, dark frames and door |
| `white_grey` | white grey glaze, dark frames, oiled timber door |

The dark sheet roof, timber soffit, deck, plinth and landing stay as they are
or within a few levels in all four. `rantasauna_glass_front` has the same names
and palette, so one name dresses the pair. Geometry, UVs, ORM, normal map and
emission are shared.

## Night lighting

`_emission.png` marks the glazing, the side light and the deck door included,
painted neutral grey by `glazing.night_rooms()`; in the glass gable
`furnish()` adds the room's darker furniture, the fire and the lamps. Every
tier binds it with the emission factor zero. The reference lit factor is linear
`[1.0, 0.80, 0.56]`. One control lights the whole house. `variants.png` shows
each colour by day and lit at night from the street side, camera and exposure
fixed between the rows; the light spill in it is the renderer's, and no lights
are exported.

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
  close views of glass, hood, roof kit and corner at `LOD0`, with a 1.8 m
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
