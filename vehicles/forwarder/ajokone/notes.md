# ajokone

## Style brief

A generic Nordic eight-wheeled forwarder of 2008–2020, the 14 tonne class:
two bogies and a bend just behind the cab. On the front half a low engine
hood sloping to the nose and, behind it, an upright cab glazed alike fore
and aft. On the rear half the crane's pillar, a headboard grille, four
bunks with tall stanchions and a load of 5 m spruce and pine logs, their
ends ragged at the rear. It stands parked: the main boom lies back over the
load space, the outer boom is folded forward over it, and the closed
grapple hangs from its tip behind the cab, over the bend, the same with the
load and without it. No make's shape, badge, stripe or text. Light forest
soil on the tyres, the bogies and the frames' feet; a machine in use, not
neglected. It pairs with the harvester `vehicles/harvester/hakkuukone`:
the same tyres, bogies, bend, lamp housings, palette and preview paint,
another machine at a glance by its hood in front and its load space.

## Body class

`forwarder`: box 10.05 x 2.95 x 3.95 m, centred on the origin (`z` −5.025
to +5.025), mirrors 0.25 m a side allowed and none built, atlas 1024.
Sidecar version 5 with five joints; the logs are part 9, `load`.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 10.00 | 9.980 (the front lamps' faces +4.990, the longest log's end −4.990); 9.690 without the load (the tail's rail −4.700) |
| Width | 2.90 | 2.900 (the tyres' outer faces); no mirrors |
| Height | 3.90 | 3.910 (the link plates round the grapple's pin at the outer boom's tip) |
| Wheelbase, first to last axle | 7.04 | 7.040 (axles at +3.97, +2.53, −1.63, −3.07) |
| Bogie spacing | 1.44 | 1.440 |
| Track | 2.22 | 2.220 |
| Front overhang | — | 1.020 |
| Rear overhang | — | 1.920 to the logs' ends; 1.630 to the tail's rail |
| Ground clearance | 0.65 | 0.650 (the frames' undersides); the ladder's foot hangs to 0.620 |
| Bend | behind the cab | `z` +1.20, between the second and the third axle |

The load space: 2.60 m between the stanchions, 1.75 m from the bunks' tops
(1.50 m) to the stanchions' tops (3.25 m), a cross-section of 4.55 m², and
4.55 m from the headboard to the last bunk's rear edge. The logs are 5.0 m
long and lie from the headboard back, 0.53 m past the last bunk and 0.29 m
past the tail's rail, inside the class box.

Against the 1.8 m figure: the tyres' tops are at 1.36 m, the cab's floor at
1.46 m, its roof at 3.13 m; the hood's top falls from 2.06 m at the cab to
1.74 m at the nose; the headboard and the stanchions end at 3.25 m, the
load's top at 3.245 m. The closed grapple hangs 1.2 m from its pin, its
claws' lowest point 2.6 m over the ground.

### Doors

One, the left cab door: centre (0.840, 0, 2.340), 0.92 m wide between the
shut lines the atlas draws on the cab's left wall. It stands on the cab's
side, 0.61 m inside the plan box's side, over the front bogie, as the
off-road machines' cab doors do. The way up: a ladder of three treads
(0.70, 0.93 and 1.16 m) hangs from the left walkway's rear end behind the
front bogie, facing outward, 0.28 m wide; the walkway (top 1.43 m) runs
forward under the door; a grab handle stands on the cab's wall behind the
door, 1.86 to 2.62 m up.

## Construction

Closed solids, each apart from its neighbours by 2 mm or more, seven pieces
and eight wheels a tier on `LOD0` and `LOD1`:

- **Body (part 0), the front half:** the frame beam (0.84 m wide, underside
  0.65 m, its rear end chamfered to the bend), the front bogie's two
  housings, the bend's block, the cab's pedestal, a walkway a side over the
  second axle's tyres, the cab (four rings from the foot up, flared at the
  belt, 1.68 m wide there and 1.48 m long), the hood lofted through four
  stations with chamfered shoulders on its bed, the block under its nose
  with the bar before it, the exhaust stack and the intake's bowl on the
  hood, and every front and roof lamp; on `LOD0` the ladder and the grab
  handle (`metsakone.Kit.ladder()`, `grab()`).
- **Rear half (15):** the frame beam, the bend's two plates, the rear
  bogie's housings, the headboard (2.64 m wide, 1.38 to 3.25 m, a grille in
  the texture) on its saddle, four bunks across the frame (at `z` −0.45,
  −1.80, −3.15 and −4.38, tops 1.50 m) on saddles, a stanchion at each end
  of each (0.10 x 0.11 m, to 3.25 m), the tail bolster and the rear lamps
  on it between two rails that reach 40 mm past their faces.
- **Load (9):** 76 logs of 0.18 to 0.31 m, settled between the stanchions
  by `timber_unit.pack_section()` to a slightly rounded top, about a
  quarter of them pine. One closed solid runs along the logs' own outline,
  round every top and side log, so the top and the sides have the relief of
  round logs; the sawn ends' picture is on its end faces. Out of its rear
  face stand the ends of every outline log and of twelve inner ones, each
  as far as its log reaches within 0.06 m, as six- and eight-sided stubs
  with bark; the front face stands flush behind the headboard. Without the
  load the bunks, stanchions, frame and headboard are whole and nothing of
  it is left.
- **Crane pillar (16):** the slewing ring on the rear frame at `z` +0.70,
  between the bend and the headboard, the column to 3.16 m, two cheeks
  round the main boom's pin, the lugs of the lift ram's foot on its rear
  face and the lift ram itself, up to its lugs under the main boom.
- **Main boom (17):** a tapered box boom 3.00 m long from the pin at
  (0.70, 3.44) in the side view back over the load space, the fork plates
  up round the outer boom's pin at (−2.42, 3.76), the lugs of the lift
  ram's head, and on its upper face the outer boom's ram.
- **Outer boom (18):** telescopic, 3.62 m from its pin forward over the
  main boom to the grapple's pin at (1.20, 3.84), over the bend: the outer
  section 2.00 m, the inner section on from it, stepped in, and under it
  the lugs of its ram's rod end.
- **Grapple (19):** link plates and the rotator under the pin, the frame
  across the machine (0.54 m), and three claws closed under it, one from
  the left between two from the right, seen whole from the front.

The crane rests in one pose for both states. The main boom passes 19.7 mm
over the headboard's top and 67 mm over the highest log; the outer boom
lies over it, and the grapple hangs plumb in the gap between the cab's rear
wall and the pillar, about 0.4 m behind the cab and 0.15 m before the
column, over the bend's axis, so it turns in place when the machine bends. It
grips nothing: with the logs hidden nothing is left hanging over an empty
bunk.

The cab's glass faces are the band between the four corner posts; lamp
faces are the cells of each housing's front (`timber_unit.lens_box()`). The
front is toward Blender `-Y`; the origin is on the ground at the centre of
the plan box. The shared solids and painters are `scripts/metsakone.py`'s;
the numbers and pictures are `ajokone_atlas.py`'s.

### Joints

| Part | Parent | Point (x, y, z), exported | Axis | Limits, degrees | Carries |
| --- | --- | --- | --- | --- | --- |
| 15 rear half | body | (0, 0.98, 1.20) | +Y | −40 to +40 | wheels 5, 6, 7, 8 and the load 9 |
| 16 crane pillar | 15 | (0, 1.60, 0.70) | +Y | −100 to +100 | — |
| 17 main boom | 16 | (0, 3.44, 0.70) | +X | 0 to +75 | — |
| 18 outer boom | 17 | (0, 3.76, −2.42) | −X | 0 to +180 | — |
| 19 grapple | 18 | (0, 3.84, 1.20) | −X | −180 to +75 | — |

The bend is just behind the cab, between the second and the third axle,
1.33 m behind the second and 2.83 m before the third; the wheel centres
are in the sidecar's `wheels`. Angle 0 is the pose as exported, which is
the crane's folded end: the main boom lies level and lifts its end by a
positive angle; the outer boom opens from its fold over the top by a
positive angle and is in line with the main boom at 180°, the most the
sidecar's schema lets a joint state. The grapple's joint is the pin it
hangs from: it hangs plumb when its angle is the main boom's less the
outer boom's, and its limits are that difference's range.

The limits are each joint's own; the validator checks the exported pose
alone. Posed on `LOD0` with the load on and tested for triangles that cut
(the review sheet's crane frames; a grid of 5° to 15°, the grapple hanging
plumb):

- Main boom 0 to 75° with the outer boom 0 to 180°: clear of the machine,
  the load and the ground, but for one pocket. With the main boom at 35° or
  more, an outer boom opened 10° to 15° (to 20° at 50°, 25° at 60°, 35° at
  75°) hangs the grapple into the cab's rear wall. Open the outer boom 40°
  first, or leave it shut.
- The pillar slews its whole ±100° clear in every pose tried, folded as
  exported too: the folded grapple stays 0.5 m from the pillar's axis and
  comes round beside the headboard at ±100°.
- The grapple alone, the booms as exported: +10° to +20° and +75° clear,
  +30° to +60° swings it into the cab; −10° to −60° swings it back into
  the pillar and the main boom; −90° to −180° lifts it clear over them.
- Within these limits the grapple does not come down: at 180° of fold it
  hangs no lower than 2.46 m (main boom level, 6.7 m behind the pillar).
  It lays logs on a load, not on the ground or an empty bunk (Known
  simplifications).

## Wheels

Eight parts, equal: radius 0.680 m, width 0.680 m, centres at `x` ±1.110.
Parts 1 and 2 the first axle left and right, 3 and 4 the second, 5 to 8 the
rear bogie's, carried by part 15. None steers. `LOD0` 18 sides with a
dished rim, `LOD1` 8 sides; on `LOD2` six-sided prisms that are body. The
bogie housings stand 20 mm inside the tyres' inner faces; the walkways and
the bunks pass 20 mm over the tyres' tops, the ladder 50 mm behind the
second axle's tyre.

## Ids

`COLOR_0` as normalised `UNSIGNED_BYTE` `VEC4`, A 255, checked by the
validator on every tier.

| Tier | R parts | G lamps | G glass | B |
| --- | --- | --- | --- | --- |
| `LOD0` | 0, 1–8, 9, 15, 16, 17, 18, 19 | 3, 4, 5, 6, 7, 8, 9, 13, 16 | 32, 33, 37 | paint |
| `LOD1` | 0, 1–8, 9, 15, 16, 17, 18, 19 | the same | the same | paint |
| `LOD2` | 0, 9 | the same, one flat triangle a lens | 32, 33, 37, the whole band | paint |
| `LOD3` | 0, 9 | none | none | paint |

The rear lamps (3, 4, 5, 6) are faces of part 15 on `LOD0` and `LOD1`, as
the class allows; glass is on part 0 alone. The load is plain and
unpainted (G 0, B 0) on every tier.

## Lamps

Nineteen lenses, measured from `LOD0`:

- Front housings on the block under the hood's nose, a side, from the
  outside in: indicator (4 left, 5 right, amber), daytime (9), low beam
  (7), high beam (8), white.
- Rear housings on the tail bolster, a side, on part 15: indicator
  (amber), tail and brake (3, red), reverse (6, white), their faces 40 mm
  inside the rails over and under them.
- Work lamps (16, white): a pair at the front and a pair at the rear of the
  cab roof.
- Beacon (13, amber): one, on the roof right of the centre line.

No 15. `LOD1` keeps every lens on housings without their rims; `LOD2` keeps
one flat triangle a lens inside the same rectangles; `LOD3` has none.

## Glass

Three groups: windscreen 32 (1.844 m²), front side 33 (2.806 m², both
sides), cab rear 37 (1.816 m²). Measured: sRGB 56, roughness 0.09,
metallic 0; each pane a little darker at its foot. The lit cabin is
`glazing.night_rooms()` at 0.25. On `LOD2` the cab is one solid whose whole
band is glass, a face a side tagged 33; `LOD3`'s glass is the dark
far-glass patch.

## Paint

Painted (B 255): the cab's walls and posts and the hood. Unpainted dark
grey: frames, bogies, headboard, bunks, stanchions, crane and grapple; grey
rims; the logs their own colours. Panel field 0.723 linear on `LOD0` and
`LOD1`; painted mean 0.571, 0.579, 0.584 and 0.571 on the four tiers
(seals, louvres and trim lie on painted faces; the far tier's flat paint
patch is darkened to 0.78 to match). No plates. `preview_paint`
(0.16, 0.27, 0.10), the harvester's muted moss green.

## Per-tier triangle counts

| Tier | With the load | Without it | Ceiling |
| --- | ---: | ---: | ---: |
| `LOD0` | 4,508 | 3,300 | 6,500 |
| `LOD1` | 1,700 | 1,476 | 2,000 |
| `LOD2` | 496 | 476 | 500 |
| `LOD3` | 80 | 68 | 80 |

`LOD0`: load 1,208 (the outline solid and its log ends), wheels 1,120 (140
each), body 740, rear half 504, main boom 316 (the outer boom's ram, lugs
and pins), pillar 280, grapple 236, outer boom 104. `LOD1`: wheels 480,
body 420, rear half 336, load 224, grapple 88, pillar 80, main boom 52,
outer boom 20. Without the load it is held under 1,500, though the ceiling
is 2,000, so that the parked copies can use it as a building's `LOD2`: what
it would gain (lugs, saddles, the telescope's step) is under 2 px at their
40 m. `LOD2`: eight wheel prisms 160, the load 20, the rest 316, 19 lamp
triangles among them. `LOD3`: five prisms, a box and the load's box.

## LOD review

Contract bands: `LOD0` under 30 m, `LOD1` 30–100 m, `LOD2` 100–400 m,
`LOD3` beyond. By the screen-size rule (1.8, 4 and 8 times 9.98 m) a
consumer may switch near 18, 40 and 80 m instead.

Reviewed twice, perspective, 75° vertical FOV, 1920x1080:

- The review sheet's tier rows: all four tiers side by side at 30, 100 and
  400 m (238, 71 and 18 px long), with the load and without it.
- `review_asset.py`, Cycles, the adjacent pairs at 18, 40 and 80 m, face-on
  from the front, oblique from above and side-on at eye level, sun at noon.

Adjacent pairs:

- `LOD0`/`LOD1`, at 18 m and at 30 m: alike in every view. The ladder, the
  grab handle, the saddles under the headboard and the bunks, the bar
  before the nose, the intake's bowl, lugs, pins' heads, the outer boom's
  ram, the telescope's step, the lower tail rail and one of the two right
  claws go, and the hood stands on the frame; none is over 3 px at 18 m.
  The load keeps its outline with three points a top log for seven, and
  its rear end becomes one flat face with the sawn ends' picture: side-on
  the ragged ends go, a step of up to 0.06 m (2 px at 18 m).
- `LOD1`/`LOD2`, at 100 m: silhouette, colours, the crane's outline and the
  load hold, with and without the logs. At 40 m the change shows from the
  side: six-sided wheels without rims, the grapple a block, the lift ram
  and the fork gone, three-sided bunks and stanchions, one beam in place of
  the bend, the load a six-cornered solid without the logs' relief. From
  the front and obliquely the two are close. Identity holds (hood, cab,
  crane, headboard, stanchions, logs), but a consumer switching there shows
  the switch.
- `LOD2`/`LOD3`, at 400 m: alike. At 80 m and at 100 m `LOD3` reads as
  blocks (the wheels drawn on one slab, the cab dark, the crane a bar on a
  post, no bunks or stanchions, the logs a box over the slab): 80 triangles
  cannot hold a 10 m machine at 150 px. It is fit for the contract's band,
  not for a switch at 80 m.

So the tiers hold at the contract's distances; switched by screen size at
18, 40 and 80 m, the first switch is clean, the second visible from the
side and the third plain. The parked copies, which are switched so, take
one tier finer from 40 m on.

## Interior geometry

No interior. The validator's hidden-surface test finds 553 of 4,508
triangles on `LOD0` (12.3 %), 122 on `LOD1`, 11 on `LOD2`, 9 on `LOD3`. On
`LOD0` they are the log ends' inner caps and the solid's rear face behind
them, the load's foot on the bunks and its front face behind the
headboard, and the faces where closed solids stand 2 mm apart (the cab on
its pedestal, the hood on its bed, the saddles, the slewing ring on the
frame, the lugs' feet). They are kept: each closes its solid, the logs'
faces show when a neighbour is hidden with the load or passed by the bend.
The load has no covered core: it is one solid along its outline.

## Known simplifications

- Within the limits a joint may state (±180° from the exported pose) the
  crane cannot hang its grapple below 2.46 m. The outer boom lies folded
  over the top of the main boom, so it would have to open about 220° to
  reach the ground beside the machine and 270° to hang plumb. Posed so on
  `LOD0`, past the limits, at ±45° to ±100° of slew, the grapple comes to
  the ground at about 222° of fold with the main boom level and at about
  262° with it lifted 15°.
- Each ram is one rigid solid, drawn for the folded pose: barrel and rod
  do not slide. The lift ram is on the pillar, so the lifted boom leaves
  its head; the outer boom's ram is on the main boom, so the opened outer
  boom leaves its rod-end lugs. The telescope does not slide; the inner
  section is part of the outer boom. No parallel linkage.
- The grapple is one rigid part, closed: the claws do not open and the
  rotator does not turn.
- The load is one solid with stubs at its rear end; no log is a solid of
  its own, and the front ends are one flat face behind the headboard. The
  logs' sides and top are pictures of the same logs on the outline's faces.
- `LOD3` has no bunks or stanchions; its load is a box 0.18 m over the
  undercarriage's slab, and with the load hidden it ends at the rear
  tyres, 0.95 m short of the frame's end.
- The bogies do not rock; their housings are part of the half they hang on.
- No cab interior, no wipers, no mirrors; the ladder does not fold.
- Louvres, hatches, the door's shut lines, bolts, the headboard's grille
  and the hoses along the booms are painted and in the normal map.

## Texture set

One 1024 set for every tier: `ajokone_albedo_plain.png`, `_orm.png`,
`_normal.png`, `_emission.png`; `glass_texels.png` beside this file for the
validator. Supersampling 4. Pictures are shelf-packed with 6 px gutters and
padded by `atlas.pad()`; densities in texels/m: wheel face 168, cab walls
and grapple 140, hood side and bogie 112, hood front and booms 105, pillar,
the logs' sawn ends and bark 98, hood top 91, headboard 77, frames 70, the
logs' sides 56 and top 52, the far tier's undercarriage 28.

The load has four pictures of the one pack of logs: the sawn ends, the
logs seen from the driver's left and from the right, and from above, each
log drawn where it lies, the outermost on top; and four strips of bark for
the stubs. Wood and bark are `roundwood.py`'s, in the colours and sizes of
the roadside stacks (`tienvarsipino.py`).

Relief in the height channel: tread bars 25 mm, shoulder lugs 16 mm,
louvres −12 mm, shut lines and joints −2 mm, pins, bosses and hoses 6 to
12 mm, door handle and grab rail 12 to 20 mm, the gaps between logs −40 to
−50 mm. Glass stays flat.

Weathering through `scripts/weathering.py` (`metsakone.dirt()`): soil dust,
more toward the foot of the frames and bogies, a thin film on the paint;
glass, lenses and logs clean.

Mip review (`review_atlas_mips.py`, then `review_asset.py --texture-dir`
at 75°): `LOD0` at 18 m on mip 1, `LOD1` at 40 m on mip 2, `LOD2` at 80 m on
mip 3, `LOD3` at 160 m on mip 4, each from the front, oblique and side-on
beside the same frame unfiltered. No colour leak between pictures, no dark
seam and no brightness step in any; the painted panels, the glass, the
logs and the dark frames stay apart down to mip 4. The consumer's own
filtering is pending.

## Variant list

`plain` (paint true): neutral grey panels for the consumer's paint.

## Export

`python3 ajokone_atlas.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 5 sidecar with its five
`joints`, `cargo` (the space between the stanchions, `door` null), the left
cab door and `coupling` null. `build.py -- facts` rewrites the sidecar
alone from a committed tree. After any change run the two lines of both
parked copies too (`buildings/industrial/ajokone_pysakoity_tyhja`,
`ajokone_pysakoity_kuorma`).

## Review status

Done here:

- `validate_asset.py ... vehicle_forwarder`: 0 FAIL, 1 WARN (`source.dirty`,
  until the sidecar is rewritten from a committed tree), 6 MANUAL, 88 PASS.
  Its joint sweep: bent −40 to +40 in 5° steps, the rear half with its
  wheels, load and crane keeps 20.0 mm from the front half (the bend's
  plates over the block); the crane as exported keeps 19.7 mm from
  everything but the parts its joints join (the main boom over the
  headboard's top).
- Measured on the exported files through the same bend, each part to the
  front half: grapple 167.7 mm on `LOD0` and 198.3 mm on `LOD1` (the cab
  roof's rear edge at +40°), pillar 163 mm, load 542 mm, booms over
  0.8 m. Main boom to the logs 67.2 mm on `LOD0`, 67.8 mm on `LOD1`; the
  crane's faces over the load 117 mm on `LOD2` and 145 mm on `LOD3`.
- The review sheet, with the machine bent both ways, with and without the
  load on every tier, and the crane posed through its limits, each crane
  frame labelled with what the posed crane cuts (under `Joints`).
- Two critique rounds on close renders and the sheet. They made the load
  one solid along the logs' outline with stubs at the rear, moved the lift
  ram to the pillar (on the boom its foot swung through the headboard),
  kept the tail's upper rail on every tier down to `LOD2` so that the
  tiers end alike without the load, and found the diagonal on the rear
  frame's side to be the headboard's cast shadow.
- Tier pairs at 18, 40 and 80 m and the sheet's rows, under `LOD review`.
- Mip stress renders, under `Texture set`.

Pending:

- In the consumer: the bend and the crane driven (the pocket under
  `Joints` is the consumer's to keep clear), the load hidden, the paint
  through B, the lamps and the lit cabin, tier switching by its own rule
  and filtering.

## Tooling versions

Blender 5.3.1; the build runs headless (`blender --background`), no MCP
session. Python 3 with numpy, scipy and Pillow for the atlas.
