# suotraktori

## Style brief

A four-wheel-drive field tractor of about 200 hp of 2005–2020, as a Finnish
peat works runs it on the bog: twin tyres front and rear, a short hood with
slatted side panels and a plain mesh nose, a block of front ballast, a high
glazed cab between the rear mudguards with four work lamps along the front
of its roof and four along the rear, an amber beacon, an upright exhaust at
the right front post, mirrors, steps and tanks under the doors, and at the
back the lower links, a top link and the drawbar that carries the eye of
`vehicles/harvester_wagon/turpeen_kokoojavaunu`. A used working machine:
peat dust on the tyres, the belly, the roof and every upward dark face. A
generic composite: no make's grille, lamp graphic, badge or colour scheme.

## Body class

`tractor`: box 5.85 x 3.65 x 3.35 m, `z` −2.925 to +2.925 about the origin,
which is on the ground at the centre of the plan box. Mirrors may add 0.25 m
a side; these stand inside the tyres' width. Wider than a road lane: field
and yard only.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 5.80 m | 5.800 m (ballast face to the lower links' ends) |
| Width over the twin tyres | 3.60 m | 3.600 m, front and rear; mirrors reach x 1.10, inside it |
| Height | 3.13 m to the cab roof, beacon within 3.35 | 3.130 m roof, 3.302 m beacon |
| Wheelbase | 2.995 m | 3.000 m (axles at `z` +1.50 and −1.50) |
| Track, twin pair centres | — | 2.56 m front, 2.24 m rear |
| Front / rear overhang | — | 1.400 m / 1.400 m |
| Ground clearance | 0.60 m under the belly | 0.600 m belly; 0.370 m under the drawbar (the sidecar's figure) |

Against the 1.8 m figure: the rear tyres' tops are at 1.96 m, the hood at
1.66–1.95 m, the cab floor at 1.25 m, the lowest step at 0.50 m.

### Doors

Both cab doors, front row: the all-glass door ahead of each rear mudguard,
its opening from `z` −0.05 to −1.02 (0.97 m), on the cab's side at
x ±0.780, which is 1.02 m inside the plan box's side, over the wheels. No
door geometry: the pane's frame is the shut line.

## Construction

Disjoint closed solids in one mesh, each 2 mm clear of its neighbours, built
by `peat_machine.py` (beside `build.py`; shared with the harvester wagon) on
`scripts/timber_unit.py`'s `Solid`, `loft()` and `box()`; every solid is
turned outward by its signed volume and checked closed (`check_solids()`).
Sizes are `tractor_atlas.py`'s, which also draws the pictures.

- Hood: a six-sided section lofted through four stations (0.68 m wide at
  the nose, 0.88 m at the cab, top 1.66 to 1.95 m), the nose its front cap.
- Belly (gearbox and frame) 0.60 m wide; axle stubs; front ballast as a
  six-sided block; tanks and three steps a side; a hydraulics block, top
  link, lower links (LOD0 also their lift rods) and the drawbar plate.
- Cab: a floor block and a narrow lower cab between the rear tyres (0.84 m
  wide, 20 mm from each tyre), the door zone ahead of the mudguards and the
  glazed upper cab over them (1.56 m wide at the waist, 1.42 m at the
  roof's foot, the screen raked 18°), a roof cap with overhangs.
- Rear mudguards: closed arcs over the inner tyres, 50 mm thick, their
  chords kept 1.015 m from the axle on every tier.
- Glass faces: each pane is the inner quad of a mitred frame cut into its
  wall face (`peat_machine.paned()`); the posts between two panes end in
  vertices of the floor and ceiling faces, so no T-junction is left.
- Lamp faces: each lens is the outer face of its own pod (a box), standing
  2 mm off the surface behind it; `LOD2` keeps each as one triangle of a
  wedge inside the same rectangle.
- Front: toward −Y. Pivot: the ground under the plan box's centre.
- Tow point (0, 0.50, −2.60) exported, on the drawbar plate, whose top is
  at 0.43 m: the wagon's eye sits over it. The wagon turns 45° either way
  about it (the pair's limit, checked with `vehicle_checks.py --train`).

## Wheels

Four parts, each a twin pair as one revolved solid with a V groove between
its two tyres, the outer rim dished and the hub standing in it.

| Part | Centre (exported) | Radius | Width | Tyres | Steer |
| --- | --- | --- | --- | --- | --- |
| 1 `front_left`, 2 `front_right` | (±1.28, 0.745, 1.50) | 0.745 m | 1.04 m | 2 x 0.50 m, 0.04 m apart | yes |
| 3 `rear_left`, 4 `rear_right` | (±1.12, 0.980, −1.50) | 0.980 m | 1.36 m | 2 x 0.66 m, 0.04 m apart | no |

`LOD0` 20 sides, `LOD1` 8; from `LOD2` six-sided prisms of the body. No
front mudguards. Clearance, measured by the validator: 15.0 mm straight
(the rear tyres against the lower links) and through ±35° of steer on
`LOD0`, 17.1 mm on `LOD1`. A twin turns about the middle of its pair, so
the axle stubs end at x 0.55, 0.21 m short of the tyres.

The rear tyres are 0.66 m wide, not the 0.72 m of the single tyre the type
wears on the road: two of those inside 3.60 m would leave 0.64 m for the
cab's foot.

## Ids

`COLOR_0` normalised `UNSIGNED_BYTE` `VEC4`, A 255, one id per triangle on
every tier (validator).

| Tier | R parts | G lamps | G glass | B |
| --- | --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–4 | 3, 4, 5, 6, 7, 8, 9, 13, 16 | 32, 33, 37 | hood, mudguards |
| `LOD2` | 0 | the same | 32, 33, 37 | hood, mudguards |
| `LOD3` | 0 | none | none | hood |

## Lamps

23 lenses, 13 mirrored pairs counted with the wheels, the beacon alone.

| Group | Lenses | Where |
| --- | --- | --- |
| 7 `low_beam`, 8 `high_beam`, 9 `daytime` | 2 each, white | the nose, beside the grille |
| 4 `indicator_left`, 5 `indicator_right` | 2 each, amber | the cab's front corners; the rear clusters |
| 3 `tail_brake` | 2, red | the clusters behind the mudguards' ends |
| 6 `reverse` | 2, white | the same clusters |
| 16 `work` | 8, white | four on the roof's front edge, four on its rear edge |
| 13 `beacon` | 1, amber | the roof, left of the centre line; sides and top are the lens |

`LOD0` and `LOD1` carry every lens as a pod; `LOD2` every id on one flat
triangle a lens (the beacon as a four-sided prism); `LOD3` none.

Each group was lit in turn on the review sheet (13 frames: 3, 4, 5, 6,
7, 8, 9, 13 and 16, front and rear where a group has both): every lens
lights in its own colour and shows from its side of the machine.

## Glass

| Group | Area | Panes |
| --- | --- | --- |
| 32 `glass_windscreen` | 1.260 m² | the screen and its two lower corners beside the hood |
| 33 `glass_front_side` | 2.526 m² | a door pane, a door-zone pane and a quarter pane a side |
| 37 `glass_cab_rear` | 0.922 m² | the rear window |

Measured (validator): base colour sRGB 57, roughness 0.083, metallic 0;
each pane 0.80 at its foot to 1.10 at its head of the base. The lit cabin
in the emission is `glazing.night_rooms()` at 0.25, neutral. On `LOD2` the
upper cab's four walls are whole glass faces (no posts) and the door-zone
panes are dark unpainted faces without an id.

## Paint

Painted (B 255): the hood's sides, top and nose and the two rear
mudguards. Unpainted: cab posts and roof (dark plastic), belly, ballast,
tanks, wheels, lamps, glass. Panel field 0.745 linear on `LOD0` and `LOD1`;
painted mean 0.691 on `LOD0`, +0.1 % on `LOD1`, −0.6 % on `LOD2`, −2.3 %
on `LOD3`; mean chroma 0.1. No plates.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| `LOD0` | 3,148 | 4,500 |
| `LOD1` | 1,336 | 1,400 |
| `LOD2` | 332 | 350 |
| `LOD3` | 60 | 60 |

`LOD0`: the four twin wheels 2,080; lamps and beacon 320; mudguards 168;
cab and roof 228; the rest hood, chassis, steps, exhaust and mirrors.

## LOD review

Tier pairs rendered with `scripts/review_asset.py`, Cycles on the CPU,
8 samples, 1920x1080 at a 75° vertical FOV, noon light, an oblique view
(40° round, 30° up) and the side view, both tiers of a pair in the same
frame settings. Distances: the table's 30, 100 and 400 m (160, 48 and
12 px long), and the screen-size switches at 1.8, 4 and 8 times the
5.8 m length: 10.4, 23.2 and 46.4 m. The percentages are the second
tier's mean linear level against the first's over the same crop round
the machine.

| Pair | Distance | Level | What changes |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 10.4 m, 30 m | +0.1 to +1.0 % | the eight-sided tyres, seen at 10.4 m from the side; the lift rods, the mirror arms and the steps' back plates go |
| `LOD1`, `LOD2` | 23.2 m | −0.5 to +0.3 % | wheels as six-sided prisms without the twin groove; flat mudguards, whose painted arc over the rear tyres goes; no steps, tanks, mirrors or axle stubs. The mudguards show at this size |
| `LOD1`, `LOD2` | 100 m | −0.2 to +0.2 % | the same at 48 px long: not seen |
| `LOD2`, `LOD3` | 46.4 m | −0.9 to +0.3 % | each axle's wheels are one dark slab across the machine, the front one only 1.10 m high so the hood stays over it; hood, cab and tail are boxes; lamps and beacon go. Seen at this size (88 px long) |
| `LOD2`, `LOD3` | 400 m | 0.0 % | alike (12 px long) |

Levels and dominant colours hold at every switch. The shapes at 23.2 m
(flat mudguards) and 46.4 m (boxes) are the tiers' ceilings at a
screen-size switch, and stay as visible transition limits: `LOD2` has 18
triangles left, `LOD3` none.

## Interior geometry

No interior. The validator counts 230 of 3,148 triangles hidden on `LOD0`
(7.3 %): the facing faces of solids that stand 2 mm apart (hood on belly,
cab on its floor block, roof on cab, pods on their walls). They are kept:
each closes its own solid.

## Known simplifications

- No front mudguards, no front axle beam through the wheels, no drive
  shafts, cab interior, wipers, door handles or hand rails.
- Tyre lugs, rim slots, hub studs, hood slats, the grille mesh and the
  roof hatch are in the texture and its normal map.
- The lamp pods stand proud of the nose; sunk lamp pockets are not cut.
- No road-width lamps (marker lamps are not a tractor's ids).
- The twin pairs are one part each: both tyres of a pair turn as one.

## Texture set

One set, 1024: `_albedo_plain`, `_orm`, `_normal`, `_emission` (four PNGs),
and `glass_texels.png` beside this file. Supersampled 4x (`atlas.SS`).
Layout by `peat_machine.Sheet`: pictures shelf-packed with 2 px padding in
each and 4 px between, flat patches 28 px alone in 64 px blocks.

| Region | Density |
| --- | --- |
| wheels from outside | 128 texels/m |
| treads | 80 across; once round in 480 and 400 px |
| hood side 128, hood top 96, nose 160, roof 80, mudguard strip 80 | |
| glass panes | 96 px squares, each pane spread over one |
| far cab | 32 |

Mirrored left/right UVs throughout; no lettering. Relief in the height
channel: tyre lugs 22 mm (14 mm on the sidewall), rim flange 6 mm, hood
slats −12 mm, seams −2 mm, grille mesh. Peat dust is
`weathering.Weather`'s settled-dust field in (113, 88, 66), on unpainted
regions only.

Mip review: `scripts/review_atlas_mips.py` levels 3, 5 and 6, rendered
with `review_asset.py --texture-dir` (75°, 1920x1080, oblique and side)
against the same frames unfiltered: `LOD1` at 30 m on mip 3, `LOD2` at
100 m on mip 5, `LOD3` at 400 m on mip 6. Mean level within 0.3 % in
every frame; the white hood, the dark cab and the glass keep their
colours, with no leak across a region's edge. On mip 5, a level past
what 100 m asks for (about 4), the wheel discs blur into the tyres.
Shipping mips and filtering are the consumer's.

## Variant list

- `plain` (paint true): painted panels neutral grey. Previews multiply
  them by a muted grey-blue, linear (0.115, 0.185, 0.245).

## Export

`python3 tractor_atlas.py export`, then
`blender --background --python build.py`; `build.py -- facts` rewrites the
sidecar from a committed tree. One mesh and one material per tier, external
PNGs: base colour, metallic-roughness and occlusion (ORM), normal at scale
1, emission bound with factor zero. `COLOR_0` from `metrum_ids`, Draco and
meshopt off, Y up, Keep Original Textures with the embedded copies
stripped. Sidecar version 3: `cargo` null, two doors, `coupling.tow`.

## Review status

Done here: validator `vehicle_tractor` 0 FAIL; the review sheet looked at
in two rounds (after the first: thicker mudguards, deeper outer rims,
20-sided tyres, less dust on the tyres, the ballast's shape, the screen's
lower corners); every lamp group lit in turn and looked at, with the
night set and the lit cabin; white, dark grey and red paint; steer ±35°;
tier pairs either side of each switch at 10.4, 23.2, 30, 46.4, 100 and
400 m (LOD review); mip stress renders on levels 3, 5 and 6 (Texture
set). None of them found a fault in the geometry. The pair with the
wagon: `vehicle_checks.py --train` passes, nearest 20.0 mm through −45°
to +45°, 14.600 m coupled and straight; the coupled frames straight and
turned both ways looked at.

Pending in the consumer: its own mips and filtering, tier switches in
motion, the twin pairs' steering about their middle, the tow point with
a moving wagon.

## Tooling versions

Blender 5.3.1, run headless; the MCP extension was not used.
