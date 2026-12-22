# turve_auto

## Style brief

A Finnish milled-peat truck of about 2005–2020, the front unit of the peat
train: a three-axle forward-control truck carrying one tall, plain, off-white
side-tipping box 7.50 m long close behind the cab, under a low grey tarpaulin.
The box sits low on a painted tipping frame; its smooth sides have thin
corner posts, a dark floor rail and a yellow reflective line along the foot
that turns up at the corners. The driver's left side is the one that opens,
hung from a hinge line under the top rail with latches along the foot; the
right side is blank, and the tipping rams stand under it. Rear double doors
on four locking bars inside a red and white outline. A used working machine:
road film runs down from the top edge, thickens toward the foot and the tail
and turns the rear doors grey-brown, with peat dust on the opening side's
foot, the tail and the tarpaulin's edges. It pulls
`vehicles/timber_dolly/puutavara_etuteli` and
`vehicles/peat_trailer/turverekka`. A generic composite: no make, no
lettering, no company colours.

## Body class

`peat_truck`: box 10.00 x 2.55 x 4.20 m, mirrors 0.25 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 9.95 m | 9.950 m (`z` +4.975 to −4.975) |
| Width | 2.54 m | 2.540 m (the box); 3.000 m with mirrors |
| Height | 4.18 m | 4.180 m (the tarpaulin's crown); box sides 4.110 m, cab roof 3.860 m, deflector 4.100 m |
| Wheelbase, first to last axle | 6.6 m | 6.615 m (5.275 m to the first driven axle, the pair 1.340 m apart) |
| Track | — | 2.080 m front, 1.900 m rear (twin pair centres) |
| Front / rear overhang | — | 1.400 m / 1.935 m |
| Ground clearance | — | 0.140 m (the mud flaps' foot) |

The box is 7.500 x 2.540 m in plan, its underside at 1.270 m on a tipping
frame whose top is 1.250 m, its front wall 0.120 m behind the cab. Inside:
7.40 x 2.44 m, floor 1.36 m, 2.75 m high. The cab is 2.30 m long and 2.50 m
wide. A 1.8 m figure stands half a metre over the box's foot; the box's top
is 2.3 times its height.

The tow point is at (0, 0.90, −4.60) in the exported frame, the middle of the
coupling's jaw, 0.375 m inside the tail.

### Doors

Two front doors, one a side, between the shut lines the atlas draws at
Blender `y` −4.62 and −3.72 on the cab's side (`x` ±1.250): opening 0.90 m.
One cargo door at the rear, the double doors of the box: opening 2.38 m wide
on the centre line at the box's tail (`z` −4.945 exported, 0.03 m inside the
plan box's rear), from the floor rail to the top rail.

## Construction

Disjoint closed solids, each turned outward by its signed volume and checked
closed and consistently wound (`timber_unit.check_solids()`). The cab is
`scripts/truck_cab.py`'s, shared with the timber truck; the box, its
fittings and its pictures are `scripts/peat_unit.py`'s, shared with the
trailer; wheels, bogie, frame rails and rear lamp rows are
`scripts/timber_unit.py`'s. `build.py` keeps the stations, `auto_atlas.py`
the far picture.

- Cab: one loft through nine plan rings from the floor line to the roof
  (seven on `LOD1`, six on `LOD2`), front corners of radius 0.20 m, shaded
  smooth with area-weighted normals; windscreen and door panes are the
  shell's own faces on all-glass atlas regions. Sun visor, roof lamp bar,
  bumper lamp pods, repeaters, a mirror a side (role `mirror`).
- Roof deflector: a painted wedge on the cab roof from `y` −4.02 to −2.70
  (Blender frame), rising to 4.10 m, 1.80 m wide at the front and 2.24 m at
  the back, in the cab's smooth-shaded piece.
- Box: one loft `y` −2.555 to +4.945. In section the tarpaulin rises from a
  ledge at `x` ±1.20 over two shoulders a side to its crown on `LOD0`, over
  one on `LOD1`, and as a shallow gable straight from the sides' top on
  `LOD2` and `LOD3`. Each side, the
  roof, the front and the rear carry their own pictures; the underside is
  dark.
- On the box: the hinge tube under the left top rail (`LOD0`, `LOD1`), four
  locking bars proud of the rear doors (`LOD0`).
- Chassis: two dark rails from the cab's back to `y` +4.52, on them the
  painted tipping frame (a rail a side to +4.83, top 1.25 m, five
  cross-members), dark spring hangers, an aluminium tank on the left, a dark
  steel locker on the right, two aluminium under-run rails a side on two
  posts, a mud flap behind the rear wheels.
- Tipping gear (`LOD0`): three rams under the right edge at `y` −1.20, +0.20
  and +3.95 (barrel, rod and outrigger), three pivot outriggers opposite on
  the left.
- Tail: a dark cross-member with the coupling's jaw at the tow point, a
  painted lamp carrier with a lamp housing a side and the plate between
  them, all above 1.02 m: nothing stands between 0.72 and 0.99 m behind `y`
  +4.55, where the drawbar turns. No under-run bar, for the same reason.

Front toward Blender `-Y`. Pivot on the ground at the centre of the plan box.

## Wheels

Six parts, front axle first, left before right. Parts 1 and 2 are the single
front wheels at `x` ±1.040, radius 0.500 m, 0.325 m wide with the hub, and
steer; parts 3–6 are the twin pairs of the two driven axles at `x` ±0.950,
0.600 m wide, and do not. `LOD0` 16 sides, `LOD1` 8 sides; from `LOD2` each
axle is one hexagonal prism of the body. Round rubber guards over every
wheel. Straight ahead and with the front wheels turned ±35° every wheel keeps
20.0 mm (`LOD0`) and 15.2 mm (`LOD1`) from the body.

## Ids

| Tier | R | G | B |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–6 | 0, 3, 4, 5, 6, 7, 8, 9, 15, 32, 33 | 255 on the cab, the deflector and the tipping frame |
| `LOD2` | 0 | 0, 3, 4, 5, 6, 7, 8, 9, 15, 32, 33 | 255 on the cab, the deflector and the tipping frame |
| `LOD3` | 0 | 0 | 255 on the cab's outline and the deflector |

`COLOR_0` measured on every tier: normalised `UNSIGNED_BYTE` `VEC4`, A 255,
whole ids, one R, G and B per triangle. No `load` part: the box is body.

## Lamps

32 lenses (14 white, 14 amber, 4 red).

- Front, a pod a side on the bumper, from the outside in: indicator (4 left,
  5 right, amber), low beam (7), high beam (8); over it the daytime strip
  (9).
- Roof: four high beams (8) in the lamp bar and a white outline marker (15)
  a side.
- Sides: a repeater (4, 5) on each door's foot and four amber markers (15) a
  side: behind the cab and three hung under the box's floor rail.
- Rear, a row a side under the box's tail, from the outside in: marker (15,
  red), indicator (4, 5), tail and brake (3), reverse (6, white).

`LOD0` and `LOD1` carry every lens. `LOD2` keeps the bumper pods, the daytime
strips and the rear rows as flat faces and drops the roof lamps, the
repeaters and the side markers. `LOD3` has none.

## Glass

Two groups: the windscreen (32), 2.23 m², and the door panes (33), 0.79 m² a
side. No rear window. Measured sRGB 58, roughness 0.081, metallic 0; each
pane a little darker at its foot. The emission holds the lit cabin at a
quarter (`glazing.night_rooms()` x 0.25). `LOD2` keeps the screen on the flat
front alone; `LOD3` has no glass id.

## Paint

Painted (B 255): the cab's shell above the floor line (but the grille, the
visor band and the glass), the roof deflector, the tipping frame's rails and
cross-members and the lamp carrier. Panel field 0.738 linear on `LOD0` and
`LOD1`; painted mean 0.715, 0.714, 0.706, 0.691 (`LOD3` −3.4 %). The box is
unpainted: off-white (sRGB 222, 220, 212 under its dirt) in the albedo, so a
coloured cab pulls a white box. Bumper block, chassis, tank, locker, running
gear and tipping gear are unpainted. The plates, front and rear, are blank
white rectangles. `preview_paint` is a muted dark red.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,188 | 5,000 |
| `LOD1` | 1,528 | 1,600 |
| `LOD2` | 412 | 420 |
| `LOD3` | 56 | 60 |

`LOD0`: wheels 1,256, the cab and its fittings 844, the rest chassis,
tipping gear, box and tail. It stays well under its ceiling: the box is
plain by nature, and nothing more would show at 30 m.

## LOD review

Review sheet tiers at 30, 100 and 400 m (75° vertical FOV); adjacent pairs
also at the screen-size switches 18 m (`LOD0`/`LOD1`), 40 m (`LOD1`/`LOD2`)
and 80 m (`LOD2`/`LOD3`), oblique, noon, 1920x1080.

- `LOD1`: 8-sided wheels, two corner segments on the cab, one shoulder on
  the tarpaulin, no rams, pivots, locking bars or spring hangers, two
  cross-members, the tank a box, a one-arm mirror.
- `LOD2`: the tarpaulin a shallow gable, the cab's corners one face, no
  mirrors, roof lamps, visor, side markers, hinge tube, mud flaps, coupling
  or plate; the wheels prisms of the body; the chassis one slab under one
  painted frame slab.
- `LOD3`: a dark chassis block the vehicle's whole length with the bumper,
  wheels and tank pictured, the cab's outline with the deflector as a wedge,
  and the box.

Seen at the switches: 18 m and 40 m hold (mean of the framed view within
0.7 sRGB levels). At 80 m `LOD3` is plainly simpler than `LOD2`: the solid
dark block under the box where `LOD2` has daylight between the wheels. The
class puts `LOD3` beyond 400 m, where the truck is 18 px long and the two
agree in outline, cab, box and brightness; a consumer that switches at 8
lengths will show the change.

Consumer switching and filtering are pending.

## Interior geometry

The validator's `LOD0` candidates, 294 of 3,188 triangles: closure faces
between solids stacked 2 mm apart (the cab's floor cap over the blocks under
it, the tipping frame on the chassis, the box's underside over the frame),
the box's front wall behind the cab and the deflector's foot on the roof.
None is a buried partition that could be removed without opening a solid.

## Known simplifications

- No suspension, drive shafts, brake chambers, exhaust, air lines or hoses.
- The box does not tip and its side does not open: hinge knuckles, latches,
  the door seal, locking-bar cams and handles, corner plates and the
  tarpaulin's bows and ties are pictures and normal map. Rams and pivots are
  plain prisms and boxes on `LOD0` only.
- The cab's door, steps, grille bars, wipers and panel seams are pictures
  and normal map.
- No under-run bar at the tail: the drawbar turns there.
- No work lamps, ladder or tarpaulin winder.

## Texture set

One 1024 atlas, `atlas.SS` 4. It is the timber units' sheet without its log
pictures (`timber_unit.paint_shared(load=False)`: wheel, frame, mudguard,
flap and lamp regions), the box's pictures in the freed regions
(`scripts/peat_unit.py`) and the cab's in the rows from 640
(`scripts/truck_cab.py`). The box's left and right sides are separate
pictures, 484 x 190 px each at 64 texels/m, the roof and the rear at 64, the
front wall at 48 (it stands 0.12 m behind the cab); the cab's side and
unrolled front at 88, back and roof at 64; the far tier's chassis picture at
28. No lettering. Relief in the height channel: floor rail +6 mm, posts and
top rail +4 to +5 mm, hinge knuckles and latches +8 to +10 mm, locking bars
+14 mm with cams and handles to +24 mm, the door seal −4 mm, the tarpaulin's
edge +8 mm and its bows up to +14 mm, plus the cab's and the shared sheet's.

### Dirt

`peat_unit.weather()`: a road film on the box that thickens downward in
broad patches, a dark edge and a few long runs under the top rail, splash
along the foot, more toward the tail; the rear doors carry it thick; peat
dust (113, 88, 66) on the opening side's foot, the rear and the tarpaulin's
edges; light rust on the floor rail and posts. The yellow line keeps most of
its colour. Measured means, sRGB: sides 184 (upper half 191), rear 141,
roof 140, against a clean panel's 222. Painted cab panels carry light wear
only.

Mips 3 and 5 rendered at 100 m and 400 m, oblique and from the side, against
the full-size textures: no colour leaks; the framed view's mean moves by
less than 0.1 sRGB levels at mip 3 and by at most 2.8 at mip 5. Five
textures, 1024 each: albedo `plain` and `helma_vihrea`, ORM, normal,
emission.

## Variant list

- `plain` (paint true): neutral grey cab, deflector and tipping frame for
  the consumer's paint; the box off-white.
- `helma_vihrea` (paint true): the same with a muted green lower sweep
  (sRGB 66, 98, 76) on the box's sides, rising toward the front under a thin
  white line. An own generic scheme, no name or mark.

## Export

`python3 auto_atlas.py export`, then `blender --background --python build.py`
here. `vehicle_build.VehicleAsset` exports the four tiers with external PNGs
(albedo, ORM on metallic-roughness and occlusion, normal at scale 1, emission
with factor 0), `COLOR_0` from `metrum_ids` rewritten as bytes, no
compression, and writes the version 3 sidecar with `cargo` (the box's
inside, `door` `rear`), the two front doors and the rear cargo door, and
`coupling.tow`.

## Review status

Done here: the review sheet, alone and coupled to the dolly and the trailer,
straight and turned ±60°; `vehicle_checks.py --train` (nearest 16.7 mm
between the jaw and the drawbar's eye, 12.0 mm at the turntable; coupled
length 24.805 m); the validator (`vehicle_peat_truck`); solids closed and
outward on every tier; close renders of the sides, the rear and the roof in
three rounds; paint in white, dark grey and red; lamps lit in turn; the tier
switches at 18, 40 and 80 m; mips 3 and 5.

Not done here: face-on and eye-level views at the tier switches (oblique
only); `helma_vihrea` beyond `variants.png`.

Pending in the consumer: tier switching and filtering, lamp control, paint
multiplication, coupling and following.

## Tooling versions

Blender 5.3.1, headless builds; the MCP addon was not used.
