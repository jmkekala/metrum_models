# turverekka

## Style brief

The body of a Finnish full peat trailer of about 2005–2020, the rear unit of
the peat train: one tall, plain, off-white side-tipping box 12.70 m long
under a low grey tarpaulin, low on a slim painted frame over a three-axle
bogie of twin wheels. Smooth sides with thin corner posts, a dark floor rail
and a yellow reflective line along the foot that turns up at the corners.
The driver's left side is the one that opens, hung from a hinge line under
the top rail with latches along the foot; the right side is blank, and the
tipping rams stand under it. Rear double doors on four locking bars inside a
red and white outline, over a lamp row, an under-run bar with the plate and
a full-width mud flap. A used working machine: road film runs down from the
top edge, thickens toward the foot and the tail and turns the rear doors
grey-brown; the front wall carries the truck's spray; peat dust lies on the
opening side's foot, the tail and the tarpaulin's edges. Its front rides on
the turntable of `vehicles/timber_dolly/puutavara_etuteli`, behind
`vehicles/peat_truck/turve_auto`. A generic composite: no make, no
lettering, no company colours.

## Body class

`peat_trailer`: box 12.90 x 2.55 x 4.20 m, from `z` +9.90 to −3.00 about the
origin, which is on the ground at the centre of the rear axle group. No
mirrors.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 12.7 m | 12.730 m (`z` +9.800 to −2.930: the box 12.700 m, the under-run bar 0.030 m behind it) |
| Width | 2.54 m | 2.540 m (the box; no mirrors) |
| Height | 4.18 m | 4.180 m (the tarpaulin's crown); box sides 4.110 m |
| Wheelbase, first to last axle | 2.68 m | 2.680 m (three axles 1.340 m apart) |
| Track | 1.90 m | 1.900 m (twin pair centres) |
| Front / rear overhang | — | 8.460 m / 1.590 m |
| Ground clearance | — | 0.140 m (the mud flap's foot) |

The box's underside is at 1.270 m on a frame whose top is 1.250 m. Inside:
12.60 x 2.44 m, floor 1.36 m, 2.75 m high. The frame over the dolly is clear
below 1.256 m. A 1.8 m figure stands half a metre over the box's foot; the
box's top is 2.3 times its height.

The eye is at (0, 1.25, 8.70) in the exported frame, the centre of the upper
turntable ring. Coupled, the truck's box and this one stand 2.16 m apart.

### Doors

One cargo door at the rear, the double doors of the box: opening 2.38 m wide
on the centre line at the box's tail (`z` −2.900 exported, 0.03 m inside the
plan box's rear), from the floor rail to the top rail. No side doors.

## Construction

Disjoint closed solids, each turned outward by its signed volume and checked
closed, consistently wound and sharing no vertex (`timber_unit.check_solids()`).
The box, its fittings and its pictures are `scripts/peat_unit.py`'s, shared
with the truck; wheels, bogie, frame rails and rear lamp rows are
`scripts/timber_unit.py`'s. `build.py` keeps the stations.

- Box: one loft `y` −9.80 to +2.90 (Blender frame). In section the tarpaulin
  rises from a ledge at `x` ±1.20 over two shoulders a side to its crown on
  `LOD0`, over one on `LOD1`, and as a shallow gable straight from the
  sides' top on `LOD2` and `LOD3`. Each side, the roof, the front and the
  rear carry their own pictures; the underside is dark.
- On the box: the hinge tube under the left top rail (`LOD0`, `LOD1`), four
  locking bars proud of the rear doors (`LOD0`).
- Frame: two painted rails 0.12 x 0.22 m from `y` −6.85 to +2.80, top
  1.25 m, with cross-members, dark hangers over the bogie, the upper
  turntable ring (16 sides) round the eye, a painted end box and lamp
  carrier (all `LOD0`; `LOD1` keeps the rails).
- Bogie: axles at `y` −1.34, 0, +1.34; an axle beam, two twin wheel parts and
  two round mudguards each.
- Between the dolly's sweep and the bogie: two aluminium under-run rails a
  side from `y` −6.80 to −2.05 on posts, an aluminium locker on the left.
- Tipping gear (`LOD0`): three rams under the right edge at `y` −6.30, −3.80
  and +2.25 (barrel, rod and outrigger), three pivot outriggers opposite on
  the left.
- Rear: a lamp housing a side under the box's tail whose rear face is cut
  into the lens row, the under-run bar on two arms with the plate cut into
  its rear face, a full-width flap under it.

Front toward Blender `-Y`. Pivot on the ground at the centre of the axle group.

## Wheels

Six parts, front axle first, left before right (1–6), all twin, none steers.
Radius 0.500 m, width 0.600 m, centres at `x` ±0.950. `LOD0` 16 sides with the
twin groove and a dished rim, `LOD1` 8 sides; from `LOD2` each axle is one
hexagonal prism of the body. Straight ahead the wheels keep 20.0 mm (`LOD0`)
and 15.2 mm (`LOD1`) from the body.

## Ids

| Tier | R | G | B |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–6 | 0, 3, 4, 5, 6, 15 | 255 on the frame |
| `LOD2` | 0 | 0, 3, 4, 5, 6, 15 | 255 on the frame |
| `LOD3` | 0 | 0 | 255 on the frame slab |

`COLOR_0` measured on every tier: normalised `UNSIGNED_BYTE` `VEC4`, A 255,
whole ids, one R, G and B per triangle. No `load` part: the box is body.

## Lamps

18 lenses (2 white, 12 amber, 4 red). At the rear, a row a side, from the
outside in: marker (15, red), indicator (4 left, 5 right, amber), tail and
brake (3, red), reverse (6, white). At the sides five amber markers (15)
each, hung under the box's floor rail at `y` −9.60, −6.65, −3.70, −0.75 and
+2.20. No front lamps. `LOD0` and `LOD1` carry every lens (`LOD1`'s side
markers as wedges); `LOD2` keeps the rear rows as flat faces and drops the
side markers; `LOD3` has none.

## Glass

None; `glass_texels.png` is empty.

## Paint

Painted (B 255): the frame rails, cross-members, the end box and the lamp
carrier. Panel field 0.738 linear on `LOD0`, 0.723 on `LOD1`; painted mean
0.714, 0.703, 0.741, 0.741 (`LOD2` and `LOD3` +3.8 %). The box is unpainted:
off-white (sRGB 222, 220, 212 under its dirt) in the albedo, so it stays
white behind any cab. Under-run rails, locker, running gear and tipping gear
are unpainted. The plate is a blank white rectangle. `preview_paint` is a
muted dark red.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,608 | 3,000 |
| `LOD1` | 892 | 900 |
| `LOD2` | 208 | 250 |
| `LOD3` | 40 | 40 |

`LOD0`: wheels 1,320, the rest frame, tipping gear, box and rear.

## LOD review

Review sheet tiers at 30, 100 and 400 m (75° vertical FOV); adjacent pairs
also at the screen-size switches 23 m (`LOD0`/`LOD1`), 51 m (`LOD1`/`LOD2`)
and 102 m (`LOD2`/`LOD3`), oblique, noon, 1920x1080.

- `LOD1`: 8-sided wheels, one shoulder on the tarpaulin, wedge markers; to
  hold 900 triangles it drops everything between the rails and under the
  box (cross-members, turntable ring, end box, lamp carrier, hangers, bar
  arms), the rams, the pivots, the under-run rails' posts and the locking
  bars.
- `LOD2`: the tarpaulin a shallow gable, the frame one slab, one slab for
  each side's under-run rails, no locker, hinge tube or side markers; the
  wheels prisms of the body; the bar plain.
- `LOD3`: the box, a dark bogie block with the wheels pictured on its sides
  and the tail's lamps and bar on its end, and the frame as one painted
  slab.

Seen at the switches: all three hold (mean of the framed view within 0.2
sRGB levels); at 102 m `LOD3`'s bogie is a solid block where `LOD2` has
daylight between the wheels.

Consumer switching and filtering are pending.

## Interior geometry

The validator's `LOD0` candidates, 271 of 2,608 triangles: closure faces
between solids stacked 2 mm apart (the box's underside over the frame, the
hangers under the rails, the ring under the frame, the carrier and end box
between the rails) and the cross-members' faces under the box. None is a
buried partition that could be removed without opening a solid.
`LOD1`–`LOD3` have 15, 2 and 5.

## Known simplifications

- No suspension, brake chambers, air lines or landing gear.
- The box does not tip and its side does not open: hinge knuckles, latches,
  the door seal, locking-bar cams and handles, corner plates and the
  tarpaulin's bows and ties are pictures and normal map. Rams and pivots are
  plain prisms and boxes on `LOD0` only.
- The hose couplings on the front wall are a picture: a box there would
  move one tier's plan box.
- The turntable's upper ring is a plain disc; the 12 mm between it and the
  dolly's turntable is the coupling clearance.
- No work lamps, ladder or tarpaulin winder.

## Texture set

One 1024 atlas, `atlas.SS` 4, painted by `scripts/peat_unit.py` (`export`).
It is the timber units' sheet without its log pictures
(`timber_unit.paint_shared(load=False)`: wheel, frame, mudguard, flap and
lamp regions) with the box's pictures in the freed regions: the left and
right sides as separate pictures, 817 x 190 px each, the roof, the rear and
the front wall, all at 64 texels/m, and the far tier's bogie and tail
pictures at 28. No lettering. Relief in the height channel: floor rail
+6 mm, posts and top rail +4 to +5 mm, hinge knuckles and latches +8 to
+10 mm, locking bars +14 mm with cams and handles to +24 mm, the door seal
−4 mm, the tarpaulin's edge +8 mm and its bows up to +14 mm, plus the shared
sheet's.

### Dirt

`peat_unit.weather()`, as the truck's: a road film on the box that thickens
downward in broad patches, a dark edge and a few long runs under the top
rail, splash along the foot, more toward the tail; the rear doors and the
front wall carry it thick; peat dust (113, 88, 66) on the opening side's
foot, the rear and the tarpaulin's edges; light rust on the floor rail and
posts. The yellow line keeps most of its colour. Measured means, sRGB:
sides 185 (upper half 195), rear 139, front 154, roof 142, against a clean
panel's 222.

Mips 3 and 5 rendered at 100 m and 400 m, oblique and from the side, against
the full-size textures: no colour leaks; the framed view's mean moves by
less than 0.1 sRGB levels at mip 3 and by 0.5 at mip 5. Five textures, 1024
each: albedo `plain` and `helma_vihrea`, ORM, normal, emission.

## Variant list

- `plain` (paint true): neutral grey frame for the consumer's paint; the box
  off-white.
- `helma_vihrea` (paint true): the same with a muted green lower sweep
  (sRGB 66, 98, 76) on the box's sides, rising toward the front under a thin
  white line, as the truck's. An own generic scheme, no name or mark.

## Export

`python3 scripts/peat_unit.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 3 sidecar with `cargo` (the
box's inside, `door` `rear`), the rear cargo door and `coupling.eye`.

## Review status

Done here: the review sheet, alone and coupled to the dolly and the truck,
straight and turned ±60°; `vehicle_checks.py --train` (12.0 mm at the
turntable, 16.7 mm between the truck's jaw and the drawbar's eye; coupled
length 24.805 m); the validator (`vehicle_peat_trailer`); solids closed and
outward on every tier; close renders of the sides, the rear and the roof in
three rounds; paint in white, dark grey and red; lamps lit in turn; the tier
switches at 23, 51 and 102 m; mips 3 and 5.

Not done here: face-on and eye-level views at the tier switches (oblique
only); `helma_vihrea` beyond `variants.png`.

Pending in the consumer: tier switching and filtering, lamp control, paint
multiplication, coupling and following.

## Tooling versions

Blender 5.3.1, headless builds; the MCP addon was not used.
