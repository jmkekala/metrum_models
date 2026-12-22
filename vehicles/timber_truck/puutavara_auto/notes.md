# puutavara_auto

## Style brief

A Finnish three-axle timber truck of about 2005–2020, the leading unit of the
timber combination: a high-roof forward-control cab, a slatted headboard, two
bunks with tall stanchion pairs, one bundle of saw logs as the `load` part and
a timber crane folded upright at the tail, behind the load. The dolly of
`vehicles/timber_dolly/puutavara_etuteli` is drawn from the coupling under the
tail. A generic composite: no make, no badge, no lettering, no company
colours.

## Body class

`timber_truck`: box 10.00 x 2.55 x 4.20 m, mirrors up to 0.25 m a side. The
origin is on the ground at the centre of the plan box.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 9.95 m | 9.950 m (`z` +4.975 to −4.975) |
| Width | 2.52 m | 2.520 m (rear mudguards and side lamps); 3.000 m with mirrors |
| Height | 4.18 m | 4.180 m (stanchion tops); cab roof 3.860 m, its lamp bar 3.960 m; crane 4.130 m; the load's top 4.137 m |
| Wheelbase, first to last axle | 6.6 m | 6.615 m (5.275 m to the first driven axle, the pair 1.340 m apart) |
| Track | — | 2.080 m front, 1.900 m rear (twin pair centres) |
| Front / rear overhang | — | 1.400 m / 1.935 m |
| Ground clearance | — | 0.140 m (the mud flaps' foot) |

The cab is 2.30 m long and 2.50 m wide, its floor line at 1.12 m; frame top
1.520 m, bunk top 1.662 m, the load space 2.20 m wide between the stanchions.
A 1.8 m figure reaches 0.3 m short of the side window's foot (2.10 m); the
cab roof is 2.1 times its height.

The tow point is at (0, 0.90, −4.60) in the exported frame, the middle of the
coupling's jaw, 0.375 m inside the tail.

### Doors

Two front doors, one a side, between the shut lines the atlas draws at
Blender `y` −4.62 and −3.72 on the cab's side (`x` ±1.250): opening 0.90 m,
the leaf from 1.16 to 3.12 m over two painted steps in the bumper block.

## Construction

Disjoint closed solids, each turned outward by its signed volume and checked
closed and consistently wound (`timber_unit.check_solids()`). The shared half
is `scripts/timber_unit.py` (atlas sheet, twin wheels, bunks, rear lamp rows,
logs); `scripts/truck_cab.py` keeps the cab's plan rings, pictures and
solids, which the peat truck shares; `cab_atlas.py` the headboard, crane and
far pictures, `build.py` the stations.

- Cab: one loft through nine plan rings from the floor line to the roof
  (seven on `LOD1`, six on `LOD2`), front corners of radius 0.20 m in four
  segments (two on `LOD1`, one face on `LOD2`), the screen raked back 0.115 m
  and the roof's front edge rounded in five steps. The shell is shaded smooth
  across its corner segments with area-weighted normals. The windscreen and
  the door panes are the shell's own faces on all-glass atlas regions. Under
  it a dark bumper and step block to the wheel arch, a dark mass between the
  front wheels and a block behind each wheel.
- On the cab: a sun visor over the screen, a lamp bar and two outline lamps
  on the roof, a lamp pod a side on the bumper with a daytime strip over it,
  side repeaters, and a mirror a side (two arms, a post, a main and a
  wide-angle head; role `mirror`).
- Chassis: two dark rails from the cab's back to `y` +4.52 (Blender frame),
  on them a painted subframe of two stacked rails a side to +4.83 with five
  cross-members, dark spring hangers, an aluminium tank on the left, a dark
  battery box and a smaller tank on the right, two aluminium under-run rails a
  side on two posts, a mud flap behind each rear wheel pair.
- Headboard: a galvanised slatted panel 2.40 m wide from the frame to 3.62 m,
  0.115 m behind the cab.
- Bunks at `y` −1.44 and +2.46, as the trailer's.
- Tail: a dark cross-member with the coupling's jaw at the tow point, a
  painted lamp carrier with a lamp housing a side and the plate between them,
  all above 1.02 m: nothing of the truck stands between 0.72 and 0.99 m
  behind `y` +4.55, where the drawbar turns. For the same reason there is no
  under-run bar under the tail.
- Crane, unpainted body (it stays when the load is hidden), on the centre
  line at `y` +4.15: a stabiliser beam across the frame with a raised leg and
  pad a side, an eight-sided slewing housing, the column and its head to
  2.80 m, the main boom up and back to a knuckle at 4.13 m, the outer boom
  down from it to 2.30 m at `y` +4.80, a rotator link, a yoke and two closed
  tines reaching down to 1.44 m, twin lift cylinders (barrel and rod) beside
  the column, and a seat beside the column's head on the left. It is 0.83 m
  behind the logs and 0.045 m inside the tail.
- Load: one bundle, `y` −2.35 to +3.15 (5.50 m), `timber_unit.Bundle`: a core
  prism under a skyline carrying the end, side and top pictures, plus log
  prisms: the top logs and the logs against the stanchions whole, more
  standing proud at each end.

Front toward Blender `-Y`. Pivot on the ground at the centre of the plan box.

## Wheels

Six parts, front axle first, left before right. Parts 1 and 2 are the single
front wheels at `x` ±1.040, radius 0.500 m, 0.325 m wide with the hub, and
steer; parts 3–6 are the twin pairs of the two driven axles at `x` ±0.950,
0.600 m wide, and do not. `LOD0` 16 sides with a dished rim (the twins with
their groove), `LOD1` 8 sides; from `LOD2` each axle is one hexagonal prism of
the body. The front arch is the bumper block ahead, the dark block behind and
a round rubber guard above (six segments, four on `LOD1`). Straight ahead and
with the front wheels turned ±35° every wheel keeps 20.0 mm (`LOD0`) and
15.2 mm (`LOD1`) from the body; the nearest are the driven wheels under their
mudguards.

## Ids

| Tier | R | G | B |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–6, 9 | 0, 3, 4, 5, 6, 7, 8, 9, 15, 32, 33 | 255 on the cab and the subframe |
| `LOD2` | 0, 9 | 0, 3, 4, 5, 6, 7, 8, 9, 15, 32, 33 | 255 on the cab and the subframe |
| `LOD3` | 0, 9 | 0 | 255 on the cab and the deck |

`COLOR_0` measured on every tier: normalised `UNSIGNED_BYTE` `VEC4`, A 255,
whole ids, one R, G and B per triangle. The load is R 9, G 0, B 0 throughout.

## Lamps

32 lenses.

- Front, a pod a side on the bumper, from the outside in: indicator (4 left,
  5 right, amber, 0.10 x 0.16 m), low beam (7, 0.15 x 0.16), high beam (8,
  0.14 x 0.16); over it the daytime strip (9, 0.38 x 0.03).
- Roof: four high beams (8, 0.18 x 0.10) in the lamp bar and a white outline
  marker (15) a side.
- Sides: a repeater (4, 5) on each door's foot and four amber markers (15) a
  side: behind the cab, on the under-run rail, on the second bunk's end and
  at the tail.
- Rear, a row a side, from the outside in: marker (15, red), indicator (4, 5),
  tail and brake (3), reverse (6, white), as the trailer's.

`LOD0` and `LOD1` carry every lens. `LOD2` keeps the bumper pods, the daytime
strips (as wedges) and the rear rows as flat faces, so every group is still
there, and drops the roof lamps, the repeaters and the side markers. `LOD3`
has none.

## Glass

Two groups: the windscreen (32), 2.23 m², wrapped onto the first two corner
segments, and the door panes (33), 0.79 m² a side. No rear window. Measured
sRGB 57, roughness 0.084, metallic 0; each pane a little darker at its foot.
The emission holds the lit cabin at a quarter (`glazing.night_rooms()` x
0.25). `LOD1` wraps the screen onto one corner segment, `LOD2` keeps it on
the flat front alone, the corner faces painted; the side panes stay their own
faces. `LOD3` has no glass id: its screen is a dark face of the cab's outline
and its side panes are the dark rubber the side picture has in their place.

## Paint

Painted (B 255): the cab's shell above the floor line (but the grille, the
visor band and the glass), the subframe rails and cross-members and the lamp
carrier. Panel field 0.738 linear on `LOD0` and `LOD1`; painted mean 0.713,
0.712, 0.702, 0.695 (`LOD3` −2.5 %: its cab sides and front are painted faces
under the cab's pictures, window, seams and grille included). The bumper and step block, the chassis,
the headboard, bunks, stanchions, crane, running gear and the load are
unpainted, so the far tier's dark chassis block matches. The plates, front and
rear, are blank white rectangles, unpainted. `preview_paint` is a dark blue.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Of which load |
| --- | ---: | ---: | ---: |
| `LOD0` | 4,420 | 6,500 | 1,092 |
| `LOD1` | 1,956 | 2,000 | 160 |
| `LOD2` | 484 | 500 | 20 |
| `LOD3` | 80 | 80 | 12 |

`LOD0`: wheels 1,256, load 1,092, the rest cab, chassis, bunks and crane.
`LOD0` stays well under its ceiling: nothing more would show at 30 m.

## LOD review

Review sheet tiers at 30, 100 and 400 m (75° vertical FOV), with and without
the load; adjacent pairs also at the screen-size switches 18 m
(`LOD0`/`LOD1`), 40 m (`LOD1`/`LOD2`) and 80 m (`LOD2`/`LOD3`), face-on,
oblique and from the side, noon.

- `LOD1`: 8-sided wheels, two corner segments on the cab, fewer proud logs,
  two cross-members, the tanks as boxes, a one-arm mirror with one head, the
  crane without its pads and seat, its cylinders one bar each.
- `LOD2`: the cab's corners one face, no mirrors, roof lamps, visor, side
  markers, under-run rails or mud flaps; the wheels prisms of the body; the
  chassis one slab under one painted subframe slab; bunks plain
  beams with pointed posts; the crane a beam, a column block, two
  three-sided booms meeting at 4.10 m and one block for the grapple; the load
  one prism with the pictures.
- `LOD3`: a dark chassis block the vehicle's whole length with the bumper,
  wheels and tank pictured, a painted deck, the cab's side outline across the
  width under the side and front pictures with a dark screen, two pairs of
  pointed posts, the crane's outline as a three-sided plate and the load as
  one box. It keeps the outline with and without the load.

Seen at the switches: at 18 m `LOD1`'s load shows the bundle's side picture
where `LOD0` has whole logs against the stanchions, a little darker and
flatter (the shared bundle's, as on the trailer). At 80 m `LOD3` is plainly
simpler than `LOD2`: the solid dark block under the deck and the crane's
plate. The class puts `LOD3` beyond 400 m, where the truck is 18 px long and
the two agree in outline, cab, load and brightness; a consumer that switches
at 8 lengths will show the change.

Consumer switching and filtering are pending.

## Interior geometry

The validator's `LOD0` candidates are the load's: the log prisms' faces
against each other and the core, and the core's sides behind the logs at the
stanchions (the trailer's bundle, unchanged). On the vehicle itself the
hidden faces are closure faces between solids stacked 2 mm apart (subframe on
chassis, bunk and crane beam on subframe, lamp pods on the bumper, the cab's
floor cap over the blocks under it). None is a buried partition that could be
removed without opening a solid.

## Known simplifications

- No suspension, drive shafts, brake chambers, exhaust, air lines, hoses,
  load binders or work lamps.
- The door, its handle and steps, the locker, grille bars, wipers and panel
  seams are pictures and normal map; the door is not recessed.
- No under-run bar at the tail: the drawbar turns there.
- The crane is rigid and folded; its pins, hoses and valve block are left out.
- The logs inside the bundle are pictures on its core; only the outer ones
  are solids.

## Texture set

One 1024 atlas, `atlas.SS` 4. Rows 0–640 are the timber units' shared sheet,
painted by `scripts/timber_unit.py` (log pictures, bark, wheel, frame, bunk,
stanchion and lamp regions; the same as the dolly's and the trailer's); the
rows from 640 are this truck's, painted by `cab_atlas.py` (the cab's by
`scripts/truck_cab.py`): the cab's side and
its unrolled front at 88 texels/m, back and roof at 64, the windscreen and
side pane as all-glass regions at 64, the headboard at 48, the far tier's
chassis picture at 28 (the whole length), and flat patches for trim, crane and visor alone in their
cells. The left and right sides share one mirrored picture; there is no
lettering. The far tier's load uses the shared sheet's first far run, whose
pictured posts stand where this truck's bunks are. Relief in the height
channel: panel seams and shut lines −1 to −2 mm, grille bars +12 mm in a
−10 mm recess, steps and slots −10 mm, headboard slats, plus the shared
sheet's. Mips 3 and 5 rendered at 100 m and 400 m, oblique and from the
side, against the full-size textures: no colour leaks, the cab stays light
and the logs brown. Four textures, 1024 each:
albedo `plain`, ORM, normal, emission.

## Variant list

`plain` (paint true): neutral grey cab and subframe for the consumer's paint.

## Export

`python3 cab_atlas.py export`, then `blender --background --python build.py`
here. `vehicle_build.VehicleAsset` exports the four tiers with external PNGs
(albedo, ORM on metallic-roughness and occlusion, normal at scale 1, emission
with factor 0), `COLOR_0` from `metrum_ids` rewritten as bytes, no
compression, and writes the version 3 sidecar with `cargo` (the space between
the stanchions from the first bunk to the second, `door` null), the two front
doors and `coupling.tow`.

## Review status

Done here: the review sheet with and without the load and coupled to the
dolly and the trailer body, straight and turned ±60° (nearest 16.7 mm between
the jaw and the drawbar's eye, 12.0 mm at the turntable; coupled length
24.475 m); the validator (`vehicle_timber_truck`); solids closed and outward
on every tier; close-ups of the cab, crane and log ends in white, dark grey
and red paint; lamps lit in turn and the cabin lit; tier pairs at 18, 40 and
80 m; mips 3 and 5.

Pending in the consumer: tier switching and filtering, lamp control, paint
multiplication, hiding the load, steering, coupling.

## Tooling versions

Blender 5.3.1, headless builds; the MCP addon was not used.
