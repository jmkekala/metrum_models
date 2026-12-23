# vastapainotrukki_pysakoity

## Style brief

A works yard's electric counterbalance forklift, standing parked as scenery
(*pysäköity*, parked): straight, its forks set down on the paving, its seat
empty. A static copy of `vehicles/forklift/vastapainotrukki` of this catalog,
in the muted yellow of its preview under grey yard dust. The vehicle's notes
describe the truck; these describe the copy.

## Category and secondary use

`buildings/industrial/`, as part of a works', a builders' merchant's or a
shop's goods yard. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
textures are 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 1.19 × 3.60 m |
| Height | 2.22 m |
| Sidecar's footprint | the outline from above, 12 points, 3.6 m² of the bounds' 4.3 |

The drive wheels give the width, the forks 1.10 m of the depth. The footprint
takes in every part in steps along each side: the forks as one strip 0.665 m
wide, the drive wheels at 1.19 m, the body behind them at 1.13 m.

## Story height

n/a: a machine has no storey.

## Door leaf height

n/a: no door; the cab is open on both sides.

## Window sills

n/a: no window. Against a 1.8 m figure: the hood's top is at 1.00 m, the seat
back's top at 1.53 m, the overhead guard's underside at 2.06 m and its top at
2.12 m; the beacon reaches 2.22 m.

## Eave overhang

None: no roof but the guard's open slats.

## Construction

`scripts/parked_copy.py` makes the copy from the vehicle's exported files;
`build.py` names the vehicle, the tiers it gives and the variant.

- **Frame:** the forks toward -Y. The pivot is the centre of the plan on the
  ground, which is the vehicle's own origin.
- **Mesh:** one mesh of disjoint closed solids, welded by position, with the
  vehicle's own corner normals. Wheels, inner mast, fork carriage and lamps are
  plain faces of it; no `COLOR_0`.
- **Pose:** the vehicle's exported one: straight, the lift down. The vehicle
  carries its forks 15 mm over the ground; the copy sets them down by moving
  every vertex up to 20 mm high to the ground, on every tier. Nothing else of
  the truck is that low but the tyres' feet.
- **Tiers:** `LOD0` and `LOD1` are the vehicle's `LOD0`, `LOD2` is its `LOD1`,
  `LOD3` is its `LOD2`. A 3.6 m piece changes tier at about 6.5, 14 and 29 m,
  where the vehicle's own tiers, made for 30, 100 and 400 m, are too coarse:
  10-sided wheels and a disc for a steering wheel would show at 6.5 m. So the
  first switch changes nothing, and the vehicle's `LOD3`, five boxes, is not
  used.
- **The cab** is open and its seat, steering wheel and dash are modelled, so
  nothing fills it as a dark block on any tier.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,336 | 12,000 |
| `LOD1` | 2,336 | 4,000 |
| `LOD2` | 1,192 | 1,500 |
| `LOD3` | 318 | 500 |

Far under a building's ceilings at `LOD0`: the count is the vehicle's, whose
class allows 4,000.

## LOD review

Perspective, 1920×1080, 75° vertical FOV, noon sun, Cycles on the CPU, 16
samples. The distances are 1.8, 4 and 8 times the 3.6 m length, where a
consumer switching by screen size changes tier; the catalog table's 35, 70 and
120 m are far beyond them for a piece this small and were not rendered. The
pixels that change by more than 24 levels, with the piece's own size in the
frame:

| Switch | Oblique | Rear oblique | Side | Front |
| --- | ---: | ---: | ---: | ---: |
| `LOD0` to `LOD1`, 6.5 m | none: one mesh | | | |
| `LOD1` to `LOD2`, 14.4 m | 377 of about 10,000 | 267 | 311 | 364 |
| `LOD2` to `LOD3`, 28.8 m | 741 of about 3,000 | 756 | 456 | 362 |

- `LOD2` has wheels of 10 sides, the counterweight on five rings, the steering
  wheel as a disc, and no levers, grab rail, lift rams or chains. At 14.4 m
  the changes are edge pixels; nothing goes that is seen against the body.
- `LOD3` is the largest step: the counterweight becomes a straight-sided
  block, the mast two uprights and a head tie, the carriage two bars without
  its backrest, the guard's five slats two wide ones, the seat's back a wedge;
  the steering wheel, mudguards and steps go. The outline, the open cab, the
  open roof and its ladder shadow, the yellow and the dark hold. At 28.8 m the
  truck is about 88 px long.
- Near views of `LOD0` at 3 m and 15 m, from the front and rear quarters, the
  side and above, and at 6.5 m against the light and in shade.

## Interior geometry

The validator's sampled test counts 6–8 % of the triangles as hidden on every
tier (`LOD0` 174 of 2,336). They are the faces with which the vehicle's solids
stand 2 mm from one another, under the hood and the cowl and between the
mast's channels, kept because the solids are closed one by one.

## Known simplifications

- What the vehicle leaves out, the copy leaves out: no driver, pedals, hoses
  or steering axle; tyre tread, the hood's louvres, the counterweight's grille
  and the dash's instruments are in the textures.
- The lamps are unlit and cannot be lit.
- No recess at grade, roof or chimney, so no floor slab, downpipe or roof
  safety equipment.

## Texture set

- **Files:** three 1024² PNGs: one albedo, one ORM and one normal map, shared
  by every tier.
- **Layout:** only the texels the truck's faces sample are kept, as 28 islands
  that cover 34 % of the sheet, packed at the vehicle's own density with 16
  texels between them. Every other texel takes its nearest island's edge, in
  all three maps.
- **Density:** the vehicle's, unchanged: half of the surface has 148 texels/m
  or more, a quarter 230 or more; the pictures run from 202 on the hood's top
  to 270 on the dash and the wheel faces. A quarter has under 58: plain bars
  and plates, each on a flat patch without a picture. Above the catalog's 64
  texels/m, as a vehicle's atlas is.
- **Paint:** the vehicle's `preview_paint`, (0.55, 0.33, 0.05) linear,
  multiplied onto the texels of the painted faces. Painted and unpainted faces
  share no texel. Measured: about (171, 135, 54) sRGB in the median.
- **Painting, weathering and relief** are the vehicle's: 4 × 4 samples, grey
  yard dust, panel seams 2 mm, louvres 10 mm, the grille 14 mm.
- **Mips:** level 2 on `LOD2` at 14.4 m and level 3 on `LOD3` at 28.8 m (75°,
  front and rear oblique) against the same frames unfiltered: at most one
  pixel changes by more than 16 levels, the mean by 0.8 or less. No colour
  leaks between islands.

## Glazing treatment

n/a: no glass.

## Variant list

- `yellow_paint`: a muted yellow. One variant: a yard's own truck, in the
  paint the moving one is shown in.

## Night lighting

None: a parked machine is unlit, by the rule for parked copies. No emission
map, so no `variants.png` either.

## Export

One material on every tier: albedo to base colour, ORM to metallic-roughness
and occlusion, normal map at scale 1, all external PNGs; no emission. glTF
binary, `+Y` up, modifiers applied, original textures kept, then the
placeholder image buffers removed (`scripts/asset_build.py`). Attributes:
position, normal and one UV set.

To rebuild, also after the vehicle has changed:

    python3 build.py export
    blender --background --python build.py

The first line packs and paints the textures, the second builds the tiers, the
preview and the sidecar, and refuses textures made from other vehicle files.
`-- facts` after the second writes the sidecar alone.

## Review status

Done here: the six views, the near views, the tier pairs and mips above, the
validator (0 FAIL).

Pending: the sidecar's `source.dirty` is true until it is rewritten from a
committed tree. In the consumer: tier switching, texture compression and
filtering, the truck's footing on uneven ground.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3 with numpy,
scipy and Pillow for the textures.
