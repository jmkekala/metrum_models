# omakotitalo_log_ell

## Style brief

A composite Finnish log house of 2016: a wide, low, single-storey L in squared
laminated logs, the body along the street and a wing behind its east end,
under one dark standing-seam roof at 1:3. The street front has a deep entrance
recess lined in warm timber and three undivided windows in slim dark frames;
trim is the walls' own colour. Behind, in the corner of the L, a wide glazed
door opens on a deck under a run-out of the main slope. A sheet-cased stack
stands just behind the ridge.

The logs are flat-faced with a chamfered joint every 0.25 m and mitred
corners, without crossed ends. The house rests on that rhythm, its long level
eave and few openings.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Main body, walls | 14.80 x 8.80 m |
| Wing behind it, walls | 7.00 x 3.80 m |
| Entrance recess, inside the walls | 2.40 x 1.30 m |
| Deck behind, its step included | 5.00 x 2.90 m |
| Overall, eaves, step and deck included | 15.60 x 13.90 m |

Heights: plinth and floor 0.30 m, the roof's underside 3.30 m at every eave
wall, roof edges 3.45 m, the main ridge 5.09 m, the wing's 4.79 m, stack
5.90 m.

The pivot is the centre of `LOD0`'s plan bounds. The roof sets the bounds in x
(+-7.80); the entrance step and the wing's rear verge set them in y (+-6.95).
Every tier keeps all of them. The front door's threshold is at (1.20, 4.75) in
the exported frame's x and z, in the back wall of the recess, facing `+Z`.

## Story height

One storey: **3.00 m** from the floor to the roof's underside at the walls,
twelve log courses. The sidecar's floor area is to the walls' outside,
153.7 m2 without the recess; with 0.35 m walls it is about 134 m2 inside.

## Door leaf height

**2.10 m** on both doors: a front door 1.00 m wide with a side light 0.40 m
wide and as high as its frame, and a sliding terrace leaf 1.50 m wide beside a
fixed pane. Neither has a transom.

## Window sills

Heights over the floor, which is 0.30 m above grade; every head is on the
ninth log joint.

| Window | Size, frame included | Sill | Head |
| --- | --- | --- | --- |
| Living room, street | 2.40 x 2.10 m | 0.15 m | 2.25 m |
| Street rooms, two | 1.80 x 1.40 m | 0.85 m | 2.25 m |
| One in each of the three gables, one at the rear | 1.60 x 1.40 m | 0.85 m | 2.25 m |
| Wash rooms in the wing, two | 1.20 x 0.60 m | 1.65 m | 2.25 m |

The wash rooms' windows are high ones on purpose and alone exceed the 1.4 m
guide. The front door's frame, 2.20 m, stands lower than the windows' heads
because its recess has a ceiling of its own at 2.50 m.

## Eave overhang

**0.50 m** at the eaves, **0.40 m** at the gables, sloping boarded soffits, a
0.32 m edge. The wing's outer eave is 0.40 m, so that it runs on from the main
gable's verge in one plane. Over the terrace the main slope runs 2.20 m past
the wall, to 2.27 m over the deck at its low edge.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): a wall ring for the body and one for the
wing, the roof, the terrace's roof with its post, the stack, vents, step,
deck, downpipes, roof ladder and walkway. Every number the mesh shares with
the atlas comes from `facade_atlas.py`.

- **The wing's outer wall is flush** with the main body's east gable, so the
  courses run 12.6 m without a break; U follows world position to match.
- **The roof** is one slab that follows the higher of the two gables, built
  face by face with its valleys as edges, above and below. No slab runs on
  under another. Its underside is split at the walls, so the soffits have UVs
  of their own.
- **Gables** are split at 3.30 m, over which they start again on the atlas's
  middle courses.
- **The recess** has a concrete floor level with the house's, over the plinth,
  and one 0.15 m step before it. Its door unit is set 0.08 m deeper, the side
  light on its left.
- **Reveals** are 0.16 m deep, in the walls' colour; the terrace door's are
  timber, as is the terrace's ceiling.
- **The stack** is open at the top, its flue sunk 0.98 m to a sooted floor
  clear of the roof, on every tier.
- **Appended after the weld,** as closed solids that touch nothing: the wall
  ladder (`roof_safety`'s lean kit), the snow guards and the heat pump's
  outdoor unit, 0.05 m off the wing's gable.
- **Steps:** two 0.15 m risers front and rear, so there is no handrail.

`check_layout()` asserts what is invisible in the numbers: openings meeting a
corner, the roof or each other, bands outgrown by what samples them, the
wing's buried back, pipes and ladder clear of the openings, the flue's floor
above the sheet and the headroom under the terrace's edge.

### Rainwater and roof access

Gutters are painted on every eave, with six downpipes: two at the street, one
at the west end of the rear eave, one on each side of the wing by its gable,
and the terrace's on the wing's wall. The roof is steeper than 1:8 and the
stack is serviced from it, so there is a wall ladder at the west end of the
rear wall, 4.45 m to its top and so without a cage, a roof ladder above it,
and a 2 m walkway to the stack. Snow guards of two tubes run along the whole
street eave, over the terrace, and from there to the ladder.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1,806 | 12,000 | everything |
| `LOD1` | 1,322 | 4,000 | every other rung and guard bracket, four-sided pipes |
| `LOD2` | 736 | 1,500 | every fourth rung, no brackets or walkway posts, straight pipes |
| `LOD3` | 494 | 500 | the ladders' bare rails, one tube on the street's and the terrace's guards and none on the third, one vent, no terrace downpipe; the front door and the gables', rear room's and wash rooms' windows flush |

The count is lower than that of the catalog's older detached houses: one
storey, no dormer, porch or casing rings. Nothing was added to raise it.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 15.6 m largest dimension: **28, 62 and 125 m**,
  75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.06-0.08 at 28 m | 0.01-0.03 | 0.06-0.08 at 35 m | 0.01-0.03 |
| `LOD1`/`LOD2` | 0.04-0.11 at 62 m | 0.02-0.05 | 0.05-0.15 at 70 m | 0.02-0.06 |
| `LOD2`/`LOD3` | 0.07-0.17 at 125 m | 0.04-0.21 | 0.11-0.25 at 120 m | 0.06-0.28 |

- Without the walkway and the roof ladder, two dark lines on a sunlit slope,
  the rear view at the last switch differed by 0.39. `LOD3` therefore keeps
  the walkway as a three-sided bar and the ladder's rails, in place of the
  small vent and the terrace's downpipe.
- What still changes there is the roof ladder's rungs, the short snow guard
  and the reveals of the windows that go flush.
- `LOD3` against `LOD0` at 250 m, 75 degrees: 0.07-0.11.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 85 of 1,806 | 4.7 % |
| `LOD1` | 43 of 1,322 | 3.3 % |
| `LOD2` | 6 of 736 | 0.8 % |
| `LOD3` | 2 of 494 | 0.4 % |

They are the faces of the ladders' and the guards' brackets that look at the
rail or tube beside them, the terrace downpipe's back, and slivers where the
terrace's roof passes under the wing's eave. No wall stands inside the house.

## Known simplifications

- Frames, sills, log joints, sheet seams, gutters and the deck's gaps are
  painted, with their relief in the normal map.
- The logs' mitred corners show no joint line, and the logs no butt joints.
- The valleys have no flashing of their own; the seams meet on the fold.
- The heat pump has no brackets and no pipe to the wall.
- There are no outdoor lamps and no house number.
- The glass is opaque; nothing is modelled behind it.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, with these deviations across V only: roof 32 px/m and
  timber lining 40 px/m, along seams and boards that do not change that way;
  decking 36 px/m across its boards.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, roof, lining, soffit, gutter fascia, gable edge and decking, and
  one region per window or door kind, the stack's case, the heat pump and the
  flat patches. A log course is 16 px, the lining's boards 0.094 m.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The roof band is painted 18 px past the ridge, since the
  timber next to it otherwise reached the ridge as an orange line at mip 4.
- **Relief** in metres: log joints 0.018, lining 0.012, seams 0.030, gutter
  0.070, frames 0.018 and sills 0.020. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s at about half the usual amounts,
  for a house a few years old: a little splash over the plinth, dust in the
  log joints and on the deck.
- **Mips:** stress renders in `white`, the variant with the most contrast,
  with whole-atlas mip 3 at 62 m (`LOD1`, `LOD2`) and mip 4 at 125 m (`LOD2`,
  `LOD3`), oblique, rear and grazing. Courses and seams merge into even
  colour; roof edges, frames, the recess and the plinth hold. `LOD3`'s
  walkway and roof ladder sample the roof band, because the gutter's rows take
  up the pale trim beside them at mip 4.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 57, linear 0.036, in every variant, 0.25 to 0.32 of
the trim's linear value. Roughness 0.08, metallic 0. The frames (sRGB 80) and
the dark brown logs are kept lighter than real stain so that the panes stay
darker than what surrounds them.

## Variant list

| Variant | Logs, soffits and trim |
| --- | --- |
| `light_grey` (default) | light grey stain |
| `greige` | between grey and beige |
| `dark_brown` | dark brown stain |
| `white` | white |

Roof, gutters, frames, front door, plinth and deck are the same in all four;
the lining's timber differs by a shade. Geometry, UVs, ORM, normal map and
emission are shared.

## Night lighting

`_emission.png` marks the glazing, each pane a lit room painted neutral grey by
`glazing.night_rooms()`; the front door's side light takes part. Every tier
binds it with the emission factor zero. The reference lit factor is linear
`[1.0, 0.88, 0.72]`. One control lights the whole house, since windows of a
kind share a region. `variants.png` shows each colour by day and lit at night,
camera and exposure fixed between the rows; the light spill in it is the
renderer's, and no lights are exported.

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

- the six working views, two aerials from the rear and six views from eye
  level at `LOD0`, with a 1.8 m figure at the front step and by the deck;
- the tier pairs, mip stress renders and all four colours above;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, how the
dark brown variant's openings read at 50-150 m, and runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
