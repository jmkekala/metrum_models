# hatchback_small

## Style brief

A generic European small (B-segment) five-door hatchback of 2005-2020, a
class below the catalog's compact hatchback and read as one at a glance: a
short nose, a cabin that is tall for the car's length, the rear wheel at
the corner with the tail standing almost over it, and only two side panes
ahead of a thick body-colour C-pillar. A composite with no recognisable
make: no badge, script or centre mark anywhere.
Its own face: tall headlamp units (0.585-0.80 at their inner ends) whose
feet climb round the corner to a tip on the wing, between them a slim
upper grille in the painted nose (one slot of upright fins, 0.84 m wide
and 75 mm tall, 30 mm under the bonnet's edge), and one upright-ended
mouth in the bumper with a diagonal
mesh, the plate on its upper half and a straight daytime strip beside each
end. Its own tail: upright lamps high on the corners (0.74-1.00), stacked
clear, amber and red, with a red wrap round the corner; a plain tailgate
with a handle recess; the plate in the bumper; the stop lamp in the
spoiler's edge. Small seven-spoke wheels. No roof rails, no tailpipe in
view. Black sill trim and bumper lips; moderate Nordic road film, not
neglected.

## Body class

`car`, box 4.50 x 1.80 x 1.95 m, mirrors 0.12 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 4.00 | 4.000 |
| Width without mirrors | 1.74 | 1.740 |
| Width with mirrors | 1.98 max | 1.960 (0.110 a side) |
| Height | 1.48 | 1.478 |
| Wheelbase | 2.55 | 2.550 |
| Track | 1.48 | 1.480 |
| Front / rear overhang | 0.82 / 0.63 | 0.820 / 0.630 |
| Wheel radius / tyre width | 0.30 / 0.185 | 0.300 / 0.187 |
| Ground clearance (lowest body point) | n/a | 0.180 (front lip); sills 0.210 |

Belt 0.942 at the A-pillar foot rising to 1.064 at the rear pane's end,
side glass head 1.335-1.370, windscreen 30 degrees from horizontal (cowl
0.99 at s 1.00 to the header 1.397 at s 1.70), roof 1.478 at s 2.40 and
1.386 at the spoiler's edge (s 3.62, over the rear wheel's rear edge),
tailgate glass 40 degrees from upright (head 1.348 at s 3.58, foot 1.052 at
s 3.835), the tailgate under it leaning forward 15 degrees. The bonnet's
leading edge is 0.80 high, 0.12 behind the bumper's foremost line. Against
the 1.8 m figure the roof is at chest height and the belt at the hip.

### Doors

Four side doors and the tailgate, as painted shut lines: front doors s 1.24
to 2.28 (opening 1.04 m, centre z +0.240 in the exported frame), rear doors
s 2.28 to 3.36 (1.08 m, centre z -0.820), their rear edge following the
arch, nearly over the wheel's centre; the tailgate 1.28 m wide at the
bumper's top, on the centre line at the plan box's rear, row `cargo`. Side
door centres on the plan box's side (x 0.870).

## Construction

Built by `scripts/car_kit.py` from the data in `small_shape.py`: the body
is one closed solid lofted through 16 stations (the nose cap, a roll
station, three on the bonnet, the cowl, a windscreen station, the header, a
station over the front seats, the B-pillar's two edges, the rear pane's
end, the spoiler's upper and lower edges, the glass's head, the tail cap)
on the kit's rows, with a front and a rear end grid; wheel arches are cut
by exact booleans with dark liners behind. Separate closed solids that
touch nothing: the two mirrors on their arms, the rear wiper's blade and
the roof's aerial fin (LOD0 only), and the four wheels. Front toward
Blender -Y; the pivot on the ground at the centre of the body's plan box.

Lamp and glass faces are cells of the grids, cut where the tables say. Each
headlamp is the band under the bonnet's edge from its tall inner end out:
low beam, high beam, and the indicator in the tip that runs up the wing to
a point. The daytime strip is the slim row at 0.372-0.410 in the bumper,
the two cells beside the mouth's end. The upper grille is a share of the
band between the lamps (0.52 to 0.87 of its height: 0.697-0.772 on the
centre line, rising 25 mm to its ends with the bonnet's edge), from the
centre line to half way across the cell next to each lamp, which leaves a
painted post 0.05 wide; its ends lean with the lamps' inner ends. LOD1
keeps it as one cut cell a side; LOD2 has no faces for it and reads it,
dark, from the island under its painted nose. The mouth is the cells from the lip
to 0.54 between the fourth columns, with the plate cut into its upper
half. At the rear the corner cell from 0.74 to 1.00 is one stack (reverse
the lowest fifth, the indicator to 0.46, the tail and brake lamp above),
and the tail lamp is the next cell round the corner. Every cut lies on a
row or a column every tier keeps, or is a share of a cell, so LOD1's and
LOD2's wider cells carry the same lenses exactly. The stop lamp is an inset
of the spoiler's upright edge, 26 mm tall and 0.28 wide. A red reflector
low in each corner of the bumper is a face of its own on LOD0. Side glass:
front door pane (33) and rear door pane (34) either side of a black
B-pillar, a sail at the mirror; the rear pane ends in a straight edge
leaning forward with the tailgate, and the C-pillar behind it is painted
body. The windscreen (32) and the tailgate glass (35) are top cells.

### Cowl

The side glass's head starts at the cowl 0.966 high, above the belt there
(0.946): lower, the front pane's quad folds under itself at the mirror on
LOD1 and LOD2, where no station stands between the cowl and the header.

### Authored normals

Behind the rear pane's rear edge (s 3.26 at its head) the pillar turns into
the tail on a few long faces that fan from one vertex, and normals averaged
from those faces swing from vertex to vertex. On LOD0 and LOD1 the painted
skin there carries authored corner normals instead (`SMOOTH_NORMALS` in the
shape file, `car_kit.smooth_normals()`): over the belt from s 3.10 back,
under it from s 3.40, and from z 0.62 up, both sides, each smooth fan takes
the normal of a quadric fitted to the loft's points within about 0.3 m of
its vertex, blended into the ordinary normal over 0.12 m at the region's
edge and between x 0.60 and 0.40 across the tail. Sharp edges split fans as
elsewhere, so the glass, trim and spoiler edges keep their break, and the
shoulder crease keeps its lean. It moves 616 corners on LOD0 and 444 on
LOD1 (554 and 406 of them on painted faces, the rest on the tail lamps'
faces that share a smooth fan with the paint), by up to 38 degrees on LOD0
and 50 on LOD1, 10 on average; no vertex, face, UV or id changes, and LOD2
and LOD3 are untouched.

## Wheels

Four parts (1 front left, 2 front right, steering; 3 rear left, 4 rear
right), radius 0.300, width 0.187, each a closed solid with its origin at
the wheel centre and a tread corner at the very bottom. Centres in the
exported frame: front (+-0.740, 0.300, 1.180), rear (+-0.740, 0.300,
-1.370). LOD0: 16 sides, a revolved profile (tread, a rounded shoulder, the
sidewall, a rim lip, the dish and a coned spoke face to a hub cap), with
one seven-spoke picture for all four wheels and every tier: slim spokes, a
plain cap, no visible nuts. LOD1: 8-sided prisms with the same picture.
LOD2: each axle one four-sided bar through the body, a corner down on the
ground (part 0). No twin wheels. Arches of radius 0.358 centred 15 mm over
the wheel centre. Arch clearance with the front wheels turned 35 degrees
(validator): 27.2 mm on LOD0, 23.5 mm on LOD1.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). LOD0/LOD1: parts 0-4, lamps 1-9,
glass 32-35. LOD2: part 0, lamps 1 and 3-8 (no 2 and no 9, see Lamps),
glass 32, 33 and 35 with the side glass as one band a side tagged 33. LOD3:
part 0 and paint only.

## Lamps

19 lenses, measured from LOD0:

| Group | Id | Lenses | Lit | Where |
| --- | --- | --- | --- | --- |
| `low_beam` | 7 | 2 | white | headlamp, the tall inner part, 0.22 x 0.27 |
| `high_beam` | 8 | 2 | white | headlamp, the middle part, 0.13 x 0.23 |
| `daytime` | 9 | 2 | white | a straight strip 0.25 x 0.04 in the bumper beside the mouth |
| `indicator_left`, `_right` | 4, 5 | 6 | amber | the headlamp's tip on the wing (position `side`); the tail lamp's middle band; the mirror housing's front |
| `reverse` | 6 | 2 | white | tail lamp, lowest band |
| `tail_brake` | 3 | 2 | red | tail lamp, upper band, 0.15 x 0.14 |
| `tail` | 1 | 2 | red | round the corner on the flank, 0.14 x 0.25 (position `side`) |
| `brake` | 2 | 1 | red | the spoiler's edge, centre line |

Unlit pictures at 224 texels/m: a projector and a reflector bowl behind
clear lenses, a bulb behind the clear tip, a plain strip, a clear reverse
lamp, a ribbed amber band, a barred tail and brake lamp, a light guide in
the wrap, a row of dots in the stop lamp. The lit colours are the groups'
own. LOD0 and LOD1 carry every lamp face. LOD2 keeps ids 1 and 3-8 on flat
faces inside the same lens rectangles. It has no stop lamp (id 2): the lens
is the spoiler's 26 mm edge, and LOD2 has no spoiler stations. It has no
daytime strip (id 9): the lens is a 38 mm row of the bumper, and LOD2's
front grid keeps three rows; the two more it would need cost about 40
triangles the tier does not have, for 0.3 px at 100 m. Both are the
validator's one WARN. LOD3 has none.

## Glass

Groups 32 windscreen (1.04 m2), 33 front door (0.47), 34 rear door (0.67),
35 tailgate (0.42). Separate faces on their own UV islands; LOD2 merges the
side glass into one band a side, tagged 33. Measured over the glass texels:
sRGB 47, 50, 54 mean, roughness 0.079, metallic 0.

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
LOD0 0.724, LOD1 0.721 (-0.4 %), LOD2 0.679 (-6.3 %), LOD3 0.710 (-2.0 %).
Panel gaps (doors, tailgate, fuel flap on the right rear quarter, the
bumpers' joints, the roof's hinge line) and the bonnet's shut lines are
dark gap lines with a groove in the height channel. Drawn on the paint: the
handles (a raised grip over a scallop) under the shoulder crease, the
doors' lower break, the door frame's line down the C-pillar behind the
rear pane, the waist seal, the roof's ditches, the
tailgate's handle recess, the front lip's chamfer. Unpainted: the black
sill trim and bumper lips (body rows of their own on every tier), the cowl,
the mouth (a diagonal lattice of 10 mm bars on a 44 mm pitch over darkness
in a dark grey frame), the upper grille (upright fins 16 mm wide on a
39 mm pitch over darkness in a dark grey rim, one fin on the centre line
and no wider than the rest), the B-pillar's black-out (gloss black,
roughness 0.10, as the glass beside it), the mirror sail, the
spoiler's underside, the reflectors, lamps, glass and plates. Plates are
blank white 0.52 x 0.11, unpainted, both in the bumpers: the front one on
the mouth at 0.42-0.53, the rear one at 0.35-0.46. The preview multiplies
the paint by linear (0.0482, 0.1620, 0.1812), dull teal sRGB
(62, 112, 118).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,708 | 3,000 |
| LOD1 | 886 | 900 |
| LOD2 | 202 | 220 |
| LOD3 | 40 | 40 |

LOD0: the body's 16 stations on all rows, both end grids, the arches'
18-sided cuts and liners, four 16-sided wheels, mirrors, wiper and fin
(the upper grille's cells cost 36 triangles, and 20 on LOD1); fewer
than the compact hatchback, which has two more stations for its third
pane and a tailpipe. LOD1 keeps 11 stations (the roll station, two bonnet
stations, the windscreen station and the one over the front seats go) on
eight rows, the glass's foot among them (36 triangles, so its panes lie in
LOD0's planes), end grids of four columns, 8-sided wheels, mirrors as
wedges. LOD2 keeps six stations (nose, cowl, header, the rear pane's end,
the glass's head, tail) on four rows, the wheels as two bars, no mirrors.
LOD3 is the side profile of eleven points extruded across the width: the
roof's one point stands at s 2.30, z 1.478, over the front seats, the roof
stays high to s 3.60 and the tail ends close behind the wheel.

## LOD review

Switches as the contract's: LOD1 from 30 m, LOD2 from 100 m, LOD3 from
400 m, for a 1080p screen at a 75 degree vertical field of view (the car is
about 94 px long at 30 m, 28 at 100 m, 7 at 400 m). Reviewed on the review
sheet's tier rows (the four tiers side by side at 30, 100 and 400 m) and on
frames of each adjacent pair at each switch from the front and rear
three-quarter and the side, the same camera and light, in the preview's
teal. Measured on the car's crop of each pair, linear mean of the later
tier over the earlier: 30 m 1.003-1.006, 100 m 0.998-1.002, 400 m
0.988-0.991.

- LOD0 to LOD1 at 30 m: outline and brightness hold in all three views. The
  bumper reflectors go. No glint on the side panes: LOD1's lie in LOD0's
  planes.
- LOD1 to LOD2 at 100 m: the mirrors and the wheel solids go (the wheels
  turn from grey faces to dark pictures), the side glass becomes one band
  and the B-pillar goes, the front plate and the daytime strips go with the
  bumper's rows; no brightness jump.
- LOD2 to LOD3 at 400 m: 7 px long. LOD3 reads a little more saturated,
  since its faces sample uniform blocks. Its profile keeps the high roof
  and the tail over the wheel.

Beside `hatchback_compact` and `suv_compact` at 30 and 100 m, side and
front three-quarter, same camera: it reads as the smaller car by its length
against its height, the two panes and the upright tail; at 100 m the two
panes and the tail over the wheel still tell it from the compact's three
panes and longer tail.

## Interior geometry

Validator hidden-surface test: LOD0 24/2,672 (the mirrors' roots and the
fin's foot among them), LOD1 4/866 (the mirrors' roots), LOD2 18/202 (the
middles of the two axle bars inside the body, kept: one bar per axle is
cheaper than two wheels), LOD3 0. No seats, no interior.

## Known simplifications

Textured, not modelled: panel gaps, bonnet shut lines, handles, window and
waist seals, the glass's printed bands, the mouth's frame and mesh, the
upper grille's rim and fins, the
front wipers (on the cowl), the fuel flap, bumper joints, the lip's
chamfer, the tailgate's handle recess, the roof's ditches. No washer jets,
tow eye, brake discs, fog lamps or tailpipe. Glass is opaque. Wheels have
no tread or hub geometry. LOD1 and LOD2 have no bumper reflectors. On LOD1
and LOD2 the front door pane's quad runs from the cowl to the header with
no station between, so a sliver of it (38 cm2 on LOD1, 96 cm2 on LOD2) lies
along the belt facing up. LOD2's roof is flat between the header and the
rear pane's end, it shows the wheels' upper parts as pictures on its side
faces, and it has no stop lamp, daytime strips or front plate (Lamps). No
frame line is drawn over the side glass: the side island sees the roof's
edge there edge-on, and a line on it broke into steps. The side glass's
head seal and the rear pane's rear-edge seal are drawn on the glass's own
faces, 14 mm wide just inside the edge. The C-pillar and the quarter
behind the rear pane are a few long faces that fan from the pane's corners
and the spoiler's tip; their normals are authored (Construction), so the
pillar's highlight is one band, but the door's shoulder highlight stops at
the shut line, where the quarter's begins lower down.

## Texture set

Above the belt, a painted face that its island sees at under half its area
(the rear pillar's rounding) lies on the plain paint patch by its own plane
(`SQUEEZED`), so its highlight is not broken up by squeezed texels.

One 1024 atlas at 128 texels/m: albedo `plain`, ORM, normal, emission and
`glass_texels.png`, all 1024, no alpha; five unique textures, four shipped.
The layout is the kit's (`small_shape.py`, `R_*`): both sides unmirrored
(s, z), top mirrored (s, |x|), front and rear mirrored (|x|, z), each face
choosing by its normal; glass on its own islands; lenses on rects packed
from LOD0's lens extents at 224 texels/m, left and right sharing one;
plate, wheel face, tread, mirror, reflector, sail and under-body patches,
and LOD3's three uniform blocks. Every tier's faces are mapped by the same
projections, so the tiers share the artwork. Deviations: uniform patches
carry no density; 45 degree faces stretch up to 1.4x in their projection.
Painted by `scripts/car_atlas.py` from the car's own faces with the art in
`small_atlas.py`, through `scripts/atlas.py` at SS 4. Heights for the
normal map: panel gaps grooved, handle grips raised over scallops, the
doors' lower break, the tailgate's recess, the mouth's frame +4 mm round a
field -6 mm with its bars at -2 mm, headlamp bowls, rim lip and hub, spoke
openings; glass and lens faces flat. Weathering through
`scripts/weathering.py` at the moderate level, resolved neutral so the
paint stays neutral. Looked at close up (nose, A-pillar, C-pillar, tail,
both plates): no stretched texture; the plates are undistorted inside one
cell each.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on LOD1, LOD2 and LOD3 from the exported tiers (the
albedo as shipped, so white paint), front oblique and rear, 75 degrees, at
30 and 100 m: no lamp red or amber bleeds into the paint, the black trims
and the glass stay inside their parts, the headlamps stay light, and LOD3's
faces keep paint, glass and under-body apart. Consumer filtering is
pending.

## Variant list

`plain` (paint true): the neutral grey panels the consumer paints. One
variant; no livery.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 small_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree.

The `NORMAL` accessor of LOD0 and LOD1 carries the authored normals of the
rear quarter (Construction); `car_kit.Build` checks them on the joined
tier, and they were read back from the exported files.

## Review status

Done here: the validator (0 FAIL; WARN: LOD2 has no stop lamp and no
daytime strip, see Lamps); every tier's solids closed and wound outward
with positive signed volume (LOD0 9 solids, LOD1 7, LOD2 3, LOD3 1; welded
export, each directed edge met once by its reverse), and the glass faces'
vertex normals against their face normals (within 3 degrees on LOD0);
every lens's facing, depth and position before each build, and the far
tiers' lamp faces against LOD0's lens rectangles; two critique rounds on
side, front and rear three-quarter renders and close views (Revision log);
the review sheet looked at (views, wheels turned 35 degrees either way,
every lamp group, the night set, the cabin, the ids, white, dark grey and
red paint, the tiers at 30, 100 and 400 m, the 1.8 m figure and the bay);
frames of each adjacent tier pair at each switch, measured and looked at;
frames beside `hatchback_compact` and `suv_compact` at 30 and 100 m; the
mip review; `preview.png` and `variants.png` opened. A generic composite:
no badge, centre mark or signature shape.

The rear quarter's highlight after the authored normals: rear quarter,
side, above and rear views in red, white and dark grey paint and under a
second sun direction, LOD0 and LOD1, and both at 30 m, each against the
same view before; the exported `NORMAL` accessors against the tier meshes
and against the earlier export (normals differ only inside the region;
positions, UVs and ids are the same).

Pending in the consumer: tier switching and screen-size thresholds, texture
filtering and compression, paint multiplication through B, lamp and cabin
lighting from the ids, wheel spin and steer.

## Tooling versions

Blender 5.3.1, headless (`--background`); the MCP addon was not used for
this asset.

## Revision log

- 2026-12-22, rear quarter: authored corner normals on LOD0 and LOD1
  (`SMOOTH_NORMALS`), for a crumple on the C-pillar and at the shoulder
  over the tail lamp. No geometry, UV, id or texture change; triangle
  counts as before.
- 2026-12-22, third round: the side glass's head seal and the rear pane's
  rear-edge seal moved onto the glass's own faces, and the frame line over
  the glass removed: both lay on the roof's edge, which the side island
  sees edge-on, and broke into light steps. The rear pillar's rounding put
  on the plain paint patch (`SQUEEZED`).
- 2026-12-22, second round: an upper grille between the headlamps, where
  the nose had been plain paint: a slim slot of upright fins under the
  bonnet's edge, its own shape and pattern in the catalog, no centre
  mark; faces on LOD0 and LOD1 (+36 and +20 triangles), a dark area on
  LOD2. The mouth is unchanged. The B-pillar's black-out is gloss black
  (it had shone light grey from behind). The rear bumper's joint runs
  round the tail's corners at one height (it had stopped on the flank,
  35 mm high). Grown trim and glass outlines are filled whole
  (`grow_exact`). Bounds, wheels, doors, ids, lenses and glass areas
  unchanged.
- 2026-12-22, second critique round: the bumpers' profiles rounded under
  the lip and over the mouth (the front lip set back 0.110, the rows over
  the mouth leaning back sooner; the rear lip 0.068), the plate's row left
  flush so its cell stays flat; LOD1 given the glass's foot row, which
  ended a glint on its rear pane at the 30 m switch; the side glass's head
  raised above the belt at the cowl (0.935 to 0.966), which ended a folded
  pane and a bright streak beside the windscreen on LOD2.
- 2026-12-22, first critique round: the slit under the bonnet's edge
  removed, leaving a plain nose; the headlamps recut with the low beam in a
  taller inner end and their feet climbing to 0.76 at the corner, so they
  read tall, not wide; the tailgate stood more upright (23 to 15 degrees)
  and the spoiler moved back 0.05, so the tail stands over the wheel; the
  tail lamp's tapering wrap along the flank removed and the lamps' feet
  lowered to 0.74; the rear pane's end moved back 0.04 and its lean kept,
  slimming the C-pillar; a station added over the front seats and the
  roof's crown moved back to s 2.40, softening the kink at the header; the
  glass head's knots put on the stations, so the painted seal follows the
  mesh; the rear door's shut line, handle, fuel flap and fin moved with the
  pane.
