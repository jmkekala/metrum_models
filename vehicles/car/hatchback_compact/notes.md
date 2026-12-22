# hatchback_compact

## Style brief

A generic European or Japanese compact (C-segment) five-door hatchback of
2005-2020: a short bonnet falling to a blunt nose, a fast windscreen, a
roof that peaks over the front seats and falls 0.09 m to a lip spoiler, a
tailgate glass leaning well forward over a short, upright tail, and a third
side pane that is short and blunt under a glass line that falls as the belt
rises. A composite with no recognisable make: no badge, script or centre
mark anywhere. Its own face: headlamp units 0.60-0.78 high swept back
along the wings to s 0.56 and a honeycomb mesh grille that fills the band
between them from post to post, so lamps and grille read as one dark band
under the bonnet's edge; an amber indicator strip along the foot of each
lamp and the daytime lamp in its clear swept tip; one low mesh intake, a
trapezium widest at its foot, and the plate on the bumper between the two. Its own tail:
two-part lamps with straight edges in two bands (clear and amber below, red
above) cut by the tailgate's shut line, a red wrap round the corner, the
plate on the tailgate under a slim handle garnish, the stop lamp in the
spoiler's edge. No roof rails. Black window surrounds, sill trim and bumper
lips; moderate Nordic road film, not neglected.

## Body class

`car`, box 4.50 x 1.80 x 1.95 m, mirrors 0.12 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 4.30 | 4.300 |
| Width without mirrors | 1.79 | 1.790 |
| Width with mirrors | 2.03 max | 2.010 (0.110 a side) |
| Height | 1.46 | 1.455 |
| Wheelbase | 2.62 | 2.620 |
| Track | 1.54 | 1.540 |
| Front / rear overhang | 0.88 / 0.80 | 0.880 / 0.800 |
| Wheel radius / tyre width | 0.32 / 0.205 | 0.320 / 0.205 |
| Ground clearance (lowest body point) | n/a | 0.185 (front lip); sills 0.215 |

Belt 0.915 at the A-pillar foot rising to 1.045 at the third pane, side
glass head 1.34-1.36 falling to 1.30 at the third pane's rear edge,
windscreen 26 degrees from horizontal (cowl 1.00 m at s 1.08 to the header
1.405 at s 1.92), roof 1.455 from s 2.43 to 2.85 and 1.365 at the spoiler's
edge (s 3.905), tailgate glass 37 degrees from upright (head 1.327 at
s 3.865, foot 1.015 at s 4.105). The bonnet's leading edge is 0.78 high,
0.13 behind the bumper's foremost line. Against the 1.8 m figure the roof
is at chest height and the belt at the hip.

### Doors

Four side doors and the tailgate, as painted shut lines: front doors s 1.30
to 2.42 (opening 1.12 m, centre z +0.290 in the exported frame), rear doors
s 2.42 to 3.335 (0.915 m, centre z -0.7275), their rear edge following the
arch; the tailgate 1.31 m wide at the bumper's top, on the centre line at
the plan box's rear, row `cargo`. Side door centres on the plan box's side
(x 0.895).

## Construction

Built by `scripts/car_kit.py` from the data in `hatchback_shape.py`: the
body is one closed solid lofted through 18 stations (the nose cap, a roll
station, four on the bonnet, the cowl, a windscreen station, the header,
the B- and C-pillars' edges, the third pane's rear edge, the spoiler's
upper and lower edges, the glass's head, the tail cap) on the kit's rows,
with a front and a rear end grid; wheel arches are cut by exact booleans
with dark liners behind. Separate closed solids that touch nothing: the two
mirrors on their arms, the rear wiper's blade, one tailpipe and the roof's
aerial fin (LOD0 only), and the four wheels. Front toward Blender -Y; the
pivot on the ground at the centre of the body's plan box.

Lamp and glass faces are cells of the grids, cut where the tables say:
each headlamp is the band under the bonnet's edge from its inner end out
(low beam, high beam, the daytime lamp in the swept tip, which runs out to
a point on the wing), with the indicator strip split off along the foot of
both beams (0.24 of the height); the grille is an inset of the band between
the lamps (0.10 to 0.88 of its height, out to a painted post 30 mm from
each lamp on LOD0; one wide cell on LOD1), the intake the row over the lip
out to a column that leans from x 0.58 at its foot to 0.50 at its head. At the rear the
lamp band (0.79-0.97) is three cells a side: on the tailgate the reverse
lamp under the fog lamp, on the quarter the indicator under the tail and
brake lamp (both split at 0.40 of the height), and the tail lamp round the
corner, tapering to a point on the flank. Every cut lies on a column or
runs from column to column, so LOD1's and LOD2's wider cells carry the
same lenses exactly. The stop lamp is an inset of the spoiler's upright
edge, 24 mm tall and 0.30 wide; the edge is straight from the centre line
to each tip, so LOD1's one cell holds it in the same plane. A red reflector
low in each corner of the bumper is a face of its own on LOD0. Side glass:
front door pane (33), rear door pane and the third pane (34) between
black-out pillars and a sail at the mirror; the windscreen (32) and the
tailgate glass (35) are top cells.

### Spoiler

The roof runs 0.04 past the glass's head and ends in the upright edge; the
face under it, down to the glass, is black. The edge's tips stand 22 mm
under its centre (the roof's own edge is 50 mm under its crown), so the
spoiler reads as a lip with a level trailing edge.

## Wheels

Four parts (1 front left, 2 front right, steering; 3 rear left, 4 rear
right), radius 0.320, width 0.205, each a closed solid with its origin at
the wheel centre and a tread corner at the very bottom. Centres in the
exported frame: front (+-0.770, 0.320, 1.270), rear (+-0.770, 0.320,
-1.350). LOD0: 16 sides, a revolved profile (tread, a rounded shoulder, the
sidewall, a rim lip, the dish and a coned spoke face to a hub cap), with
one five-spoke alloy picture for all four wheels and every tier. LOD1:
8-sided prisms with the same picture. LOD2: each axle one four-sided bar
through the body, a corner down on the ground (part 0). No twin wheels.
Arches of radius 0.370 centred 15 mm over the wheel centre. Arch clearance
with the front wheels turned 35 degrees (validator): 37.5 mm on LOD0,
12.0 mm on LOD1.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). LOD0/LOD1: parts 0-4, lamps 1-9
and 11, glass 32-35. LOD2: part 0, lamps 1, 3-9 and 11 (no 2, see Lamps),
glass 32, 33 and 35 with the side glass as one band a side tagged 33. LOD3:
part 0 and paint only.

## Lamps

21 lenses, measured from LOD0:

| Group | Id | Lenses | Lit | Where |
| --- | --- | --- | --- | --- |
| `low_beam` | 7 | 2 | white | headlamp, inner part, over the strip |
| `high_beam` | 8 | 2 | white | headlamp, outer part, over the strip |
| `daytime` | 9 | 2 | white | the headlamp's swept tip, round the corner to a point on the wing |
| `indicator_left`, `_right` | 4, 5 | 6 | amber | one strip along the foot of both beams; the quarter lamp's lower band; the mirror housing's front |
| `reverse` | 6 | 2 | white | tailgate lamp, lower band |
| `fog_rear` | 11 | 2 | red | tailgate lamp, upper band, both sides |
| `tail_brake` | 3 | 2 | red | quarter lamp, upper band |
| `tail` | 1 | 2 | red | round the corner, to a point on the flank |
| `brake` | 2 | 1 | red | the spoiler's edge, centre line |

Unlit pictures at 224 texels/m: a projector and a reflector bowl behind
clear lenses over a ribbed amber strip, a light guide in the clear swept
tip, a clear reverse lamp, ribbed amber and fog cells, a barred tail and brake lamp, a
light guide in the wrap, a row of dots in the stop lamp. The lit colours are
the groups' own. LOD0 and LOD1 carry every lamp face. LOD2 keeps ids 1,
3-9 and 11 on flat faces inside the same lens rectangles; it has no stop
lamp (id 2): the lens is the spoiler's 24 mm edge, and LOD2 has no spoiler
stations (the validator's one accepted WARN; a face inside that rectangle
would need the spoiler's two stations, about 20 triangles the tier does not
have). LOD3 has none.

## Glass

Groups 32 windscreen (1.24 m2), 33 front door (0.52), 34 rear door and
third pane (0.78), 35 tailgate (0.44). Separate faces on their own UV
islands; LOD2 merges the side glass into one band a side, tagged 33.
Measured over the glass texels: sRGB 54 mean, roughness 0.079,
metallic 0.

### Glazing treatment

Departure from `glazing.rooms()`, as the Vehicles contract states:
`car_atlas.vehicle_glass()` paints each pane neutral dark (52, 56, 60) with
a gentle falloff toward the pane's foot, a per-pane level and glazing's
grain. No privacy glass. The windscreen and the tailgate glass carry a
printed black band round their edge with rounded inner corners; it is still
glass (same ids, texels, gloss and emission), and the rear wiper's arm is
printed on the tailgate glass under its modelled blade. The emission's
cabin is `glazing.night_rooms()` at 0.25 on the glass texels.

## Paint

Painted panels (B = 1) are neutral grey 228 sRGB before wear: the panel
field (the area-weighted median of the painted texels, LOD0 and LOD1)
measures 0.761 linear. The area-weighted painted mean per tier, linear:
LOD0 0.712, LOD1 0.698 (-1.9 %), LOD2 0.667 (-6.2 %), LOD3 0.713 (+0.1 %). Panel gaps (doors, tailgate, fuel flap on the right rear quarter,
the bumpers' joints, the roof's hinge line) and the bonnet's shut lines are
13.5 mm dark gap lines with a 4 mm groove in the height channel. Drawn on
the paint: the handles (a raised grip over a scallop) under the shoulder
crease, the doors' lower break, the door frames above the window seal, the
waist seal, the roof's ditches, the tailgate's handle recess under a slim
garnish and the front lip's chamfer. The bumper covers' joints run level
from each arch round the corner and across the end at one height.
Unpainted: the black sill trim and bumper lips, the rear bumper's black
lower insert with rounded ends, the cowl, the grille and the intake (a
honeycomb mesh of round holes 36 mm apart over darkness, in a dark grey
frame all round), the B- and C-pillars' black-outs (gloss black, roughness
0.10, as dark as the glass beside them), the mirror sail, the spoiler's underside, the
reflectors, lamps, glass and plates. Plates are blank white 0.52 x 0.11,
unpainted, the front one on the bumper at 0.45-0.56, the rear one on the
tailgate at 0.67-0.78 in a shallow recess. The preview multiplies the paint
by linear (0.2159, 0.0194, 0.0176), dark red sRGB (128, 38, 36).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,856 | 3,000 |
| LOD1 | 898 | 900 |
| LOD2 | 210 | 220 |
| LOD3 | 40 | 40 |

LOD0: the body's 18 stations on all rows, both end grids, the arches'
18-sided cuts and liners, four 16-sided wheels, mirrors, wiper, tailpipe
and fin. LOD1 keeps 13 stations (the roll station and three bonnet stations
go, the windscreen station goes) on seven rows, end grids of four columns,
8-sided wheels, mirrors as wedges. LOD2 keeps six stations (nose, cowl,
header, the third pane's rear edge, the glass's head, tail) on four rows,
the wheels as two bars, no mirrors. LOD3 is the side profile of eleven
points extruded across the width: the roof's one point stands at s 2.40,
z 1.452, over the front seats, so the roof still falls to the tail, and the
tail stays short and upright.

## LOD review

Switches as the contract's: LOD1 from 30 m, LOD2 from 100 m, LOD3 from
400 m, for a 1080p screen at a 75 degree vertical field of view (the car is
about 100 px long at 30 m, 30 at 100 m, 8 at 400 m). Reviewed on the
review sheet's tier rows (the four tiers side by side at 30, 100 and
400 m) and on frames of each adjacent pair at each switch from the front
and rear three-quarter and the side, the same camera and light, in the
preview's dark red: 
- LOD0 to LOD1 at 30 m: outline and brightness hold in all three views.
  The bumper reflectors go and the grille loses its painted posts. From the rear three-quarter LOD1's third pane, one flat face,
  catches the studio sun as a glint that LOD0's pane does not at that angle:
  a specular highlight on flat glass, view dependent.
- LOD1 to LOD2 at 100 m: the mirrors and the wheel solids go, the side glass
  becomes one band, the roof flattens to 1.405 (0.05 m, 0.4 px); no
  brightness jump.
- LOD2 to LOD3 at 400 m: 8 px long. LOD3 reads a little more saturated,
  since its faces sample uniform blocks; its painted mean is LOD0's. Its
  profile keeps the falling roof (1.452 at s 2.40 to 1.365) and the short
  upright tail, seen on the sheet's 30 m tile.

## Interior geometry

Validator hidden-surface test: LOD0 16/2,872 (the fin's foot, the tailpipe's
top, the wiper's back), LOD1 2/886 (the mirrors' roots), LOD2 17/210 (the
middles of the two axle bars inside the body, kept: one bar per axle is
cheaper than two wheels), LOD3 0. No seats, no interior.

## Known simplifications

Textured, not modelled: panel gaps, bonnet shut lines, handles, window and
waist seals, the glass's printed bands, the grille's and the intake's
frames and mesh, the front wipers (on the cowl), the fuel flap, bumper
joints, the lip's chamfer, the tailgate's handle recess and garnish, the
roof's ditches. The third pane's blunt rear edge is a black seal drawn on
the glass's island edge. No washer jets, tow eye, brake discs or front fog
lamps. Glass is opaque. Wheels have no tread or hub geometry. LOD1 and
LOD2 have no bumper reflectors, LOD1's grille runs to the lamps without
the posts, and LOD2's grille is the painted band's texture. LOD2's roof is flat between the header and the third pane's rear
edge, 0.05 m under LOD0's crown (0.4 px at 100 m), and it shows the wheels'
upper parts as pictures on its side faces. LOD2 has no stop lamp (Lamps).

## Texture set

One 1024 atlas at 128 texels/m: albedo `plain`, ORM, normal, emission and
`glass_texels.png`, all 1024, no alpha; five unique textures, four shipped.
The layout is the kit's (`hatchback_shape.py`, `R_*`): both sides
unmirrored (s, z), top mirrored (s, |x|), front and rear mirrored (|x|, z),
each face choosing by its normal; glass on its own islands; lenses on rects
packed from LOD0's lens extents at 224 texels/m, left and right sharing
one; plate, wheel face (294 texels/m), tread, mirror, reflector, sail and
under-body patches, and LOD3's three uniform blocks. Paint islands stand a
free 64-texel block apart from every dark or coloured patch. Every tier's
faces are mapped by the same projections, so the tiers share the artwork.
Above the belt, a painted face that its island sees at under half its area
(the rear pillar's rounding, turning from the side to the tail) lies on the
plain paint patch by its own plane (`SQUEEZED`), so its highlight is not
broken up by squeezed texels. The grown trim and glass outlines are filled
whole (`grow_exact`), and the side glass's head seal is drawn from station
to station along the mesh's own edge, on the side and on the roof.
Deviations: uniform patches carry no density; 45 degree faces stretch up to
1.4x in their projection. Painted with `scripts/atlas.py` at SS 4. Heights
for the normal map: panel gaps -4 mm (the bonnet's -6 mm), handle grips
+8 mm over scallops -12 mm, the doors' lower break -4 mm, the tailgate's
recess -6 mm under a +5 mm garnish, the grille's and the intake's mesh
+1 mm over holes -2 mm, headlamp bowls -5 mm, rim lip and hub +3 mm, spoke openings -12 mm;
glass and lens faces flat. Weathering through `scripts/weathering.py` at
the moderate level (road film falling off above the sills, spray behind
each wheel, dust on the lower tailgate), resolved neutral so the paint
stays neutral.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on LOD1, LOD2 and LOD3 from the exported tiers (the
albedo as shipped, so white paint), front oblique and rear, 75 degrees: no
lamp red or amber bleeds into the paint, the black trims and the glass stay
inside their parts, the headlamps stay light, and LOD3's faces keep paint,
glass and under-body apart. Consumer filtering is pending.

## Variant list

`plain` (paint true): the neutral grey panels the consumer paints. One
variant; no livery.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 hatchback_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree.

## Review status

Done here: the validator (0 FAIL; WARN: LOD2 has no stop lamp, see
Lamps); every tier's solids closed and wound outward with positive signed
volume (LOD0 10 solids, LOD1 7, LOD2 3, LOD3 1; welded export, each directed
edge met once by its reverse); far-tier lamp faces against LOD0's lens
rectangles; three critique rounds on side, front and rear three-quarter
renders (Revision log); the review sheet looked at (views, wheels turned
35 degrees either way, every lamp group, the night set, the cabin, the ids,
white, dark grey and red paint, the tiers at 30, 100 and 400 m, the 1.8 m
figure and the bay); frames of each adjacent tier pair at each switch;
frames beside `estate_compact` at 30, 100 and 400 m (the two read as
different cars by nose, side glass, roof and tail); the mip review; panel
gaps read at 30 m on the sheet's tile; the fourth pass's close views of
the nose, the tail, the valance, the rear pillar and the glass's head
before and after, in red, white and dark grey, on LOD0 and LOD1 and at 30
and 100 m, with the lamp and night frames of the review sheet and mip 2
and mip 4 renders at 60 and 200 m (no amber or red bleeds into the paint).
A generic composite: no badge, centre mark or signature shape.

Pending in the consumer: tier switching and screen-size thresholds, texture
filtering and compression, paint multiplication through B, lamp and cabin
lighting from the ids, wheel spin and steer.

## Tooling versions

Blender 5.3.1, headless (`--background`); the MCP addon was not used for
this asset.

## Revision log

- 2026-12-22, fourth pass: a face of its own: a honeycomb mesh grille from
  lamp to lamp in place of the slim slatted one, the indicator a strip
  along the foot of each lamp and the daytime lamp in the swept tip (the
  two changed places), one trapezium intake in the same mesh in place of
  the slatted slot with stepped ends. The pillars' black-outs gloss black;
  the side glass's head seal drawn along the mesh's edge; the rear pillar's
  rounding on the plain paint patch; the rear bumper's insert with rounded
  ends, the stub of its lower break removed, and the bumper's joint run
  round the tail's corners at one height.
- 2026-12-22, third pass: a black lower insert in the rear bumper under the
  reflectors, its upper edge run on as the bumper's lower break.
- 2026-12-22, second pass: the tail lamps recut in two bands on the kit's
  columns (reverse under fog on the tailgate, indicator under tail and
  brake on the quarter), so the tailgate's shut line cuts them in two and
  the far tiers carry the same lenses; the spoiler's edge made straight to
  its tips; the bumper reflectors made faces of their own; the roofline
  smoothed (header raised 15 mm to 1.405, the crown level at 1.455 from
  s 2.43 to 2.85) so it no longer peaks like a tent; the tailpipe
  shortened.
- 2026-12-22, first pass: the headlamps drawn further in toward the centre
  and their feet lowered at the corners, so each unit is longer with a more
  level foot; the grille narrowed and slimmed to three slats, standing
  clear of the lamps, and left to the texture on the far tiers; the
  indicator moved from an amber end cell to a bulb behind the clear swept
  tip; the belt raised 20 mm over the front wing so the shoulder runs into
  the lamp's tip; a rear fog lamp added over the reverse lamp; the roll
  station dropped from LOD1, and LOD2's sill strip and axle bars thinned,
  to meet the ceilings.
