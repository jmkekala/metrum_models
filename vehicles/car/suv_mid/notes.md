# suv_mid

## Style brief

A generic European or Japanese mid-size SUV of 2005-2020, the boxy kind:
a five-door body 4.485 m long on big wheels, with a square, upright nose
under a high and nearly flat bonnet, a roof that stays level from the front
seats to the tail, a level belt, three panes a side and an upright tail.
Its marks: wheel arches that are squared, five straight sides with a flat
top, each under a thin black band; raised roof rails that stand clear of
the roof with daylight under them; a light satin skid panel in each
bumper's black lip; ten-spoke wheels. A composite with no recognisable
make: no badge, script or centre mark anywhere. Its own face: a tall box
grille of fine mesh that reaches below the lamps, an upright daytime bar
on each side of it, and level lamp units with two round projectors and an
amber corner that ends in a swept tip on the wing; a plain painted bumper
with the plate on it and a slot intake in its foot. Its own tail: lamps
under the glass's foot in level blocks across the tailgate's shut line, an
amber strip along their heads over red, a slim white reverse strip at the
inner foot, red round the corner; the plate on the tailgate under a handle
recess, the stop lamp over the glass. Black sills, thin; the rest of the
body painted. Moderate Nordic road film, not neglected.

## Body class

`car`, box 4.50 x 1.80 x 1.95 m, mirrors 0.12 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 4.485 | 4.485 |
| Width without mirrors | 1.79 | 1.790 (the arch bands' faces; the door skin 1.76) |
| Width with mirrors | 2.03 max | 2.014 (0.112 a side) |
| Height | 1.68 | 1.677 (the rails; the roof 1.620) |
| Wheelbase | 2.69 | 2.690 |
| Track | 1.55 | 1.550 |
| Front / rear overhang | 0.90 / 0.895 | 0.900 / 0.895 |
| Wheel radius / tyre width | 0.36 / 0.225 | 0.360 / 0.225 |
| Ground clearance (lowest body point) | n/a | 0.225 (front lip); sills 0.280 |

Belt 1.054 at the cowl and 1.068 at the front door's leading edge, then
all but level: 1.094 at mid-length, 1.118 at the tail. Side glass head
1.50, level from the B-pillar back. Windscreen 29 degrees from horizontal
(cowl 1.132 at s 1.16 to the header 1.531 at s 1.88), roof 1.620 at s 2.80
and 1.588 at its rear edge (s 4.11), tailgate glass 26 degrees from upright
(head 1.505 at s 4.150, foot 1.120 at s 4.335). The bonnet's leading edge
is 0.995 high, 0.118 behind the bumper's foremost line. Against the 1.8 m
figure the roof is at the shoulder, the rails at the chin and the belt at
the waist.

### Doors

Four side doors and the tailgate, as painted shut lines: front doors s 1.40
to 2.48 (opening 1.08 m, centre z +0.3025 in the exported frame), rear
doors s 2.48 to 3.46 (0.98 m, centre z -0.7275), their rear edge following
the arch band, their feet 12 mm over the black sill; the tailgate 1.311 m
wide at the lamps' cut, on the centre line at the plan box's rear, row
`cargo`. Side door centres on the plan box's side (x 0.895).

## Construction

Built by `scripts/car_kit.py` from the data in `suv_mid_shape.py`: the body
is one closed solid lofted through 18 stations (the nose cap, a roll
station, three on the bonnet, the cowl, a windscreen station, the header,
the roof's roll behind it, the B-pillar's edges, the bar's edges before
the third pane, the third pane's leaning rear edge, the roof's rear edge,
the roll's foot over the glass, the glass's head, the tail cap) on the
kit's rows, with a front and a rear end grid; wheel arches are cut by exact
booleans with dark liners behind. Separate closed solids that touch
nothing: the four arch bands, the two mirrors on their arms, the two roof
rails, the rear wiper's blade and the roof's aerial fin, and the four
wheels. Front toward Blender -Y; the pivot on the ground at the centre of
the body's plan box.

Lamp and glass faces are cells of the grids, cut where the tables say.
Each headlamp is the band under the bonnet's edge from the grille out: the
upright daytime bar (a column of its own, 0.44 to 0.49 from the centre
line), the high beam, the low beam, and the indicator in the corner, which
ends as a triangle on the wing. The grille is the middle of that band,
inset under the bonnet's edge, and the row under it between the bars'
feet; the intake is an inset of the bumper's lowest painted row. The front
plate's two rows share one plan, and the column beside the plate stands so
that the plate's end lies on the arch boolean's 0.1 mm grid: the plate's
corners then survive the boolean. At the rear the lamps are two rows of
the grid under the glass's foot and three column groups a side: on the
tailgate the reverse strip under the tail and brake lamp, on the quarter
the same tail and brake lamp (one lens across the tailgate's shut line),
over both the indicator's strip, and round the corner the tail lamp over
both rows. LOD1 and LOD2 have one row there and cut it at the same shares,
so their lamp faces lie in LOD0's lens rectangles. The stop lamp is an
inset of the strip between the roof's roll and the glass's head, 0.34 wide.
A red reflector in each end of the painted rear bumper is a face of its
own on LOD0. Side glass: the front door pane (33), the rear door pane and
the third pane (34) between black-out pillars and a sail at the mirror;
the windscreen (32) and the tailgate glass (35) are top cells. The side
glass's foot stands 30 mm over the belt in the panes' own plane, so the
far tiers' panes, which run down to the belt, keep LOD0's normals.

### Arch bands

Each band is a solid of its own: a flat face 0.054 wide on the body's full
width (x 0.895, inside the class box), chamfered back into the skin, with
the arch's five sides, its inner edge 4 mm inside the arch's cut and on the
cut's own corners, its feet cut level on the sill's black at 0.384. LOD0
has the whole bands; LOD1 keeps the wedge over each arch's flat top, which
holds the plan box, and shows the rest as the black the atlas paints on
the side; LOD2 has that black alone and holds the plan box with its sill,
widened to x 0.895.

### Roof rails

Two rails 0.545 from the centre line, each a bar 30 mm wide and 34 mm deep
from s 2.40 to 3.84 with about 0.05 of daylight between its underside
and the roof, its ends bent down into the roof at s 2.26 and 3.98; their
tops set the height, 1.677. LOD0 and LOD1 have them; LOD2 and LOD3 do not, and
LOD3's roof stands between the roof's and the rails' heights.

### Authored normals

Behind the third pane's rear edge (s 3.79 at its head) the pillar turns
into the tail on a few long faces that fan from one vertex, and normals
averaged from those faces swing from vertex to vertex. On LOD0 and LOD1 the
painted skin there carries authored corner normals instead
(`SMOOTH_NORMALS` in the shape file, `car_kit.smooth_normals()`): from s
3.62 back and from z 0.75 up, both sides, each smooth fan takes the normal
of a quadric fitted to the loft's points within about 0.3 m of its vertex,
blended into the ordinary normal over 0.12 m at the region's edge and
between x 0.60 and 0.40 across the tail. Sharp edges split fans as
elsewhere, so the glass, trim and spoiler edges keep their break, and the
shoulder crease keeps its lean. It moves 546 corners on LOD0 and 298 on
LOD1 (454 and 248 of them on painted faces, the rest on the tail lamps'
faces that share a smooth fan with the paint), by up to 23 degrees on LOD0
and 26 on LOD1, 10 and 9 on average; no vertex, face, UV or id changes, and
LOD2 and LOD3 are untouched.

## Wheels

Four parts (1 front left, 2 front right, steering; 3 rear left, 4 rear
right), radius 0.360, width 0.225, each a closed solid with its origin at
the wheel centre and a tread corner at the very bottom. Centres in the
exported frame: front (+-0.775, 0.360, 1.3425), rear (+-0.775, 0.360,
-1.3475). LOD0: 16 sides, a revolved profile (tread, a rounded shoulder,
the sidewall, the dish and a coned spoke face to the hub), with one alloy
picture for all four wheels and every tier: ten slim spokes to a plain hub
under a cap, no nuts showing. LOD1: 8-sided prisms with the same picture.
LOD2: each axle one three-sided bar through the body, a corner down on the
ground (part 0). No twin wheels. Arches of five straight sides on a circle
of radius 0.420 centred 20 mm over the wheel centre (the flats 0.380 from
that centre), the same five sides on LOD0 and LOD1, the liner's inner wall
at x 0.460. Clearance with the front wheels turned 35 degrees (validator):
16.4 mm on LOD0 and on LOD1, nearest at the liner's inner wall.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). LOD0/LOD1: parts 0-4, lamps 1-9,
glass 32-35. LOD2: part 0, lamps 1 and 3-9 (no 2, see Lamps), glass 32, 33
and 35 with the side glass as one band a side tagged 33. LOD3: part 0 and
paint only. The sills, the bumpers' lips with their skid panels, the arch
bands, grille, intake, pillars, rails and mirror glass are unpainted (B 0).

## Lamps

19 lenses, measured from LOD0:

| Group | Id | Lenses | Lit | Where |
| --- | --- | --- | --- | --- |
| `daytime` | 9 | 2 | white | one upright bar beside the grille (0.06 x 0.20) |
| `high_beam` | 8 | 2 | white | headlamp, inner part (0.24 x 0.20) |
| `low_beam` | 7 | 2 | white | headlamp, outer part (0.17 x 0.18) |
| `indicator_left`, `_right` | 4, 5 | 6 | amber | the headlamp's corner and its swept tip on the wing (0.25 x 0.17); the strip along the rear lamp's head (0.27 x 0.06); the mirror housing's front |
| `reverse` | 6 | 2 | white | tailgate lamp, the strip at its foot (0.21 x 0.05) |
| `tail_brake` | 3 | 2 | red | under the indicator's strip, across the tailgate's shut line (0.33 x 0.12) |
| `tail` | 1 | 2 | red | round the corner, the lamp's whole height (0.12 x 0.17) |
| `brake` | 2 | 1 | red | over the tailgate glass, centre line (0.34 x 0.045) |

Unlit pictures at 224 texels/m: two projectors behind clear lenses, a
plain strip in the daytime bar, ribbed amber, a clear reverse lamp, a
ribbed tail and brake lamp, a barred corner lamp, a row of dots in the stop
lamp. The lit colours are the groups' own. LOD0 and LOD1 carry every lamp
face. LOD2 keeps ids 1 and 3-9 on flat faces inside the same lens
rectangles; it has no stop lamp (id 2): the lens is the 45 mm strip
between the roof's roll and the glass's head, and LOD2 has no station for
the roll (the validator's one lamp WARN; a face inside that rectangle
would need the roll's station, about 16 triangles the tier does not have).
LOD3 has none.

## Glass

Groups 32 windscreen (1.10 m2), 33 front door (0.48), 34 rear door and
third pane (0.99), 35 tailgate (0.50). Separate faces on their own UV
islands; LOD2 merges the side glass into one band a side, tagged 33.
Measured over the glass texels: sRGB 53 mean, roughness 0.085, metallic 0.

### Glazing treatment

Departure from `glazing.rooms()`, as the Vehicles contract states:
`car_atlas.vehicle_glass()` paints each pane neutral dark with a gentle
falloff toward the pane's foot, a per-pane level and glazing's grain. No
privacy glass. The windscreen and the tailgate glass carry a printed black
band round their edge; it is still glass (same ids, texels, gloss and
emission). The emission's cabin is `glazing.night_rooms()` at 0.25 on the
glass texels.

## Paint

Painted panels (B = 1) are neutral grey 228 sRGB before wear: the panel
field (the area-weighted median of the painted texels, LOD0 and LOD1)
measures 0.761 linear. The area-weighted painted mean per tier, linear:
LOD0 0.705, LOD1 0.707 (+0.3 %), LOD2 0.670 (-5.0 %), LOD3 0.723 (+2.5 %);
LOD2's fall is the arch bands' black and the wheels' pictures on its
painted side faces. Panel gaps (doors, tailgate, fuel flap on the right
rear quarter, the bumpers' joints, the roof's hinge line) and the bonnet's
shut lines are dark gap lines with a groove in the height channel. Drawn on
the paint: the handles under the shoulder crease, the doors' lower break,
the waist seal, the tailgate's handle recess. Unpainted: the sills (black
to 0.38) and the bumpers' lips (to 0.34 at the front, 0.36 at the rear),
matt black, roughness 0.86; on each lip a skid panel, satin light grey
(sRGB 176-180, roughness 0.50, nonmetallic) with four dark slots, 0.84 wide
at the front and 0.88 at the rear; the arch bands; the cowl; the grille (a
mesh of dark grey bars one texel wide on the texel grid, over black, in a
dark grey frame) and the intake (a coarse mesh); the B-pillar and the bar
before the third pane (gloss black, roughness 0.10, so they stay black
beside the glass under a low sun), the mirror sail, the rails, the
reflectors, lamps, glass and plates. Plates are blank white 0.52 x 0.11,
unpainted, the front one on the bumper at 0.495-0.605, the rear one on the
tailgate at 0.765-0.875. The preview multiplies the paint by linear
(0.0648, 0.0802, 0.0685), graphite-green sRGB (72, 80, 74).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,654 | 3,000 |
| LOD1 | 878 | 900 |
| LOD2 | 208 | 220 |
| LOD3 | 40 | 40 |

LOD0: the body's 18 stations on all rows, both end grids, the arches'
five-sided cuts and liners, four 16-sided wheels, the arch bands, rails,
wiper and fin, mirrors. LOD1 keeps 11 stations (the roll and bonnet
stations, the windscreen station, the roof's roll and its rear edge go) on
seven rows, end grids of four columns with the lips and the bumper's foot
as three strips, the same five-sided arches, 8-sided wheels, mirrors as
wedges, the arch bands' top wedges and the rails. LOD2 keeps six stations
(nose, cowl, header, the third pane's rear edge, the glass's head, tail)
on five rows, the wheels as two bars, no mirrors or rails. LOD3 is the
side profile of eleven points extruded across the width: the bonnet, the
screen, a level roof at 1.640 to 1.615 and the upright tail, its under
band black to 0.40.

## LOD review

Switches as the contract's: LOD1 from 30 m, LOD2 from 100 m, LOD3 from
400 m, for a 1080p screen at a 75 degree vertical field of view (the car is
about 115 px long at 30 m, 34 at 100 m, 9 at 400 m). Reviewed on the
review sheet's tier rows (the four tiers side by side at 30, 100 and
400 m, in red) and on frames of each adjacent pair at each switch from the
side and the front and rear three-quarter, the same camera and light, in
the preview's graphite-green:
- LOD0 to LOD1 at 30 m: outline and brightness hold in all three views;
  the rails, the level roof, the squared arches and the three panes read
  the same. The arch bands' sides become paint on the flank, and the
  bumper reflectors, the wiper and the fin go.
- LOD1 to LOD2 at 100 m: the rails (0.5 px tall there), the mirrors and
  the wheel solids go, the side glass becomes one band and the arch bands
  are texture alone; the box outline, the upright tail and the dark sills
  hold; no brightness jump.
- LOD2 to LOD3 at 400 m: 9 px long. LOD3 reads a little darker below,
  since its whole under band is uniform black; its painted mean is within
  2.5 % of LOD0's.

## Interior geometry

Validator hidden-surface test: LOD0 102/2,654 (3.8 %): the arch bands'
chamfers and inner edges where they stand in the skin and the skin under
them, the rails' feet sunk in the roof, the mirrors' roots, the fin's foot
and the wiper's back, all closure faces of separate closed solids, kept.
LOD1 20/878 (the bands' wedges, the rails' feet, the mirrors' roots), LOD2
13/208 (the middles of the two axle bars inside the body, kept: one bar
per axle is cheaper than two wheels), LOD3 0. No seats, no interior.

## Known simplifications

Textured, not modelled: panel gaps, bonnet shut lines, handles, window and
waist seals, the glass's printed bands, the grille's and the intake's
mesh, the skid panels, the front wipers (on the cowl), the fuel flap,
bumper joints, the tailgate's handle recess. The pillars' feet between the
belt and the waist seal, 14 mm, are black rubber. No fog lamps, washer
jets, tow eye, brake discs or tailpipe. Glass is opaque. Wheels have no
tread or hub geometry. The arches' five sides are equal, so the chamfers
are as long as the flat top. LOD1's arch bands are modelled over the
arches' tops only. LOD1 and LOD2 have no bumper reflectors, wiper or fin.
LOD2 has no rails, shows the wheels' upper parts and the arch bands as
pictures on its side faces, and has no stop lamp (Lamps). The D-pillar's
rounding between the third pane and the tailgate glass is still two rows
of long faces that fan from the pillar's top; their normals are authored
(Construction), so the highlight is one soft patch by the pane's head, but
from straight behind the fan's edges still show as faint lines down the
pillar.

## Texture set

The grown trim and glass outlines are filled whole (`grow_exact`), so the
edges of the grille, the intakes and the lamps are straight.

One 1024 atlas at 128 texels/m: albedo `plain`, ORM, normal, emission and
`glass_texels.png`, all 1024, no alpha; five unique textures, four
shipped. The layout is the kit's (`suv_mid_shape.py`, `R_*`): both sides
unmirrored (s, z), top mirrored (s, |x|), front and rear mirrored (|x|, z),
each face choosing by its normal; glass on its own islands; lenses on
rects packed from LOD0's lens extents at 224 texels/m, left and right
sharing one; plate, wheel face, tread, mirror, reflector, rail, sail and
under-body patches, and LOD3's three uniform blocks. The arch bands' faces
are mapped on the side islands, where the atlas paints their black from
two texels inside their inner edge to two texels past their outer edge, so
neither the bands' edge faces nor their chamfers sample paint. Every
tier's faces are mapped by the same projections, so the tiers share the
artwork. Deviations: uniform patches carry no density; 45 degree faces
stretch up to 1.4x in their projection. Painted with `scripts/atlas.py` at
SS 4. Heights for the normal map: panel gaps -4 mm (the bonnet's -6 mm),
handle grips +8 mm over scallops -12 mm, the doors' lower break -4 mm, the
tailgate's recess -6 mm, grille bars +2 mm over -6 mm, the skid panels
+4 mm with slots -2 mm, rim lip and hub +3 mm, spoke openings -12 mm; the
arch bands, glass and lens faces flat. Weathering through
`scripts/weathering.py` at the moderate level (road film falling off above
the sills, spray behind each wheel, dust on the lower tailgate), resolved
neutral so the paint stays neutral.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on LOD1 and LOD2 (mip 4) and LOD2 and LOD3 (mip 6) from
the exported tiers (the albedo as shipped, so white paint), front oblique
and rear, 75 degrees, at 7 m: no lamp red or amber bleeds into the paint,
the glass stays inside its parts and the headlamps stay light. At mip 4
the grille and the sills stay dark. At mip 6 LOD2's grille, lamps and sills
grey toward the paint (their strips are a few texels tall there), while
LOD3's uniform blocks keep paint, glass and under band apart; mip 6 belongs
to about 400 m, where LOD3 is shown. Consumer filtering is pending.

## Variant list

`plain` (paint true): the neutral grey panels the consumer paints. One
variant; no livery.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 suv_mid_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree. The
atlas uses one option of `scripts/car_atlas.py` that is off by default,
the per-car `rough` table.

The `NORMAL` accessor of LOD0 and LOD1 carries the authored normals of the
rear quarter (Construction); `car_kit.Build` checks them on the joined
tier, and they were read back from the exported files.

## Review status

Done here: the validator (0 FAIL; WARN: LOD2 has no stop lamp, see Lamps);
every tier's solids closed and wound outward with positive signed volume
(LOD0 15 solids, LOD1 13, LOD2 3, LOD3 1; welded export, each directed edge
met once by its reverse); the triangles a ray test finds facing into
another solid are the overlaps of the separate solids listed under
Interior geometry, none a flipped face; far-tier lamp faces against LOD0's
lens rectangles; every lens's facing (the beams face forward, the
indicator's tip sideways); three critique rounds on side, front and rear
three-quarter renders, with close-ups of the nose, the arches, the
pillars, the waist and the tail for stretched texture and uneven shading
(Revision log); the review sheet looked at (views, wheels turned 35 degrees
either way, every lamp group, the night set, the cabin, the ids, white,
dark grey and red paint, the tiers at 30, 100 and 400 m, the 1.8 m figure
and the bay); frames of each adjacent tier pair at each switch, beside
`suv_compact`'s at the same distances (the two are told apart by outline
at 30 and 100 m: this one's level roof, upright tail and square arches
against that one's falling roof, raked tail and round arches); a line-up
with the other cars and the panel van; the mip review. A generic
composite: no badge, centre mark or signature shape.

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
  (`SMOOTH_NORMALS`), for a kinked vertical streak down the D-pillar. No
  geometry, UV, id or texture change; triangle counts as before.
- 2026-12-22, fourth pass: the joint drawn under the lamps removed: it ran
  out from the grille's foot and stopped short of the arch. The bumper
  cover meets the grille's and the lamps' feet, and its joint is the
  flank's, from the headlamp's tip down to the arch band. Grown trim and
  glass outlines filled whole (`grow_exact`): the grille's ends are
  straight.
- 2026-12-22, third pass: the grille's mesh put on the texel grid, one
  texel a bar (it wavered close up); the front bumper cover's joint drawn
  under the lamps.
- 2026-12-22, second pass: the front indicator shortened to the corner and
  a swept tip on the wing (it had run 0.27 along the wing as a block); the
  grille's mesh made finer and darker (it read as a cage); the arch bands'
  black widened two texels past each edge and the kit's round arch lip
  removed from under them (their edges had sampled paint as dotted lines);
  the side glass's foot lowered from 40 to 30 mm over the belt, so the
  pillars' feet under the waist seal are 14 mm.
- 2026-12-22, first pass: the arches cut with five sides instead of seven
  on both near tiers, with a flat top (seven read as round), their centre
  raised 5 mm; the bands rebuilt on the arches' own corners with level
  feet on the sill; the nose's lip raised from 0.30 to 0.34 and the lamp
  band and the bonnet's edge 25-30 mm; the tail lamps regrouped as level
  blocks reaching the glass's foot, amber along the head, with their inner
  ends on one leaning line, instead of a block under a painted strip; the
  front plate's rows given one plan (the arch boolean had opened the
  plate's corners); LOD1 cut from 13 to 11 stations and LOD2 from 7 to 6
  to meet the ceilings.
