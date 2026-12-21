# omakotitalo_render_timber

## Style brief

A composite Finnish detached house of 2014 for a narrow lot: one plain rendered
two-storey volume with its low gable to the street, under dark standing-seam
sheet. Heat-treated timber, laid level, is the only ornament: it fills the
panels between windows that stand over one another, lines the entrance cut out
of the street corner, and clads the wall behind the terrace. The terrace runs
the full width of the garden side under a flat roof on slim dark posts.

Windows are few, large and undivided, in slim dark frames. Eaves, gutters,
pipes, stack and frames share one near black. No dormers, glazing bars, corner
boards or ornament.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Walls | 8.20 x 10.80 m |
| Entrance, cut out of the street corner | 2.50 x 1.50 m |
| Step before it | 2.50 x 0.30 m |
| Terrace, behind | 8.30 x 2.20 m, its step included |
| Overall, eaves, wall ladder and terrace included | 9.18 x 13.30 m |

Heights: step 0.15 m, plinth, ground floor and terrace 0.30 m, upper floor
3.40 m, eave underside 6.10 m, ridge 8.02 m, stack 8.75 m.

The pivot is the centre of `LOD0`'s plan bounds. The east eave and the wall
ladder's rails set the bounds in x (+-4.59), the front verge and the terrace's
step in y (+-6.65); every tier keeps all four. The walls lie at x -4.01 to 4.19
and y -6.35 to 4.45 in the build frame. The front door's threshold is at
(2.60, 4.85) in the exported frame's x and z, facing `+Z`, 1.50 m behind the
front wall's face.

The sidecar's footprint is the walls with the entrance left out; the step and
the terrace are outside it.

## Story height

**3.10 m**, floor to floor (0.30 to 3.40 m). The upper storey is full height,
2.70 m from its floor to the roof's underside at the eave walls. Floor areas in
the sidecar, over the outer walls: 84.8 m2 down, the entrance left out, and
88.6 m2 up, over it. Inside 0.35 m walls that is about 72 and 76 m2, some
144 m2 of living area without the stair's opening.

## Door leaf height

**2.10 m** for both doors: the front leaf 1.00 m wide, the terrace's sliding
leaf 1.40 m. Neither has a transom or fanlight; the front door has a side light
as tall as its frame.

## Window sills

Above the floor of their storey, frame included.

| Window | Size | Sill | Head |
| --- | --- | --- | --- |
| Street, ground storey | 2.40 x 2.10 m | 0.15 m | 2.25 m |
| Street and rear, upper storey | 2.40 x 1.50 m | 0.65 m | 2.15 m |
| Sides, ground storey, four | 0.90 x 2.10 m | 0.15 m | 2.25 m |
| Sides, upper storey, four | 0.90 x 1.50 m | 0.65 m | 2.15 m |
| Terrace, beside the sliding door | 1.80 x 2.25 m | 0 m | 2.25 m |
| Terrace, sliding door | 3.00 x 2.25 m | 0 m | 2.25 m |

The front door's unit is 1.70 x 2.20 m.

## Eave overhang

**0.40 m** at the eaves, **0.30 m** at the verges, the soffit following the
slope. The terrace's roof stands 2.05 m out and 0.10 m past the side walls.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): the wall ring with the entrance notched
out of its corner, the roof slab, stack, step, terrace and its roof, vents,
downpipes and roof ladder. Walls run up into the slab and are trimmed by the
union. The posts, the wall ladder and the snow guards are lean solids that cut
nothing, appended after the weld; the posts stop 1.5 mm short of floor and
ceiling. Every number the mesh shares with the atlas comes from
`facade_atlas.py`.

- **The roof** has a slope of 1:2.5 and a 0.28 m edge.
- **Windows over one another** share one upright recess, 0.18 m deep at the
  windows and 0.06 m at the timber panel between them.
- **The entrance** is open to the street and to the side, 2.40 m high, its
  walls and ceiling boarded, with one slim post at the corner. The upper storey
  runs over it.
- **The wall ring** is laid in two layers that meet 3.00 m up, where the
  atlas's two render bands meet; nothing is drawn there.
- **The stack** is cased in sheet, 0.56 m square, open at the top: a 0.09 m rim
  round a flue sunk 0.90 m, clear of the roof below, on every tier.
- **Two risers** of 0.15 m at the entrance and along the terrace, so no
  handrails.

`check_layout()` asserts openings clear of corners, roof and each other, the
door inside its recess, terrace posts clear of the glazing, bands not outgrown
by what samples them, the origin at the plan bounds' centre, pipes and ladder
clear of openings, and the stack's floor above the roof.

### Rainwater, roof safety kit and snow guards

Four downpipes (`scripts/downpipes.py`) on the side walls, near the corners;
the one at the street on the entrance's side stands behind the entrance. The
kit (`scripts/roof_safety.py`) is on the west wall's rear half: a wall ladder,
and above it a roof ladder that ends beside the stack, so no walkway is needed.
The wall ladder is under 8 m and has no cage.

A snow guard of two bars on brackets runs 0.50 m up the slope from each eave,
broken for the ladder. It is under the 0.25 m relief threshold and modelled
because its line and shadow divide an otherwise plain roof; the cost is below.
All of it samples the atlas's `PIPE_STRIP`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 1828 | 12,000 | eight-sided pipes with both bends; the kit with every rung; guards with brackets |
| `LOD1` | 1298 | 4,000 | four-sided pipes; every other rung; guard brackets as tetrahedra |
| `LOD2` | 724 | 1,500 | timber panels in the windows' plane; the front door flat in its recess; straight pipes; every fourth rung; guards without brackets |
| `LOD3` | 492 | 500 | side windows and the rear upper one flat on the wall; three-sided pipes; vents and roof ladder gone; the wall ladder two bare rails; one bar a guard |

Measured by building without them: the ladders take 724, 468, 132 and 16
triangles on the four tiers, the snow guards 256, 140, 48 and 24, the pipes
330, 172, 74 and 58, the terrace's roof with all four posts about 80 on each,
the window recesses with their panels 80, 80, 40 and 8 over flat windows.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front, oblique, rear and both sides, by noon and by night, at two sets
of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 13.3 m largest dimension: **24, 53 and
  106 m**, 75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.06-0.48 at 24 m | 0.02-0.11 | 0.07-0.48 at 35 m | 0.02-0.11 |
| `LOD1`/`LOD2` | 0.09-0.35 at 53 m | 0.06-0.12 | 0.09-0.39 at 70 m | 0.06-0.13 |
| `LOD2`/`LOD3` | 0.17-0.45 at 106 m | 0.07-0.38 | 0.22-0.66 at 120 m | 0.07-0.48 |

- The largest value of each noon range is the west side, where the wall
  ladder's rungs and their shadow on the pale render thin out from tier to
  tier. The rails and their shadow stay throughout.
- `LOD1` to `LOD2`: the panels sink 0.12 m and the pipes lose their bends.
- `LOD2` to `LOD3`: the side windows lose the shadow of their reveals and show
  a little more lit glass at night from an angle; the two vents go. The
  entrance and the street windows stay recessed on every tier, and so do the
  terrace's openings.

The two switches at 53 and 106 m were also compared with the sun behind
the house (0.14-0.41), and `LOD3` was rendered at 200 m.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 145 of 1828 | 7.9 % |
| `LOD1` | 64 of 1298 | 4.9 % |
| `LOD2` | 27 of 724 | 3.7 % |
| `LOD3` | 20 of 492 | 4.1 % |

The largest candidates are the downpipes' backs, 0.03 m off the wall; the posts'
end caps are kept to close them. No wall stands inside the house.

## Known simplifications

- The gutters, verge boards, seams, boards, frames and sills are painted, with
  their relief in the normal map.
- The terrace is a solid block, without the gap under a deck, and its flat roof
  has no gutter or pipe of its own.
- No concrete floor slab at any door: the front door stands on the entrance's
  floor and the sliding door on the terrace, both 0.30 m over grade.
- The entrance has no lamp.
- `LOD3` drops the roof ladder, the rungs, the vents and the guards' lower bar.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, with these deviations: the render over 3.00 m is
  32 px/m in height, the roof down its slope 28 px/m, the deck's boards 36 px/m
  across, the soffit about 35 px/m across, and the timber 12 px/m along its
  boards, where nothing but grain changes.
- **A trim sheet:** bands that tile round the atlas (16 m) for the timber, deck,
  wall with its plinth, upper wall, soffit, roof, fascia with gutter and verge,
  and one region per opening kind, the stack and the flat patches. The timber
  band lies on its side: U is height on the wall and V runs along the boards.
- **The wall band's V is height from the ground,** so ground splash sits in it.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters.
- **Relief** in metres: render 0.020 proud of the plinth, frames 0.018, sills
  0.020, roof seams 0.030, joints of the timber 0.012 and the deck 0.004,
  gutter 0.070 half round. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s below its moderate level, placed
  by `weather()`: the house is a few years old. The roof's roughness is kept
  nearly even, since patches in it showed as stains in the sheen.
- **Mips:** stress renders with whole-atlas mip 3 at 53 m (`LOD1`, `LOD2`) and
  mips 3 and 4 at 106 m (`LOD2`, `LOD3`), front, oblique and rear, in `white`,
  `light_grey` and `white_dark_timber`. Boards and, at mip 4, roof seams merge
  into even colour; frames, panels, entrance and plinth hold. The gutter's rows
  lie among dark metal bands, 600 px from the timber: they measure sRGB
  75/76/77 at mips 0 and 3 and 73/74/75 at mip 4 in every variant.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask the
albedo measures sRGB 52, linear 0.031, in every variant, darker than the
frame beside it (sRGB 78, linear 0.076). Roughness 0.08, metallic 0. Frames,
sheet and doors are painted no darker than about sRGB 75, so the glass stays the
darkest thing on the wall. Panes differ by opening kind; the side windows have
two kinds a storey, one of them mirrored where it repeats.

## Variant list

| Variant | Render | Timber |
| --- | --- | --- |
| `white` (default) | warm white | brown heat-treated |
| `light_grey` | light grey | brown heat-treated |
| `sand` | sand | brown heat-treated, a little darker |
| `white_dark_timber` | white | dark brown stain |

Roof, frames, doors, gutters, pipes and stack are the same near black in all
four. Geometry, UVs, ORM, normal map and emission are the same for all four.

## Night lighting

`_emission.png` marks the glazing, each pane a lit room painted neutral grey by
`glazing.night_rooms()`; the front door's side light and the sliding door take
part. Every tier binds it with the emission factor zero. The reference lit
factor is linear `[1.0, 0.88, 0.72]`. One control lights the whole house, since
windows of a kind share a region. `variants.png` shows each colour by day and
lit at night, camera and exposure fixed between the rows; the light spill in it
is the renderer's, and no lights are exported.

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

- the six working views, two aerials and five from eye level at `LOD0`,
  close-ups of the entrance, a window panel, the terrace, the eave and the roof
  kit;
- the tier pairs, the mip stress renders and all four colours by day and night;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, runtime
cost, and how the house stands on a narrow lot.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
