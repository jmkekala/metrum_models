# vastapainotrukki

## Style brief

A four-wheeled electric counterbalance forklift of about 2.5 t (*vastapainotrukki*),
the everyday truck of a works yard, a builders' merchant or a shop's goods
yard, of 2005–2020. A generic composite: no badge, no maker's colour scheme or
body shape. Open cab under an overhead guard, the seat empty: no driver is
modelled. It is built to move later (rear wheels that steer, a lift in two
sliding parts); its first use is as the parked static copy
`buildings/industrial/vastapainotrukki_pysakoity`, so `LOD0` is made for a near
look.

## Body class

`forklift`: box 3.65 × 1.25 × 2.25 m, measured over the forks, no mirrors,
atlas 1024.

## Dimensions

| | Target | Built |
| --- | ---: | ---: |
| Length over the forks | 3.60 | 3.600 |
| Width (no mirrors) | 1.19 | 1.190 |
| Height (beacon) | 2.20 | 2.220 |
| Guard's top | — | 2.120 |
| Wheelbase | 1.70 | 1.700 |
| Track, front / rear | — | 0.965 / 0.960 |
| Front overhang, to the fork tips | — | 1.530 |
| Front axle to the fork face | — | 0.460 |
| Rear overhang | — | 0.370 |
| Ground clearance (the outer mast's foot) | — | 0.100 |
| Forks: length × width, centres | 1.07 | 1.07 × 0.125, ±0.27 |

Against the 1.8 m figure: the hood's top is at 1.00 m, the seat cushion at
1.10 m, the seat back's top at 1.53 m, the guard's underside at 2.06 m, so a
driver would sit with the head about 0.3 m under the slats. The mast's head is
at 2.06 m, level with the guard, as a truck that passes a 2.2 m door has it.

### Doors

None: the cab is open on both sides, and `doors` is empty. `cargo` is null.

## Construction

`build.py` builds every tier from the numbers in `trukki_atlas.py`, with the
solid kit of `scripts/timber_unit.py`: each part is its own closed solid, 2 mm
from its neighbours, and `timber_unit.check_solids()` refuses an open edge, a
vertex shared by two solids or a solid turned inward.

- **Front** toward -Y (the forks). **Pivot** on the ground at the centre of the
  plan box, 3.60 × 1.19 m, forks included.
- **Body (part 0):** the frame between the wheels with the battery floor; the
  hood over the battery, chamfered, with the seat on it; the cowl with the dash
  and the steering column; a round mudguard over each drive wheel; a step each
  side; the counterweight, a loft of eight rounded rings with a real arch a
  side for the steered wheels; the outer mast (two channels, two ties, the lift
  rams and the tilt rams' rods); the overhead guard, two side loops of leg,
  rail and leg with two cross members and five slats, open between them; a grab
  rail on the left front leg; the seat, the steering wheel (a ring on three
  spokes) and two levers; the lamp pods and the beacon.
- **Inner mast (part 13):** two channels inside the outer ones, a head tie and
  a foot tie, the chains as two strips with a sheave each at the head.
- **Fork carriage (part 14):** two bars across, two brackets that reach back
  between the inner channels, the load backrest and two forks.
- **Open cab:** the guard's legs are four real posts and the gaps in the guard
  and the mast are real; nothing is painted see-through.
- **Lamp faces** are the front faces of small boxes let into the pods, each
  lens its own solid; the beacon is a housing with a six-sided lens on it.
- **Exported pose:** forks down, their underside 15 mm over the ground, the
  mast upright, the wheels straight.

### Joints

| Part | Parent | Kind | Point (exported frame) | Travel |
| --- | --- | --- | --- | --- |
| 13 inner mast | 0 body | slide, +Y | (0, 2.010, 0.481) | 0 to 1.50 m |
| 14 fork carriage | 13 | slide, +Y | (0, 0.480, 0.659) | 0 to 1.50 m |

Fully raised, the fork blades' top is 3.05 m over the ground. The inner mast
rises in front of the guard: its channels stand 90 mm ahead of the guard's
foremost point in plan. `check_layout()` holds the plan clearances between the inner mast, the
carriage and everything fixed: the slides are straight up, so parts that are
apart in plan never meet.

## Wheels

| Part | Wheel | Centre x, height, z | Radius | Width | Steers | Sides `LOD0` / `LOD1` |
| --- | --- | --- | ---: | ---: | --- | --- |
| 1, 2 | front, drive | ±0.4825, 0.295, 0.270 | 0.295 | 0.225 | no | 20 / 10 |
| 3, 4 | rear | ±0.480, 0.230, −1.430 | 0.230 | 0.170 | 70° either way | 16 / 10 |

Single wheels, no twins. From `LOD2` the wheels are body, six-sided in front
and five-sided behind. The rear arches are cut for the turned wheel: no axle
stub stands in them. Measured by the validator on `LOD0` and `LOD1`: every
wheel straight and the rear wheels at ±70° keep 15.0 mm or more from the body,
the nearest being a front wheel straight ahead beside the frame.

## Ids

`COLOR_0` as normalised `UNSIGNED_BYTE` `VEC4`, A 255, checked by the validator
on every tier.

| Tier | R parts | G lamps | G glass | B |
| --- | --- | --- | --- | --- |
| `LOD0` | 0, 1–4, 13, 14 | 3, 4, 5, 6, 7, 13 | none | paint |
| `LOD1` | 0, 1–4, 13, 14 | the same | none | paint |
| `LOD2` | 0 | the same, one flat triangle a lens | none | paint |
| `LOD3` | 0 | none | none | paint |

## Lamps

Eleven lenses, in pods on the guard's legs and on its rear cross member.

| Group | Id | Lenses | Where | Size (m) |
| --- | ---: | --- | --- | --- |
| `tail_brake` | 3 | left, right, red | rear legs, 1.755 m up | 0.045 × 0.07 |
| `indicator_left` | 4 | front and rear, amber | left legs, outermost | 0.04 × 0.08, 0.045 × 0.07 |
| `indicator_right` | 5 | front and rear, amber | right legs, outermost | the same |
| `reverse` | 6 | left, right, white | rear legs, innermost | 0.04 × 0.07 |
| `low_beam` | 7 | left, right, white | front legs, 1.84 m up | 0.10 × 0.08 |
| `beacon` | 13 | one, amber | the rear cross member, centre line, top at 2.22 m | 0.083 across, 0.065 high |

No 8, 9 or 12. `LOD0` and `LOD1` carry every lens; `LOD2` has each as one flat
triangle inside its lens rectangle; `LOD3` has none.

## Glass

None: an open cab. `glass_texels.png` is written and empty, the sidecar's
`glass` list is empty, and the emission holds the lit lenses alone.

## Paint

Painted (B = 255): the hood, the cowl, the counterweight, the mudguards and the
steps' sides. Unpainted: the frame, the mast, the carriage and forks, the
guard, the seat, the wheels, the dash and the lamp pods. The panels are neutral
grey with panel seams, the battery hood's louvres and lid and light yard dust.
Measured by the validator: panel field 0.723 linear on `LOD0` and `LOD1`;
painted mean `LOD0` 0.675, `LOD1` 0.674, `LOD2` 0.673, `LOD3` 0.712 (+5.6 %).
No plate. `preview_paint` is a muted yellow, (0.55, 0.33, 0.05) linear.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,336 | 4,000 |
| `LOD1` | 1,192 | 1,200 |
| `LOD2` | 318 | 320 |
| `LOD3` | 60 | 60 |

`LOD0` stays well under its ceiling: the truck is made of plain bars and
plates, and nothing more was found that reads at 3 m and is not already a
solid. Where the triangles go on `LOD0`: the wheels 560, the counterweight 376,
the steering wheel and its column 232, the lamps 216, the fork carriage 180,
the outer mast 144, the inner mast 140, the guard 140, the mudguards 104.

## LOD review

The vehicle's tiers are for 30, 100 and 400 m (1080p, 75° vertical FOV: 87, 26
and 7 px long). The review sheet shows the four side by side at each, in EEVEE.

- `LOD1`: wheels of 10 sides, the counterweight on five rings, the steering
  wheel a disc, no levers, grab rail, lift rams or chains.
- `LOD2`: wheels as body; the counterweight a straight-sided block on its
  plan; the mast two uprights and a head tie; the carriage its two bars and
  wedge-shaped forks, without the backrest; the guard's legs tapered, its roof
  open with two wide slats for the five; the seat's back a wedge; no steering
  wheel, mudguards or steps.
- `LOD3`: five boxes: the foot with the wheels drawn on it, the hood and
  counterweight, the mast with the carriage, the forks as one slab, and the
  roof as a slab on no legs. At 400 m it is 7 px long and the roof reads as a
  dark line over the body.

The parked copy is seen much nearer and uses these tiers one step finer; its
notes carry the pairs at its own switches.

## Interior geometry

The validator's sampled test counts 6–10 % of each tier's triangles as hidden
(`LOD0` 174 of 2,336). They are the faces with which the closed solids stand
2 mm from one another: the frame under the hood and the cowl, the hood against
the counterweight, the ties between the mast's channels. They are kept because
every solid is closed on its own, which the sliding parts need: no height of
the lift opens a hole.

## Known simplifications

- No driver, pedals, seat belt, hoses, drive motors or steering axle; the
  rear arches are empty behind the wheels.
- The lift rams' rods are not drawn, and the chains are strips on the inner
  mast that do not shorten as the carriage rises.
- The mast does not tilt: no joint for it.
- Tyre tread, wheel nuts, the hood's louvres and lid, the counterweight's
  grille, tow pin and plugs, the dash's display and switches and the
  floor's tread plate are in the textures.
- The seat, the steering wheel and the dash are plain solids of the body, as
  the class allows for an open cab.

## Texture set

- **Files:** four 1024² PNGs (albedo `plain`, ORM, normal, emission), one set
  for every tier, and `glass_texels.png`, empty, beside these notes.
- **Layout:** shelf-packed pictures, each drawn in metres on the part it maps:
  `side` and `rear` and the forks at 256 texels/m, the dash and the wheel faces
  at 270, the mast, the carriage bars and the seat at 230, the hood's and
  counterweight's top and the floor at 202, the chains at 297, the far tiers'
  roof at 122 and their side at 86; two tread bands that wrap in U; sixteen
  flat 28 px patches for plain parts and lenses. Mirrored left and right; no
  lettering. `python3 trukki_atlas.py regions` checks the regions.
- **Padding:** 2 px round each picture, then `atlas.pad()`.
- **Supersampling:** `atlas.SS`, 4 × 4.
- **Relief** in the height channel: panel seams 2 mm, louvres and vents
  10 mm deep, the counterweight's grille 14 mm deep with 8 mm bars, the tow
  pin's pocket 30 mm, the stop button 12 mm, chain links 3 mm, tyre tread and
  the floor's tread plate.
- **Weathering:** `scripts/weathering.py` with grey yard dust: thin on the
  paint and thicker toward the ground, on the tyres and the floor; scuffs
  along the counterweight's widest line. The forks' steel and the lenses stay
  clean.
- **Mips:** reviewed on the parked copy, which shares these texels (its notes).

## Variant list

- `plain` (paint true): the neutral grey panels, for the consumer's paint.

## Export

`python3 trukki_atlas.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 6 sidecar with its two sliding
`joints`, `cargo` null, no doors and `coupling` null. `build.py -- facts`
rewrites the sidecar alone from a committed tree. After any change here, run
the parked copy's two build lines again.

## Review status

Done here:

- `validate_asset.py ... vehicle_forklift`: 0 FAIL. Steer: 15.0 mm or more,
  wheels straight and the rear wheels at ±70°. Lift, 56 poses of both slides
  on `LOD0` and `LOD1`: nearest 14.0 mm, the inner mast beside the outer
  channel.
- The inner mast against the fork carriage, which the validator does not
  measure: with its exact mesh distance, the carriage at every 0.125 m of its
  travel, nearest 15.0 mm on `LOD0` (a bracket under the chain sheave, carriage
  at the top) and 30 mm on `LOD1`; the carriage keeps 50 mm from the body at
  every height tried.
- The review sheet, three rounds: every view, the rear wheels at ±70° from
  above and from the front quarter, the lift at half and full height, each lamp
  group lit, the ids in false colour, three paints, the tiers at 30, 100 and
  400 m. Round 1 rounded the counterweight's shoulder, raised and shaped the
  seat's back, added the steps, the grab rail and the chain sheaves and
  thinned the steering wheel; round 2 added the scuffs and rebuilt `LOD2` (the
  carriage as two bars, tapered guard legs, the frame's foot under the
  counterweight, an open roof, the mast's head tie).
- Near views at 3 m and 15 m and the tier pairs at the parked copy's switch
  distances, on the copy.

Pending:

- In the consumer: the lift and the rear steering driven, the paint through B,
  the lamps, tier switching and filtering.
- The sidecar's `source.dirty` is true until it is rewritten from a committed
  tree.

## Tooling versions

Blender 5.3.1; the build runs headless (`blender --background`), no MCP
session. Python 3 with numpy, scipy and Pillow for the atlas.
