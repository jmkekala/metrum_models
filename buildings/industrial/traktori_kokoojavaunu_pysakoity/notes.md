# traktori_kokoojavaunu_pysakoity

## Style brief

The peat works' tractor on twin tyres with its harvester wagon, standing
coupled and straight on the works lot as scenery (*pysäköity*, parked). A
static copy of two vehicles of this catalog,
`vehicles/tractor/suotraktori` and
`vehicles/harvester_wagon/turpeen_kokoojavaunu`, in the paints of their
previews: blue-grey and green, under the brown dust of the bog. Their notes
describe the machines; these describe the copy.

## Category and secondary use

`buildings/industrial/`, as part of a peat works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
textures are 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 4.02 × 14.60 m |
| Height | 4.45 m; 4.40 at `LOD3` |
| Sidecar's footprint | the outline from above, 46 points, 43 m² of the bounds' 59 |

The footprint takes in every part, overhanging ones too, in steps along each
side: nothing of the machines stands outside it.

## Story height

n/a: a machine has no storey.

## Door leaf height

n/a: no door is stated. The cab's doors are painted on, as on the vehicle.

## Window sills

n/a: no window but the cab's. The size is read against a 1.8 m figure: the
tractor's rear tyres are about shoulder height, its roof at 3.1 m.

## Eave overhang

None: no roof.

## Construction

`scripts/parked_copy.py` makes the copy from the vehicles' exported files;
`build.py` names the two vehicles, the tiers they give and the variant.

- **Frame:** the tractor's nose toward -Y. The wagon's eye is on the tractor's
  tow, straight. The pivot is the centre of the pair's plan on the ground, 4.40 m
  behind the tractor's own origin.
- **Mesh:** one mesh of disjoint closed solids, welded by position, with the
  vehicles' own corner normals. Wheels, lamps and glass are plain faces of it;
  no `COLOR_0`. The two machines keep 5 mm or more between them on every tier,
  which the build checks.
- **Tiers:** which of its own tiers each vehicle gives:

| Tier | Tractor | Wagon |
| --- | --- | --- |
| `LOD0` | `LOD0` | `LOD0` |
| `LOD1` | `LOD1` | `LOD1` |
| `LOD2` | `LOD2` | `LOD1` |
| `LOD3` | `LOD2` | `LOD3` |

A building changes tier nearer than a vehicle and may have more triangles, so
the far tiers take finer ones where the ceilings allow. The tractor's own
`LOD3` is not used: it is a box that reaches into the wagon's drawbar.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,396 | 12,000 |
| `LOD1` | 2,388 | 4,000 |
| `LOD2` | 1,384 | 1,500 |
| `LOD3` | 392 | 500 |

The tractor takes 3,148, 1,336, 332 and 332 of them.

## LOD review

Perspective, 1920×1080, noon sun, Cycles. The distances at 75° are 1.8, 4 and 8
times the 14.6 m length; those at 50° are the catalog table's. The pixels that
change by more than 24 levels, the largest of the views:

| Switch | 75°, front, oblique, eye-level grazing | 50°, oblique and rear |
| --- | --- | --- |
| `LOD0` to `LOD1` | 487 px at 26 m | 752 px at 35 m |
| `LOD1` to `LOD2` | 250 px at 58 m | 456 px at 70 m |
| `LOD2` to `LOD3` | 238 px at 116 m | 537 px at 120 m |

- `LOD1` has wheels of fewer sides.
- `LOD2` joins each pair of the tractor's twin tyres into one block.
- `LOD3` drops the wagon's pickup and gauge wheels, and its bogie becomes one
  dark block. This is the biggest step, seen from the side below the body; the
  body, the conveyor and the whole tractor hold.

## Interior geometry

The validator's sampled test counts 8–13 % of the triangles as hidden on every
tier, under its limit. They are the faces with which the vehicles' solids stand
2 mm from one another (tank on frame, body on rails, hub on axle), kept because
the solids are closed one by one.

## Known simplifications

- What the vehicles leave out, the copy leaves out: no cab interior, hoses or
  drive shaft; tyre lugs, slats, posts and rails are in the textures.
- The lamps are unlit and cannot be lit.
- The wagon's pickup and gauge wheels hang 50–80 mm over the ground, as on the
  vehicle; they are not lowered for parking.
- The wagon stands on its drawbar's eye and wheels; the parking jack is up.
- No recess at grade, roof or chimney, so no floor slab, downpipe or roof safety
  equipment.

## Texture set

- **Files:** three 1024² PNGs: one albedo, one ORM and one normal map, shared by
  every tier.
- **Layout:** only the texels the machines' faces sample are kept, as 59 islands
  that cover 71 % of the sheet, packed at the vehicles' own density with 16
  texels between them. Every other texel takes its nearest island's edge, in all
  three maps.
- **Density:** unchanged by the packing. Half of the surface has 72 texels/m or
  more: wheels, wagon side and hood side 128, roof, belt and hood top 96, treads
  about 72 to 78. A quarter has under 22: plain frame parts, each a flat patch
  without a picture.
- **Paint:** the vehicles' `preview_paint`, (0.115, 0.185, 0.245) and
  (0.150, 0.185, 0.085) linear, multiplied onto the texels of the painted faces.
  Painted and unpainted faces share no texel. Measured in the middle:
  (83, 104, 118) and (94, 104, 71) sRGB.
- **Check:** points sampled on every tier's faces read the vehicle's texels times
  the paint within 0.5 of an 8-bit level, and its ORM and normal exactly.
- **Painting, weathering and relief** are the vehicles': 4 × 4 samples, settled
  peat dust, tyre lugs 22 mm, posts 30 mm, rails 20 mm, belt cleats 40 mm.
- **Mips:** level 3 on `LOD2` at 58 m and level 4 on `LOD3` at 116 m (75°,
  oblique and rear) against the same frames unfiltered: no pixel changes by more
  than 24 levels, the mean by 0.4 or less. No colour leaks between islands.

## Glazing treatment

The cab's glass as the vehicle has it: opaque, neutral dark, a little darker at
the foot of a pane, in place of `scripts/glazing.py`'s rooms, whose lit wall
reads as a stain on a windscreen. Base colour 42–71 per channel, mean
(52, 56, 60); roughness 0.08 in the median, 0.04–0.14 with its variation; metallic 0.

## Variant list

- `blue_green_paint`: blue-grey tractor, green wagon. One variant: the pair is
  this works' own machines, in the paints the moving ones are shown in.

## Night lighting

None: a parked machine is unlit, by the rule for parked copies. No emission map,
so no `variants.png` either.

## Export

One material on every tier: albedo to base colour, ORM to metallic-roughness and
occlusion, normal map at scale 1, all external PNGs; no emission. glTF binary,
`+Y` up, modifiers applied, original textures kept, then the placeholder image
buffers removed (`scripts/asset_build.py`). Attributes: position, normal and one
UV set.

To rebuild, also after either vehicle has changed:

    python3 build.py export
    blender --background --python build.py

The first line packs and paints the textures, the second builds the tiers, the
preview and the sidecar, and refuses textures made from other vehicle files.
`-- facts` after the second writes the sidecar alone.

## Review status

Done here: the six views, the tier pairs and mips above, the texel check, the
validator.

Pending in the consumer: tier switching, texture compression and filtering, the
machines' footing on uneven ground.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
