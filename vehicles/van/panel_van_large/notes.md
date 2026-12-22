# panel_van_large

## Style brief

A generic European large panel van of 2005-2020: a wedge nose whose bonnet
and windscreen run nearly in one line, high blind sides with three pressed
recesses each, a long flat high roof, an upright tail with two glazed
doors, and black bumpers joined by a black moulding along the sills. One
sliding door, on the right side only; tall two-part mirrors on arms; narrow
upright tail lamps on the corners; a stop lamp over the rear doors. A
composite with no recognisable make: plain grille slats between painted
posts, no badge or centre mark, no signature lamp graphic. It must read as
a van by its outline at 100 m, on the last tier too.

## Body class

`van`: box 6.00 x 2.10 x 2.70 m, mirrors up to 0.25 m a side, 1024 atlas.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 5.95 | 5.950 |
| Width without mirrors | 2.05 | 2.050 |
| Width with mirrors | 2.43 | 2.430 (0.190 a side) |
| Height | 2.60 | 2.600 |
| Wheelbase | 3.66 | 3.660 |
| Track | 1.72 | 1.720 |
| Front overhang | 1.00 | 1.000 |
| Rear overhang | 1.29 | 1.290 |
| Ground clearance | 0.215 | 0.215 |

Against the 1.8 m figure: the roof stands 0.80 m over its head, the cab
window's sill is at 1.40 (1.315 at its dipped front corner), the bonnet's
leading edge at 1.12 and the moulding's top at 0.52. LOD1 is 2.582 high,
LOD2 2.545 and LOD3 2.560 (the roof's crown flattens); every tier keeps
LOD0's plan box. The load box, as the sidecar states it: 3.40 long, 1.83
wide and 1.93 high inside, its floor at 0.60, from 0.15 m inside the tail
to the cab's bulkhead (exported frame: x -0.915..0.915, y 0.60..2.53,
z -2.825..0.575), door `rear`. It is a nominal box: the walls lean in
toward the roof, so its upper corners stand a little outside the skin.

### Doors

Painted shut lines, four in the sidecar:

| Door | Side | Row | Opening along the body | Centre (exported) |
| --- | --- | --- | --- | --- |
| Cab door | left | front | 1.150 (s 1.30-2.45) | (1.025, 0, 1.100) |
| Cab door | right | front | 1.150 | (-1.025, 0, 1.100) |
| Sliding door | right | cargo | 1.550 (s 2.45-4.00) | (-1.025, 0, -0.250) |
| Rear doors | rear | cargo | 1.550 (x -0.775..0.775) | (0, 0, -2.975) |

The left wall has no door behind the cab. The sliding door's track is a
dark slot behind it at 1.335, under the recesses. The rear pair is one
`cargo` door: two leaves split on the centre line, their outer edges 0.115
inboard of the tail lamps, hinged on the corner pillars.

## Construction

Built on `scripts/car_kit.py` as data (`van_shape.py`): the kit lofts one
closed shell through 15 stations, lays the two end grids, cuts the cells
into lamps, panes and trim by the tables and maps every face onto the
atlas. The rows are read for a box: the side rows run from the sill to the
roof's shoulder (the waist row is the cab window's sill, the next the
window's head and the rear panes' head), so the blind walls and the
upright tail are plain grids, and the low rows end at the cowl. Lamp and
glass faces are whole cells of those grids, or a cell split at a stated
height (the daytime strip over the beams, the rear lamp's three cells).
The front plate stands in a shallow recess in the bumper; the rear plate
and the two door handles are rectangles cut into the doors' cells. The
nose bumper's upper strip, from the grille's edge out round each corner,
is a trim kind of its own (`bumper`, LOD0 and LOD1) whose faces map to a
uniform black patch: its top edge climbs 0.09 m round the corner under
the painted posts and lamps, and on the projected island that edge was a
slanted line of texels, seen stepped at close range. Now it is the
mesh's own edge. LOD2 has no such strip and reads the bumper there from
the island, a texel under the edge. The
arches are cut by exact booleans whose cutter faces become the dark
liners. The mirrors are their own closed solids (`van_shape.mirror`): a
black housing 0.35 m tall with an upper and a lower mirror glass, on two
arms from the door. Front toward Blender -Y; the origin on the ground at
the centre of the plan box, one for every tier.

The black lower band is rows of its own on every tier (the sill, and the
moulding from 0.33 to 0.52, rising to the bumpers: 0.56-0.75 at the nose's
corners, 0.60 at the tail), unpainted, so it costs the painted faces no
brightness on any tier.

The kit options this body uses, all off for the cars: `MIRROR_SOLID` (the
spec's own mirror), `PLATE_REST` (black round a plate that stands on
trim), `POLY_KINDS` and the `stack=` cap rule (polygon end cells that are
lamps or trim, and several kinds one over another in one cell), and a top
strip's `STRIP_COLS`, which thins the end station's ring with it.

## Wheels

Four parts (1 front left, 2 front right, steering; 3 rear left, 4 rear
right), radius 0.350, width 0.235, each a closed solid with its origin at
the wheel centre and a tread corner at the very bottom. Centres in the
exported frame: front (+-0.860, 0.350, 1.975), rear (+-0.860, 0.350,
-1.685). LOD0: 16 sides, a revolved profile, with one picture for all four
wheels and every tier: a steel wheel with eight slots round a plain hub.
LOD1: 8-sided prisms with the same picture. LOD2: each axle one four-sided
bar through the body, a corner down on the ground (part 0). No twin
wheels. Arches of radius 0.435 centred 10 mm over the wheel centre, 14
sides on LOD0 and 5 on LOD1. Arch clearance with the front wheels turned
35 degrees (validator): 43.0 mm on LOD0, 34.1 mm on LOD1.

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255). LOD0/LOD1: parts 0-4, lamps 2-9,
glass 32, 33 and 35. LOD2: part 0, lamps 3-9 (no 2, see Lamps), glass 32,
33 and 35. LOD3: part 0 and paint only. The bumpers, the moulding and the
sills, the grille, the cowl, the mirrors, the arch liners, the door
handles at the rear, the lamps, the glass and the plates are unpainted
(B 0).

## Lamps

15 lenses, measured from LOD0:

| Group | Id | Lenses | Lit | Where |
| --- | --- | --- | --- | --- |
| `high_beam` | 8 | 2 | white | headlamp, inner part (0.11 x 0.24) |
| `low_beam` | 7 | 2 | white | headlamp, outer part (0.22 x 0.26) |
| `daytime` | 9 | 2 | white | one straight strip over both beams (0.30 x 0.08) |
| `indicator_left`, `_right` | 4, 5 | 4 | amber | the headlamp's outer upright (0.15 x 0.31); the tail lamp's middle cell (0.10 x 0.14) |
| `tail_brake` | 3 | 2 | red | the tail lamp's top cell (0.10 x 0.14) |
| `reverse` | 6 | 2 | white | the tail lamp's bottom cell (0.10 x 0.20) |
| `brake` | 2 | 1 | red | over the rear doors, centre line (0.26 x 0.075, at 2.46) |

The tail lamps are uprights 0.10 wide and 0.48 tall on the corners, from
0.92 to 1.40. Unlit pictures at 224 texels/m: a projector and a fluted
reflector behind clear lenses under the strip, a ribbed amber upright,
three plain ribbed cells at the rear, a row of dots in the stop lamp. No
side repeater, no fog lamps, no markers. LOD0 and LOD1 carry every lamp
face. LOD2 keeps ids 3-9 on flat faces inside the same lens rectangles
(its rear lamp is one cell cut in three, its headlamp one row cut at the
strip's line); it has no stop lamp (id 2): the lens lies on the roof's
roll over the doors, between two stations LOD2 does not keep (the
validator's one accepted WARN; a flat face inside that rectangle would
need both, about 16 triangles of the tier's 2 spare). LOD3 has none.

## Glass

Groups 32 windscreen (1.60 m2), 33 the cab's door windows (1.14, both
sides), 35 the rear doors' two panes (0.77). No load-area windows.
Separate faces on their own UV islands; LOD2's windscreen runs pillar to
pillar, and nothing merges on the sides (one pane a side already).
Measured over the glass texels: sRGB 48 mean, roughness 0.078, metallic 0.

### Glazing treatment

Departure from `glazing.rooms()`, as the Vehicles contract states:
`car_atlas.vehicle_glass()` paints each pane neutral dark with a gentle
falloff toward the pane's foot, a per-pane level and glazing's grain. The
windscreen and the rear panes carry a printed black band round their
edge; it is still glass (same ids, texels, gloss and emission). The cab
windows have a black rubber seal drawn round them on the door. The
emission's cabin is `glazing.night_rooms()` at 0.25 on the glass texels.

## Paint

Painted panels (B = 1) are neutral grey 228 sRGB before wear: the panel
field (the area-weighted median of the painted texels, LOD0 and LOD1)
measures 0.761 linear. The area-weighted painted mean per tier, linear:
LOD0 0.737, LOD1 0.734 (-0.4 %), LOD2 0.714 (-3.2 %), LOD3 0.709 (-3.8 %).
Drawn on the paint: the cab doors' and the sliding door's shut lines, the
left wall's joint with the tail's pillar, the roof's seam along the
shoulder and the cab roof's joint, the bonnet's shut lines, the rear
doors' split and edges, the handles, the filler flap behind the left cab
door, a pressed line under the waist, and the three recesses a side as
relief alone. Unpainted: the bumpers, the moulding and the sills (matt
black, sRGB 40), the grille (plain slats in a dark grey frame) and the
intake in the bumper, the cowl and its wipers, the mirrors, the rear
doors' two upright handles and their hinges' drawn blocks (black under
any paint), lamps, glass and plates. Plates are blank white 0.52 x 0.11,
unpainted: the front one in the bumper at 0.49-0.60, the rear one on the
left door at 0.715-0.825. The preview multiplies the paint by linear
(0.7305, 0.7305, 0.7011), white sRGB (222, 222, 218).

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| LOD0 | 2,382 | 3,500 |
| LOD1 | 938 | 1,000 |
| LOD2 | 258 | 260 |
| LOD3 | 40 | 40 |

LOD0 is well under its ceiling: the walls and the roof are flat between
few stations, and nothing was added to fill it. The triangles go to the
nose (four stations and the front grid), the tail's grid,
the 14-sided arch cuts and liners, four 16-sided wheels and the mirrors.
LOD1 keeps 8 stations on 11 rows, end grids thinned strip by strip, 5-sided
arches, 8-sided wheels and the mirrors as one prism on one arm; about 64
of its triangles are the vertices the thinned strips leave on their
neighbours' edges. LOD2 keeps five stations (nose, cowl, header, the cab's
rear edge, tail) on six rows, the wheels as two bars, no mirrors. LOD3 is
the side profile of eleven points extruded across the width: bonnet,
screen, the roof's rise to 2.56 and the upright tail, its under band black
to 0.54.

## LOD review

Switches as the contract's: LOD1 from 30 m, LOD2 from 100 m, LOD3 from
400 m, for a 1080p screen at a 75 degree vertical field of view (the van
is about 149 px long at 30 m, 45 at 100 m, 11 at 400 m). Reviewed on the
review sheet's tier rows (the four tiers side by side at 30, 100 and
400 m, in red) and on frames of each adjacent pair at each switch from the
front and rear three-quarter and the side, the same camera and light, in
the preview's white:
- LOD0 to LOD1 at 30 m: outline and brightness hold in all three views;
  the black band, the lamps, the panes and the recesses read the same. The
  mirrors lose their second arm and the nose its rounding in plan.
- LOD1 to LOD2 at 100 m: the mirrors, the wheel solids and the stop lamp
  go, the roof's crown flattens by 0.04 m (0.3 px); the wedge nose, the
  black band and the rear panes hold; no brightness jump.
- LOD2 to LOD3 at 400 m: 11 px long. The outline holds (wedge, flat roof,
  upright tail); LOD3's under band is one uniform black to 0.54, a little
  heavier than LOD2's band and wheels.

Beside `suv_compact` and `rigid_box_18t` at 30 and 100 m, one scale: the
van stands between them, a third longer and half as tall again as the
car, and reads as neither: one body from nose to tail, where the truck is
a cab and a box.

## Interior geometry

Validator hidden-surface test: LOD0 24/2,382 (1.0 %) and LOD1 11/938
(1.2 %): the mirror arms' ends inside the doors and the housings, closure
faces of separate closed solids, kept. LOD2 17/258 (6.6 %): the parts of
the two axle bars inside the body, kept (one bar per axle is cheaper than
two wheels). LOD3 0. No seats, no bulkhead, no interior.

## Known simplifications

Textured, not modelled: the three recesses a side (10 mm deep in the
height channel), panel gaps, the sliding door's track, handles, the window
seals, the grille's slats and the intake, the wipers on the cowl, the
filler flap, the roof's ribs, the rear doors' hinges. The mirror housings
are plain prisms. No side repeaters, no step in the rear bumper, no tow
eye, tailpipe, brake discs or tread. Glass is opaque; the load area has no
windows and no roof vent. LOD1's mirrors are one prism on one arm. LOD2
has no mirrors, no stop lamp (Lamps) and a windscreen from pillar to
pillar; its wheels are pictures on its side faces over two axle bars. The
body's density is 96 texels/m, so the shut lines and the handles are soft
within a few metres.

## Texture set

One 1024 atlas at 96 texels/m on the body: albedo `plain`, ORM, normal,
emission and `glass_texels.png`, all 1024, no alpha; five unique textures,
four shipped. The layout is the kit's (`van_shape.py`, `R_*`): both sides
unmirrored (s, z) at 576 x 254, so the sliding door is on the right wall
alone; top mirrored (s, |x|); front and rear mirrored (|x|, z); glass on its own islands; lenses on rects
packed from LOD0's lens extents at 224 texels/m, left and right sharing
one; plate, wheel face (251 texels/m), tread, mirror and under-body
patches, and LOD3's three uniform 64 px blocks. Every tier's faces are
mapped by the same projections, so the tiers share the artwork.
Deviations: 96 texels/m is between a car's 128 and a truck's 64, the most
a 5.95 m side takes on the sheet; uniform patches carry no density; the
nose's leaning faces stretch up to 1.4x in their projection. Painted with
`scripts/atlas.py` at SS 4. Heights for the normal map: the recesses
-10 mm over a 35 mm bevel, panel gaps -4 mm, the moulding +6 mm, the
pressed line -3 mm, the track -8 mm, handle scoops -10 mm under grips
+10 mm, the roof's ribs +7 mm, the hinges +10 mm, grille slats +4 mm over
-6 mm, the window seal +3 mm; glass and lens faces flat. The black trim is
carried one texel up onto the paint over it, so a slanted trim edge finds
no half-light texel. The grown trim and glass outlines are filled whole
(`grow_exact`): the kit's default left a strip inside one edge of each
cell to the neighbour's trim, which showed as a ragged foot under the
grille and a ragged intake slot; slivers under a texel wide at the
intake cells' joints are tidied before its frame is drawn. The bumper's
uniform patch (32 px) is toned to the island's black beside it (sRGB 43
to 45), so the strip's joints do not show. One bonnet gap is drawn, on
the top island, from wing to wing; nothing is drawn over the grille's
head and the lamps. Weathering through `scripts/weathering.py` at the
moderate level (the kit's: road film falling off above the sills, spray
behind each wheel, dust on the lower tail), resolved neutral so the paint
stays neutral.

### Mip review

`scripts/review_atlas_mips.py` at mips 4 and 6, rendered with
`review_asset.py` on LOD1 and LOD2 (mip 4) and LOD2 and LOD3 (mip 6) from
the exported tiers, front oblique and rear, 75 degrees, at 10 m, and
measured on the tiers' own UVs (mean albedo sRGB under each face group):
no lamp red or amber bleeds into the paint, and the glass stays dark
inside its parts (windscreen texels 49 at both mips). At mip 4 the black
trim stays dark on LOD1 (46 to 60) and on LOD2 but its rear bumper (47 to
95), and the paint holds (219 to 220). At mip 6 LOD2's trim greys toward
the paint (to 85-167); mip 6 belongs beyond 400 m, where LOD3 is shown,
and LOD3 samples a 10 px spot in the middle of each uniform 64 px block:
unchanged at mip 4 (paint 219, under band 24, screen 47), and at mip 6
the under band holds (28) while the paint falls to 200 and the screen
rises to 91. Consumer filtering is pending.

## Variant list

`plain` (paint true): the neutral grey panels the consumer paints. One
variant; no livery.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 van_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree.

## Review status

Done here: the validator (0 FAIL; WARN: LOD2 has no stop lamp, see Lamps);
every tier's solids closed and wound outward with positive signed volume
(LOD0 11 solids, LOD1 9, LOD2 3, LOD3 1; welded export, each directed edge
met once by its reverse); far-tier lamp faces against LOD0's lens
rectangles; every lens's facing; two critique rounds and a finishing pass
on side, front and rear three-quarter renders, with close-ups of the nose,
the cab's pillar and the tail's plate for stretched texture (Revision
log); the review sheet looked at (views, wheels turned 35 degrees either
way, every lamp group, the night set, the cabin, the ids, white, dark grey
and red paint, the tiers at 30, 100 and 400 m, the 1.8 m figure and the
bay); frames of each adjacent tier pair at each switch; frames beside
`suv_compact` and `rigid_box_18t` at 30 and 100 m; the mip review. A
generic composite: no badge, centre mark or signature shape.

Pending in the consumer: tier switching and screen-size thresholds, texture
filtering and compression, paint multiplication through B, lamp and cabin
lighting from the ids, wheel spin and steer.

## Tooling versions

Blender 5.3.1, headless (`--background`); the MCP addon was not used for
this asset.

## Revision log

- 2026-12-22, second round, the nose: the second bonnet edge painted
  across the grille's head and over the lamps, which stopped short of the
  corner, is removed (one bonnet gap remains, on the top island); the
  grille's foot and the intake slot are clean (grown outlines filled
  whole, slats moved off the foot rail); the bumper's upper edge under
  the posts and the lamps is a mesh edge over a uniform patch instead of
  a stepped line of texels. Triangles, bounds, wheels, doors, ids and
  lenses unchanged.
- 2026-12-22, finishing pass: the black trim carried one texel onto the
  paint (a dashed light line had run along the cab doors' foot and the
  bumpers' slanted edges); the rear doors' outer edges moved 0.087 m
  inboard, to a 1.55 m opening between the corner pillars.
- 2026-12-22, second pass: the headlamps enlarged (their foot 30 mm
  lower, their inner edge 35 mm nearer the grille, leaving a painted post
  between); both rear door handles made black uprights (one had been
  paint-coloured); LOD2's daytime strip brought inside LOD0's lens; LOD3's
  black under band lowered from 0.62 to 0.54, since it read heavier than
  the nearer tiers' band at 400 m.
- 2026-12-22, first pass: the black lower band, which reached nearly to
  the wheels' tops and made the van two-tone, lowered to a moulding ending
  at 0.52 (the bumpers stay taller); a black strip at mid height dropped
  for that moulding joined to the sill, unpainted rows on every tier; the
  cab window's sill dipped toward its front corner, where it had been a
  plain triangle with a sharp point, and the door's front line led to that
  corner; the front plate's cell widened so its recess closes; the rear
  door handles given their cells' full height.
