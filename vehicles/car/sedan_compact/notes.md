# sedan_compact

## Style brief

A generic European or Japanese compact (C-segment) four-door saloon of
2005-2020: three clear boxes. A bonnet falling to a rounded nose, a fast
windscreen, a roof that peaks over the front seats and falls to a rear
glass lying 22 degrees from horizontal, a real notch at the glass's foot
and a short, level boot deck over a tall, upright tail. The car is short
for its class, so the cabin is not stretched: the deck is 0.48 m long and
the rear door's glass ends on the door, on an edge that leans forward
to the roof, ahead of a broad painted C-pillar that runs unbroken from
the roof to the boot's shoulder. A composite with no recognisable make: no badge, script or
centre mark anywhere. Its own face: slim headlamp units 0.63-0.79 high
swept back along the wings, with the high beam inboard, the low beam
outboard, one straight daytime strip along the head of both and a clear
indicator in the swept tip, so the unit shows no amber unlit; between
them, clear of both, a grille let into the painted nose as an inverted
trapezium: a black opening in a slim bright frame, crossed by two level
bright bars; one wide lower intake over the lip, a black slot crossed by
two plain dark bars; the plate on the
bumper between the two. Its own tail: wide lamps 0.85-1.02 high with
straight edges, cut in two by the boot lid's shut line (clear reverse and
amber indicator cells on the lid, the red tail and brake lamp on the wing,
a red wrap tapering to a point on the flank), the plate on the lid between
them under a slim garnish, the stop lamp at the foot of the rear glass.
Seven-spoke wheels with a plain hub. Black window seals, pillar
black-outs, sill trim and bumper lips; moderate Nordic road film, not
neglected.

## Body class

`car`, box 4.50 x 1.80 x 1.95 m, mirrors 0.12 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 4.485 | 4.485 |
| Width without mirrors | 1.78 | 1.780 |
| Width with mirrors | 2.02 max | 2.000 (0.110 a side) |
| Height | 1.44 | 1.440 |
| Wheelbase | 2.68 | 2.680 |
| Track | 1.53 | 1.530 |
| Front / rear overhang | 0.845 / 0.96 | 0.845 / 0.960 |
| Wheel radius / tyre width | 0.32 / 0.205 | 0.320 / 0.206 |
| Ground clearance (lowest body point) | n/a | 0.180 (front lip); sills 0.210 |

Positions along the body are s, metres behind the front bumper's foremost
line. Belt 0.90 at the A-pillar foot rising to 1.019 at the rear door glass's
foot; side glass s 1.28 to 3.315 at its foot and to 3.07 at its head,
the head 1.32-1.336, falling to 1.315;
windscreen 24.5 degrees from horizontal (cowl 1.00 at s 1.10 to the header
1.388 at s 1.95); roof 1.440 at s 2.46, 1.362 at the rear glass's head
(s 3.27); rear glass 22 degrees from horizontal, 0.68 m long, its foot at
s 3.90, 1.103 high; boot deck 1.075 at its front edge to 1.068 at the lip
(s 4.39), 0.48 m long. The bonnet's leading edge is 0.785 high, 0.12
behind the bumper. Against the 1.8 m figure the roof is at chest height,
the deck and the belt at the hip.

### Doors

Four side doors and the boot lid, as painted shut lines: front doors
s 1.32 to 2.43 (opening 1.11 m, centre z +0.3675 in the exported frame),
rear doors s 2.43 to 3.37 (0.94 m, centre z -0.6575), their rear edge
following the arch; the boot lid 1.04 m wide between its cut lines at the
bumper's top, on the centre line at the plan box's rear, row `cargo`. Side
door centres on the plan box's side (x 0.89).

## Construction

Built by `scripts/car_kit.py` from the data in `sedan_shape.py`, with no
change to the kit: the body is one closed solid lofted through 17 stations
(the nose cap, a roll station, four on the bonnet, the cowl, a windscreen
station, the header, the B- and C-pillars' edges, the roof's end at the
rear glass's head, the glass's foot, the deck's front edge, the tail cap)
on the kit's rows, with a front and a rear end grid; wheel arches are cut
by exact booleans with dark liners behind. Separate closed solids that
touch nothing: the two mirrors on their arms, one tailpipe and the roof's
aerial fin (LOD0 only), and the four wheels. Front toward Blender -Y; the
pivot on the ground at the centre of the body's plan box.

Lamp and glass faces are cells of the grids, cut where the tables say:
each headlamp is the band under the bonnet's edge (high beam inboard, low
beam, the indicator in the swept tip, which runs out to a point on the
wing), with the daytime strip split off along the head of both beams at
0.74 of the height; the grille is an inset of the painted band between the
lamps, the intake two rows over the lip. At the rear the lamp band
(0.845-1.015) is three cells a side: on the lid the reverse lamp inboard of
the indicator (split at 0.48 of the cell's width), on the wing the tail and
brake lamp, and the tail lamp round the corner, tapering to a point on the
flank. Every cut lies on a column or splits a cell at a fixed share, so
LOD1's and LOD2's wider cells carry the same lenses exactly. A red
reflector low in each corner of the bumper is a face of its own on LOD0.
Side glass: front door pane (33) and rear door pane (34) either side of
the B-pillar's black-out, a sail at the mirror; the windscreen (32) and
the rear glass (35) are top cells. The side glass's
foot stands 40 mm over the belt in the pane's own plane, so LOD1's panes,
which run down to the belt, keep LOD0's normals.

### C-pillar

The rear door's pane ends on a ring (C1) that leans forward: s 3.315 at
its foot, 3.07 at its head. Behind it the pillar is painted from the roof
to the boot's shoulder. In side view its narrowest width, from the pane's
upper rear corner to the rear glass's upper corner (s 3.295), is 0.225 m;
at the belt it is 0.58 m, from the pane's foot to the rear glass's foot.
In rear view a painted strip 0.09 to 0.19 m wide lies between the rear
glass's edge (x 0.585 to 0.622) and the body side. The pillar's crest,
the crease between its outer face and the flank beside the rear glass,
runs straight in side view from the pane's upper rear corner to s 3.49,
z 1.20, and on to the deck; the ring between (C2) crosses it at s 3.26.
The pane's rear edge carries a black seal 26 mm wide that runs down to
the belt, where the rear door's shut line (s 3.37) starts: above the
belt the seal is the door's edge. The pillar's top between C2 and the
roof's end maps to the top island by its slope.

### Notch and boot deck

The rear glass ends at s 3.90; behind it the lid's front edge is an
upright riser 28 mm tall, and the deck runs level from its foot (1.075 on
the centre line) to the lip. The high-mounted stop lamp is an inset of
that riser, on the centre line at the foot of the rear glass, 0.30 wide
and 24 mm tall, facing rearward (facing 0.97 rear, 0.26 up; the sidecar
lists it `centre`, `rear`). The shoulder beside the rear glass (the
C-pillar's top face) is mapped on the top island, not the side: its side
projection is nearly a line. The notch and the deck are stations of every
tier, and two of LOD3's eleven profile points.

## Wheels

Four parts (1 front left, 2 front right, steering; 3 rear left, 4 rear
right), radius 0.320, width 0.205, each a closed solid with its origin at
the wheel centre and a tread corner at the very bottom. Centres in the
exported frame: front (+-0.765, 0.320, 1.3975), rear (+-0.765, 0.320,
-1.2825). LOD0: 16 sides, a revolved profile (tread, a rounded shoulder,
the sidewall, a rim lip, the dish and a coned spoke face to the hub), with
one seven-spoke alloy picture for all four wheels and every tier: spokes
that widen toward the rim, a plain hub under a small cap, no nuts. LOD1:
8-sided prisms with the same picture. LOD2: each axle one four-sided bar
through the body, a corner down on the ground (part 0). No twin wheels.
Arches of radius 0.378 centred 15 mm over the wheel centre. Arch clearance
with the front wheels turned 35 degrees (validator): 37.5 mm on LOD0,
19.2 mm on LOD1.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). LOD0/LOD1: parts 0-4, lamps 1-9,
glass 32-35. LOD2: part 0, lamps 1 and 3-9 (no 2, see Lamps), glass 32, 33
and 35 with the side glass as one band a side tagged 33. LOD3: part 0 and
paint only.

## Lamps

19 lenses, measured from LOD0:

| Group | Id | Lenses | Lit | Where |
| --- | --- | --- | --- | --- |
| `high_beam` | 8 | 2 | white | headlamp, inboard part, under the strip |
| `low_beam` | 7 | 2 | white | headlamp, outboard part, under the strip |
| `daytime` | 9 | 2 | white | one straight strip along the head of both beams |
| `indicator_left`, `_right` | 4, 5 | 6 | amber | the headlamp's swept tip; the lid lamp's outboard cell; the mirror housing's front |
| `reverse` | 6 | 2 | white | lid lamp, inboard cell |
| `tail_brake` | 3 | 2 | red | wing lamp |
| `tail` | 1 | 2 | red | round the corner, to a point on the flank |
| `brake` | 2 | 1 | red | the lid's front edge at the foot of the rear glass, centre line |

Unlit pictures at 224 texels/m: a reflector bowl and a projector behind
clear lenses under the strip, a clear fluted bowl in the swept tip (amber
only when lit), a clear
reverse lamp beside a plain amber cell, a light guide in the wing lamp, a
barred tail lamp in the wrap, a row of dots in the stop lamp. The lit
colours are the groups' own. The headlamp's tip (4, 5) and the tail
lamp's wrap (1) face mostly sideways and are listed `side`; the beams, the
strip and the lid and wing lamps face forward or rearward. LOD0 and LOD1
carry every lamp face. LOD2 keeps ids 1 and 3-9 on flat faces inside the
same lens rectangles; it has no stop lamp (id 2): the lens is the lid's
28 mm front edge, which LOD2 folds into the glass's foot (the validator's
one accepted WARN; the riser would cost LOD2 a station, about 20 triangles
the tier does not have). LOD3 has none.

## Glass

Groups 32 windscreen (1.23 m2), 33 front door (0.44), 34 rear door
(0.48), 35 rear glass (0.81). Separate faces on their own UV
islands; LOD2 merges the side glass into one band a side, tagged 33.
Measured over the glass texels: sRGB 54 mean, roughness 0.079,
metallic 0.

### Glazing treatment

Departure from `glazing.rooms()`, as the Vehicles contract states:
`car_atlas.vehicle_glass()` paints each pane neutral dark with a gentle
falloff toward the pane's foot, a per-pane level and glazing's grain. No
privacy glass. The windscreen and the rear glass carry a printed black
band round their edge with rounded inner corners; it is still glass (same
ids, texels, gloss and emission). The emission's cabin is
`glazing.night_rooms()` at 0.25 on the glass texels.

## Paint

Painted panels (B = 1) are neutral grey 228 sRGB before wear: the panel
field (the area-weighted median of the painted texels, LOD0 and LOD1)
measures 0.761 linear. The area-weighted painted mean per tier, linear:
LOD0 0.712, LOD1 0.699 (-1.8 %), LOD2 0.675 (-5.2 %), LOD3 0.713 (+0.0 %).
Panel gaps (doors, boot lid, fuel flap on the right rear quarter, the
bumpers' joints) and the bonnet's shut lines are 13.5 mm dark gap lines
with a groove in the height channel. Drawn on the paint: the handles (a
raised grip over a scallop) under the shoulder crease, the doors' lower
break, the waist seal and the seal along the glass's head, the roof's
ditches, the lid's handle recess under a slim garnish, the front lip's
chamfer and the rear bumper's black lower insert with rounded ends. Unpainted: the black sill trim
and bumper lips, the cowl, the grille (two bright bars across a black opening
in a bright frame) and the intake (two dark bars across a black slot), the B-pillar's black-out (gloss black, roughness 0.10, as the glass
beside it), the mirror
sail, the reflectors, lamps, glass and plates. Plates are blank white
0.52 x 0.11, unpainted, the front one on the bumper at 0.43-0.54, the rear
one on the lid at 0.86-0.97 in a shallow recess. The preview multiplies
the paint by linear (0.3916, 0.4073, 0.4233), silver sRGB (168, 171, 174).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,778 | 3,000 |
| LOD1 | 864 | 900 |
| LOD2 | 218 | 220 |
| LOD3 | 40 | 40 |

LOD0: the body's 17 stations on all rows, both end grids, the arches'
cuts and liners, four 16-sided wheels, mirrors, tailpipe and fin. LOD1
keeps 12 stations (the roll station, three bonnet stations and the
windscreen station go) on seven rows (the glass's foot row goes, so each
pane runs to the belt), end grids of four columns in front and five at the
rear, 8-sided wheels, mirrors as wedges. LOD2 keeps six stations (nose, cowl, header, the rear
door glass's rear edge, the deck's front edge, tail) on four rows, the wheels as two bars,
no mirrors. LOD3 is the side profile of eleven points extruded across the
width: bonnet, windscreen, one roof point at s 2.10, the rear glass down
to the notch at s 3.90, z 1.075, and the level deck to s 4.39, so the
three boxes stay.

## LOD review

Switches as the contract's: LOD1 from 30 m, LOD2 from 100 m, LOD3 from
400 m, for a 1080p screen at a 75 degree vertical field of view (the car
is about 114 px long at 30 m, 34 at 100 m, 9 at 400 m). Reviewed on the
review sheet's tier rows (the four tiers side by side at 30, 100 and
400 m) and on frames of each adjacent pair at each switch from the front
and rear three-quarter and the side, the same camera and light, in the
preview's silver:
- LOD0 to LOD1 at 30 m: outline and brightness hold in all three views.
  The bumper reflectors, the tailpipe and the fin go. LOD1's side panes
  show no glint from the rear three-quarter: each is LOD0's pane run down
  to the belt in the same plane.
- LOD1 to LOD2 at 100 m: the mirrors and the wheel solids go, the side
  glass becomes one band, the stop lamp goes; no brightness jump. From the
  side LOD2's headlamp, one flat lens face, can catch the studio sun as a
  single bright pixel that LOD1's curved lens spreads: a specular
  highlight, view dependent.
- LOD2 to LOD3 at 400 m: 9 px long. LOD3 reads a little more even, since
  its faces sample uniform blocks; its painted mean is LOD0's. Its profile
  keeps the notch and the deck: at 400 m from the side the dark glass
  block stands over the middle with light paint ahead and behind, where
  the estate's and the hatchback's run to the tail.

## Interior geometry

Validator hidden-surface test: LOD0 28/2,778 (the fin's foot, the
tailpipe's top), LOD1 4/864 (the mirrors' roots), LOD2 19/218 (the middles
of the two axle bars inside the body, kept: one bar per axle is cheaper
than two wheels), LOD3 0. No seats, no interior.

## Known simplifications

Textured, not modelled: panel gaps, bonnet and boot lid shut lines,
handles, window and waist seals, the glass's printed bands, the grille's
frame and bars, the intake's frame and bars, the front wipers (on the cowl), the
fuel flap, bumper joints, the lip's chamfer, the lid's handle recess and
garnish, the roof's ditches. No washer jets, tow eye, brake discs, fog
lamps or plate lamp. Glass is opaque. Wheels have no tread or hub
geometry. LOD1's B-pillar black-out reaches the belt; the 38 mm under the waist
seal are black rubber there, which LOD0 shows as the pillar's foot under
the seal. The seals' edges are texels (128 per metre) and show their
steps within about 2 m. LOD2's side band ends on the rear door glass's
leaning edge as LOD0's does, on the ring it takes there in place of the
roof's end: so its rear glass starts 0.19 m ahead of LOD0's on the
centre line, and its roofline is up to 37 mm low at the roof's end. LOD1 and LOD2 have no bumper
reflectors. LOD2's roof is flat between the header and the rear glass's
head, and it shows the wheels' upper parts as pictures on its side faces.
LOD2 has no stop lamp (Lamps). LOD3 spans the full width from sill to
roof, so its volume is larger than the body's.

## Texture set

One 1024 atlas at 128 texels/m: albedo `plain`, ORM, normal, emission and
`glass_texels.png`, all 1024, no alpha; five unique textures, four
shipped. The layout is the kit's (`sedan_shape.py`, `R_*`): both sides
unmirrored (s, z), top mirrored (s, |x|), front and rear mirrored
(|x|, z), each face choosing by its normal; glass on its own islands;
lenses on rects packed from LOD0's lens extents at 224 texels/m, left and
right sharing one; plate, wheel face (294 texels/m), tread, mirror,
reflector, sail and under-body patches, and LOD3's three uniform blocks.
Paint islands stand a free 64-texel block apart from every dark or
coloured patch. Every tier's faces are mapped by the same projections, so
the tiers share the artwork. Deviations: uniform patches carry no density;
45 degree faces stretch up to 1.4x in their projection. Painted with
`scripts/atlas.py` at SS 4. Heights for the normal map: panel gaps -4 mm
(the bonnet's -6 mm), handle grips +8 mm over scallops -12 mm, the doors'
lower break -4 mm, the lid's recess -6 mm under a +5 mm garnish, the
grille's frame and bars +3 mm over -8 mm, the intake's frame +4 mm and
bars +2 mm over -6 mm, headlamp bowls -5 mm,
rim lip and hub +3 mm, spoke openings -12 mm; glass and lens faces flat.
Weathering through `scripts/weathering.py` at the moderate level (road
film falling off above the sills, spray behind each wheel, dust on the
lower tail), resolved neutral so the paint stays neutral.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on LOD1, LOD2 and LOD3 from the exported tiers (the
albedo as shipped, so white paint), front oblique and rear, 75 degrees: no
lamp red or amber bleeds into the paint, the black trims and the glass
stay inside their parts, the deck stays light behind the rear glass, and
LOD3's faces keep paint, glass and under-body apart. Consumer filtering is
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

    python3 sedan_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree.

## Review status

Done here: the validator (0 FAIL; WARN: LOD2 has no stop lamp, see
Lamps); every tier's solids closed and wound outward with positive signed
volume (LOD0 9 solids, LOD1 7, LOD2 3, LOD3 1; welded export, each
directed edge met once by its reverse); every lens's oriented facing and
depth before the build, and the far tiers' lamp faces against LOD0's lens
rectangles; three critique rounds on side, front and rear three-quarter
renders and on close views of the nose, the waist, the C-pillar, the deck
and the tail (Revision log); the nose's close views before and after the
third round, in red, white and dark grey, on LOD0 and LOD1 and at 30 and
100 m, with the review sheet's lamp and night frames and mip 2 and mip 4
renders at 60 and 200 m; the review sheet looked at (views, wheels
turned 35 degrees either way, every lamp group, the night set, the cabin,
the ids, white, dark grey and red paint, the tiers at 30, 100 and 400 m,
the 1.8 m figure and the bay); frames of each adjacent tier pair at each
switch; frames beside `hatchback_compact` and `estate_compact` at 30, 100
and 400 m, side and three-quarter (the three read as different cars by
nose, side glass, roof and tail, and the saloon by its notch and deck at
every distance); the mip review. A generic composite: no badge, centre
mark or signature shape.

Pending in the consumer: tier switching and screen-size thresholds,
texture filtering and compression, paint multiplication through B, lamp
and cabin lighting from the ids, wheel spin and steer.

## Tooling versions

Blender 5.3.1, headless (`--background`); the MCP addon was not used for
this asset.

## Revision log

- 2026-12-22, third round: a face of its own, in the texture alone (no
  face of the mesh moved, so lenses, ids and counts are as they were). The
  grille's dark slats gave way to two level bright bars across a black
  opening, their edges on the island's texel rows; the indicator in the
  swept tip is a clear fluted bowl in place of the amber cell; the intake
  is a black slot with two plain bars in place of the square mesh.
- 2026-12-22, second round: the C-pillar. The side glass and the rear
  glass had all but met at their heads (the third pane's head at s 3.49,
  the rear glass's at 3.27), so the painted pillar pinched to a point,
  and the pillar's top folded inward there, a dark triangle. The third
  pane and the black-out bar ahead of it are gone; the rear door's pane
  ends on a leaning edge on the door, and the pillar is painted and
  0.225 m wide at its narrowest; its crest is straight. The seals follow
  the mesh's edges, 12 mm past them on the glass's side (the head seal
  had followed the roof's profile instead, thick and thin by turns). The
  B-pillar's black-out is gloss black (it had shone light grey from
  behind), its foot under the seal black rubber. The rear valance's
  insert has rounded ends and no stub of line beside it; the bumper's
  joint runs round the tail's corners at one height (it had stopped
  38 mm high on the flank). Grown trim and glass outlines are filled
  whole (`grow_exact`). Triangles, bounds, wheels, doors, ids and lenses
  unchanged; glass group 34 smaller.
- 2026-12-22, third pass: the shoulder beside the rear glass moved from
  the side island to the top, which removed a comb of stretched texels
  along the C-pillar's top; the front indicator made an amber cell and the
  rear lamps' pictures set (light guide on the wing, bars in the wrap, a
  plain amber cell on the lid).
- 2026-12-22, second pass: LOD1's pillar feet painted over under the waist
  seal, which had shown as blocks under the B- and C-pillars; the waist
  seal widened to meet the glass's foot; the door-frame line above the
  windows removed and the head seal slimmed and run straight along the
  rear door's glass, where it had stood off the glass in ragged slivers;
  the wipers shortened clear of the cowl's corner; a gloss finish tried on
  the pillar black-outs and dropped (the C-pillar glinted white).
- 2026-12-22, first pass: the headlamps' feet raised 15 mm and their inner
  ends drawn 20-35 mm outboard, so the units are slimmer and the grille
  between them wider; the lamp band stood more upright, so the beams face
  forward; the roof's rear curve eased into the rear glass's head; the
  grille's bright frame widened and its slats set evenly inside it; the
  front plate kept inside one cell of the bumper; LOD1's glass-foot row
  dropped to meet the ceiling.
