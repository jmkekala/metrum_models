# omakotitalo_mono_pitch_box

## Style brief

A composite Finnish detached house of 2020: one plain two-storey box in
upright boards under a single-pitch standing-seam roof that rises toward the
street. The street front has a deep entrance recess lined in warm timber and
a few large undivided windows in slim dark frames; trim is the wall's own
colour. Behind, a sliding door opens on a deck, half of it under a thin flat
canopy on two posts. A slim steel flue stands by the rear eave.

There is no ornament, so the house rests on its proportions: the tall street
wall against the low garden one, few and large openings, and timber only
where something is set back. Both sides are finished to be seen, since the
house may stand with either one to the street.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls | 10.40 x 8.60 m |
| Entrance recess, inside the walls | 2.40 x 1.30 m |
| Deck behind, its step included | 6.40 x 2.75 m |
| Canopy over the deck | 3.20 x 2.40 m |
| Overall, eaves, step and deck included | 10.80 x 11.70 m |

Heights: plinth and ground floor 0.30 m, upper floor 3.40 m, roof's underside
6.10 m at the rear wall and 7.53 m at the street wall, roof edges 6.36 and
7.91 m, flue 7.95 m.

The pivot is the centre of `LOD0`'s plan bounds. The roof's sides set the
bounds in x (+-5.40); in y the front eave, with the entrance step under it,
and the deck's step behind (+-5.85). Every tier keeps all of them. The front
door's threshold is at (2.60, 4.20) in the exported frame's x and z, in the
back wall of the recess, facing `+Z`.

## Story height

**3.10 m**, floor to floor. The upper storey has 2.70 m under the roof at the
rear wall and 4.13 m at the street, where the ceiling follows the slope. Floor
areas in the sidecar are to the walls' outside: 86.3 m2 without the recess,
and 89.4 m2. Inside 0.35 m walls that is about 73 and 77 m2, 149 m2 in all.

## Door leaf height

**2.10 m** for both doors: the front door's leaf is 1.00 m wide beside a
full-height side light, the sliding leaf's clear opening 1.10 m. No transom.

## Window sills

Above the floor of their storey.

| Window | Size, frame included | Sill | Head |
| --- | --- | --- | --- |
| Living rooms, street and garden | 2.40 x 2.20 m | 0.10 m | 2.30 m |
| Ground floor, one in each side | 1.80 x 2.10 m | 0.20 m | 2.30 m |
| Upper street rooms, two | 2.00 x 1.80 m | 0.70 m | 2.50 m |
| Upper floor, sides and rear | 1.80 x 1.50 m | 0.80 m | 2.30 m |
| Utility room and bathroom, rear | 1.20 x 0.60 m | 1.70 m | 2.30 m |

The low sills are the period's near floor-to-ceiling glazing. The small
windows are the high ones of washrooms, their heads in line with the others;
they alone are above the 1.4 m guide.

## Eave overhang

**0.35 m** at the street and the rear, sloping boarded soffits, a 0.32 m
fascia. **0.20 m** at the two sides, under the 0.3 m default: a box of this
kind has tight verges.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): the wall ring with its recess, the roof
slab, canopy and posts, flue, vents, step, deck, downpipes and roof ladder.
Every number the mesh shares with the atlas comes from `facade_atlas.py`.

- **The wall ring** is split at the storey joint (z 3.25), a flashing between
  two lengths of boards, because the boards above it use a band of their own.
- **The roof** is one slab at 1:6 whose underside is split at the walls, so
  the soffits have UVs of their own.
- **The recess** has a concrete floor level with the ground floor, over the
  plinth, and one 0.15 m step before it. Its door unit is set 0.08 m deeper,
  the side light toward the middle of the house.
- **Reveals** are 0.16 m deep. Those of the tall ground-floor windows are
  lined in timber, the rest in the wall's colour.
- **The flue** is a round tube open at the top, its bore sunk 1.05 m to a
  sooted floor clear of the roof, on every tier.
- **Appended after the weld,** as closed solids that touch nothing: the wall
  ladder (`roof_safety`'s lean kit), the snow guard and the heat pump's
  outdoor unit, which hangs 0.06 m off the rear wall.
- **Steps:** two 0.15 m risers front and rear, so there is no handrail.

`check_layout()` asserts what is invisible in the numbers: openings meeting a
corner, the roof, the storey joint or each other, bands outgrown by what
samples them, pipes and ladder clear of the openings, the flue beside the roof
ladder and its floor above the sheet.

### Rainwater and roof access

One gutter, at the rear eave, painted on the fascia, with a downpipe at each
rear corner. The roof is steeper than 1:8 and the flue is serviced from it, so
there is a wall ladder at the east end of the rear wall, 7.36 m to its top and
so without a cage, and a roof ladder up to the flue, which stands 0.4 m beside
it. No walkway is needed. Two snow guard tubes run along the rear eave, broken
at the ladder.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1,350 | 12,000 | everything |
| `LOD1` | 1,036 | 4,000 | every other rung and guard bracket, four-sided pipes, an eight-sided flue |
| `LOD2` | 674 | 1,500 | every fourth rung, no brackets, straight pipes, no flue collar |
| `LOD3` | 490 | 500 | no roof ladder, the wall ladder's bare rails, one guard tube, a square flue; the front door, and the upper and small rear windows, flush |

The count is about half that of the catalog's older detached houses: one
volume, one roof plane, no dormer, porch or casing rings. Nothing was added to
raise it.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 11.7 m largest dimension: **21, 47 and 94 m**,
  75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.00-0.08 at 21 m | 0.01-0.02 | 0.01-0.08 at 35 m | 0.01-0.02 |
| `LOD1`/`LOD2` | 0.01-0.12 at 47 m | 0.02-0.04 | 0.02-0.10 at 70 m | 0.02-0.03 |
| `LOD2`/`LOD3` | 0.08-0.22 at 94 m | 0.04-0.33 | 0.10-0.26 at 120 m | 0.04-0.38 |

- With every window flush at `LOD3` the black house lost its openings' shadow
  lines, and the front view differed by 0.36. The street, side and tall garden
  windows therefore keep their reveals to the last tier.
- What still changes at the last switch is at the rear: the upper windows'
  reveals, the roof ladder and one of the two guard tubes.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 66 of 1,350 | 4.9 % |
| `LOD1` | 33 of 1,036 | 3.2 % |
| `LOD2` | 5 of 674 | 0.7 % |
| `LOD3` | 2 of 490 | 0.4 % |

They are the flue's sunk floor and the faces of the ladders' and the guard's
brackets that look at the rail or tube beside them. No wall stands inside the
house.

## Known simplifications

- Frames, sills, board joints, sheet seams, the gutter and the deck's gaps are
  painted, with their relief in the normal map.
- The canopy has no gutter or drain of its own.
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

- **Density 64 px/m**, with these deviations across V only, along boards and
  seams that do not change that way: boards over the storey joint and the
  timber lining 32 px/m, roof 24 px/m; decking 36 px/m across its boards.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, the upper boards, roof, lining, soffit, gutter fascia, plain
  roof edge and decking, and one region per window or door kind, the heat pump
  and the flat patches. Boards are 0.145 m wide (110 round the atlas), the
  lining's 0.094 m.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters.
- **Relief** in metres: board joints 0.010, lining 0.012, seams 0.030, gutter
  0.070, frames 0.018 and sills 0.020. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s at about half the usual amounts,
  for a house a few years old: a little splash over the plinth, faint runs on
  the roof, dust on the deck.
- **Mips:** stress renders in `white`, the variant with the most contrast,
  with whole-atlas mip 3 at 47 m (`LOD1`, `LOD2`) and mip 4 at 94 m (`LOD2`,
  `LOD3`), oblique, rear and grazing. Boards and seams merge into even colour;
  roof edges, frames, the recess and the plinth hold, and no band leaks into
  its neighbour.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 53, linear 0.031, in every variant, 0.23 to 0.30 of
the trim's linear value. Roughness 0.08, metallic 0. The black boards (sRGB
77) and the frames (80) are kept lighter than real black stain so that the
panes stay darker than what surrounds them.

## Variant list

| Variant | Boards | Front door |
| --- | --- | --- |
| `black` (default) | black stain | black |
| `white` | white | black |
| `warm_grey` | warm grey | black |
| `petrol_blue` | muted petrol blue | the boards' colour |

Roof, gutter, frames, plinth and deck are the same in all four; the lining's
timber differs by a shade. Geometry, UVs, ORM, normal map and emission are
shared.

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

- the six working views, an aerial from the rear and five views from eye
  level at `LOD0`, with a 1.8 m figure at the front door and on the garden
  side;
- the tier pairs, mip stress renders and all four colours above;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, how the
black variant's openings read at 50-150 m, and runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
