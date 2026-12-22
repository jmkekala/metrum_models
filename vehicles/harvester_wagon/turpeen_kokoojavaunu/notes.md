# turpeen_kokoojavaunu

## Style brief

A mechanical collector-type harvester wagon of a Finnish peat works of
2005–2020, about 45 m3, towed by `vehicles/tractor/suotraktori`: a tall
eight-sided body on a tandem bogie of four wide tyres, a rear hatch hinged
at the roof, a steep cleated conveyor from a low pickup with flared blades
up to a head on the body's front, two small gauge wheels behind the pickup,
a hydraulic tank and cabinet on the right, a parking jack and a single
drawbar to the eye. Lamps low on the rear bar, amber lamps on the sides,
striped width plates behind the rear tyres. A used working machine: brown
peat dust thickest on the roof, its rails, the conveyor's cover and every
upward ledge. A generic composite: no make's shapes, name or colour
scheme; the body's sides take the consumer's paint, the frame is dark.

## Body class

`harvester_wagon`: box 9.15 x 4.05 x 4.50 m, `z` −1.70 to +7.45 about the
origin, which is on the ground midway between the two axles. No mirrors,
no glass, no doors, no cargo box. Wider than a road lane: field and yard
only.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length, drawbar included | 9.10 m | 9.100 m (`z` +7.450 at the eye to −1.650 at the hatch) |
| Width | 4.00–4.04 m on the tyres | 4.020 m over the tyres; the body 3.960 m, its side lamps to 4.008 m |
| Height | 4.45 m | 4.450 m (roof rails); the roof sheet 4.400 m |
| Wheelbase | 1.45 m | 1.450 m (axles at `z` ±0.725) |
| Track | — | 3.32 m |
| Front / rear overhang | — | 6.725 m / 0.925 m |
| Ground clearance | pickup and gauge wheels clear | 0.052 m under the gauge wheels, 0.060 m under the pickup's lip |

The body runs from `z` +3.05 to −1.30: underside at 1.42 m (2.80 m wide),
lower fold at 2.22 m, upper fold at 3.60 m, roof at 4.40 m (2.30 m wide).
Against the 1.8 m figure: the tyres' tops are at 1.37 m, the lower fold
over head height, the pickup's hood at 0.72 m.

### Doors

None: the wagon is loaded by its conveyor and emptied through the rear
hatch, and nobody enters it.

## Construction

Disjoint closed solids in one mesh, each 2 mm clear of its neighbours, on
`peat_machine.py` (beside the tractor's `build.py`) and
`scripts/timber_unit.py`'s `Solid`; every solid is turned outward by its
signed volume and checked closed. Sizes are `wagon_atlas.py`'s.

- Body: one eight-sided prism, each end in three bands (dark below the
  lower fold, painted between the folds, galvanised above). The hatch is
  an eight-sided frustum 0.35 m deep on the rear end, a hinge bar on the
  roof over it.
- Roof: two edge rails and, on `LOD0`, five cross ribs standing 50 mm
  proud, the ledges the dust lies on.
- Frame: two rails under the body running forward to `z` +4.60, cross
  members, struts down to the pickup, a rear bar with the lamps, and the
  width plates beside it. Bogie: a walking beam a side inside the tyres
  on a cross beam hung from the rails.
- Conveyor: a trough 1.45 m wide at 50° from `z` +5.50 to +3.46, its
  belt 1.35 m wide between two side boards, the upper run under a cover,
  ending in a head box on the body's front; two legs on the rails.
- Pickup: a hood 2.30 m wide over the drum with a sloped front, a lower
  box the conveyor rises from, two flared blades to `z` +6.25 and a lip.
- Gauge wheels: twelve-sided drums of 0.35 m radius at `z` +4.25 on arms
  from the pickup, part of the body (R 0) and 52 mm off the ground.
- Drawbar: a single beam 0.12 x 0.11 m, 0.45–0.56 m high, from the pickup
  to the eye (0, 0.50, 7.45), with two braces and a parking jack. It
  passes 20 mm over the tractor's drawbar plate and under its lower links.
- Lamp faces: each lens is the outer face of its own pod; `LOD2` keeps
  each as one triangle of a wedge inside the same rectangle.
- Front: toward −Y. Pivot: the ground midway between the axles.

## Wheels

Four parts, single tyres 1.37 m across and 0.70 m wide, none steering:
1 `front_left` and 2 `front_right` at (±1.66, 0.685, 0.725), 3 `rear_left`
and 4 `rear_right` at (±1.66, 0.685, −0.725). `LOD0` 20 sides, `LOD1` 8;
from `LOD2` six-sided prisms of the body. No mudguards: the body's lower
fold overhangs the tyres, 50 mm over their tops. Clearance 20.0 mm (the
bogie beam), measured by the validator.

## Ids

`COLOR_0` normalised `UNSIGNED_BYTE` `VEC4`, A 255, one id per triangle on
every tier (validator).

| Tier | R parts | G lamps | G glass | B |
| --- | --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–4 | 3, 4, 5 | none | body sides and end bands, hatch, cabinet |
| `LOD2` | 0 | 3, 4, 5 | none | the same |
| `LOD3` | 0 | none | none | body sides and end bands |

## Lamps

8 lenses, 4 mirrored pairs.

| Group | Lenses | Where |
| --- | --- | --- |
| 3 `tail_brake` | 2, red | the rear bar, at x ±1.14, 1.14 m high |
| 4 `indicator_left`, 5 `indicator_right` | 1 each, amber | the rear bar, at x ±0.95 |
| 4 `indicator_left`, 5 `indicator_right` | 2 each, amber | the body's sides just over the lower fold, at `z` +2.80 and −1.05 |

No reverse lamp and no marker lamps: neither is among the class's ids.
`LOD0` and `LOD1` carry every lens as a pod, `LOD2` every id on one
triangle a lens, `LOD3` none.

## Glass

None. `glass_texels.png` is there and empty.

## Paint

Painted (B 255): the body's two vertical sides, the band between the
folds on both ends, the hatch's side and rear faces between the folds,
and the cabinet. Unpainted: the galvanised upper folds, roof, conveyor
and head; the dark lower folds, frame, pickup and drawbar; the grey tank;
wheels, lamps and plates. Panel field 0.753 linear on `LOD0` and `LOD1`;
painted mean 0.737 on `LOD0`, `LOD1` and `LOD2`, −0.5 % on `LOD3`; mean
chroma 0.0. The width plates are striped red and white, blank, unpainted.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| `LOD0` | 2,088 | 4,000 |
| `LOD1` | 920 | 1,200 |
| `LOD2` | 312 | 320 |
| `LOD3` | 60 | 60 |

`LOD0`: the four wheels 1,264; gauge wheels 88; lamps 96; body and hatch
56; the rest boxes and beams of frame, conveyor, pickup and roof. Well
under the ceiling: the machine is large flat sheets.

## LOD review

Review sheet (`scripts/review_vehicle.py`, Cycles on the CPU, 8 samples,
960x540; tier rows 1920x1080 at a 75° vertical FOV): the four tiers at 30,
100 and 400 m.

- `LOD1` at 30 m: eight-sided tyres and gauge wheels; the roof's cross
  ribs, the pickup's lip, the tank's filler and the conveyor's tie go.
- `LOD2` at 100 m: wheels as six-sided prisms; gauge wheels, blades,
  braces, struts, bogie beams, side boards, cover and roof rails go, so
  the height drops 50 mm to the roof sheet.
- `LOD3` at 100 m, nearer than its band: the body runs on to the hatch's
  rear, the tyres are one dark slab across the machine, and conveyor and
  pickup are one wedge that fills the open space under the conveyor. At
  400 m the four tiers read alike.

## Interior geometry

No interior. The validator counts 163 of 2,088 triangles hidden on `LOD0`
(7.8 %, 33 m2): the body's rear end against the hatch's front face, both
whole, its front end behind the conveyor's head, and the facing faces of
solids that stand 2 mm apart. They are kept: each closes its own solid.

## Known simplifications

- The body's posts and rails are in the texture and its normal map (the
  body is 20 mm inside the tyres' width, so nothing can stand proud).
- No chain floor, hatch rams, hoses, drive shaft, pickup drum or tines,
  conveyor truss or ladder; the eye is the drawbar's plain tip.
- The body's front is flat, without the plan chamfers such bodies have.
- The gauge wheels do not turn or follow the ground; they are body.
- No road-width marker lamps; the width plates carry no reflector faces.

## Texture set

One set, 1024: `_albedo_plain`, `_orm`, `_normal`, `_emission` (four PNGs),
and an empty `glass_texels.png` beside this file. Supersampled 4x
(`atlas.SS`). Layout by `peat_machine.Sheet`: pictures shelf-packed with
2 px padding in each and 4 px between, flat patches 28 px alone in 64 px
blocks.

| Region | Density |
| --- | --- |
| body side | 128 texels/m |
| roof, upper fold, lower fold, end band, conveyor belt | 96 |
| wheel from outside 128; tread 80 across, once round in 344 px | |
| width plate 128; gauge wheel 96 | |

Mirrored left/right UVs throughout; no lettering. Relief in the height
channel: posts 30 mm, rails 20 mm, belt cleats 40 mm, tyre lugs 22 mm.
Peat dust is `weathering.Weather`'s settled-dust field in (113, 88, 66),
on unpainted regions only: 0.78 on the roof and the ledge patch, 0.50 on
the upper folds, 0.60 on the belt, 0.16 on the lower folds. Mip review:
pending in the consumer.

## Variant list

- `plain` (paint true): painted panels neutral grey. Previews multiply
  them by a muted olive green, linear (0.150, 0.185, 0.085).

## Export

`python3 wagon_atlas.py export`, then
`blender --background --python build.py`; `build.py -- facts` rewrites the
sidecar from a committed tree. Both import `peat_machine.py` from
`vehicles/tractor/suotraktori`. One mesh and one material per tier,
external PNGs: base colour, metallic-roughness and occlusion (ORM), normal
at scale 1, emission bound with factor zero. `COLOR_0` from `metrum_ids`,
Draco and meshopt off, Y up, Keep Original Textures with the embedded
copies stripped. Sidecar version 3: `cargo` null, no doors,
`coupling.eye`.

## Review status

Done here: validator `vehicle_harvester_wagon` 0 FAIL; the review sheet
looked at in two rounds (after the first: the pickup hood's sloped front,
larger blades, the conveyor's cover, the parking jack); tail lamps seen
lit; white, dark grey and red paint; the four tiers at 30, 100 and 400 m.
The pair with the tractor: `vehicle_checks.py --train` passes, nearest
20.0 mm (the two drawbars, the wagon turned 45°) through −45° to +45° in
5° steps, 14.600 m coupled and straight; the coupled frames straight and
turned both ways looked at.

Pending in the consumer: mip filtering, tier switches in motion, the eye
on a moving tow point, the gauge wheels and pickup over uneven ground.

## Tooling versions

Blender 5.3.1, run headless; the MCP extension was not used.
