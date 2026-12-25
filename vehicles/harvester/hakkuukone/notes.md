# hakkuukone

## Style brief

A generic Nordic eight-wheeled forest harvester of 2008–2020, about 20
tonnes: two bogies, a bend in the middle, a tall glazed cab on the front
half with the crane's pillar before it, a low rounded engine hood with
louvred sides and two tanks on the rear half. It stands parked: the crane
folded, the main boom leaning back over the cab and the outer boom lying
forward over it, the harvester head hanging at rest before the nose, lying
across the machine with the stem's opening downward, clear of the ground. No make's shape, badge, stripe or text. Light forest soil on
the tyres, the bogies and the frames' feet; a machine in use, not neglected.

## Body class

`harvester`: box 7.55 x 2.95 x 3.95 m, centred on the origin (`z` −3.775 to
+3.775), mirrors 0.25 m a side allowed and none built, atlas 1024. Sidecar
version 5 with five joints.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 7.50 | 7.480 (the head's front feed roller +3.740, bumper −3.740) |
| Width | 2.90 | 2.900 (the tyres' outer faces); no mirrors |
| Height | 3.90 | 3.896 (the main boom's fork round the outer boom's pin) |
| Wheelbase, first to last axle | 5.44 | 5.440 (axles at +2.49, +1.05, −1.51, −2.95) |
| Bogie spacing | 1.44 | 1.440 |
| Track | 2.22 | 2.220 |
| Front overhang | — | 1.250 to the head; 0.490 to the frame's nose |
| Rear overhang | — | 0.790 |
| Ground clearance | 0.65 | 0.650 (the frames' undersides) |

Against the 1.8 m figure: the tyres' tops are at 1.36 m, the cab's floor at
1.44 m, its roof at 3.07 m, the hood's top at 2.42 m. The head is 1.32 m
long and 0.84 m across its rollers; its knives' points hang 1.39 m over the
ground, 33 mm over the tyres' tops.

### Doors

One, the left cab door: centre (0.740, 0, 0.830), 0.94 m wide between the
shut lines the atlas draws on the cab's left wall. It stands on the cab's
side, 0.71 m inside the plan box's side, over the front bogie, as the
off-road machines' cab doors do. The way up: a ladder of three treads
(0.72, 0.94 and 1.16 m) hangs from the left walkway's edge behind the front
bogie, facing outward, 0.27 m wide; the walkway (top 1.43 m) runs forward
under the door; a grab handle stands on the cab's wall behind the door,
1.75 to 2.55 m up.

## Construction

Closed solids, each apart from its neighbours by 2 mm or more, six pieces
and eight wheels a tier on `LOD0` and `LOD1`:

- **Body (part 0), the front half:** the frame beam (0.84 m wide, underside
  0.65 m), the front bogie's two housings between the wheels on their
  pivots, the bend's block, the cab's pedestal, a walkway a side over the
  second axle's tyres, the cab and every front and roof lamp; on `LOD0` the
  ladder and the grab handle (`metsakone.Kit.ladder()`, `grab()`).
- **Rear half (15):** the frame beam, the bend's two plates, the rear
  bogie's housings, a deck, two tanks, the hood lofted through five
  stations with chamfered shoulders, the exhaust stack and the intake's
  bowl, the bumper between the rear tyres and the rear lamps.
- **Crane pillar (16):** the slewing ring on the front frame at `z` +2.55,
  the column, two cheeks round the main boom's pin and the lugs of the lift
  ram's foot.
- **Main boom (17):** a tapered box boom 1.85 m long from the pin at
  (2.55, 2.42) in the side view, the fork plates up round the outer boom's
  pin, and both rams: the lift ram under it, from the pillar's lugs to lugs
  under the boom, and the outer boom's ram on its upper face, from lugs
  0.32 m along it to the outer boom's lugs 1.25 m along it.
- **Outer boom (18):** telescopic, 2.70 m from the pin at (0.72, 3.76)
  forward and down to the head's pin at (3.32, 3.03): the outer section
  1.80 m long (0.24 to 0.21 m deep, 0.22 m wide), the inner section on
  from it, stepped in (0.17 to 0.15 m deep, 0.16 m wide), and under the
  outer section the lugs of its ram's rod end.
- **Head (19):** link plates and the rotator under the boom's tip, then the
  tilt yoke (a bar and a leg down either long side, round the tilt pin) and
  in it the frame, lying across the machine, 1.08 m long, the stem's
  opening downward: the painted cover on its back, two feed rollers under
  it either side of the opening (toothed drums of 12 teeth, 0.40 m across
  and 0.32 m tall, standing on their ends), four curved delimbing knives,
  a pair at either end of the frame, hooking down round the stem's place
  to a point, the saw box at the butt end on the driver's left with a
  short saw bar under it, and the hoses in one loop from the boom's tip
  on the driver's right.

Every ram is one solid on the main boom; pins' heads and lugs mark both
ends of each on `LOD0`. The cab's glass faces are the band between the four
corner posts; lamp faces are the cells of each housing's front
(`timber_unit.lens_box()`). The front is toward Blender `-Y`; the origin is
on the ground at the centre of the plan box. The shared solids and painters
are `scripts/metsakone.py`'s; the numbers and pictures are
`hakkuukone_atlas.py`'s.

### Joints

| Part | Parent | Point (x, y, z), exported | Axis | Limits, degrees | Carries |
| --- | --- | --- | --- | --- | --- |
| 15 rear half | body | (0, 0.98, −0.23) | +Y | −40 to +40 | wheels 5, 6, 7, 8 |
| 16 crane pillar | body | (0, 1.42, 2.55) | +Y | −120 to +120 | — |
| 17 main boom | 16 | (0, 2.42, 2.55) | +X | 0 to +115 | — |
| 18 outer boom | 17 | (0, 3.76, 0.72) | −X | 0 to +140 | — |
| 19 head | 18 | (0, 3.03, 3.32) | −X | −140 to +115 | — |

The bend is midway between the first and the last axle. Angle 0 is the
pose as exported, which is the crane's folded end: the main boom stands
58° back of upright and swings up and forward by a positive angle, the
outer boom opens from a fold of 20° by a positive angle. The head's joint
is the pin it hangs from at the boom's tip: it hangs as exported when its
angle is the main boom's less the outer boom's, and its limits are that
difference's range.

The limits are each joint's own; the validator checks the exported pose
alone. Posed on `LOD0` and tested for triangles that cut (the review
sheet's crane frames; a 5° and 10° grid, the head hanging plumb):

- Main boom 0 to 80° with the outer boom anywhere in 0 to 140°: clear of
  the machine and the ground. Over 80° the outer boom must be open at least
  10° (20° at 115°), or the folded crane swings its head into the pillar and
  the frame's nose.
- The head reaches the ground with the main boom at 90° and more, about
  1.5 to 4 m before the pillar; stretched (115°, 140°) the booms point up
  and forward, the tip about 4.4 m before the pillar and 4 m up.
- The pillar slews its whole ±120° clear once the main boom is up 20° and
  the outer boom open 40°. Folded as exported it does not slew: the main
  boom passes 49 mm over the cab roof and meets the work lamps from ±10°,
  the head the cab from ±100°.
- The head alone, the booms as exported: 0 to +115° clear; a negative angle
  swings it back into the pillar.

## Wheels

Eight parts, equal: radius 0.680 m, width 0.680 m, centres at `x` ±1.110.
Parts 1 and 2 the first axle left and right, 3 and 4 the second, 5 to 8 the
rear bogie's, carried by part 15. None steers. `LOD0` 18 sides with a
dished rim, `LOD1` 8 sides; on `LOD2` six-sided prisms that are body. The
bogie housings stand 20 mm inside the tyres' inner faces; the walkways and
the hood pass 20 mm and 40 mm over the tyres' tops, the ladder 50 mm behind
the second axle's tyre.

## Ids

`COLOR_0` as normalised `UNSIGNED_BYTE` `VEC4`, A 255, checked by the
validator on every tier.

| Tier | R parts | G lamps | G glass | B |
| --- | --- | --- | --- | --- |
| `LOD0` | 0, 1–8, 15, 16, 17, 18, 19 | 3, 4, 5, 6, 7, 8, 9, 13, 16 | 32, 33, 37 | paint |
| `LOD1` | 0, 1–8, 15, 16, 17, 18, 19 | the same | the same | paint |
| `LOD2` | 0 | the same, one flat triangle a lens | 32, 33, 37, the whole band | paint |
| `LOD3` | 0 | none | none | paint |

The rear lamps (3, 4, 5, 6) are faces of part 15 on `LOD0` and `LOD1`, as
the class allows; glass is on part 0 alone.

## Lamps

Nineteen lenses, measured from `LOD0`:

- Front housings on the cab's foot, a side, from the outside in: indicator
  (4 left, 5 right, amber), daytime (9), low beam (7), high beam (8), white.
- Rear housings on the hood's tail, a side, on part 15: indicator (amber),
  tail and brake (3, red), reverse (6, white).
- Work lamps (16, white): a pair at the front and a pair at the rear of the
  cab roof.
- Beacon (13, amber): one, on the roof right of the centre line, clear of
  the booms.

No 15. `LOD1` keeps every lens on housings without their rims; `LOD2` keeps
one flat triangle a lens inside the same rectangles; `LOD3` has none.

## Glass

Three groups: windscreen 32 (1.775 m², leaning back 27° from upright),
front side 33 (2.691 m², both sides), cab rear 37 (1.589 m²). Measured:
sRGB 57, roughness 0.08, metallic 0; each pane a little darker at its foot.
The lit cabin is `glazing.night_rooms()` at 0.25. On `LOD2` the cab is one
solid whose whole band is glass, a face a side tagged 33; `LOD3`'s glass is
the dark far-glass patch.

## Paint

Painted (B 255): the cab's walls and posts, the hood, the head's cover. Unpainted dark grey: frames, bogies, tanks, crane and head; grey
rims. Panel field 0.723 linear on `LOD0` and `LOD1`; painted mean 0.616,
0.617, 0.618 and 0.606 on the four tiers (seals, louvres and trim lie on
painted faces; the far tier's flat paint patch is darkened by 0.83 to
match). No plates. `preview_paint` (0.16, 0.27, 0.10), a muted moss green.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| `LOD0` | 3,552 | 6,000 |
| `LOD1` | 1,492 | 1,800 |
| `LOD2` | 440 | 450 |
| `LOD3` | 68 | 70 |

`LOD0`: wheels 1,120 (140 each), head 708 (the two toothed rollers 216, the
four knives 160), body 584, rear half 440, main boom 372 (two rams, their
lugs and pins), pillar 224, outer boom 104. `LOD1`: wheels 480, body 364,
rear half 260, head 180, main boom 104, pillar 72, outer boom 32. It is held
under 1,500, though its ceiling is 1,800, so that the parked copy can use
it as a building's `LOD2`: what it would gain (lugs, the hose, rounder
rollers) is under 2 px at its 30 m. `LOD2`: eight wheel prisms 160, lamp
triangles 76, the rest 204. `LOD3`: five prisms and a box.

## LOD review

Contract bands: `LOD0` under 30 m, `LOD1` 30–100 m, `LOD2` 100–400 m,
`LOD3` beyond. By the screen-size rule (1.8, 4 and 8 times 7.48 m) a
consumer may switch near 13, 30 and 60 m instead.

Reviewed twice, perspective, 75° vertical FOV, 1920x1080:

- The review sheet's tier rows: all four tiers side by side at 30, 100 and
  400 m (186, 56 and 14 px long).
- `review_asset.py`, Cycles, every tier at 13, 30 and 60 m (and `LOD3` at
  120 m), face-on from the front, oblique from above and side-on at eye
  level, sun at noon and reversed.

Adjacent pairs:

- `LOD0`/`LOD1`, at 13 m and at 30 m: alike in every view. The ladder, the
  grab handle, the hose loop, the saw bar, lugs, pins' heads, the rollers'
  teeth and the intake's bowl go; none is over 3 px at 13 m but the hose
  loop, a dark line against the dark boom.
- `LOD1`/`LOD2`, at 100 m: silhouette, colours and the crane's outline hold.
  At 30 m the change shows from the side: six-sided wheels without rims,
  the rams and the fork gone, the head as blocks, one beam in place of the
  bend. Identity holds (two bogies, cab, crane, hood with its stack), but a
  consumer switching there shows the switch.
- `LOD2`/`LOD3`, at 400 m: alike. At 60 m and at 100 m `LOD3` reads as
  blocks (the wheels drawn on one slab, the cab dark, the crane a bent
  bar): 68 triangles cannot hold a 7.5 m machine at 150 px. It is fit for
  the contract's band, not for a switch at 60 m.

So the tiers hold at the contract's distances; switched by screen size at
13, 30 and 60 m, the first switch is clean, the second visible from the
side and the third plain.

## Interior geometry

No interior. The validator's hidden-surface test finds 325 of 3,552
triangles on `LOD0` (9.1 %), 109 on `LOD1`, 30 on `LOD2`, 8 on `LOD3`: the
faces where closed solids stand 2 mm apart (the cab on its pedestal, the
slewing ring on the frame, the deck, the hood's and the tanks' feet, the
head's frame under its cover and against the saw box, the lugs' feet). They
are kept: each closes its solid, and the bend exposes the frames' ends.

## Known simplifications

- The crane is short for the class (main boom 1.85 m, outer boom 2.70 m,
  the telescope drawn in), so that it folds inside the 7.55 m box with the
  head before the nose; its reach unfolded is about 4.4 m.
- Each ram is one rigid solid on the main boom, drawn for the folded pose:
  barrel and rod do not slide, so posed, the lift ram's foot leaves the
  pillar's lugs and the outer boom's ram its rod-end lugs under the outer
  boom. The telescope does not slide either; the inner section is part of
  the outer boom. No parallel linkage.
- The outer boom's ram lies nearly along the line to the outer boom's pin
  (a lever of about 0.07 m): it is placed to read between the folded
  booms, not to work.
- The head is one rigid part: the tilt yoke and the frame do not turn
  against each other, the rollers' arms and the knives do not open, the
  saw bar does not swing. No measuring wheel; the rollers' studs are their
  twelve teeth.
- The bogies do not rock; their housings are part of the half they hang on.
- No cab interior, no wipers, no mirrors; the ladder does not fold.
- Louvres, hatches, the door's shut lines, bolts, the valve block and the
  hoses along the booms are painted and in the normal map.

## Texture set

One 1024 set for every tier: `hakkuukone_albedo_plain.png`, `_orm.png`,
`_normal.png`, `_emission.png`; `glass_texels.png` beside this file for the
validator. Supersampling 4. Pictures are shelf-packed with 6 px gutters and
padded by `atlas.pad()`; densities in texels/m: wheel face 144, cab walls
and head 120, rollers 150, hood side, tank, pillar and booms 96, bogie 96,
hood rear 84, hood top and frames 78, the far tier's undercarriage 28.

Relief in the height channel: tread bars 25 mm, shoulder lugs 16 mm,
louvres −12 mm, shut lines and joints −2 mm, pins, bosses and hoses 6 to
12 mm, door handle and grab rail 12 to 20 mm. Glass stays flat.

Weathering through `scripts/weathering.py` (`metsakone.dirt()`): soil dust,
more toward the foot of the frames, bogies and tanks, a thin film on the
paint; glass and lenses clean.

Mip review (`review_atlas_mips.py`, then `review_asset.py --texture-dir`
at 75°): `LOD0` at 13 m on mip 1, `LOD1` at 30 m on mip 2, `LOD2` at 60 m on
mip 3, `LOD3` at 120 m on mip 4, each from the front, oblique and side-on
beside the same frame unfiltered. No colour leak between pictures, no dark
seam and no brightness step in any; the painted panels, the glass and the
dark frames stay apart down to mip 4. The consumer's own filtering is
pending.

## Variant list

`plain` (paint true): neutral grey panels for the consumer's paint.

## Export

`python3 hakkuukone_atlas.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 5 sidecar with its five
`joints`, `cargo` null, the left cab door and `coupling` null. `build.py --
facts` rewrites the sidecar alone from a committed tree. After any change
run the parked copy's two lines too
(`buildings/industrial/hakkuukone_pysakoity`).

## Review status

Done here:

- `validate_asset.py ... vehicle_harvester`: 0 FAIL, 1 WARN (`source.dirty`,
  until the sidecar is rewritten from a committed tree), 6 MANUAL, 84 PASS.
  Its joint sweep: bent −40 to +40 in 5° steps, the rear half with its
  wheels keeps 20.0 mm from the front half, the crane and the front wheels
  (the bend's plates over the block); the crane as exported keeps 43.4 mm
  from everything but the parts its joints join (the head's rear roller
  over the slewing ring; the main boom 49.3 mm over the cab roof's front
  edge).
- The review sheet, five rounds, with the machine bent both ways and the
  crane posed through its limits, each crane frame labelled with what the
  posed crane cuts (under `Joints`). The later rounds added the outer
  boom's ram and both rams' lugs, stepped the outer boom, laid the head
  across at rest with its rollers as toothed drums, added the ladder and
  the grab handle, and took the crane's limits to start at the exported
  pose.
- Tier pairs at 13, 30 and 60 m and the sheet's rows, under `LOD review`.
- Mip stress renders, under `Texture set`.

Pending:

- In the consumer: the bend and the crane driven (the limits' combinations
  under `Joints` are the consumer's to keep), the paint through B, the lamps
  and the lit cabin, tier switching by its own rule and filtering.

## Tooling versions

Blender 5.3.1; the build runs headless (`blender --background`), no MCP
session. Python 3 with numpy, scipy and Pillow for the atlas.
