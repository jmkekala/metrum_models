# omakotitalo_flat_roof

## Style brief

A composite Finnish detached house of 1974: a two-storey brick block under a
flat felt roof with a deep dark edge. A one-storey brick volume stands in
front of its west end, and one low roof covers that volume and the entrance
beside it, carried at its free corner by a brick fin. The windows are wide
single panes in dark frames, set with boarded panels into one shallow recess:
ribbons along the front, a strip from plinth to roof edge in each side wall.
Behind, a balcony between a two-storey brick blade and a post covers a paved
terrace with the back door.

The quality is in the proportions: solid brick against dark ribbons, two
thick horizontal roof edges at different heights, and volumes that step. All
four sides are finished to be seen, so the house can stand on a lot any way
round.

## Category and secondary use

`buildings/residential/`. One dwelling, no secondary use.

## Hero/landmark status

**No.** Ordinary budgets, a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Two-storey block | 9.40 x 7.80 m |
| Front volume, one storey | 2.10 x 1.90 m |
| Terrace behind | 4.90 x 1.85 m |
| Overall, roof edges and the terrace's step included | 10.10 x 12.30 m |

Heights: plinth and ground floor 0.31 m, low roof's underside 2.66 m and edge
3.16 m, upper floor 3.36 m, main roof's underside 6.17 m and edge 6.67 m,
chimney 7.75 m.

The pivot is the centre of `LOD0`'s plan bounds. The main roof's edge sets the
bounds in x (+-5.05); in y the low roof's edge in front and the terrace's step
behind (+-6.15). Every tier keeps all of them. The front door's threshold is
at (-2.60, 4.72) in the exported frame's x and z, in the side of the front
volume, facing `+X`.

## Story height

**3.05 m**, floor to floor (0.3125 to 3.359 m), 39 brick courses. The upper
storey has 2.81 m under the roof slab. Floor areas in the sidecar: 77.3 m2
with the front volume, and 73.3 m2.

## Door leaf height

**2.10 m** for all three doors (front 0.95 m wide, terrace and balcony doors
0.90 m), with no transom or fanlight.

## Window sills

Above the floor of their storey. Every head, and the head of every door's
frame, is 2.19 m above it.

| Window | Size, frame included | Sill over the floor |
| --- | --- | --- |
| Wide pane, all four sides | 2.40 x 1.33 m | 0.86 m |
| Small, front volume, utility room and bathroom | 1.20 x 0.78 m | 1.41 m |

The small windows are the high ones of washrooms and utility rooms, their
heads in line with the others; they are the only sills at the 1.4 m guide.

## Eave overhang

**0.35 m** all round, both roofs, with a flat boarded soffit and a 0.50 m
fascia. The low roof runs 2.50 m past the front volume as the entrance canopy.

## Construction

`build.py` builds closed solids and joins them with one exact union
(`asset_build.union()`, `snap=SNAP`): two wall rings, two roof slabs, fin,
blade, chimney, vents, steps, terrace, deck and post. Every number the mesh
shares with the atlas comes from `facade_atlas.py`, and all heights on the
brick are whole courses.

- **An opening** is one 0.14 m recess with brick returns and a sheet sill,
  holding a grid of units side by side: window or door regions and boarded
  panels.
- **Flush walls:** the front volume's west wall and the blade's east face
  carry on the block's walls in plane. Brick is mapped by world position, so
  the bond runs through; the solids abut there rather than overlap.
- **The roofs** have a 0.24 m sheet-capped rim standing 0.12 m over the felt.
  They drain inside, so there is no gutter and no downpipe.
- **The chimney** is `asset_build.open_stack()`: a 0.16 m rim round a flue
  sunk 1.05 m, its floor clear of the felt, open on every tier.
- **The balcony's railing** is four horizontal boards with open gaps, on five
  posts, and the wall ladder is `roof_safety`'s lean kit. Both are closed
  solids that stand 2 mm or more clear of everything and are appended after
  the weld.
- **Steps:** front and rear have two 0.156 m risers, so neither has a
  handrail. The front landing can be walked onto from the street and, between
  fin and wall, from the side.

`check_layout()` asserts what is invisible in the numbers: units that do not
fill their recess, openings meeting a corner, a roof or each other, bands
outgrown by what samples them, the ladder clear of the openings, the flue's
floor above the felt.

### Roof access

A flat roof needs only the wall ladder up to it. It stands at the west end of
the rear wall, 7.67 m to its top, so it has no cage.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | --- | --- | --- |
| `LOD0` | 998 | 12,000 | everything; every rung and bracket |
| `LOD1` | 854 | 4,000 | every other rung |
| `LOD2` | 678 | 1,500 | every fourth rung, no brackets; the railing without its posts |
| `LOD3` | 484 | 500 | openings flush; the railing one panel with painted gaps; the ladder's bare rails |

The railing takes 140, 140, 80 and 20 triangles, the ladder 312, 168, 52 and
16. The count is about half that of the catalog's other detached houses,
which have pitched roofs, roof ladders, walkways, downpipes and casing rings;
this one is flat planes, and its depth is in a few large recesses. Nothing
was added to raise it.

## LOD review

Rendered from the exported files with `scripts/review_asset.py` at 1920x1080,
from the front (raised 12 degrees), oblique and rear (raised 30) and both
sides level, by noon and by night, at two sets of switches:

- the catalog's 35, 70 and 120 m, 50 degree vertical FOV;
- about 1.8, 4 and 8 times the 12.3 m largest dimension: **22, 49 and 98 m**,
  75 degree vertical FOV.

Mean absolute difference between the adjacent tiers, of 255, over frames
cropped to the house; the range is over the five views:

| Pair | 75 degrees, noon | night | 50 degrees, noon | night |
| --- | --- | --- | --- | --- |
| `LOD0`/`LOD1` | 0.00-0.06 at 22 m | 0.01-0.02 | 0.00-0.06 at 35 m | 0.01-0.02 |
| `LOD1`/`LOD2` | 0.00-0.06 at 49 m | 0.01-0.02 | 0.00-0.07 at 70 m | 0.01-0.03 |
| `LOD2`/`LOD3` | 0.09-0.23 at 98 m | 0.11-0.58 | 0.11-0.30 at 120 m | 0.13-0.74 |

- `LOD0` to `LOD2`: only the ladder's rungs thin.
- `LOD2` to `LOD3`: the recesses lose their shadow line, and at night the
  obliquely seen windows show their whole pane.
- The ladder's rails and the two vents stay to the last tier because their
  loss was visible against the sky at 98 m.

## Interior geometry

| Tier | Hidden triangles | Share |
| --- | --- | --- |
| `LOD0` | 88 of 998 | 8.8 % |
| `LOD1` | 59 of 854 | 6.9 % |
| `LOD2` | 16 of 678 | 2.4 % |
| `LOD3` | 4 of 484 | 0.8 % |

The largest candidates are the faces of the railing's posts that look at the
boards 2 mm away, and the boards' ends 2 mm from the wall and the blade: the
closure faces of solids that touch nothing. No wall stands inside the house.

## Known simplifications

- Frames, sashes, sills, board joints, felt laps and the paving's joints are
  painted, with their relief in the normal map.
- The balcony has no modelled drain, and the roofs no modelled outlets.
- The entrance has no lamp and no house number.
- The glass is opaque; nothing is modelled behind it.
- `LOD3` paints the railing's gaps and keeps only the ladder's rails.

## Texture set

| File | Space | Notes |
| --- | --- | --- |
| `_albedo_<variant>.png` x4 | sRGB | 1024, 8-bit RGB |
| `_orm.png` | Non-Color | 1024, R occlusion, G roughness, B metallic |
| `_normal.png` | Non-Color | 1024, OpenGL (+Y up) |
| `_emission.png` | sRGB | 1024, neutral glazing mask |

Seven unique 1024 images; every tier and colour shares the last three.

- **Density 64 px/m**, with these deviations across V only: boarding 32 px/m
  along its boards, felt 32 px/m, paving 40 px/m.
- **A trim sheet:** bands that tile round the atlas (16 m) for the wall with
  its plinth, boarding, felt, fascia with capping, soffit, railing, sheet
  metal and paving, and one region per window or door kind, the chimney and
  the flat patches. The 2.4 m window has three regions, so neighbours differ.
- **The brick** is `scripts/brickwork.py`'s module with a wider range of tones
  and a rougher face than the catalog's smooth facings. The wall band's V is
  height from the ground over both storeys, so ground splash and the eave's
  shelter sit in it.
- **Rasterised** by `scripts/atlas.py` at 4 x 4 samples per pixel; `pad()`
  fills the gutters.
- **Relief** in metres: brick 0.006, boards 0.010, fascia boards 0.012 under a
  capping at 0.030, frames and sills 0.022, railing boards 0.020, felt laps
  0.004. Glass is flat.
- **Weathering** is `scripts/weathering.py`'s at the moderate level, placed by
  `weather()`.
- **Mips:** stress renders in `red_brick`, the variant with the most contrast,
  with whole-atlas mip 3 at 49 m (`LOD1`, `LOD2`) and mip 4 at 98 m (`LOD2`,
  `LOD3`), oblique, rear and grazing; `white_brick` at mip 4 on `LOD3`. Brick
  and boards merge into even colour, and roof edges, ribbons and frames hold.
  The felt band carries the roof's edge at its head, beside the fascia: the
  other way round, a white fascia drew a pale line along the roof's middle at
  mip 4.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Over the glass mask
the albedo measures sRGB 58, linear 0.038, in every variant, darker than the
trim beside it (0.25 to 0.40 of its linear value). Roughness 0.08, metallic 0.
Panes differ by region, not by window.

## Variant list

| Variant | Brick | Roof edge | Panels and frames | Front door |
| --- | --- | --- | --- | --- |
| `white_brick` (default) | white | dark brown | dark brown | teak |
| `red_brick` | red | white, as is the railing | dark brown | teak |
| `yellow_brick` | yellow | brown | brown | grey-green |
| `brown_brick` | dark brown | black | black stain | teak |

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

- the six working views, an aerial from the rear and five views from eye
  level at `LOD0`, with a 1.8 m figure at both doors;
- the tier pairs, mip stress renders and all four colours above;
- `scripts/validate_asset.py`.

Pending in the consumer: switch distances, mip and anisotropic filtering,
tangent generation for the normal map, glass and night calibration, and
runtime cost.

## Tooling versions

- Blender 5.3.1, background processes only; the MCP extension was not used.
- CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the
  textures.
