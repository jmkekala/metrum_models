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

Coupling: the eye, (0, 0.50, 7.45), sits on the tractor's tow point. The
wagon turns at most 45° either way about it: the pair is clear, and
checked, that far and no further. The sidecar does not state the limit.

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
- Pickup, what tells the machine from a farm trailer: two side plates at
  x ±0.80–0.86 from `z` +6.08 to +5.05, 0.10 to 0.88 m high, and an open
  mouth 1.59 m wide between them. In the mouth a tined roller on the axis
  `z` +5.80, 0.40 m high: a twelve-sided drum of 0.26 m radius with six
  tine bars to 0.32 m, standing 2 mm off it (`LOD1`: eight sides, four
  bars), its lowest point 80 mm off the ground. A curved hood covers the
  roller's top and rear only, from 14° ahead of the top to 38° behind,
  so the roller shows from the front and from above. Behind it a pan
  with its top at 0.60 m under the conveyor's foot.
- Blades: two flared plates 50 mm thick from the side plates' front
  corners (x ±0.86, `z` +6.06, 0.78 m high) out and forward to their
  tips at x ±1.15, `z` +6.35 (0.50 m high), 80 mm off the ground: 2.30 m
  over the tips.
- Gauge wheels: twelve-sided drums of 0.35 m radius at `z` +4.25,
  x ±0.94–1.16, on arms from the side plates, part of the body (R 0) and
  52 mm off the ground.
- Drawbar: a single beam 0.12 x 0.11 m, 0.45–0.56 m high, from the eye
  (0, 0.50, 7.45) to `z` +6.70, where it forks into two braces that rise
  to a cross beam on the side plates' tops, over the mouth; a parking
  jack beside it at `z` +6.8. It passes 20 mm over the tractor's drawbar
  plate and under its lower links.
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
| 4 `indicator_left`, 5 `indicator_right` | 2 each, amber | the body's sides just over the lower fold, at `z` +2.80 and −1.05; 0.20 x 0.12 m, so they show from the side |

No reverse lamp and no marker lamps: neither is among the class's ids.
`LOD0` and `LOD1` carry every lens as a pod, `LOD2` every id on one
triangle a lens, `LOD3` none.

Each group was lit in turn on the review sheet (tail and brake,
indicator left, indicator right; front and rear three-quarter frames):
every lens lights in its own colour, and both side indicators of a side
show in each frame.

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
| `LOD0` | 2,248 | 4,000 |
| `LOD1` | 1,052 | 1,200 |
| `LOD2` | 312 | 320 |
| `LOD3` | 60 | 60 |

`LOD0`: the four wheels 1,264; the pickup's roller 116 (`LOD1` 76); gauge
wheels 88; lamps 96; body and hatch 56; the rest boxes and beams of
frame, conveyor, pickup and roof. Well under the ceiling: the machine is
large flat sheets. `LOD3`: body 28, the tyres' slab 12, the conveyor's
bar 12, the drawbar as a three-sided bar 8.

## LOD review

Tier pairs rendered with `scripts/review_asset.py`, Cycles on the CPU,
8 samples, 1920x1080 at a 75° vertical FOV, noon light, an oblique view
(40° round, 30° up) and the side view, both tiers of a pair in the same
frame settings. Distances: the table's 30, 100 and 400 m, and the
screen-size switches at 1.8, 4 and 8 times the 9.1 m length: 16.4, 36.4
and 72.8 m. The percentages are the second tier's mean linear level
against the first's over the same crop round the machine.

| Pair | Distance | Level | What changes |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 16.4 m, 30 m | +0.1 to +0.2 % | eight-sided tyres and gauge wheels, four tine bars; the roof's cross ribs, the tank's filler and the conveyor's tie go. Nothing pops |
| `LOD1`, `LOD2` | 36.4 m | +0.7 to +1.4 % | the pickup's plates, roller, hood and fork become one box on a single drawbar; blades, gauge wheels, struts, bogie beams, side boards, cover and roof rails go (the height drops 50 mm); six-sided wheels. The gauge wheels' going (13 px) and the plain pickup show from the side |
| `LOD1`, `LOD2` | 100 m | +0.7 to +1.2 % | the same at 64 px long: not seen |
| `LOD2`, `LOD3` | 72.8 m | +0.5 to +1.5 % | the tyres become one dark slab across the machine, the pickup's box and the tank go, the conveyor is one sloping bar with the belt's picture on top and nothing under it, to 0.07 m over the ground at `z` +5.95. Seen at this size (88 px long) |
| `LOD2`, `LOD3` | 400 m | +0.2 % | alike (16 px long) |

The conveyor's bar first took the galvanised top patch and was 3.4 %
lighter than `LOD2` at 72.8 m; with the belt's picture it is within
0.5 %. `LOD2` has 8 triangles left and `LOD3` none, so the pickup's box
at 36.4 m and the slab at 72.8 m stay as visible transition limits.

`scripts/review_vehicle.py`'s tier rows (the four tiers at 30, 100 and
400 m) and the coupled frames were looked at again after the changes.

## Interior geometry

No interior. The validator counts 184 of 2,248 triangles hidden on `LOD0`
(8.2 %, 31 m2): the body's rear end against the hatch's front face, both
whole, its front end behind the conveyor's head, and the facing faces of
solids that stand 2 mm apart. They are kept: each closes its own solid.

## Known simplifications

- The body's posts and rails are in the texture and its normal map (the
  body is 20 mm inside the tyres' width, so nothing can stand proud).
- No chain floor, hatch rams, hoses, drive shaft, conveyor truss or
  ladder; the eye is the drawbar's plain tip. The roller's tines are six
  plain bars, not rows of spring tines, and the roller does not turn.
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
the upper folds, 0.60 on the belt, 0.16 on the lower folds.

Mip review: `scripts/review_atlas_mips.py` levels 3, 5 and 6, rendered
with `review_asset.py --texture-dir` (75°, 1920x1080, oblique and side)
against the same frames unfiltered: `LOD1` at 30 m on mip 3, `LOD2` at
100 m on mip 5, `LOD3` at 400 m on mip 6. Mean level within 0.2 % in
every frame; no paint, dust or dark colour leaks across a region's edge.
On mip 5, a level past what 100 m asks for (about 4), the wheel discs
blur into the tyres. Shipping mips and filtering are the consumer's.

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
looked at in three rounds (after the first: larger blades, the conveyor's
cover, the parking jack; in the third: the pickup's side plates, open
mouth, tined roller and flared blades, `LOD3`'s conveyor as a bar with
nothing under it, larger side indicators); every lamp group lit in turn
and looked at; white, dark grey and red paint; tier pairs either side of
each switch at 16.4, 30, 36.4, 72.8, 100 and 400 m (LOD review); mip
stress renders on levels 3, 5 and 6 (Texture set). The pair with the
tractor: `vehicle_checks.py --train` passes, nearest 20.0 mm (the two
drawbars, the wagon turned 45°) through −45° to +45° in 5° steps,
14.600 m coupled and straight; the coupled frames straight and turned
both ways looked at.

Pending in the consumer: its own mips and filtering, tier switches in
motion, the eye on a moving tow point, the gauge wheels and pickup over
uneven ground.

## Tooling versions

Blender 5.3.1, run headless; the MCP extension was not used.
