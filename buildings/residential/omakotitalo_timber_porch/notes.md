# omakotitalo_timber_porch

## Style brief

A composite Finnish detached house of the early 1990s: two full storeys of
pale horizontal boarding with white corner boards, under a low-pitched
standing-seam roof, its gable to the street. The front door stands in a
glazed porch that carries the upper floor's balcony. Beside it a living-room
window, a panel of diagonal boards and a bedroom window make one framed column
up the gable, with a half-round light over them. A shallow bay opens the
living room to the side, and a boarded terrace with the back door lies along
the rear gable.

The low roof, the oblong two-storey body and the porch with its balcony set it
apart from a post-war house with a steep roof and a half storey under it. All
four sides are finished to be seen.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Main walls | 7.80 x 8.90 m |
| Porch, in front | 2.70 x 1.40 m |
| Side bay, east | 0.80 x 2.60 m |
| Terrace, behind | 4.60 x 1.50 m, steps 0.60 m more to the east |
| Overall, roof, steps, terrace and wall ladder included | 9.56 x 13.40 m |

Heights: plinth and ground floor 0.45 m, balcony deck 3.47 m, upper floor
3.55 m, eave underside 6.20 m, ridge 8.44 m, chimney 9.05 m.

The pivot is the centre of `LOD0`'s plan bounds. The wall ladder (west) and
the bay's roof (east) set the bounds in x (+-4.78), the front steps and the
terrace in y (+-6.70); every tier keeps all four. The walls lie at x -4.10 to
3.70 and y -3.70 to 5.20 in the build frame. The front door's threshold is at
(-1.20, 5.10) in the exported frame's x and z, facing `+Z`.

The sidecar's footprint is the walls with porch and bay; the terrace is
outside it.

## Story height

**3.10 m**, floor to floor (0.45 to 3.55 m). The upper storey is full height:
its walls stand 2.65 m over the floor at the eaves. Floor areas in the
sidecar: 75.3 m2 down, porch and bay included, and 69.4 m2 up.

## Door leaf height

**2.10 m** for all three doors (front 0.95 m wide, back and balcony doors
0.90 m), with no transom or fanlight. The half-round light is in the front
door's leaf.

## Window sills

Above the floor of their storey. Every head is 2.10 m above it, level with the
doors'.

| Window | Size | Sill over the floor |
| --- | --- | --- |
| Living rooms, front, rear and bay; rear upper room | 1.80 x 1.50 m | 0.60 m |
| Bay's side lights | 0.40 x 1.50 m | 0.60 m |
| Square windows | 1.20 x 1.20 m | 0.90 m |
| Small window, west | 0.60 x 0.90 m | 1.20 m |
| Porch, beside the door | 0.42 x 1.75 m | 0.35 m |
| Porch, sides | 1.00 x 1.75 m | 0.35 m |

The half-round lights, 1.00 m wide, light the loft: 3.13 m above the upper
floor. The front gable carries two openings a storey, a door and a window; the
rear one carries a door and a window down and one window up.

## Eave overhang

| Where | Projection |
| --- | --- |
| Main eaves and rakes | 0.50 m |
| Bay's roof, eave | **0.28 m** |
| Bay's roof, ends | **0.25 m** |

The bay's short roof is under the 0.3-0.6 m default: its eave lies on the plan
bounds, and a deeper one would hang over the bay's window. Soffits are boarded
and follow the slope.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): three wall rings (house, porch, bay),
the roof slab, the bay's roof, the balcony and terrace with their railings,
the chimney, steps, downpipes, roof ladder and walkway. Walls run up into the
slab over them and are trimmed by the union. The wall ladder and both
handrails are lean solids that cut nothing, appended after the weld, as are
`LOD3`'s downpipes. Every number the mesh shares with the atlas comes from
`facade_atlas.py`, the layout of the porch's and the bay's walls included.

- **The roof** has a slope of 0.51 (27 degrees) and a 0.25 m edge.
- **The framed column** of two windows and the diagonal panel shares its
  edges, so the wall gives up one hole for the three.
- **The balcony** stands on the porch and oversails the front door by
  0.45 m, so it is the door's canopy. Its railing is 1.03 m above the deck, the
  terrace's 0.90 m above its own.
- **The chimney** is clad in the roof's sheet and open at the top: a 0.13 m
  rim round a flue sunk 1.00 m, clear of the roof below, on every tier.
- **The steps**: three 0.15 m risers at the front, up to a 1.00 m landing, and
  three at the terrace's east end.

`check_layout()` asserts what is invisible in the numbers: openings meeting a
corner, a roof, the belt board or each other, the column's parts standing on
each other, bands outgrown by what samples them, the bounds balanced about the
pivot, the bay's roof clear of the windows over and under it, pipes, ladder
and handrails clear of openings, the flue's floor above the roof.

### Rainwater, roof safety kit and handrails

Four downpipes (`scripts/downpipes.py`), two on each eave wall. The kit
(`scripts/roof_safety.py`) serves the chimney from the back: a wall ladder at
the rear end of the west eave wall, a roof ladder above it and a walkway to
the chimney. The wall ladder is under 8 m and has no cage. Both flights have
three risers and a handrail on the right going up (`scripts/handrails.py`);
the terrace's railing ends at its handrail's height. All sample the atlas's
`PIPE_STRIP`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 2094 | 12,000 | casing rings, reveals and glass on every opening; eight-sided pipes; the kit with every rung |
| `LOD1` | 1520 | 4,000 | each opening one recess with its casing painted on it; four-sided pipes; every other rung |
| `LOD2` | 1084 | 1,500 | straight pipes; every fourth rung; openings still recessed |
| `LOD3` | 498 | 500 | openings flush; the porch's and the bay's walls one face each; handrails, roof ladder and walkway dropped, the wall ladder two bare rails; soffits one colour; the terrace's steps as one slope |

Measured by building without them: the roof kit's ladder and walkway take 392,
312, 74 and 0 triangles on the four tiers, the pipes 326, 170, 70 and 48, the
recessed or flush openings 642, 436, 440 and 156, the corner boards 68, 66, 72
and 42, the handrails 108 on `LOD2`. The count is close to the catalog's other detached houses.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front, oblique, rear and both sides, by noon and by night, at two sets
of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 13.4 m largest dimension: **24, 54 and
  107 m**, 75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.31-0.86 at 24 m | 0.18-0.30 | 0.36-0.93 at 35 m | 0.18-0.34 |
| `LOD1`/`LOD2` | 0.04-0.21 at 54 m | 0.04-0.05 | 0.04-0.21 at 70 m | 0.03-0.05 |
| `LOD2`/`LOD3` | 0.35-1.22 at 107 m | 0.30-1.14 | 0.35-1.38 at 120 m | 0.27-1.20 |

- `LOD0` to `LOD1`: the casings sink into the recess, seen as a slightly
  wider shadow round the front openings.
- `LOD1` to `LOD2`: the wall ladder's rungs thin out, seen from the west side.
  The handrails stay a tier longer than `scripts/handrails.py`'s default,
  since their loss showed at 54 m.
- `LOD2` to `LOD3`: the front door and windows lose their reveal's shadow, so
  the door reads a little brighter, and at night the obliquely seen windows
  show their whole pane. The roof ladder and walkway go, missed from the rear
  and the west as a thin line beside the chimney, and so do the handrails, a
  faint thread from the sides.
- The balcony stays open at the top, the corner boards white and the pipes
  four-sided to the last tier, because their loss was visible at 107 m.

The other three colours were also compared at 107 m on `LOD0`, `LOD2` and
`LOD3` under two sun directions.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 83 of 2094 | 4.0 % |
| `LOD1` | 50 of 1520 | 3.3 % |
| `LOD2` | 24 of 1084 | 2.2 % |
| `LOD3` | 3 of 498 | 0.6 % |

The largest candidates are the walkway's and the roof ladder's undersides close
over the sheet; vertical ones come to 0.1 m2 at most. No wall stands inside
the house. The lean ladder, handrails and `LOD3` pipes are closed solids of
their own that meet nothing.

## Known simplifications

- The railings' gaps are painted, not open: a see-through railing would need
  alpha.
- The gutters, verge boards, seams, belt board, corner boards, sills and
  glazing bars are painted, with their relief in the normal map.
- The porch is opaque glass like every other window; nothing is modelled
  behind it.
- No downpipe on the bay's roof.
- No concrete floor slab at any door: the front door stands on its landing,
  the back door on the terrace and the balcony door on a sill over its deck.
- `LOD3` drops the handrails, roof ladder and walkway, and draws the terrace's
  steps as one slope with the railing run on to them and to the ground.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, with these deviations: the gable boarding is 32 px/m
  along its boards and the roof 32 px/m down the slope, where little but grain
  changes, and the wall copies below are 32 px/m both ways.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, gable boarding, sheet roof, fascia with gutter, soffit, verge and
  corner boards, and one region per opening kind, the diagonal panel, the
  chimney, the railing and the flat patches.
- **The wall band's V is height from the ground,** so ground splash and the
  eave's shelter sit in it.
- **Wall copies for `LOD3`:** the porch's and the bay's four walls, each whole
  at half density, made from the finished maps by `far_walls()` so that every
  pane keeps its own room. No nearer tier samples them.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The roof band's own colour runs on 20 px past the ridge,
  which kept a pale line off the ridge in the coarse mips.
- **Relief** in metres: board joints 0.010, casings and corner boards 0.022,
  sills 0.030, sashes 0.012, belt board 0.026, roof seams 0.028, railing boards
  0.020, gutter 0.065 half round. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s at the moderate level, placed by
  `weather()`.
- **Mips:** stress renders with whole-atlas mip 3 at 54 m (`LOD1`, `LOD2`) and
  mips 3 and 4 at 107 m (`LOD2`, `LOD3`), front, oblique, grazing and rear, in
  `pastel_blue`. The boarding merges into even colour; corner boards, casings,
  panel and window bars hold. At mip 4 the half-density wall copies blur on
  `LOD3`: the porch's lights fade into its boarding while the door stays. The
  white fascia bleeds into the gutter rows beside it, so ladders and pipes turn
  paler: the rows measure sRGB 117/58/49 at mip 0, 135/106/100 at mip 3 and
  144/125/121 at mip 4 in `pastel_blue`.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 51, linear 0.029, in every variant, darker than the
trim beside it (0.23 to 0.24 of its linear value). Roughness 0.08, metallic 0.
Panes differ by opening kind, not by window; the square window has two.

## Variant list

| Variant | Boarding | Corner boards, casings, railings | Sheet roof | Front door |
| --- | --- | --- | --- | --- |
| `pastel_blue` (default) | pale blue | white | red | blue |
| `pale_yellow` | pale yellow | white | grey | green-grey |
| `white` | white | blue-grey | blue-grey | blue-grey |
| `grey_green` | grey-green | white | red | red-brown |

Gutters, pipes, ladders, sills and the chimney's cladding follow the roof.
Geometry, UVs, ORM, normal map and emission are the same for all four.

## Night lighting

`_emission.png` marks the glazing, each pane a lit room painted neutral grey by
`glazing.night_rooms()`; the doors' lights, the porch and the half-round lights
take part. Every tier binds it with the emission factor zero. The reference
lit factor is linear `[1.0, 0.88, 0.72]`. One control lights the whole house,
since windows of a kind share a region. `variants.png` shows each colour by
day and lit at night, camera and exposure fixed between the rows; the light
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

- the six working views, two aerials and three from eye level at `LOD0`,
  close-ups of the porch, balcony, bay, terrace, roof kit and gable;
- the tier pairs, mip stress renders and all four colours above;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, and
runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
