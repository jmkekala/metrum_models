# omakotitalo_barn_gable

## Style brief

A composite Finnish detached house of the late 2010s in the form of a barn: one
plain long volume under a steep roof of dark standing-seam sheet, its ridge
along the street, eaves and verges cut almost flush. Dark upright boards with
battens cover the walls, trim in the same colour. A row of four tall windows
faces the street beside the front door's recess, whose warm timber lining is
the only light wood on the house. Each gable has one large window a storey, the
back a terrace between two wide windows, and a slim steel flue stands behind
the ridge.

No dormers, glazing bars, corner boards or ornament: the volume, the recess and
the undivided glass carry it. The gables are finished as well as the front, so
the house can stand with either to the street.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls | 13.00 x 7.80 m |
| Entrance recess, cut into the front | 3.00 x 1.20 m |
| Landing before the door | 3.00 x 1.00 m |
| Terrace, behind | 6.20 x 2.40 m, its step included |
| Overall, roof, landing and terrace included | 13.20 x 11.20 m |

Heights: landing 0.15 m, plinth, ground floor and terrace 0.30 m, upper floor
3.40 m, eave underside 4.20 m, ridge 7.73 m, flue 8.60 m.

The pivot is the centre of `LOD0`'s plan bounds. The verges set the bounds in x
(+-6.60), the landing and the terrace in y (+-5.60); every tier keeps all four.
The walls lie at y -4.60 to 3.20 in the build frame. The front door's threshold
is at (3.35, 3.40) in the exported frame's x and z, facing `+Z`, 1.20 m behind
the front wall's face.

The sidecar's footprint is the walls with the recess left out; the landing and
the terrace are outside it.

## Story height

**3.10 m**, floor to floor (0.30 to 3.40 m). The upper storey is under the
roof, its eave walls 0.80 m over the floor. Floor areas in the sidecar, over
the outer walls: 97.8 m2 down, the recess left out, and 76.6 m2 up, where the
roof's underside is 1.6 m or more over the floor. Inside 0.35 m walls and a
lined roof that is about 83 and 57 m2 of living area, 140 m2 in all.

## Door leaf height

**2.10 m** for both doors (front 0.95 m wide, terrace door 1.00 m), with no
transom or fanlight. The front leaf has a tall narrow light in it.

## Window sills

Above the floor of their storey. The tall windows stand on the plinth by their
casing; their heads are 2.10 or 2.16 m up, level with the doors'.

| Window | Size | Sill over the floor |
| --- | --- | --- |
| Street row, four | 1.00 x 2.10 m | 0.06 m |
| Gables, ground storey | 1.80 x 2.10 m | 0.06 m |
| Beside the terrace door, two | 1.80 x 2.04 m | 0.06 m |
| Beside the front door | 0.65 x 2.04 m | 0.06 m |
| Bedroom, rear | 1.20 x 1.20 m | 0.90 m |
| Gables, upper storey | 1.60 x 1.60 m | 0.50 m |

Every pane is undivided.

## Eave overhang

**0.15 m** at the eaves, **0.10 m** at the verges, a deliberate departure from
the 0.3-0.6 m default: the nearly flush roof edge is the mark of the type. The
soffit follows the slope, in the wall's colour.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): the one wall ring with the entrance
recess cut into it, the roof slab, flue, landing, terrace, downpipes, roof
ladder and walkway. Walls run up into the slab and are trimmed by the union.
The wall ladder and the snow guards, and on `LOD3` the walkway's plank, are
lean solids that cut nothing, appended after the weld. Every number the mesh
shares with the atlas comes from `facade_atlas.py`.

- **The roof** has a slope of 0.84 (40 degrees) and a 0.25 m edge.
- **The entrance recess** is 3.00 m wide, 1.20 m deep and 2.50 m high, lined
  on its back, sides and soffit; its floor is the ground floor's level.
- **The gables' boards** break at a flashed joint 3.30 m up.
- **The flue** is round, 0.30 m across, open at the top: a 0.035 m rim round a
  bore sunk 1.00 m, clear of the roof below, on every tier.
- **Two risers** of 0.15 m at the door and round the terrace's outer edge, so
  no handrails.

`check_layout()` asserts openings clear of corners, roof, joint, recess and
each other, bands not outgrown by what samples them, pipes and ladder clear of
openings and terrace, and the flue's floor above the roof.

### Rainwater, roof safety kit and snow guards

Four downpipes (`scripts/downpipes.py`), one at each corner of the eave walls.
The overhang is too shallow for a swan-neck, so they run straight up into the
soffit. The kit (`scripts/roof_safety.py`) serves the flue from the back: a
wall ladder on the rear eave wall beside the terrace, a roof ladder above it
and a walkway to the flue. The wall ladder is under 8 m and has no cage.

A snow guard of two bars on brackets runs 0.45 m up the slope from each eave,
broken at the back for the ladder. It is under the 0.25 m relief threshold and
modelled because, on a roof this plain, its line and shadow are what divides
it; the cost is below. All of it samples the atlas's `PIPE_STRIP`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1718 | 12,000 | casing rings, reveals and glass on every opening; eight-sided pipes, ten-sided flue; the kit with every rung; guards with brackets |
| `LOD1` | 1252 | 4,000 | four-sided pipes, eight-sided flue; every other rung; guard brackets as tetrahedra |
| `LOD2` | 638 | 1,500 | each opening one recess with its casing painted on it; straight pipes; every fourth rung; guards without brackets |
| `LOD3` | 486 | 500 | openings still recessed; four-sided flue; the wall ladder two bare rails, the walkway its plank, the roof ladder gone; one bar a guard |

Measured by building without them: the ladders and walkway take 718, 494, 140
and 28 triangles on the four tiers, the snow guards 272, 148, 48 and 24, the
pipes 200, 102, 64 and 64, the wall openings outside the recess 294, 294, 198
and 198. The count is under the catalog's other detached houses because the
house is a single volume.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front, oblique, rear and both sides, by noon and by night, at two sets
of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 13.2 m largest dimension: **24, 53 and
  106 m**, 75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.04-0.17 at 24 m | 0.01-0.02 | 0.06-0.17 at 35 m | 0.01-0.02 |
| `LOD1`/`LOD2` | 0.10-0.22 at 53 m | 0.04-0.18 | 0.11-0.27 at 70 m | 0.04-0.20 |
| `LOD2`/`LOD3` | 0.01-0.16 at 106 m | 0.03-0.05 | 0.02-0.21 at 120 m | 0.03-0.04 |

- `LOD0` to `LOD1`: the pipes' and the ladder's edges only. The casings stay on
  the wall a tier longer than elsewhere, since their sinking was the largest
  change at 24 m.
- `LOD1` to `LOD2`: the casings sink into the recess, a slightly wider shadow
  round the openings; the rungs thin out.
- `LOD2` to `LOD3`: the roof ladder goes, missed from the rear as a thin line.
  The plank and its shadow beside the flue stay because their loss showed at
  106 m.
- The recess and all openings stay recessed to the last tier: on dark walls the
  reveals' shadow and the lit lining are what they are seen by.

The other three colours were also compared at 106 m on `LOD0`, `LOD2` and
`LOD3` under two sun directions, and `LOD3` was rendered at 200 and 300 m.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 135 of 1718 | 7.9 % |
| `LOD1` | 52 of 1252 | 4.2 % |
| `LOD2` | 12 of 638 | 1.9 % |
| `LOD3` | 2 of 486 | 0.4 % |

The largest candidates are the roof ladder's undersides close over the sheet
and, on `LOD3`, the flue's floor; none is vertical. No wall stands inside the
house.

## Known simplifications

- The gutters, verge boards, seams, battens, joint, casings and sills are
  painted, with their relief in the normal map.
- The flue has no base flashing and no rain cap; the flue is left open.
- The terrace and the landing are solid blocks, without the gap under a deck.
- No concrete floor slab at any door: the front door stands on the recess's
  floor and the terrace door on the terrace.
- The recess has no lamp.
- `LOD3` drops the roof ladder, the rungs and the guards' lower bar.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, with these deviations: the gables' boards above the
  joint, the recess's lining and the roof down its slope are 32 px/m along the
  board or sheet, and the terrace's boards 8 px/m along theirs, where nothing
  but grain changes.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, gable, roof, fascia with gutter, verge, lining and deck, and one
  region per opening kind, the flue and the flat patches.
- **The wall band's V is height from the ground,** so ground splash sits in it.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters. The roof band's own colour runs on 20 px past the ridge
  against a line there in the coarse mips.
- **Relief** in metres: battens 0.018, casings 0.022, sills 0.030, sashes
  0.014, roof seams 0.030, joints of the lining 0.008 and the deck 0.010,
  gutter 0.060 half round. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s below its moderate level, placed
  by `weather()`: the house is a few years old. The roof's roughness is kept
  nearly even, since patches in it showed as stains in the sheen.
- **Mips:** stress renders with whole-atlas mip 3 at 53 m (`LOD1`, `LOD2`) and
  mips 3 and 4 at 106 m (`LOD2`, `LOD3`), front, oblique and rear, in `black`.
  Boards and, at mip 4, roof seams merge into even colour; window frames,
  recess, joint and plinth hold. The fascia bleeds into the gutter rows beside
  it: in `barn_red` they measure sRGB 76/76/77 at mip 0, 92/60/55 at mip 3 and
  82/66/64 at mip 4, so far pipes and ladders turn reddish. In `black` they
  stay within 5.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 53, linear 0.032, in every variant, darker than the
frame beside it (0.29 to 0.32 of its linear value). Roughness 0.08, metallic 0.
Boards, casings and frames are painted no darker than about sRGB 77, so the
glass stays the darkest thing on the wall. Panes differ by opening kind, not by
window; the street row has two, the outer pair and the inner.

## Variant list

| Variant | Boards, casings, verges | Sheet roof | Recess lining |
| --- | --- | --- | --- |
| `black` (default) | black stain | near black | warm spruce |
| `dark_grey` | dark grey | near black | warm spruce |
| `barn_red` | red ochre | black | pale spruce |
| `natural_brown` | brown oil | black | pale spruce |

Frames, doors, gutters, pipes, ladders and guards are dark in all four.
Geometry, UVs, ORM, normal map and emission are the same for all four.

## Night lighting

`_emission.png` marks the glazing, each pane a lit room painted neutral grey by
`glazing.night_rooms()`; the doors' lights take part. Every tier binds it with
the emission factor zero. The reference lit factor is linear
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

- the six working views, two aerials and three from eye level at `LOD0`,
  close-ups of the entrance, both gables, terrace, roof kit and eave;
- the tier pairs, mip stress renders and all four colours above;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, runtime
cost, and how the house stands with a gable to the street.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
