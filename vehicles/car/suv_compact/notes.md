# suv_compact

## Style brief

A generic European or Japanese compact SUV (crossover) of 2005-2020: a
tall five-door body on big wheels with more ground clearance than a car's,
a bluff nose, a roof that is highest over the front seats and falls 0.13 m
to a short spoiler, a belt that kicks up behind the rear door, and a
strongly raked tailgate glass over a full tail. Its mark is unpainted black
cladding: the sills and both bumpers' feet are black to 0.45 m as one
continuous lower band, and a proud black band 0.06 m wide runs round each
wheel arch. A composite with no recognisable make: no badge, script or
centre mark anywhere. Its own face: slim lamps high under the bonnet's
edge (0.80-0.95), a slim slatted grille running from lamp to lamp, and
under a plain painted bumper bar a wide black intake that rises out of the
cladding with the plate standing on it; round fog lamps in the cladding's
corners. Its own tail: lamps directly under the glass in two strips (a
slim white and amber strip below, a red wedge above that grows toward the
corner and wraps it), the plate on the tailgate at 0.85 under a handle
recess, the stop lamp in the spoiler's edge. Two side panes and a sliver
behind the rear door, between gloss-black pillars. Low roof rails. Moderate
Nordic road film, not neglected.

## Body class

`car`, box 4.50 x 1.80 x 1.95 m, mirrors 0.12 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 4.40 | 4.400 |
| Width without mirrors | 1.79 | 1.790 (the arch bands' faces; the door skin 1.764) |
| Width with mirrors | 2.03 max | 2.010 (0.110 a side) |
| Height | 1.62 | 1.605 (roof; the rails stand no higher) |
| Wheelbase | 2.65 | 2.650 |
| Track | 1.56 | 1.560 |
| Front / rear overhang | 0.87 / 0.88 | 0.870 / 0.880 |
| Wheel radius / tyre width | 0.34 / 0.215 | 0.340 / 0.215 |
| Ground clearance (lowest body point) | n/a | 0.215 (front lip); sills 0.270 |

Belt 1.05 at the A-pillar's foot rising to 1.13 at the rear door's glass,
then kicked up to 1.27 at the sliver's rear end (s 3.57); side glass head
1.46-1.48, falling to 1.42 at the sliver. Windscreen 26 degrees from
horizontal (cowl 1.13 at s 1.12 to the header 1.533 at s 1.93), roof 1.606
at s 2.58 and 1.472 at the spoiler's edge (s 3.95), tailgate glass
48 degrees from upright (head 1.432 at s 3.905, foot 1.17 at s 4.195). The
bonnet's leading edge is 0.95 high, 0.15 behind the bumper's foremost
line. Against the 1.8 m figure the roof is at the shoulder and the belt at
the waist.

### Doors

Four side doors and the tailgate, as painted shut lines: front doors s 1.33
to 2.435 (opening 1.105 m, centre z +0.3175 in the exported frame), rear
doors s 2.435 to 3.42 (0.985 m, centre z -0.7275), their rear edge
following the arch band, their feet 14 mm over the cladding; the tailgate
1.28 m wide at the bumper's top, on the centre line at the plan box's rear,
row `cargo`. Side door centres on the plan box's side (x 0.895).

## Construction

Built by `scripts/car_kit.py` from the data in `suv_shape.py`: the body is
one closed solid lofted through 17 stations (the nose cap, a roll station,
three on the bonnet, the cowl, a windscreen station, the header, the
B-pillar's edges, the slim bar's edges before the sliver, the sliver's
rear end, the spoiler's upper and lower edges, the glass's head, the tail
cap) on the kit's rows, with a front and a rear end grid; wheel arches are
cut by exact booleans with dark liners behind. Separate closed solids that
touch nothing: the four arch bands, the two mirrors on their arms, the two
roof rails, the rear wiper's blade and the roof's aerial fin, and the four
wheels. Front toward Blender -Y; the pivot on the ground at the centre of
the body's plan box.

Lamp and glass faces are cells of the grids, cut where the tables say.
Each headlamp is the band under the bonnet's edge from its inner end out:
the high beam with the daytime strip split off along its head, the low
beam, and the indicator in the swept tip, which runs out to a point on the
wing. The grille is an inset of the same band between the lamps; the
intake is the middle of the row over the cladding and a slot in the
cladding under it, both ending on one slanted line a side under the lamps'
inner ends. At the rear the lamps are two rows of the grid under the
glass and three column groups a side: on the tailgate the reverse lamp
under the tail and brake lamp, on the quarter the indicator under the same
tail and brake lamp (one lens across the tailgate's shut line), and round
the corner the tail lamp over both rows. Every cut is a row or a column,
so LOD1's and LOD2's wider cells carry the same lenses exactly. The stop
lamp is an inset of the spoiler's upright edge, 24 mm tall and 0.34 wide;
the edge is straight from the centre line to each tip. A red reflector in
each end of the painted rear bumper is a face of its own on LOD0. Side
glass: the front door pane (33), the rear door pane and the sliver (34)
between black-out pillars and a sail at the mirror; the windscreen (32)
and the tailgate glass (35) are top cells.

### Cladding

The lower band is the body's own faces: its three lowest rows (0.27 at the
sill's foot to 0.45) and the end grids' rows to 0.45 are unpainted black,
on every tier (LOD2 keeps them as one strip, LOD3 as its under band to
0.45). The arch bands are solids of their own: a flat face 0.059 wide on
the body's full width (x 0.895, inside the class box), chamfered back into
the skin, its inner edge 4 mm inside the arch's cut and on the cut's own
corners. LOD0 has the whole half-rings; LOD1 keeps the wedge over each
arch's top, which holds the plan box, and shows the rest as the black
annulus the atlas paints on the side; LOD2 has the annulus alone, and
holds the plan box with its sill, widened to x 0.895.

### Spoiler

The roof runs 0.045 past the glass's head and ends in the upright edge;
the face under it, down to the glass, is black.

### Authored normals

Behind the sliver's rear end (s 3.56) the pillar turns into the tail on a
few long faces that fan from one vertex, and normals averaged from those
faces swing from vertex to vertex. On LOD0 and LOD1 the painted skin there
carries authored corner normals instead (`SMOOTH_NORMALS` in the shape
file, `car_kit.smooth_normals()`): from s 3.38 back and from z 0.78 up,
both sides, each smooth fan takes the normal of a quadric fitted to the
loft's points within about 0.3 m of its vertex, blended into the ordinary
normal over 0.12 m at the region's edge and between x 0.60 and 0.40 across
the tail. Sharp edges split fans as elsewhere, so the glass, trim and
spoiler edges keep their break, and the shoulder crease keeps its lean. It
moves 518 corners on LOD0 and 322 on LOD1 (438 and 276 of them on painted
faces, the rest on the tail lamps' faces that share a smooth fan with the
paint), by up to 54 degrees on LOD0 and 62 on LOD1, 12 and 14 on average;
no vertex, face, UV or id changes, and LOD2 and LOD3 are untouched.

## Wheels

Four parts (1 front left, 2 front right, steering; 3 rear left, 4 rear
right), radius 0.340, width 0.215, each a closed solid with its origin at
the wheel centre and a tread corner at the very bottom. Centres in the
exported frame: front (+-0.780, 0.340, 1.330), rear (+-0.780, 0.340,
-1.320). LOD0: 16 sides, a revolved profile (tread, a rounded shoulder, the
sidewall, the dish and a coned spoke face to the hub), with one alloy
picture for all four wheels and every tier: five twin spokes, each spoke
slotted down its middle. LOD1: 8-sided prisms with the same picture. LOD2:
each axle one four-sided bar through the body, a corner down on the ground
(part 0). No twin wheels. Arches of radius 0.396 centred 15 mm over the
wheel centre, 14 sides on LOD0 and 5 on LOD1. Arch clearance with the
front wheels turned 35 degrees (validator): 26.9 mm on LOD0, 15.4 mm on
LOD1.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). LOD0/LOD1: parts 0-4, lamps 1-9,
glass 32-35. LOD2: part 0, lamps 1 and 3-9 (no 2, see Lamps), glass 32, 33
and 35 with the side glass as one band a side tagged 33. LOD3: part 0 and
paint only. The cladding, arch bands, grille, intake, pillars, rails and
mirror glass are unpainted (B 0).

## Lamps

19 lenses, measured from LOD0:

| Group | Id | Lenses | Lit | Where |
| --- | --- | --- | --- | --- |
| `high_beam` | 8 | 2 | white | headlamp, inner part, under the strip (0.27 x 0.12) |
| `daytime` | 9 | 2 | white | one straight strip along the high beam's head (0.26 x 0.06) |
| `low_beam` | 7 | 2 | white | headlamp, outer part (0.16 x 0.15) |
| `indicator_left`, `_right` | 4, 5 | 6 | amber | the headlamp's swept tip; the quarter lamp's lower strip; the mirror housing's front |
| `reverse` | 6 | 2 | white | tailgate lamp, lower strip (0.21 x 0.07) |
| `tail_brake` | 3 | 2 | red | upper strip across the tailgate's shut line (0.38 x 0.16) |
| `tail` | 1 | 2 | red | round the corner, both strips (0.13 x 0.27) |
| `brake` | 2 | 1 | red | the spoiler's edge, centre line (0.34 x 0.027) |

Unlit pictures at 224 texels/m: a reflector bowl under the strip and a
projector behind clear lenses, ribbed amber tips, a clear reverse lamp, a
barred tail and brake lamp, a ribbed corner lamp, a row of dots in the stop
lamp. The lit colours are the groups' own. The front fog lamps in the
cladding are drawn, not lamps (no id). LOD0 and LOD1 carry every lamp
face. LOD2 keeps ids 1 and 3-9 on flat faces inside the same lens
rectangles; it has no stop lamp (id 2): the lens is the spoiler's 24 mm
edge, and LOD2 has no spoiler stations (the validator's one accepted WARN;
a face inside that rectangle would need the spoiler's two stations, about
20 triangles the tier does not have). LOD3 has none.

## Glass

Groups 32 windscreen (1.20 m2), 33 front door (0.52), 34 rear door and
sliver (0.73), 35 tailgate (0.42). Separate faces on their own UV islands;
LOD2 merges the side glass into one band a side, tagged 33. Measured over
the glass texels: sRGB 52 mean, roughness 0.078, metallic 0.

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
LOD0 0.710, LOD1 0.700 (-1.3 %), LOD2 0.674 (-5.0 %), LOD3 0.709 (-0.1 %);
LOD1's and LOD2's fall is the arch bands' black annulus on their painted
side faces. Panel gaps (doors, tailgate, fuel flap on the right rear
quarter, the bumpers' joints, the roof's hinge line) and the bonnet's shut
lines are dark gap lines with a groove in the height channel. Drawn on the
paint: the handles under the shoulder crease, the doors' lower break, the
waist seal, the tailgate's handle recess, the black round the front plate.
Unpainted: the cladding and the arch bands (matt black, roughness 0.86),
the cowl, the grille (plain slats in a dark grey frame) and the intake (a
coarse mesh), the fog lamps' pods, the B-pillar and the slim bar before the
sliver (gloss black, roughness 0.10, so they stay black beside the glass
under a low sun), the mirror sail, the spoiler's underside, the rails, the
reflectors, lamps, glass and plates. Plates are blank white 0.52 x 0.11,
unpainted, the front one on the intake at 0.478-0.588, the rear one on the
tailgate at 0.795-0.905. The preview multiplies the paint by linear
(0.1946, 0.1500, 0.1070), bronze-grey sRGB (122, 108, 92).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,876 | 3,000 |
| LOD1 | 844 | 900 |
| LOD2 | 218 | 220 |
| LOD3 | 40 | 40 |

LOD0: the body's 17 stations on all rows, both end grids, the arches'
14-sided cuts and liners, four 16-sided wheels, the arch bands (340 with
the rails, wiper and fin), mirrors. LOD1 keeps 11 stations (the roll and
bonnet stations, the windscreen station and the slim bar's rear edge go)
on seven rows, end grids of four columns, 5-sided arches, 8-sided wheels,
mirrors as wedges, the arch bands' top wedges; no rails. LOD2 keeps six
stations (nose, cowl, header, the sliver's rear end, the glass's head,
tail) on five rows, the wheels as two bars, no mirrors. LOD3 is the side
profile of eleven points extruded across the width: its roof point stands
at s 2.55, z 1.600, so the roof still falls to the raked tail, and its
under band is black to 0.45.

## LOD review

Switches as the contract's: LOD1 from 30 m, LOD2 from 100 m, LOD3 from
400 m, for a 1080p screen at a 75 degree vertical field of view (the car is
about 113 px long at 30 m, 34 at 100 m, 8 at 400 m). Reviewed on the
review sheet's tier rows (the four tiers side by side at 30, 100 and
400 m, in red) and on frames of each adjacent pair at each switch from the
front and rear three-quarter and the side, the same camera and light, in
the preview's bronze-grey:
- LOD0 to LOD1 at 30 m: outline and brightness hold in all three views;
  the dark lower band and the arch bands read the same. The rails, the
  bumper reflectors and the fog lamps' faces go (the fog lamps stay as
  texture). From the rear three-quarter LOD1's sliver and rear door pane,
  one flat face, catch the studio sun as a glint that LOD0's panes do not
  at that angle: a specular highlight on flat glass, view dependent.
- LOD1 to LOD2 at 100 m: the mirrors and the wheel solids go, the side
  glass becomes one band, the arch bands are texture alone, the roof
  flattens to 1.533 (0.07 m, 0.6 px); the dark band holds; no brightness
  jump.
- LOD2 to LOD3 at 400 m: 8 px long. LOD3 reads a little darker below,
  since its whole under band is uniform black; its painted mean is LOD0's.

## Interior geometry

Validator hidden-surface test: LOD0 154/2,876 (5.4 %): the arch bands'
chamfers and inner edges where they stand in the skin, the rails' feet sunk
in the roof, the fin's foot and the wiper's back, all closure faces of
separate closed solids, kept. LOD1 2/844 (the mirrors' roots), LOD2 18/218
(the middles of the two axle bars inside the body, kept: one bar per axle
is cheaper than two wheels), LOD3 0. No seats, no interior.

## Known simplifications

Textured, not modelled: panel gaps, bonnet shut lines, handles, window and
waist seals, the glass's printed bands, the grille's slats and the
intake's mesh, the fog lamps, the front wipers (on the cowl), the fuel
flap, bumper joints, the tailgate's handle recess. The sliver's blunt rear
edge is a black seal drawn on the glass's island edge. The intake's black
round the front plate is drawn on two painted slivers (black under any
paint). No washer jets, tow eye, brake discs, tailpipe or skid plates.
Glass is opaque. Wheels have no tread or hub geometry. LOD1 has no rails;
its arch bands are modelled over the arches' tops only. LOD1 and LOD2 have
no bumper reflectors. LOD2's roof is flat between the header and the
sliver's rear end, 0.07 m under LOD0's crown, and it shows the wheels'
upper parts and the arch bands as pictures on its side faces. LOD2 has no
stop lamp (Lamps). The D-pillar and the quarter behind the sliver are still
a few long faces that fan from the glass's corners and the spoiler's tip;
their normals are authored (Construction), so the highlight is one band
from the sliver's rear corner down to the tail lamp, but the faces' own
outline is unchanged and shows as a faint kink beside the spoiler's tip.

## Texture set

The grown trim and glass outlines are filled whole (`grow_exact`), so the
edges of the grille, the intakes and the lamps are straight.

One 1024 atlas at about 130 texels/m: albedo `plain`, ORM, normal, emission
and `glass_texels.png`, all 1024, no alpha; five unique textures, four
shipped. The layout is the kit's (`suv_shape.py`, `R_*`): both sides
unmirrored (s, z), top mirrored (s, |x|), front and rear mirrored (|x|, z),
each face choosing by its normal; glass on its own islands; lenses on
rects packed from LOD0's lens extents at 224 texels/m, left and right
sharing one; plate, wheel face (282 texels/m), tread, mirror, reflector,
rail, sail and under-body patches, and LOD3's three uniform blocks. The
arch bands' faces are mapped on the side islands, where the atlas paints
their annulus. Every tier's faces are mapped by the same projections, so
the tiers share the artwork. Deviations: uniform patches carry no density;
45 degree faces stretch up to 1.4x in their projection. Painted with
`scripts/atlas.py` at SS 4. Heights for the normal map: panel gaps -4 mm
(the bonnet's -6 mm), handle grips +8 mm over scallops -12 mm, the doors'
lower break -4 mm, the tailgate's recess -6 mm, grille slats +3 mm over
-6 mm, rim lip and hub +3 mm, spoke openings and slots -12 mm; the arch
bands, glass and lens faces flat. Weathering through
`scripts/weathering.py` at the moderate level (road film falling off above
the sills, spray behind each wheel, dust on the lower tailgate), resolved
neutral so the paint stays neutral.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on LOD1 and LOD2 (mip 4) and LOD2 and LOD3 (mip 6) from
the exported tiers (the albedo as shipped, so white paint), front oblique
and rear, 75 degrees, at 7 m: no lamp red or amber bleeds into the paint,
the glass stays inside its parts and the headlamps stay light. At mip 4
the cladding stays dark. At mip 6 LOD2's cladding and arch bands grey
toward the paint (their strips are a few texels tall there), while LOD3's
uniform blocks keep paint, glass and under band apart; mip 6 belongs to
about 400 m, where LOD3 is shown. Consumer filtering is pending.

## Variant list

`plain` (paint true): the neutral grey panels the consumer paints. One
variant; no livery.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 suv_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree. The
atlas uses two options of `scripts/car_atlas.py` that are off by default:
the wheel's `slot` and the per-car `rough` table.

The `NORMAL` accessor of LOD0 and LOD1 carries the authored normals of the
rear quarter (Construction); `car_kit.Build` checks them on the joined
tier, and they were read back from the exported files.

## Review status

Done here: the validator (0 FAIL; WARN: LOD2 has no stop lamp, see Lamps);
every tier's solids closed and wound outward with positive signed volume
(LOD0 15 solids, LOD1 11, LOD2 3, LOD3 1; welded export, each directed edge
met once by its reverse); far-tier lamp faces against LOD0's lens
rectangles; every lens's facing (the low beams face forward, not up); two
critique rounds on side, front and rear three-quarter renders, with
close-ups of the nose, the pillars and the tail for stretched texture
(Revision log); the review sheet looked at (views, wheels turned 35 degrees
either way, every lamp group, the night set, the cabin, the ids, white,
dark grey and red paint, the tiers at 30, 100 and 400 m, the 1.8 m figure
and the bay); frames of each adjacent tier pair at each switch; frames
beside `estate_compact` and `hatchback_compact` at 30, 100 and 400 m (it
reads as a different, taller car by its dark band, nose, side glass and
tail); the mip review. A generic composite: no badge, centre mark or
signature shape.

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
  (`SMOOTH_NORMALS`), for a starburst on the D-pillar and a crumple over
  the tail lamp. No geometry, UV, id or texture change; triangle counts as
  before.
- 2026-12-22, third pass: grown trim and glass outlines filled whole
  (`grow_exact`): the edges of both intakes, which broke into steps, are
  straight.
- 2026-12-22, second pass: the grille slimmed to the lamp band alone; the
  intake widened to the lamps' inner ends, ending on one slanted line, and
  blacked round the plate; the nose's plan corners rounded; the lamp band
  made more upright (the low beams had faced more up than forward) and
  20 mm taller; the rails lowered again; a dashed door-frame line over the
  side glass removed; the tailgate's handle reduced to one recess; the
  rear lamps' ids regrouped (tail and brake across the tailgate's shut
  line, tail round the corner); the arches enlarged 6 mm for LOD1's steer
  clearance.
- 2026-12-22, first pass: the windscreen's header raised 25 mm so the roof
  no longer humps; the nose's face leaned back; the rails slimmed and
  lowered; the grille run from lamp to lamp without painted posts; the
  intake grown from a slot in the cladding to a mouth with the plate on
  it; the rear lamps moved up under the glass as two rows of the grid, red
  wrapping the corner over a slim reverse and indicator strip, instead of
  an amber corner block; the lamps' wrap on the flank dropped (too deep a
  lens); LOD1's rails and most of its arch bands and LOD2's strips thinned
  to meet the ceilings.
