# omakotitalo_brick_dormer

## Style brief

A composite Finnish detached house of the mid 1980s, one and a half storeys:
red brick to the eaves, dark-stained boarding in the gables, and a 40 degree
roof of concrete tiles with its ridge along the street. The front door stands
in a gabled brick vestibule; beside it a gabled, boarded dormer looks out over
the street. The east gable carries a small timber balcony under the
oversailing roof, and at the back the roof runs on down over a glazed sunroom
with the back door.

All four sides are finished to be seen, so the house can stand on a lot
either way round. Four colours cover the period's usual brick and timber
combinations.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Main walls | 9.10 x 8.40 m |
| Vestibule, in front | 2.60 x 1.20 m |
| Sunroom, behind | 4.60 x 1.50 m |
| Overall, rakes and both flights of steps included | 10.60 x 13.20 m |

Heights: plinth and ground floor 0.31 m, upper floor 3.44 m, balcony deck
3.40 m, eave underside 3.95 m, ridge 7.79 m, chimney 8.65 m.

The pivot is the centre of `LOD0`'s plan bounds. The rakes set the bounds in
x (+-5.30) and the two flights of steps in y (+-6.60); every tier keeps both.
The walls lie at x -4.80 to 4.30 and y -4.10 to 4.30 in the build frame. The
front door's threshold is at (-1.30, 5.30) in the exported frame's x and z,
facing `+Z`.

## Story height

**3.125 m**, floor to floor (0.3125 to 3.4375 m), 40 brick courses. The upper
storey lies under the roof: its floor area in the sidecar, 52.9 m2, counts
only where the underside is 1.6 m or more over the floor. The ground floor is
79.6 m2 with the vestibule; the sunroom is in the footprint but not in the
area.

## Door leaf height

**2.10 m** for all three doors (front 0.95 m wide, sunroom and balcony doors
0.90 m), with no transom or fanlight.

## Window sills

Above the floor of their storey; heads 2.10 m to 2.36 m above it.

| Window | Size | Sill over the floor |
| --- | --- | --- |
| Street, wide | 2.40 x 1.30 m | 0.90 m |
| Street, small | 0.80 x 1.10 m | 1.00 m, its head level with the door's |
| Gables and rear | 1.80 x 1.30 m | 0.90 m |
| Dormer | 1.50 x 1.10 m | 1.26 m |
| Balcony window | 0.80 x 1.10 m | 1.00 m |
| Sunroom | 1.25 x 1.65 m | 0.45 m |

The dormer's sill is the highest, since its front stands on the tiles; it is
under the 1.4 m guide.

## Eave overhang

| Where | Projection |
| --- | --- |
| Main eaves | 0.50 m |
| West rake | 0.50 m |
| East rake | **1.00 m** |
| Vestibule's and dormer's eaves and sunroom's rakes | 0.30 m |

The east rake is past the 0.3-0.6 m default because it roofs the balcony.
Soffits are boarded and follow the slope.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): four wall rings (house, vestibule,
sunroom, dormer), the main roof slab with the sunroom's extension, the two
small gable roofs, the balcony, chimney, steps, downpipes and roof kit. Walls
run 0.10 m up into the slab over them and are trimmed by the union. Every
number the mesh shares with the atlas comes from `facade_atlas.py`.

- **The roof** has a slope of 0.84 (40 degrees), 18 tile courses from eave to
  ridge. The sunroom's roof is the rear slope run on by five more courses, so
  the courses carry through without a break. The dormer's and the
  vestibule's ridges both die into the main slab.
- **The chimney** is `asset_build.open_stack()`: a 0.13 m rim round a flue
  sunk 0.84 m, clear of the roof below, open on every tier.
- **The balcony** stands on two joists, its railing 1.02 m above the deck.
- **The roof window** in the rear slope stands 0.07 m proud.

`check_layout()` asserts what is invisible in the numbers: openings meeting a
corner, a roof or each other, both small ridges ending inside the main slab,
bands outgrown by what samples them, the balcony inside the rake, pipes and
kit clear of openings and roofs, the flue's floor above the roof.

### Rainwater and roof safety kit

Five downpipes (`scripts/downpipes.py`): two on each eave wall, one on the
sunroom's rear wall. The kit (`scripts/roof_safety.py`) serves the chimney
from the back: a wall ladder at the west end of the rear wall, a roof ladder
above it and a walkway to the chimney. The wall ladder is under 8 m and has
no cage. All sample the atlas's `PIPE_STRIP`.

Both flights have two 0.156 m risers, so neither has a handrail.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 2210 | 12,000 | casing rings, reveals and glass on every opening; eight-sided pipes; the kit with every rung |
| `LOD1` | 1616 | 4,000 | each opening one recess with its casing painted on it; four-sided pipes; every other rung |
| `LOD2` | 934 | 1,500 | openings still recessed; joists dropped; straight pipes; every fourth rung, no brackets or posts |
| `LOD3` | 488 | 500 | openings flush; roof kit and the sunroom's pipe dropped; three-sided pipes; steps as one slope; balcony as one closed box |

Measured by building without them: the roof kit takes 1038, 756, 222 and 0
triangles on the four tiers, the pipes 412, 212, 98 and 56, the recessed or
flush openings 390, 274, 276 and 144. The count is close to the catalog's
other detached houses.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 13.2 m largest dimension: **24, 53 and
  106 m**, 75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.12-0.39 at 24 m | 0.06-0.10 | 0.13-0.41 at 35 m | 0.05-0.12 |
| `LOD1`/`LOD2` | 0.03-0.06 at 53 m | 0.02-0.03 | 0.03-0.07 at 70 m | 0.02-0.03 |
| `LOD2`/`LOD3` | 0.14-0.26 at 106 m | 0.10-0.41 | 0.20-0.35 at 120 m | 0.14-0.52 |

- `LOD0` to `LOD1`: the casings sink into the recess, seen as a slightly
  wider shadow round the front openings.
- `LOD1` to `LOD2`: no change found by eye.
- `LOD2` to `LOD3`: the front door and windows lose their reveal's shadow, so
  the door reads a little brighter, and at night the obliquely seen windows
  show their whole pane. The roof ladder and walkway go; side by side they
  are missed from the rear, as a thin line beside the chimney.
- The roof window and the balcony stay to the last tier because their loss
  was visible at 106 m.

`red_brick_white`, the variant with the most contrast, was also compared at
106 m on `LOD0`, `LOD2` and `LOD3` under two sun directions.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 39 of 2210 | 1.8 % |
| `LOD1` | 25 of 1616 | 1.5 % |
| `LOD2` | 11 of 934 | 1.2 % |
| `LOD3` | 3 of 488 | 0.6 % |

The largest candidates are the inner face of the balcony's railing, exterior
surface that the sampled rays leave only through the narrow gap between rail
and roof. On `LOD3` two are the roof window's underside, a closure face
0.02 m over the tiles. No wall stands inside the house.

## Known simplifications

- The railing's gaps are painted dark, not open: a see-through railing would
  need alpha.
- The gutters, verge boards, tile courses, ridge tiles, sills and mullions are
  painted, with their relief in the normal map.
- The sunroom is opaque glass like every other window; nothing is modelled
  behind it.
- No gutter or pipe on the vestibule's and the dormer's small roofs.
- `LOD3` drops the roof kit and the sunroom's downpipe, draws the steps as one
  slope and closes the balcony's top at the railing's height.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, with these deviations: the gable boarding is 32 px/m
  along its boards, where only grain changes, and the roof band is 288 px for
  6.14 m of slope, 47 px/m.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, boarding, tiles, fascia with gutter, soffit and verge, and one
  region per opening kind, the chimney, the railing and the flat patches.
- **The brick** is `scripts/brickwork.py`'s module, and the wall band's V is
  height from the ground, so ground splash and the eave's shelter sit in it.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters.
- **Relief** in metres: tile roll 0.030 and course nose 0.022, battens 0.016,
  casings 0.020, sills 0.030, sashes 0.012, gutter 0.065 half round, verge
  boards 0.022. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s at the moderate level, placed by
  `weather()`.
- **Mips:** stress renders with whole-atlas mip 3 at 53 m (`LOD1`, `LOD2`) and
  mip 4 at 106 m (`LOD2`, `LOD3`, `red_brick_white`), front, oblique, grazing
  and rear. The tile courses and brick bond merge into even colour; casings,
  verge boards and window bars hold their colours. At mip 4 the white fascia
  bleeds into the gutter rows beside it, so in `red_brick_white` the roof
  ladder and walkway turn pale on `LOD2`; the rows measure sRGB
  110/64/52 at mip 0, 117/85/76 at mip 3 and 169/158/151 at mip 4.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 57, linear 0.037, in every variant, darker than the
trim beside it (0.26 to 0.40 of its linear value). Roughness 0.08, metallic 0.
Panes differ by opening kind, not by window.

## Variant list

| Variant | Brick | Timber and joinery | Tiles |
| --- | --- | --- | --- |
| `red_brick` (default) | red | brown stain | brown |
| `white_brick` | white | black stain | dark grey |
| `yellow_brick` | yellow | brown stain | brown-grey |
| `red_brick_white` | red | white paint, green-grey door | red |

Sheet metal (gutters, pipes, ladders, sills) follows the dark timber, and in
`red_brick_white` the red of the tiles: white ladders stood out on the red
roof and went abruptly at the last switch. Geometry, UVs, ORM, normal map and
emission are the same for all four.

## Night lighting

`_emission.png` marks the glazing, each pane a lit room painted neutral grey by
`glazing.night_rooms()`; the doors' lights, sunroom and roof window take part.
Every tier binds it with the emission factor zero. The reference lit factor is
linear `[1.0, 0.88, 0.72]`. One control lights the whole house, since windows
of a kind share a region. `variants.png` shows each colour by day and lit at
night, camera and exposure fixed between the rows; the light spill in it is
the renderer's, and no lights are exported.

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

- the six working views and an aerial from the rear at `LOD0`, close-ups of
  the vestibule, dormer, balcony, sunroom, roof kit and steps;
- the tier pairs, mip stress renders and all four colours above;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, and
runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
