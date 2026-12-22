# van_small_glazed

## Style brief

A generic small glazed five-seat van, the leisure or family version of a
small European van of 2005-2020: a tall box on a car's footprint, with a
short steep nose, a tall painted roll over the windscreen, a level roof,
tall side glass in three panes all the way back, a sliding door on each
side behind the front doors, and an upright tail with one lifting tailgate
and a large window. A composite with no make: no badge or centre mark, a
plain mesh slot between plain trapezoid lamps, block tail lamps under the
belt. Unpainted black lower bumpers, sills and door rub strips, black roof
rails. Preview paint deep blue, sRGB 44, 66, 104.

## Body class

`car`: box 4.50 x 1.80 x 1.95 m, mirrors 0.12 m a side, 1024 atlas, tier
ceilings 3,000 / 900 / 220 / 40. A van by its form, a car by its size and
its seats, so the sidecar states no load box.

## Dimensions

| | Target (m) | Built (m) |
| --- | --- | --- |
| Length | 4.45 | 4.450 |
| Width without mirrors | 1.79 | 1.790 |
| Width with mirrors | at most 2.02 | 2.016 (0.113 a side) |
| Height | 1.83 | 1.827 over the rails, 1.770 roof |
| Wheelbase | 2.75 | 2.750 |
| Track | 1.54 | 1.540 |
| Front / rear overhang | 0.91 / 0.79 | 0.910 / 0.790 |
| Ground clearance | 0.20 | 0.205 |

The roof stands level with the 1.8 m figure's head; the belt is at the
figure's waist (1.03-1.06 m), the side glass 0.54-0.57 m tall above it.
`LOD2` and `LOD3` have no rails and are 1.768 and 1.770 m high.

### Doors

Five, from the shut lines the atlas draws (`DOOR_S`, `GATE_X` in
`van_small_atlas.py`): a front door a side, s 1.33-2.42 (opening 1.09 m);
a sliding door a side behind it, s 2.42-3.38 (0.96 m), row `rear`, its
track a channel along the rear quarter under the third pane; and the
lifting tailgate, 1.32 m wide between the tail lamps, row `cargo` on the
plan box's rear. Side doors are on the plan box's side (x 0.895).

## Construction

A kit car: `van_small_shape.py` is data for `scripts/car_kit.py`, which
lofts the shell through 18 stations on the kit's rows (sill to belt, then
the glasshouse rows over the roof) and closes it with two end grids. No
kit change was needed.

- The upright tail is three stations 0.25 m apart (the roof's rear edge,
  the roll's foot, the glass's head) ahead of the end grid: the glass rows
  climb the D-pillar and come down the tail's corner, and the pillar's
  rear face maps by its own facing on the rear island.
- The nose: bonnet leading edge at z 0.94, 0.11 m behind the bumper line,
  rising about 10 degrees to the cowl at s 1.05, z 1.10; the windscreen at
  31 degrees to the header at s 1.85, z 1.57; then a painted roll to the
  roof's 1.77 at s 2.45, level from there to the tailgate's hinge.
- Lamp and glass faces are cells of the grid: the lamps are whole cells of
  the end grids (the tail lamps' joint and the daytime strip's head are
  grid rows placed at a fixed share of the lamps' height, so `LOD2`'s one
  taller cell cuts at the same place), the side panes the cells between
  the belt and the glass's head from station to station, the windscreen
  and the tailgate glass the roof rows between their stations. The
  high-mounted stop lamp is an inset of the roll over the tailgate glass.
- Black trim is unpainted geometry, never texture on painted faces: the
  bumpers' lower halves and the sills are one strip under the grid row S1
  (z 0.48 at the nose, 0.47 at the tail, 0.30 along the side), the door
  rub strips closed bars standing about 10 mm proud, sunk into the door skin.
- Pieces: the body shell (arches cut by exact booleans, the cutters'
  faces the dark liners), two mirrors, four wheels, and as separate closed
  solids four rub strips, two roof rails and the rear wiper (`LOD0`; two
  longer rub strips and the rails on `LOD1`).
- Front toward `-Y`; the origin on the ground at the plan box's centre.

## Wheels

Four parts, 1 front left, 2 front right, 3 rear left, 4 rear right;
centres x 0.770, s 0.91 and 3.66 (exported z 1.315 and -1.435), radius
0.320, width 0.206, no twin. `LOD0` 16 sides, `LOD1` 8; on `LOD2` each
axle is one three-sided bar through the body (part 0). Arch radius 0.380
about a centre 0.015 above the axle, liners 0.46 m from the centre line.
Steer clearance at +-35 degrees: 42.5 mm on `LOD0`, 21.1 mm on `LOD1`
(nearest: front left at -35). The face is a six-spoke cover on a 15 inch
rim.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). `LOD0`/`LOD1`: parts 0-4, lamps
1-9, glass 32-35. `LOD2`: part 0, lamps 1 and 3-9 (no 2, see Lamps), glass
32, 33 and 35 with the side glass as one band a side tagged 33. `LOD3`:
part 0 and paint only.

## Lamps

19 lenses on `LOD0`:

| Group | Id | Lenses | Colour | Where |
| --- | --- | --- | --- | --- |
| `tail` | 1 | 2 | red | the tail lamps' outer column round each rear corner, 0.11 x 0.44 m |
| `brake` | 2 | 1 | red | high-mounted, centre, over the tailgate glass, 0.34 x 0.04 m |
| `tail_brake` | 3 | 2 | red | the tail lamps' upper block, 0.19 x 0.32 m |
| `indicator_left`/`_right` | 4, 5 | 6 | amber | the headlamps' outer corners, the tail lamps' lower outer cells, a repeater on each mirror |
| `reverse` | 6 | 2 | white | the tail lamps' lower inner cells |
| `low_beam` | 7 | 2 | white | the headlamps' outer block |
| `high_beam` | 8 | 2 | white | the headlamps' inner block |
| `daytime` | 9 | 2 | white | one straight strip along each headlamp's foot, 0.33 x 0.10 m |

The headlamps are trapezoids 0.28 m tall whose inner edge leans in toward
the head; the tail lamps upright blocks from z 0.63 to the belt beside the
tailgate. `LOD1` keeps every lens. `LOD2` keeps each id on flat faces
inside `LOD0`'s lens rectangles, except the high-mounted stop lamp, which
it drops (the validator's one lamp `WARN`). `LOD3` has none.

## Glass

Four groups, areas measured on `LOD0`: 32 windscreen 1.258 m2, 33 front
door glass 0.543 m2, 34 sliding door glass and third pane 1.567 m2, 35
tailgate glass 0.742 m2. The third pane behind the sliding doors is rear
side glass (34), as on any car; 38 is not used. Painted neutral dark, each
pane a little darker at its foot: sRGB 50, roughness 0.085, metallic 0
(validator). The cabin in the emission is `glazing.night_rooms()` at about
a quarter, neutral. The B- and C-pillars are black-outs between the panes,
unpainted. `LOD1` drops the glass's foot row, so each pane runs down to
the belt in its own plane. `LOD2` merges the side glass into one band a
side, tagged 33, and runs the tailgate glass from the roof's rear edge.

## Paint

Painted: bonnet, wings, doors, quarters, roof, the roll over the
windscreen, A- and D-pillars, tailgate, the bumpers' upper halves and the
mirror housings. Unpainted: the black lower bumpers and sills, rub strips,
rails, grille, cowl, pillars' black-outs, lamps, glass, plates, wheels and
liners. Panel field 0.761 linear on `LOD0` and `LOD1` (band 0.70-0.80);
painted mean 0.720, 0.719, 0.705 and 0.723 on the four tiers (-0.1 %,
-2.0 %, +0.5 % against `LOD0`). Two blank white plates: the front on the
painted bumper, the rear on the tailgate.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,760 | 3,000 |
| LOD1 | 886 | 900 |
| LOD2 | 212 | 220 |
| LOD3 | 40 | 40 |

`LOD0`: 18 stations on all rows, both end grids, the arches' cuts and
liners, four 16-sided wheels, mirrors, rub strips, rails and wiper.
`LOD1`: 13 stations (the bonnet's and the A-pillar's go) on seven rows,
end grids of five rows and four columns, 8-sided wheels, wedge mirrors,
one rub strip a side, three-sided rails. `LOD2`: six stations (nose, cowl,
header, the roof's start, the roof's rear edge, tail) on five rows, end
grids of four rows with each lamp unit one cell cut once, the grille slot
a band of the nose's middle cell, the wheels as two bars. `LOD3`: the side
profile of eleven points extruded across the width.

## LOD review

Switches as the contract's: `LOD1` from 30 m, `LOD2` from 100 m, `LOD3`
from 400 m, at 1080p and a 75 degree vertical field of view (114 px long
at 30 m, 34 at 100 m, 9 at 400 m). Reviewed on the review sheet's tier
rows and on frames of each adjacent pair at each switch from the front and
rear three-quarter and the side, same camera and light, in the preview's
blue.

- `LOD0` to `LOD1` at 30 m: outline and brightness hold. The bumper
  reflectors and the wiper go; the two rub strips a side become one.
- `LOD1` to `LOD2` at 100 m: mirrors, rails, rub strips and wheel solids
  go, the side glass becomes one band and the pillars with it, the stop
  lamp goes; the roll over the screen, the level roof and the upright tail
  stay; no brightness jump. Without rails the tier is 0.06 m lower.
- `LOD2` to `LOD3` at 400 m: 9 px long; the dark glass block stands over
  the rear two thirds to the tail, the short nose light ahead of it.

## Interior geometry

Validator: 126 of 2,760 triangles hidden on `LOD0` (4.6 %), 42 of 886 on
`LOD1`, 12 of 212 on `LOD2`, none on `LOD3`. They are kept on purpose: the
door skin behind the rub strips (the strips are separate solids sunk about 15 mm
into it, so no skin triangle is split along them), the roof under the
rails' feet, the arch liners behind the wheels, and on `LOD2` the axle
bars' run through the body. No buried partitions; every solid is closed
and wound outward.

## Known simplifications

No interior; glass opaque. Doors, bonnet, tailgate, fuel flap, handles,
the sliding doors' tracks, cowl, wipers on the cowl, the lower intake and
the bumper's step plate are drawn, not modelled. The tail lamps stop at
the belt. The mirrors are the kit's painted housings. No tailpipe, aerial
or tow eye. `LOD2` has no high-mounted stop lamp.

## Texture set

The grown trim and glass outlines are filled whole (`grow_exact`), so the
edges of the grille, the intakes and the lamps are straight.

One 1024 atlas at 128 texels/m: albedo `plain`, ORM, normal, emission and
`glass_texels.png`, all 1024, no alpha; five unique textures, four
shipped. The layout is the kit's (`van_small_shape.py`, `R_*`): both sides
unmirrored (s, z), top mirrored (s, |x|), front and rear mirrored
(|x|, z), the rear island tall enough for the tail up to the roof; glass
on its own islands; lenses on a 3 x 5 grid of 128 x 120 cells at 224
texels/m (the corner tail lamp is 0.44 m tall), left and right sharing
one; plate, wheel face, tread, rail (also the rub strips'), mirror,
reflector, sail and under-body patches, and `LOD3`'s uniform blocks. Every
tier's faces map by the same projections, so the tiers share the artwork.
Deviations: uniform patches carry no density; faces near 45 degrees
stretch up to 1.4x in their projection. Painted with `scripts/atlas.py` at
SS 4. Heights for the normal map: panel gaps -4 mm, the sliding doors'
tracks -3 mm, handle grips +8 mm over their scallops, the doors' lower
break -4 mm, the tailgate's handle recess -6 mm, the grille's frame and
mesh +3 and +2 mm over -6 mm, the step plate +2 mm, rim and hub relief as
the kit's; glass and lens faces flat. Weathering through
`scripts/weathering.py` at the moderate level, resolved neutral.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on `LOD1`, `LOD2` and `LOD3` (the albedo as shipped, so
white paint), front oblique and rear at 30 m, 75 degrees: no lamp red or
amber in the paint, the black trim and the glass stay inside their parts,
and `LOD3`'s faces keep paint, glass and under-body apart. Consumer
filtering is pending.

## Variant list

`plain` (paint true): the neutral grey panels the consumer paints. One
variant; no livery.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 van_small_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree.

## Review status

Done here: the validator (0 FAIL; WARN: `LOD2` has no stop lamp, see
Lamps); every tier's solids closed and wound outward with positive signed
volume (`LOD0` 14 solids, `LOD1` 11, `LOD2` 3, `LOD3` 1; welded export,
each directed edge met once by its reverse); every lens's oriented facing
and depth before the build, and the far tiers' lamp faces against `LOD0`'s
lens rectangles; two critique rounds on side, front and rear three-quarter
renders and close views of the nose, the waist, the C-pillar, the tailgate
and the tail (Revision log), with no stretched texture or uneven shading
found on the nose, the pillars, the tail or the plates; the review sheet
looked at (views, wheels turned 35 degrees either way, every lamp group,
the night set, the cabin, the ids, white, dark grey and red paint, the
tiers at 30, 100 and 400 m, the 1.8 m figure and the bay); frames of each
adjacent tier pair at each switch; frames beside `suv_compact` and
`panel_van_large` at 30 and 100 m, side and rear three-quarter (the three
read apart by height, glass and tail: this one by its tall glass band run
to an upright tail); the mip review. A generic composite: no badge, centre
mark or signature shape.

Pending in the consumer: tier switching and screen-size thresholds,
texture filtering and compression, paint multiplication through B, lamp
and cabin lighting from the ids, wheel spin and steer.

## Tooling versions

Blender 5.3.1, headless (`--background`); the MCP addon was not used for
this asset.

## Revision log

- 2026-12-22, third pass: grown trim and glass outlines filled whole
  (`grow_exact`): the grille's outline is straight, and the notch in the
  headlamp's outer upper corner is gone.
- 2026-12-22, second pass: `LOD1`'s pillar feet under the waist seal made
  black rubber, where a light foot showed as a pale speck under each
  pillar in a dark paint; the sliding doors' track channels made shallower
  (-7 to -3 mm), where their lower wall caught the light as a bright
  strip.
- 2026-12-22, first pass: the nose raised and stood more upright (the
  bonnet's leading edge from z 0.88 to 0.94 and 0.02 m further forward,
  the wings' tops with it), where it had read as a car's low wedge; the
  headlamps made taller (0.24 to 0.28 m) with the inner edge leaning in
  toward the head, where they had been plain rectangles, and the pointed
  tip on the wing removed; the grille slot made taller (0.09 to 0.115 m);
  the bumper's black raised from z 0.45 to 0.48 with the plate; the tail
  lamps widened by 0.04 m; `LOD1`'s end grids thinned by one row and
  `LOD2`'s lamp units cut from one cell, to meet the ceilings.
