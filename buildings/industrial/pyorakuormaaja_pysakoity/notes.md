# pyorakuormaaja_pysakoity

## Style brief

The peat works' wheel loader, standing straight on the works lot as scenery
(*pysäköity*, parked), its big light-material bucket set down. A static copy of
`vehicles/wheel_loader/pyorakuormaaja` of this catalog, in the ochre yellow of
its preview under the brown dust of the bog. The vehicle's notes describe the
machine; these describe the copy.

## Category and secondary use

`buildings/industrial/`, as part of a peat works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
textures are 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 3.40 × 8.98 m |
| Height | 3.44 m |
| Sidecar's footprint | the outline from above, 40 points, 23 m² of the bounds' 31 |

The bucket gives the width. The footprint takes in every part, overhanging ones
too, in steps along each side: nothing of the machine stands outside it.

## Story height

n/a: a machine has no storey.

## Door leaf height

n/a: no door is stated. The cab's door is painted on, as on the vehicle.

## Window sills

n/a: no window but the cab's. Against a 1.8 m figure: the tyres stand 1.62 m
high, the cab's sill at 1.90 m.

## Eave overhang

None: no roof.

## Construction

`scripts/parked_copy.py` makes the copy from the vehicle's exported files;
`build.py` names the vehicle, the tiers it gives and the variant.

- **Frame:** the bucket toward -Y. The pivot is the centre of the plan on the
  ground, which is the vehicle's own origin.
- **Mesh:** one mesh of disjoint closed solids, welded by position, with the
  vehicle's own corner normals. Wheels, front frame, arms, bucket, lamps and
  glass are plain faces of it; no `COLOR_0`.
- **Pose:** the vehicle's exported one, straight, its bucket low. The vehicle
  carries the bucket 20 mm over the ground; the copy sets the underside down on
  it by moving every vertex up to 25 mm high to the ground, on every tier.
- **Tiers:** `LOD0` is the vehicle's `LOD0`, `LOD1` and `LOD2` are its `LOD1`,
  `LOD3` is its `LOD2`. A building changes tier nearer than a vehicle and may
  have more triangles. `LOD1` and `LOD2` are therefore the same mesh: the
  vehicle has nothing between its `LOD1` and `LOD2`, and at 36 m its `LOD2`
  would change up to 1,630 pixels by more than 24 levels. Its own `LOD3`, a few
  boxes for beyond 400 m, is not used.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,680 | 12,000 |
| `LOD1` | 1,488 | 4,000 |
| `LOD2` | 1,488 | 1,500 |
| `LOD3` | 380 | 500 |

## LOD review

Perspective, 1920×1080, noon sun, Cycles. The distances at 75° are 1.8, 4 and 8
times the 9 m length; those at 50° are the catalog table's. The pixels that
change by more than 24 levels, the largest of the views:

| Switch | 75°, front, oblique, eye-level grazing | 50°, oblique and rear |
| --- | --- | --- |
| `LOD0` to `LOD1` | 1,531 px at 16 m | 969 px at 35 m |
| `LOD1` to `LOD2` | none at 36 m | none at 70 m |
| `LOD2` to `LOD3` | 406 px at 72 m | 407 px at 120 m |

- `LOD1` drops the exhaust and the access ladder's rails and folds the bucket's
  curved back into fewer planes, which shows as a lost highlight at its foot.
- `LOD3` has the arms and the linkage as one yellow slab, the cab as one glass
  band, and no mirrors. This is the biggest step in shape; the outline, the
  mudguards and the bucket hold.

## Interior geometry

The validator's sampled test counts 6–12 % of the triangles as hidden on every
tier, under its limit. They are the faces with which the vehicle's solids stand
a few millimetres from one another, among them the plates of the lift tower,
kept because the solids are closed one by one.

## Known simplifications

- What the vehicle leaves out, the copy leaves out: no cab interior, hoses,
  drive shaft or steering rams; tyre lugs, grilles, the bucket's ribs and the
  spill guard's mesh are in the textures.
- The lamps are unlit and cannot be lit.
- No recess at grade, roof or chimney, so no floor slab, downpipe or roof safety
  equipment.

## Texture set

- **Files:** three 1024² PNGs: one albedo, one ORM and one normal map, shared by
  every tier.
- **Layout:** only the texels the machine's faces sample are kept, as 32 islands
  that cover 35 % of the sheet, packed at the vehicle's own density with 16
  texels between them. Every other texel takes its nearest island's edge, in all
  three maps.
- **Density:** the vehicle's, unchanged: half of the surface has 66 texels/m or
  more; the pictures run from 62 on the bucket's skin to 134 on the cab. A tenth
  has under 19: plain parts, each a flat patch without a picture.
- **Paint:** the vehicle's `preview_paint`, (0.50, 0.29, 0.05) linear, multiplied
  onto the texels of the painted faces. Painted and unpainted faces share no
  texel. Measured in the middle: (161, 126, 53) sRGB.
- **Check:** points sampled on every tier's faces read the vehicle's texels times
  the paint within 0.5 of an 8-bit level, and its ORM and normal exactly.
- **Painting, weathering and relief** are the vehicle's: 4 × 4 samples, settled
  peat dust, tyre lugs 20 mm, bucket ribs 12–20 mm, grille slats 8–12 mm.
- **Mips:** level 2 on `LOD2` at 36 m and level 3 on `LOD3` at 72 m (75°, oblique
  and rear) against the same frames unfiltered: no pixel changes by more than 16
  levels, the mean by 0.15 or less. No colour leaks between islands.

## Glazing treatment

The cab's glass as the vehicle has it: opaque, neutral dark, a little darker at
the foot of a pane, in place of `scripts/glazing.py`'s rooms, whose lit wall
reads as a stain on a windscreen. Base colour 48–65 per channel, mean
(53, 57, 61); roughness 0.08 in the median, 0.04–0.11 with its variation;
metallic 0.

## Variant list

- `yellow_paint`: a muted ochre yellow. One variant: it is this works' own
  machine, in the paint the moving one is shown in.

## Night lighting

None: a parked machine is unlit, by the rule for parked copies. No emission map,
so no `variants.png` either.

## Export

One material on every tier: albedo to base colour, ORM to metallic-roughness and
occlusion, normal map at scale 1, all external PNGs; no emission. glTF binary,
`+Y` up, modifiers applied, original textures kept, then the placeholder image
buffers removed (`scripts/asset_build.py`). Attributes: position, normal and one
UV set.

To rebuild, also after the vehicle has changed:

    python3 build.py export
    blender --background --python build.py

The first line packs and paints the textures, the second builds the tiers, the
preview and the sidecar, and refuses textures made from other vehicle files.
`-- facts` after the second writes the sidecar alone.

## Review status

Done here: the six views, the tier pairs and mips above, the texel check, the
validator.

Pending in the consumer: tier switching, texture compression and filtering, the
machine's footing on uneven ground.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
