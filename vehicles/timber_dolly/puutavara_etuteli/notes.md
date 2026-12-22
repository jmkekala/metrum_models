# puutavara_etuteli

## Style brief

The front bogie (dolly) of a Finnish full timber trailer of about 2005–2020,
the middle unit of the timber combination: two axles of twin wheels under a
short painted frame, a turntable for the trailer body
(`vehicles/timber_trailer/puutavara_peravaunu`), round mudguards and an
A-shaped drawbar to the towing eye. A generic composite: no make, no
lettering, no company colours.

## Body class

`timber_dolly`: box 4.80 x 2.55 x 1.50 m, from `z` +3.60 (the eye) to −1.20
about the origin, which is on the ground on the turntable's axis. No mirrors.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 4.78 m | 4.780 m (`z` +3.598 to −1.182) |
| Width | 2.52 m | 2.520 m (mudguards; no mirrors) |
| Height | 1.24 m | 1.244 m (the turntable's top) |
| Wheelbase | 1.34 m | 1.340 m |
| Track | 1.90 m | 1.900 m (twin pair centres) |
| Front / rear overhang | — | 2.928 m / 0.512 m |
| Ground clearance | — | 0.430 m (the axle beams) |

The turntable is at the hip of a 1.8 m figure, the drawbar at the knee.
Coupling points, exported frame: `eye` (0, 0.90, 3.60), `tow` (0, 1.25, 0).

### Doors

None; the sidecar lists none.

## Construction

Disjoint closed solids, each turned outward by its signed volume and checked
closed, consistently wound and sharing no vertex (`timber_unit.check_solids()`).
The shared half is `scripts/timber_unit.py`; `build.py` keeps the stations.

- Frame: two rails 0.12 x 0.22 m, 2.30 m long, three cross-members, dark
  hangers.
- Turntable: a painted seat 1.00 m square and a 16-sided ring of radius 0.55 m
  with its top at 1.244 m, 6 mm under the tow point's plane.
- Drawbar: two tapering beams from the frame's front to a block at `y` −3.30
  (Blender frame), a brace plate under them, and the eye, an eight-sided lug
  whose tip is the box's front.
- Running gear: axles at `y` ±0.67, an axle beam, two twin wheel parts and two
  round mudguards each.
- A marker lamp a side on an arm between the mudguards.

Front toward Blender `-Y`. Pivot on the ground on the turntable's axis.

## Wheels

Four parts, front axle first, left before right (1–4), all twin, none steers.
Radius 0.500 m, width 0.600 m, centres at `x` ±0.950. `LOD0` 16 sides with the
twin groove and a dished rim, `LOD1` 8 sides; from `LOD2` each axle is one
hexagonal prism of the body. Straight ahead the wheels keep 20.0 mm (`LOD0`)
and 15.2 mm (`LOD1`) from the body.

## Ids

| Tier | R | G | B |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–4 | 0, 15 | 255 on frame, seat and drawbar |
| `LOD2` | 0 | 0, 15 | 255 on frame, seat and drawbar |
| `LOD3` | 0 | 0 | 255 on the drawbar |

`COLOR_0` measured on every tier: normalised `UNSIGNED_BYTE` `VEC4`, A 255,
whole ids, one R, G and B per triangle.

## Lamps

Two lenses: an amber marker (15) a side, 0.12 x 0.05 m, at `x` ±1.25, height
0.88 m, on the turntable's axis. A box on `LOD0`, a wedge on `LOD1` and
`LOD2`; `LOD3` has none.

## Glass

None; `glass_texels.png` is empty.

## Paint

Painted (B 255): the rails and cross-members, the turntable's seat, the
drawbar's beams, brace and block. Panel field 0.761 linear on `LOD0` and
`LOD1`; painted mean 0.742 on `LOD0`, every tier within 2.5 % of it. The
turntable ring, the eye, hangers, axles and mudguards are unpainted. No
plate. `preview_paint` is a dark blue.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,392 | 1,800 |
| `LOD1` | 528 | 550 |
| `LOD2` | 120 | 120 |
| `LOD3` | 20 | 24 |

`LOD0`: wheels 880, mudguards 240, the rest frame, turntable and drawbar.

## LOD review

Review sheet tiers at 30, 100 and 400 m (75° vertical FOV); adjacent pairs
also at the screen-size switches 8.6, 19 and 38 m, oblique, noon.

- `LOD1`: 8-sided wheels, three-chord mudguards, a four-sided eye, no hangers,
  brace or marker arms.
- `LOD2`: the frame a short slab between the axles, the turntable a box
  painted on its sides, the drawbar's two beams as three-sided prisms meeting
  at the eye's tip, flat guards, wedge markers.
- `LOD3`: a dark box with the wheels pictured and the drawbar as one painted
  triangle; the open A closes, seen at 38 m by a screen-size switch.

Consumer switching and filtering are pending.

## Interior geometry

The validator passes every tier (117 of 1,392 on `LOD0`): closure faces
between the seat and the ring and between frame members stacked 2 mm apart.

## Known simplifications

- No suspension, brake chambers, air lines or support leg.
- The turntable is a plain disc on a square seat; the eye is a solid lug.
- Wheel faces, frame holes and tread are texture and normal map.

## Texture set

One 1024 atlas shared with `puutavara_peravaunu`, painted by
`scripts/timber_unit.py` (`export`) and written into each unit's `export/`
under its own name; `atlas.SS` 4. The dolly samples the wheel face at
104 texels/m, the tread at 67, the frame side at 64, the mudguard strip, the
flat patches, the amber lens patch and the far picture of its wheels at 28.
Relief in the height channel: tread grooves −6 to −8 mm, frame flanges +3 mm
and holes −8 mm, lens grid −1 mm. Mip 3 rendered at 100 m without colour
leaks. Four textures, 1024 each: albedo `plain`, ORM, normal, emission.

## Variant list

`plain` (paint true): neutral grey frame for the consumer's paint.

## Export

`python3 scripts/timber_unit.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 3 sidecar with `cargo` null, no
doors and `coupling` (`eye` and `tow`).

## Review status

Done here: the review sheet alone and coupled to the trailer body and a
stand-in truck; train clearance turned ±60° (120 mm to the stand-in truck,
12.0 mm to the trailer body at the turntable); the validator
(`vehicle_timber_dolly`); solids closed and outward on every tier; paint in
white, dark grey and red; the markers lit; mip 3.

Pending in the consumer: tier switching and filtering, lamp control, paint
multiplication, coupling to the real truck.

## Tooling versions

Blender 5.3.1, headless builds; the MCP addon was not used.
