# pyorakuormaaja

## Style brief

The wheel loader of a Finnish peat works: a 20 tonne class articulated
loader of about 2005–2020 that fills the receiving pocket and trims the
stockpiles. A generic composite with no make's grille, lamp graphic, badge or
colour split. The silhouette carries it: four big tyres, a high glazed cab
right behind the bend, a sloping engine hood over a counterweight, Z-bar
lifting arms on a tower, and an oversized light-material bucket with a
straight edge, no teeth and a spill guard, which says peat. A used working
machine: brown peat dust and splash on the frames, tyres and bucket, a thin
film on the paint.

## Body class

`wheel_loader`: box 9.05 x 3.45 x 3.45 m, mirrors 0.25 m a side, atlas 1024.
An off-road machine, wider than a road lane: yard and field only.

## Dimensions

Exported straight, the bucket flat on the ground.

| | Target | Built |
| --- | ---: | ---: |
| Length, bucket edge to counterweight | 8.98 | 8.980 |
| Width, the bucket | 3.40 | 3.400 |
| Width over the tyres | 2.67 | 2.670 |
| Width with mirrors | within the bucket's | 3.400 (mirrors reach x 1.20) |
| Height, cab roof | 3.38 | 3.380 |
| Height with the beacon | within 3.45 | 3.440 |
| Wheelbase | 3.20 | 3.200 |
| Track | 2.07 | 2.070 |
| Tyre, across x width | 1.62 x 0.60 | 1.620 x 0.600 |
| Front overhang, to the bucket's edge | n/a | 3.730 |
| Rear overhang | n/a | 2.050 |
| Ground clearance | 0.43 | 0.430 |

Against the 1.8 m figure: the tyre tops are at 1.62 m, the cab's sill at
1.90 m and its floor at 1.64 m, reached by three steps; the bucket's spill
guard stands 2.20 m high and the bucket's pin rises to 3.91 m.

### Doors

One, the cab's left door: `front`, `left`, centre (0.78, 0, -1.65) on the
cab's side, 1.22 m wide between the shut lines the atlas draws from the front
post to the rear post. The cab's side lies well inside the plan box, over the
wheels (CLAUDE.md, Off-road machines). `cargo` is null.

## Construction

Disjoint closed solids, each built outward and checked
(`timber_unit.check_solids()`), 2 mm apart where they meet; no booleans. The
shapes are numbers in `kuormaaja_atlas.py`, in the side view (s forward, h
up), which `build.py` and the pictures share. The front is toward Blender
`-Y`; the pivot is on the ground at the centre of the plan box, bucket edge
to counterweight.

- **Body (part 0):** the rear frame, the counterweight with chamfered
  corners, the hood lofted through three stations (2.50 m high behind the
  cab, 2.10 m at the tail), the exhaust stack and the intake's bowl, the
  cab's pedestal, the steps with a grab rail on the left and a tank on the
  right, the rear mudguards, the rear axle, and the cab: a base, the glazed
  band between four corner posts, a header and the roof cap. Every lamp is on
  it.
- **Front frame (part 10):** the frame box, the front axle, the tower (two
  painted plates with round tops about the arms' pivot, a dark core between
  them), the
  pivot's tube, two centre lugs, the front mudguards, and the bend's two
  plates over and under the body's hinge block.
- **Arms (part 11):** two plates from the pivot over a knee to the bucket's
  pin, a cross tube, and the whole Z-bar linkage drawn with them: the two
  lift rams, the bellcrank on its bracket, the tilt ram and the bucket link.
- **Bucket (part 12):** a skin 40 mm thick extruded across 3.32 m, two side
  plates, and six narrow hinge ears on its back, each tapering from a 0.51 m
  foot to a 0.15 m round end about the pin: a pair round each arm's tip
  (40 mm plates either side of the arm) and a pair on the centre line round
  the link's end (60 mm plates), with the pins' heads on the outer faces of
  each pair on `LOD0`.
- **Mirrors:** two, on the cab's front posts.

### Joints

In the build frame (x left, y back, z up); the sidecar states them in the
exported frame.

| Part | Point | Axis | Limits | Sign |
| --- | --- | --- | --- | --- |
| 10 front frame | (0, 0.84, 0.90), midway between the axles | vertical | -40 to +40 | exported: about `+Y`, positive turns the front to the driver's left |
| 11 arms | (0, -0.25, 2.35), the tower's pivot | `(-1, 0, 0)` | 0 to +85 | positive lifts; +85 puts the bucket's pin 3.91 m high |
| 12 bucket | (0, -1.98, 0.45), the pin at the arms' tip | `(-1, 0, 0)` | -120 to +40 | negative dumps (the edge goes down), positive curls back |

The bucket's angle is against the arms, so a raised bucket is level at about
minus the arms' angle: at full lift, -85 is level and -120 tips it 35 degrees.
That is why the dump limit is wider than a bucket's own 45 degrees. Low down
the same angle drives the edge into the ground, as on a real machine: the
ground is not a limit the sidecar states. -120 is as far as the bucket's heel
clears the front tyres with the arms down (27 mm on `LOD1`). The curl stops
at +40, where the spill guard nears the bellcrank.

### Nothing telescopes

The rams are rigid shapes of the arms, so each foot lies where turning does
not take it off its mount, and no rod has to change length:

- A lift ram's foot is 0.36 m from the arms' pivot, beside a tower plate
  whose round top (0.48 m about the pivot) it slides along as the arms rise.
- The tilt ram's foot is 0.21 m from the pivot, between the two centre lugs
  (0.30 m discs about the pivot).
- The bucket link ends 0.08 m from the bucket's pin, between the centre pair
  of hinge ears, whose round ends (0.15 m about the pin) cover it at every
  bucket angle; `check_layout()` holds the link's end inside that radius.
- The bend is a block on the body between two plates of the front frame, all
  round the bend's axis, 20 mm apart.

## Wheels

Four parts, none steers: 1 front left, 2 front right (carried by the front
frame), 3 rear left, 4 rear right. Radius 0.810 m, width 0.600 m, centres at
x ±1.035, z +0.76 and -2.44; no twins. `vehicle_build.wheel_solid()` with a
0.47 rim and a 0.10 m dish: 18 sides on `LOD0`, 8 on `LOD1`; on `LOD2` plain
6-sided prisms as body; `LOD3` draws them on the undercarriage box. The
tyres keep 20 mm or more from the body and the front frame (the axle tubes'
ends); the hood stands 35 mm inside the rear tyres and the cab begins 20 mm
over them.

## Ids

`COLOR_0` as normalised `UNSIGNED_BYTE` `VEC4`, A 255, checked by the
validator on every tier.

| Tier | R parts | G lamps | G glass | B |
| --- | --- | --- | --- | --- |
| `LOD0` | 0, 1–4, 10, 11, 12 | 3, 4, 5, 6, 7, 8, 9, 13, 16 | 32, 33, 37 | paint |
| `LOD1` | 0, 1–4, 10, 11, 12 | the same | the same | paint |
| `LOD2` | 0 | the same, one flat triangle a lens | 32, 33, 37, the whole band | paint |
| `LOD3` | 0 | none | none | paint |

## Lamps

19 lenses, all on the body (part 0), so none moves with the front frame.

- Front, a housing on each front corner of the cab under the screen, 1.76 to
  1.98 m up, the front mudguards passing under them in a bend; from the
  outside in: indicator (4 left, 5 right, amber), daytime (9), low beam (7),
  high beam (8), white.
- Rear, a housing on each end of the counterweight's top: indicator (amber),
  tail and brake (3, red), reverse (6, white).
- Work lamps (16, white): two on the roof's front edge, two on its rear.
- Beacon (13, amber): a small drum on the roof, on the centre line, its top
  at 3.44 m.

`LOD0` and `LOD1` carry every lens as the housing's cells; `LOD2` keeps each
as one triangle inside the lens's rectangle; `LOD3` has none.

## Glass

Three groups, the cab's band between sill (1.90 m) and head (3.14 m):
windscreen 32 (1.62 m²), the two sides 33 (2.82 m², the left one the door's),
the rear pane 37 (1.61 m²). Measured: sRGB 57, roughness 0.081, metallic 0;
each pane darker at its foot, in black rubber seals. The lit cabin is
`glazing.night_rooms()` at 0.25. On `LOD2` the cab is one solid whose whole
band is glass, a side a face, tagged as on `LOD0`. `LOD3` has a dark cab box
from the texture.

## Paint

Painted (B 255): the hood, the cab's base and posts, the tank, the mudguards,
the tower's two plates, the arms with the bellcrank, the cross tube and the
link. Unpainted: both frames, the tower's core, the counterweight, the
bucket with its hinge ears, the roof cap and the cab's header, the rams, the
steps, the lamp housings, the mirrors. The painted plates beside the dark
core let the tower's two plates and the space between them be told apart.
Base grey 0.76 linear under a thin dust film: the panel field measures 0.713
on `LOD0` and `LOD1`; painted means 0.657, 0.656, 0.643 and 0.669 on the four
tiers (-2.1 % and +1.9 % at most). No plates: a works machine carries none.
`preview_paint` is a muted ochre, linear (0.50, 0.29, 0.05).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,680 | 5,000 |
| `LOD1` | 1,488 | 1,500 |
| `LOD2` | 380 | 380 |
| `LOD3` | 68 | 70 |

`LOD0` by part: body 844, four wheels 560, front frame 396, arms and linkage
428, bucket 452; the shapes are plates and boxes, so half the ceiling is
enough. `LOD1` (body 604, wheels 240, front frame 236, arms 220, bucket 188)
thins the round sections (tubes to 4 sides, wheels to 8), the bucket's skin
to five points and the hinge ears' round ends to two segments, and drops the
steps' treads, the grab rail, the intake's bowl, the mirrors' arms, the
mudguards' brackets, the bellcrank's bracket and the pins' heads.
`LOD2` keeps the frames, hood, cab, the tower as one painted wedge, the arms,
the mudguards over all four wheels as wedges, the bucket and the wheels as
plain prisms, without rams, linkage, hinge ears, steps, tank or mirrors.
`LOD3` is six prisms: undercarriage, hood, cab, the tower (dark) and the arms
(painted) as a wedge each, the bucket.

## LOD review

The review sheet (`scripts/review_vehicle.py`, Cycles on the CPU, 8
samples): the four tiers at 30, 100 and 400 m at 1080p and a 75 degree
vertical field of view. The machine is 9 m long, so it is about 210 px at
30 m, 64 px at 100 m and 16 px at 400 m.

Adjacent tiers either side of each switch (`scripts/review_asset.py`, 75
degree vertical field of view, 1920x1080, Cycles on the CPU, 8 samples, noon
light, the oblique and the side view): at the class's distances, 30, 100 and
400 m, and at the screen-size switches of a 9 m asset, about 16, 36 and 72 m.
Measured on each pair of frames, cropped to the bounds: the far tier's mean
luminance against the near one's, and the share of pixels that change by
more than 16/255.

| Pair | At | Luminance, oblique / side | Pixels changed, oblique / side |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 16 m | +0.1 % / +1.0 % | 1.7 % / 1.8 % |
| `LOD0`, `LOD1` | 30 m | +0.1 % / +0.7 % | 1.2 % / 1.4 % |
| `LOD1`, `LOD2` | 36 m | +0.8 % / +1.7 % | 5.3 % / 3.9 % |
| `LOD1`, `LOD2` | 100 m | +0.2 % / +0.5 % | 2.2 % / 1.2 % |
| `LOD2`, `LOD3` | 72 m | +1.5 % / -1.7 % | 7.4 % / 4.2 % |
| `LOD2`, `LOD3` | 400 m | +0.1 % / -0.2 % | 0.8 % / 0.4 % |

- `LOD0` to `LOD1` holds at both distances: the round sections thin and the
  small fittings go.
- `LOD1` to `LOD2` holds at 100 m. At 36 m the rams and the linkage's bars
  vanish and the daylight between the tower's plates closes; the review gave
  `LOD2` its front mudguards (their loss bared the front tyres) and a painted
  tower in place of a dark one, which brought its luminance from -2.9 % to
  +0.8 % in the oblique view.
- `LOD2` to `LOD3` holds at 400 m. At 72 m `LOD3` reads as what it is, six
  prisms: the undercarriage is a slab with the wheels drawn on it and no
  daylight under the body, and the cab is a dark box. Its colours hold; its
  outline does not, within 70 triangles. A consumer that switches by screen
  size should hold `LOD2` to about 150 m on this class.

Consumer switching and filtering are pending there.

## Interior geometry

No interior. The hidden-surface sample finds 317 of `LOD0`'s 2,680
triangles (11.8 %): the faces of solids that stand 2 mm from each other (the
frame's top under the pedestal and the hood, the pedestal's top under the
cab, the cab's top under the roof cap, the tower's core between its plates,
the bucket's skin against its side plates). They are kept: each solid is
closed on its own, which the moving parts need. The cab is a closed solid
with opaque glass.

## Known simplifications

- The rams do not telescope and the linkage does not work: rams, bellcrank
  and link turn rigidly with the arms, so the bellcrank does not rock when
  the bucket tilts, and the lift rams' feet are near the arms' pivot instead
  of low on the frame.
- No steering rams across the bend: a rigid ram would stretch or poke
  through the frames when the machine bends, and nothing here telescopes.
  No hoses and no drive shafts either.
- The bucket link ends in the centre hinge ears by the bucket's pin, not on
  a pin of its own higher on the bucket's back: an end away from the pin
  would sweep an arc over the bucket as it tilts and need a disc to hide in.
- The bucket rests 20 mm over the ground at its floor; its edge plate is
  drawn, not modelled. The spill guard's mesh is painted opaque.
- Grilles, door shut lines, handles, panel seams, wheel nuts and the bucket's
  wear strips and ribs are in the texture.
- The tyres have no tread geometry; the lugs are in the texture and the
  normal map.

## Texture set

One 1024 set: `pyorakuormaaja_albedo_plain.png`, `_orm.png`, `_normal.png`,
`_emission.png` (four textures). Painted by `kuormaaja_atlas.py` on an
`atlas.Canvas` at 4 x 4 samples a texel, shelf-packed pictures with 2 px
insets, `atlas.pad()` last.

- Pictures, each a side or plan view its faces project onto, in texels a
  metre: cab sides, front and rear 134; wheel face 129; hood sides and rear
  112, hood top 90; arms 84; bucket side 78, bucket skin inside and outside
  62 (across x arc length from the edge); the frames' sides 73; the far
  tier's undercarriage 28. A tyre tread band 300 x 48 px. Glass panes and
  28 px flat patches (paint, frame, steel, rubber, chrome, roof, housing,
  hole, three lens colours, far glass, far paint).
- The class's 1024 atlas on a 9 m machine gives about 60–130 texels a metre,
  round the catalog's 64.
- Relief in the height channel: grille slats 8–12 mm, seals 2 mm, handles and
  rails 12–20 mm, pins and bosses 6–12 mm, the bucket's wear strips 8 mm and
  ribs 12–20 mm, the spill guard's mesh 10 mm deep, tyre lugs 20 mm.
- Weathering through `scripts/weathering.py`, its dust field in peat brown
  (113, 88, 66): thick inside the bucket and on the tread, a splash toward
  the frames' feet, a thin film on the paint, none on glass and lenses.
- Mips (`scripts/review_atlas_mips.py`, then `review_asset.py
  --texture-dir`): each tier rendered under the mip its distance calls for
  and compared with its full-resolution frame, oblique and side: mip 1 at
  16 m (`LOD0`, `LOD1`), mip 2 at 36 m (`LOD1`, `LOD2`), mip 4 at 100 m
  (`LOD1`, `LOD2`) and mip 5 at 400 m (`LOD2`, `LOD3`). Mean luminance moves
  0.2 % at most, at most 0.3 % of the pixels change by more than 16/255, and
  the largest 5 x 5 px mean change is 16/255: no leak between the painted,
  the dark and the lens patches, no seam. Consumer filtering is pending.

## Variant list

- `plain` (paint true): neutral grey panels for the consumer's paint.

## Export

`python3 kuormaaja_atlas.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 5 sidecar with its three
`joints`, `cargo` null, the left cab door and `coupling` null. `build.py --
facts` rewrites the sidecar alone from a committed tree.

## Review status

Done here:

- `validate_asset.py ... vehicle_wheel_loader`: 0 FAIL. Its joint sweep: bent
  -40 to +40 the front frame and what it carries keep 20.0 mm from the body;
  arms 0 to +85 with the bucket -120 to +40, straight and bent to both
  limits, keep 357 mm from the body; the bucket keeps 27 mm from the front
  frame and its wheels (`LOD1`; 35 mm on `LOD0`).
- The review sheet, three rounds, looked at posed: bent both ways from the
  front quarter and above, the arms and bucket at each pair of their limits
  from the side, the arms at their highest from the front quarter; and close
  views of the bend, the bucket's pins and the linkage, posed. Round 1
  narrowed the hood and raised the cab clear of the rear tyres, cut the front
  mudguards' tails that met the steps in a bend, slimmed the tower, and set
  the bucket's dump limit from the tyres; round 2 gave `LOD3` its dark tower
  and peat-brown bucket.
- Round 3 replaced the bucket's centre disc and pin lugs with the hinge
  ears, painted the tower's plates, and, from the tier pairs, gave `LOD2`
  its front mudguards and painted tower.
- The pairs the validator lets touch, measured over their whole range in
  5 degree steps with its own exact mesh distance, on `LOD0` and `LOD1`: the
  arms from the front frame, 0 to +85 (18 poses), and the bucket from the
  arms, -120 to +40 (33 poses). Neither passes through the other in any
  pose, the pins included; the nearest surfaces stay 20 mm apart throughout
  (the arms beside the tower's plates, the hinge ears beside the arms' tips
  and the link).
- Tier pairs either side of each switch and the mip stress renders, with
  their numbers under `LOD review` and `Texture set`.

Pending:

- In the consumer: the joints driven, the paint through B, the lamps and the
  lit cabin, tier switching and filtering.
- The parked static copy (`pyorakuormaaja_pysakoity`) is not built.

## Tooling versions

Blender 5.3.1; the build runs headless (`blender --background`), no MCP
session. Python 3 with numpy, scipy and Pillow for the atlas.
