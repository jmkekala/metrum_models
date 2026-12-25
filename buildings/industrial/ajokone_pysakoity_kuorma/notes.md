# ajokone_pysakoity_kuorma

## Style brief

The forwarder, standing straight at a landing or on a works lot as scenery
(*pysäköity*, parked), loaded (*kuorma*, a load): 5 m spruce and pine logs between the
stanchions, its crane folded: the main boom back over
the load space, the outer boom forward over it and the closed grapple
hanging behind the cab. A static copy of `vehicles/forwarder/ajokone` of
this catalog, in the moss green of its preview under light forest soil. The
vehicle's notes describe the machine; these describe the copy. Its
empty twin is `ajokone_pysakoity_tyhja`.

## Category and secondary use

`buildings/industrial/`, as part of a timber landing or a works yard. No
secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
textures are 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 2.90 × 9.98 m |
| Height | 3.91 m |
| Sidecar's footprint | the outline from above, 44 points |

The tyres give the width, the front lamps and the logs' ends the length. The
footprint takes in every part, overhanging ones too, in steps along each side:
nothing of the machine stands outside it.

## Story height

n/a: a machine has no storey.

## Door leaf height

n/a: no door is stated. The cab's door is painted on, as on the vehicle.

## Window sills

n/a: no window but the cab's. Against a 1.8 m figure: the tyres stand 1.36 m
high, the cab's sill at 1.76 m, its roof at 3.13 m, the stanchions' tops at
3.25 m.

## Eave overhang

None: no roof.

## Construction

`scripts/parked_copy.py` makes the copy from the vehicle's exported files;
`build.py` names the vehicle, the tiers it gives, the parts it leaves out and
the variant.

- **Frame:** the hood toward -Y. The pivot is the centre of the plan on the
  ground, which is the vehicle's own origin.
- **Mesh:** one mesh of disjoint closed solids, welded by position, with the
  vehicle's own corner normals. Wheels, the rear half, the crane's four parts,
  lamps and glass are plain faces of it; no `COLOR_0`.
- **Pose:** the vehicle's exported one: straight, the crane folded, the
  grapple closed and plumb over the bend, its claws 2.6 m over the ground.
  Nothing is set down.
- **Parts:** the vehicle is named twice, as the machine without its logs
  (part 9) and as the logs alone, so that each can take its own tier
  (`parked_copy.Unit(without=...)`). They stand as the vehicle has them.
- **Tiers:** `LOD0` is the vehicle's `LOD0`, `LOD1` its `LOD1`. `LOD2` is the
  machine of its `LOD1` with the logs of its `LOD2`, `LOD3` is its `LOD2`. A
  building changes tier nearer than a vehicle and may have more triangles:
  at 40 m the vehicle's `LOD2`, with six-sided wheels and no rams, would
  show. Machine and logs of the vehicle's `LOD1` together are 1,700
  triangles, over a building's 1,500, so the logs go a tier plainer there:
  one six-cornered solid of 20 triangles with the same pictures of the same
  logs on its faces. The vehicle's own `LOD3` is not used.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,508 | 12,000 |
| `LOD1` | 1,700 | 4,000 |
| `LOD2` | 1,496 | 1,500 |
| `LOD3` | 496 | 500 |

## LOD review

Intended switches by screen size at 75°, 1.8, 4 and 8 times the 10.0 m
length: about 18, 40 and 80 m; the catalog table's at 50° are 35, 70 and
120 m.

Rendered with `review_asset.py` (Cycles, perspective, 75° vertical FOV,
1920x1080, sun at noon): the adjacent pairs at 18, 40 and 80 m, and `LOD3` at
160 m, face-on from the front, oblique from above and side-on at eye level.

- `LOD0` to `LOD1` at 18 m: alike in every view. The ladder, the grab
  handle, the saddles under the bunks and the headboard, the bar before the
  nose, lugs, pins' heads, the outer boom's ram and the lower tail rail go,
  each under 3 px there. The logs' ragged rear ends become one face with the
  sawn ends' picture, a step of up to 0.06 m.
- `LOD1` to `LOD2` at 40 m: the machine is the same mesh. The logs lose the
  relief of the round logs along their top and sides and become a
  six-cornered solid. From the front the top's row of round backs becomes a
  low peak of the same height; obliquely the top reads a little smoother;
  side-on nothing shows. The two differ by about 1 of 255 in the mean in
  every view, under the noon sun and with the sun reversed.
- `LOD2` to `LOD3` at 80 m: the bogie housings, the boom's fork, the lift ram
  and the bend go, the wheels become six-sided without rims, the grapple a
  block, bunks and stanchions three-sided, the lamps flat; the logs are the
  same solid. The biggest step. From the front and obliquely the two are
  alike at 80 m (the machine about 90 px long); side-on the plainer wheels
  and the thinner crane can be told apart, with outline, colours, the two
  bogies and the load unchanged. At 160 m `LOD3` holds.

## Interior geometry

The validator's sampled test counts 5–13 % of the triangles as hidden on every
tier (592 of 4,508 on `LOD0`), under its limit. They are the faces with which
the vehicle's solids stand a few millimetres from one another (the cab on its
pedestal, the hood on its bed, the slewing ring on the frame, the saddles
under the bunks), the logs' foot on the bunks and their front face behind the
headboard, and on `LOD0` the inner caps of the log ends that stand out of the
load's rear face. They are kept because the solids are closed one by one.

## Known simplifications

- What the vehicle leaves out, the copy leaves out: no cab interior, no
  linkage on the crane, claws that do not open; louvres, shut lines, bolts,
  the headboard's grille and the booms' hoses are in the textures.
- The lamps are unlit and cannot be lit.
- No recess at grade, roof or chimney, so no floor slab, downpipe or roof
  safety equipment.

## Texture set

- **Files:** three 1024² PNGs: one albedo, one ORM and one normal map, shared
  by every tier.
- **Layout:** only the texels the machine's faces sample are kept, as 45
  islands that cover 43 % of the sheet, packed at the vehicle's own
  density with 16 texels between them. Every other texel takes its nearest
  island's edge, in all three maps.
- **Density:** the vehicle's, unchanged: half of the surface has 69
  texels/m or more, a quarter 96 or more, a tenth 169 or more. A tenth
  has under 18: plain parts, each a flat patch without a picture.
- **Paint:** the vehicle's `preview_paint`, (0.16, 0.27, 0.10) linear,
  multiplied onto the texels of the painted faces. Painted and unpainted faces
  share no texel.
- **Check:** `parked_copy.py`'s own, in the Blender build, which refuses
  textures made from other vehicle files.
- **Painting, weathering and relief** are the vehicle's: 4 × 4 samples, light
  forest soil, tread bars 25 mm, tyre lugs 16 mm, louvres 12 mm, the gaps between logs 40 to
  50 mm.
- **Mips:** `review_atlas_mips.py`, then `review_asset.py --texture-dir` at
  75°: `LOD0` at 18 m on mip 1, `LOD1` at 40 m on mip 2, `LOD2` at 80 m on
  mip 3, `LOD3` at 160 m on mip 4, from the front, oblique and side-on, each
  beside the same frame unfiltered. The green stays on the painted faces, the wood on the logs
  and the dark on the frames down to mip 4: no leak across the 16-texel
  gaps, no seam, no brightness step (the machine's mean colour moves by
  under 1 of 255). The consumer's filtering is pending.

## Glazing treatment

The cab's glass as the vehicle has it: opaque, neutral dark, a little darker
at the foot of a pane, in place of `scripts/glazing.py`'s rooms, whose lit
wall reads as a stain on a windscreen. Base colour sRGB 56 in the mean,
roughness 0.09, metallic 0, as measured on the vehicle.

## Variant list

- `green_paint`: a muted moss green. One variant: the paint the moving
  machine is shown in, the harvester's.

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

Done here:

- `validate_asset.py ... building`: 0 FAIL, 1 WARN (`source.dirty`, until the
  sidecar is rewritten from a committed tree), 9 MANUAL, 44 PASS.
- The six views of `LOD0` (`review_asset.py --six-views`): front, back, both
  sides, top and the aerial; the machine whole from every side, the crane's
  parts and the grapple in place, nothing under the ground.
- Tier pairs at 18, 40 and 80 m and `LOD3` at 160 m, under `LOD review`; mip renders, under
  `Texture set`.
- The preview, and the vehicle's review sheet for the shared meshes.

Pending in the consumer: tier switching, texture compression and filtering,
the machine's footing on uneven ground.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3 with numpy,
scipy and Pillow for the textures.
