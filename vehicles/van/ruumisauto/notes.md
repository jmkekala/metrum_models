# ruumisauto

## Style brief

A Finnish funeral director's hearse of about 2016-2020: a long estate
conversion, not a van. An estate car's nose, bonnet and windscreen, one
front door a side, and behind the windscreen header a roof that sweeps up
in one convex curve into a tall rounded load body. One big window a side
over the load space, its upper rear corner cut, with a broad painted pillar
between it and the front door's window; a rear hatch with its own glass,
and slim red lamps up the tail's corners beside that glass. Pale grey
curtains hang behind the load panes and the hatch glass, drawn back to the
panes' ends under a pelmet. One quiet bright trim line runs along the
window foot from the front door to the rear pillar. A generic composite
with no recognisable make: no badge, name, cross or lettering; its own
face (an upright bright-framed grille of plain horizontal slats, slim
headlamps with amber outer ends, daytime lamp blades in the bumper, a
square-mesh intake) and its own tail. Clean and cared for, with the kit's
moderate road film on the lower body. Decided by the owner on 2026-12-23;
the consumer paints it black or dark grey.

## Body class

`van`, box 6.00 x 2.10 x 2.70 m, mirrors 0.25 m a side.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 5.80 | 5.800 |
| Width without mirrors | 1.90 | 1.900 |
| Width with mirrors | 2.40 max | 2.148 (0.124 a side) |
| Height | 1.88 | 1.881 over the aerial fin (roof 1.870) |
| Wheelbase | about 3.80 | 3.800 |
| Track | n/a | 1.630 |
| Front / rear overhang | n/a | 0.950 / 1.050 |
| Wheel radius / tyre width | n/a | 0.335 / 0.235 (0.237 over the rim lip) |
| Ground clearance (lowest body point) | n/a | 0.185 (front lip) |

Belt 0.80 at the nose rising to about 1.10 at the tail. The roof leaves
the windscreen header at 1.45 m (s 2.23 from the front bumper), passes
1.69 at s 2.75 and 1.85 at s 3.40, peaks at 1.87 over the load space and
falls to 1.84 at the tail. Door pane head 1.40, load pane head 1.63. Beside the 1.8 m
figure the roof comes just over its head; the belt is at its hip.

### Doors

Three in the sidecar, from the shut lines the atlas draws (`DOOR_S` and
`HATCH_X` in `ruumisauto_atlas.py`), each centre at ground level: the two
front doors s 1.50-2.70 (1.20 wide) on the plan box's sides at |x| 0.95,
and the rear hatch, row `cargo`, 1.40 wide between its cut lines, on the
plan box's rear. `cargo` is the load space: x -0.74 to 0.74, 0.66 to
1.68 high, 2.60 long from 0.25 m inside the rear bumper's line, door
`rear`.

## Construction

`ruumisauto_shape.py` holds the shape as data for `scripts/car_kit.py`
(unchanged): the side rows SB, S1-S5 and SH (belt) under the glass rows GB
and GT and the roof rows, lofted through stations F0 (the front cap's
edge), FR, F1-F4, CW (cowl), A1, HD (header), H1, B1, B2, B3, C1, X1, D0,
D1, RL, RK, RG and R0 (the rear cap's edge), with a rounded cap at each
end. `build.py` hands it to `car_kit.Build`; `ruumisauto_atlas.py` paints
the same face lists. Front toward Blender `-Y`; the origin on the ground
at the centre of the plan box.

- Pieces: the body (one closed shell), two mirrors (closed, on sail
  patches), four wheels, and on `LOD0` a small aerial fin at the roof's
  end (a closed solid standing on the roof).
- The door pane (B1 2.62) and the load pane (B2 3.00 to D1 5.27) are cells
  of the glass rows; the broad pillar between them is painted cells of the
  same rows. The load pane's upper rear corner is cut by ending the glass
  head at D0 (5.10) while its foot runs on to 5.27.
- The tail: GT climbs from the load pane's upper rear corner to the tail's
  upper corner and comes down the tail as the lamps' outer edge; GB keeps
  to the belt, so the rear pillar's side is one even band and no face of it
  fans from a point on the belt. The strip between GT and the hatch glass
  is the tail lamp, a tube-cell rule on every tier that has lamps. The
  hatch glass is the roof rows' last segment (RG to R0); the strip over it
  carries the stop lamp.
- Lamp faces on the caps are cells of the cap grid named by rule
  (`CAP_CELLS`): headlamp cells between the S5 row and the bonnet's edge,
  daytime blades and rear bumper strips as bands stacked inside a bumper
  cell. Glass and lamp cells are separate faces, unpainted.
- The bright trim line is a row of cells 24 mm high over the belt (GB
  lifted), on a uniform bright patch of the atlas; `LOD0` only.
- Authored corner normals (`SMOOTH_NORMALS`) on the rear quarter's
  rounding, `LOD0` and `LOD1`: the roof's and the pillar's turn into the
  tail shade as one surface. `car_kit.Build.check_smoothed()` passes (at
  most 0.0003 off after the join).

## Wheels

Four parts (front left/right steering, rear left/right), radius 0.335,
width 0.235, each a closed solid with its origin at the wheel centre and a
tread corner at the very bottom. `LOD0`: 16 sides, a revolved profile with
a rim lip and a dished face; `LOD1`: 8-sided prisms with the same picture;
`LOD2`: each axle one prism through the body (part 0). One wheel face
picture for all four: ten slim silver spokes over dark openings, a hub
with nuts. No twin. Arch radius 0.415; with the front wheels turned 35
degrees either way the nearest body triangle is 26.6 mm away on `LOD0`
and `LOD1` (validator).

## Ids

`COLOR_0` normalised UNSIGNED_BYTE VEC4 on every tier (validator: whole
ids, one R, G and B per triangle, A 255, lamps and glass unpainted body).
`LOD0`/`LOD1`: parts 0-4, lamps 2, 3, 4, 5, 6, 7, 8, 9, glass 32, 33, 35,
38. `LOD2`: part 0, lamps 3-9 (no 2, see Lamps), glass 32, 33, 35 with the
side glass as bands tagged 33. `LOD3`: part 0 and paint only.

## Lamps

Seventeen lenses in the sidecar, measured from `LOD0`; every pair mirrors
within 1 mm.

| Id | Group | Lenses | Colour | Where, size (m) |
| --- | --- | --- | --- | --- |
| 2 | `brake` | 1 | red | high-mounted, on the centre line over the hatch glass, 0.40 x 0.06 at 1.76 high |
| 3 | `tail_brake` | 2 | red | blades up the tail's corners beside the hatch glass, 0.094 x 0.70, from about 1.05 to 1.71 high |
| 4, 5 | `indicator_left`, `_right` | 3 a side | amber | the headlamp's outer end on the wing, 0.28 x 0.15; the rear bumper strip's outer part, 0.14 x 0.06; the mirror's repeater |
| 6 | `reverse` | 2 | white | the rear bumper strip's inner part, 0.16 x 0.06 |
| 7 | `low_beam` | 2 | white | the headlamp's outer cell, 0.17 x 0.15 |
| 8 | `high_beam` | 2 | white | the headlamp's inner cell, 0.29 x 0.15 |
| 9 | `daytime` | 2 | white | a blade in the bumper under each headlamp, 0.29 x 0.05 |

Low beam, high beam and the indicator are separate faces inside one
headlamp unit; the headlamp faces lean back with the nose (facing about
0.6 up, 0.7-0.8 forward), their sidecar position `front`. No fog lamps,
plate lamp, beacon or markers.

`LOD0` carries every face. `LOD1` carries every lens; its front indicator
is the cap's corner cell alone, without the end on the wing: `LOD1` has no
station there, and a tip cut from its long first side cell would lie about
2 mm outside `LOD0`'s lens rectangle. `LOD2` keeps 3, 4, 5, 6, 7, 8 and 9
on flat faces inside the same lens rectangles (24 faces, validator) and
drops the high-mounted brake lamp 2: the kit gives that lamp shares on
`LOD0` and `LOD1` only, as on the catalog's other kit cars, so the
validator's `LOD2` presence line for id 2 is a WARN here too. `LOD3` has
none.

## Glass

| Id | Group | Area (m2) |
| --- | --- | --- |
| 32 | `glass_windscreen` | 1.310 |
| 33 | `glass_front_side` | 0.469 (both doors) |
| 35 | `glass_rear` | 0.872 (the hatch) |
| 38 | `glass_saloon` | 2.621 (both load panes) |

Opaque. Measured over all 141,331 glass texels: mean sRGB 55 (validator's
band 40-78), roughness 0.078, metallic 0. The windscreen and the door
panes are the kit's plain dark glass (mean sRGB about 50), darker at the
foot, with a black printed band at the edge of the windscreen and the
hatch glass. Lit cabin level 0.25 of `glazing.night_rooms()`, neutral, on
every glass texel (validator: every one lit). `LOD2` merge: the door panes
and the load pane are bands tagged 33 (38 goes with the merge); 32 and 35
keep their ids. `LOD3`'s glass is in the texture.

### Curtains

The kit paints every pane plain dark and has no hook for a pane's
picture, so the curtains are the generator's own last step
(`curtains()` in `ruumisauto_atlas.py`): it repaints only the glass texels
of the load panes and the hatch glass in the exported albedo, as cloth
seen through dark glass. A drape at each end of the pane (0.62 m wide at
the head narrowing to 0.30 at the foot on the load panes, 0.30 to 0.16 on
the hatch), folds at a 0.085 m pitch, a pelmet 0.07 m deep under the
pane's head; the middle of each pane stays plain dark. Neutral grey,
sRGB 51 to 69 on the 19,706 repainted texels, inside the 45-70 band; the
load panes average sRGB 56. The printed band at the hatch glass's edge is
left alone. ORM, emission and `glass_texels.png` are the kit's, so
roughness and the lit cabin are those of plain glass. The folds read from
the catalog preview's distance and in the close views; at 30 m they are a
slightly lighter end to each pane.

## Paint

Painted: every body panel (bonnet, wings, doors, pillars, roof, load body,
hatch, bumpers above the lip), the mirror caps and the aerial fin,
B 255. Unpainted: glass, lamps, the grille and the intake, the black
bumper lips and sill trim, the bright trim line, plates, wheels, arches
and the under-body. Panel field (area-weighted median of the painted
texels) 0.761 linear on `LOD0` and `LOD1` (band 0.70-0.80); painted mean
`LOD0` 0.731, `LOD1` 0.725 (-0.7 %), `LOD2` 0.688 (-5.9 %), `LOD3` 0.716
(-2.1 %). Painted faces neutral (mean chroma 0.1). Plates blank white:
front 0.52 x 0.11 under the grille, rear on the hatch. No body colour is
baked; `preview_paint` is near black, linear (0.0130, 0.0130, 0.0144),
about sRGB 30, 30, 32.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | --- | --- |
| `LOD0` | 2,890 | 3,500 |
| `LOD1` | 986 | 1,000 |
| `LOD2` | 260 | 260 |
| `LOD3` | 40 | 40 |

`LOD0`: the body 1,906, four wheels 188 each, two mirrors 112 each, the
fin 8.
`LOD1` drops the stations FR, F1-F4, A1, H1 and C1, the side rows S2 and
S3, half the cap columns and the fin; wheels 8 sides. `LOD2` keeps eight
stations and the rows S1, SH, GT and RE; its front cap has three rows and
its rear cap two, the mirrors go, the wheels are two prisms. `LOD3` is an
11-point side profile extruded across the width.

## LOD review

Switches as the class's table: `LOD1` from 30 m, `LOD2` from 100 m, `LOD3`
from 400 m (1080p, 75 degree vertical FOV: 143, 43 and 11 px long). The
review sheet shows the four tiers side by side at those distances in red
paint. `LOD1` against `LOD0` at 30 m: the silhouette, the roof sweep, the
panes, the pillar and every lamp hold; the trim line, the fin and the
indicator's end on the wing go. `LOD2` at 100 m: the roof sweep is three
segments, the intake is paint, the rear bumper ledge is merged into one
face, the stop lamp is gone; body and glass masses match. `LOD3` at 400 m
is the side profile with the glass in the texture. `LOD1` and `LOD2` were
also viewed near (nose and tail three-quarter) for holes and wrong faces:
none. Height by tier: 1.881, 1.861, 1.840, 1.850; every tier has `LOD0`'s
plan box (validator).

## Interior geometry

One closed shell with no interior. Validator's hidden-surface sample:
`LOD0` 2 of 2,890 triangles (the roof under the fin's foot), `LOD1` 0,
`LOD2` 21 of 260 (the axle prisms' parts inside the body and the body's
faces they cover, kept so each solid stays closed), `LOD3` 0. Every loose
solid of every tier is closed with a positive volume (body 11.84 m3 on
`LOD0`).

## Known simplifications

- No interior, coffin deck or see-through glass; the curtains are paint.
- Shut lines, the hatch's cut lines, the handle, the filler flap, the
  bonnet's lines, wipers, grille slats and intake mesh are painted with
  height for the normal map, not modelled.
- The bright trim line is flat cells on `LOD0` only; from `LOD1` it is
  body colour.
- The grille is upright with texel-aligned slats, so its edges stay
  straight at 100 texels/m; a slanted outline would stair-step.
- One sliding or side load door is not drawn: the load space opens at the
  rear only.
- No roof rails, landau bars, flag holders or lettering.
- The high-mounted brake lamp is not on `LOD2` (Lamps).
- At about 1 m the rear upper corner shows a faint facet line in its
  highlight where the roof's rounding meets the tail; it is not visible
  from the catalog preview's distance.

## Texture set

One 1024 atlas: albedo `plain`, ORM, normal and emission, all 1024 RGB,
no alpha, and `glass_texels.png` (1024, grey, not shipped). The body's
projected islands are at 100 texels/m (`PPM`): a 5.8 m side does not fit
the kit's layout at a car's 128. Denser: the lamp rects at 170 texels/m
(`LENS_PPM`, each centred in its own 128 x 136 cell, left and right
sharing one, mirrored) and the wheel face at about 263 texels/m
(176 x 176, shared by all four wheels). Islands: both sides unmirrored,
the top mirrored, front and rear mirrored, glass on its own islands (side
panes, `LOD2`'s band, windscreen, hatch), plate, tread, mirror glass,
uniform patches for the sail, the bright trim, flat paint, the under-body
and `LOD3`'s three 64-texel blocks (paint, glass, under-body). Every tier
is mapped by the same projections, so the tiers share the artwork.
Painted with `scripts/atlas.py` at SS 4 through `scripts/car_atlas.py`;
heights for the normal map: panel gaps and shut lines sunk, the grille
-8 mm behind a +3 mm bright frame with +2 mm slats, the intake's mesh, the
handle and plate holders raised a few mm; glass and lenses flat. Weathering
through `scripts/weathering.py` by the kit at its moderate level (road
film on the lower body, spray behind the wheels), neutral so the paint
stays neutral. Four unique textures, 1024 each.

### Mip review

`scripts/review_atlas_mips.py` at mips 2, 3 and 4, rendered from the
exported tiers with `review_asset.py --texture-dir` (Cycles on the CPU,
75 degree FOV; front, oblique and rear): `LOD0` and `LOD1` at 30 m on
mip 2, `LOD2` at 100 m on mips 3 and 4, `LOD3` at 400 m on mip 4. In the
set looked at (all four tiers, shipped grey paint) the panes stay dark and
apart from the paint, no lamp red or amber bleeds into the panels, the
grille stays a dark block and the plates stay light. The curtains' folds
average into the pane at mip 2 and beyond. Consumer filtering is pending.

## Variant list

`plain` (paint true): the only variant; the consumer paints the body
black or dark grey.

## Export

Every tier: one mesh, one material (albedo to base colour, ORM to
roughness/metallic and occlusion, normal map at scale 1, emission bound
with factor 0), external PNGs with no `bufferView`, `COLOR_0` as exact
bytes, no other attribute; `asset_build` export options (yup, selection
only, keep originals, apply, Draco and meshopt off). Rebuild:

    python3 ruumisauto_atlas.py export
    blender --background --python build.py

`build.py -- facts` rewrites the sidecar alone from a committed tree.

## Review status

Done here: validator at `vehicle_van` (0 FAIL; WARN for `LOD2`'s brake
lamp, and for `source.dirty` until the tree is committed); every loose
solid of every tier closed and facing outward (signed volumes); the
review sheet (`scripts/review_vehicle.py`): side, front, rear, top,
three-quarter, steered wheels, each lamp group, the night set, the cabin,
ids, white, dark grey and red paint, tiers at 30, 100 and 400 m; close
views of `LOD0` in near-black paint (nose three-quarter, head-on, low and
from above; tail three-quarter, from behind and from above; both pillars;
the side; the rear upper corner at three distances), with two critique
rounds against the brief (the grille made upright and framed, the roof a
convex sweep, the trim line's end, the rear pillar's rows); `LOD1` and
`LOD2` near; the mip set above; the hearse beside the catalog's compact
estate and a 1.8 m figure in near-black paint. Pending in the consumer:
runtime LOD switching and mip filtering, lamp intensities and cabin
lighting, black and dark grey paint on the real shader, tangents for the
normal map, performance.

## Tooling versions

Blender 5.3.1, headless (`--background`); the MCP addon was not used for
this asset.
