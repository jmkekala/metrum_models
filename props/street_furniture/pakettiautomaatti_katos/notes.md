# pakettiautomaatti_katos

## Style brief

An outdoor parcel locker beside a present-day Finnish grocery: a dark steel
cabinet of light grey doors in several sizes, a few of them in one accent
colour, a control unit with a screen under a small hood, and a raked canopy
with the word `PAKETIT` and a plain parcel sign. Generic: no operator's name,
mark or colour pair. Used and cared for: splash at the foot, faint runs under
the door seams.

## Category and secondary use

`props/street_furniture/`. No secondary use.

## Footprint

2.50 x 0.77 x 2.25 m (width x depth x height), the canopy included. Against
the 1.8 m figure the canopy's edge is 0.45 m over the head and the screen is
at chest to chin height.

Ground contact: the plinth, a rectangle 2.46 x 0.61 m centred on the pivot,
exported `x` -1.23 to +1.23, `z` -0.305 to +0.305.

## Construction

It stands against a wall. **The back is one flat plane at exported
`z = -0.305`, 0.305 m behind the pivot** (Blender `y = +0.305`), and nothing
passes behind it on any tier. The roof falls to the back, from 2.25 to
2.17 m.

Pivot on the ground at the centre of the plinth. The canopy reaches 0.16 m
farther forward, so the plan bounds are off-centre: exported `z` -0.305 to
+0.465, `x` -1.25 to +1.25. Front toward Blender `-Y`, exported `+Z`.

- Body: one closed solid, its cheeks' front at `z` +0.345, the doors 50 mm
  behind it, from 0.17 to 1.88 m up; the plinth is 0.12 m high and 40 mm in
  at the front.
- Canopy: part of the body, raking forward from 1.88 to 2.20 m, the sign on
  its face, set 20 mm into its frame on `LOD0`.
- Control unit: a closed wedge 0.30 m wide, 0.98 to 1.46 m up, standing 50 mm
  out at its foot and 30 mm at its head; the hood over it is a third solid.

Five columns of doors; the second carries the control unit and a plate with
painted notices.

## Per-tier triangle counts

| Tier | Triangles | Band |
| --- | ---: | ---: |
| `LOD0` | 88 | 200-800 |
| `LOD1` | 68 | 40-200 |
| `LOD2` | 40 | none |

`LOD0` is under the band's floor: the locker is a box, and its door gaps,
bevels, locks and keys are 2 to 10 mm deep, which the normal map carries.
More triangles would show nothing.

## LOD review

Perspective, 1920x1080, 75° vertical FOV, back faces culled, at 1.8, 4 and 8
times the width: 4.5 m, 10 m and 20 m, face-on and oblique from above, by a
high sun, and at 10 m by a sun from behind.

- `LOD0` to `LOD1` (4.5 m): the sign's 20 mm frame and the plinth's set-in
  ends go. No change seen.
- `LOD1` to `LOD2` (10 m): the doors come flush with the frame, so the thin
  shadow under the canopy and down one cheek goes; the control unit is painted
  under its hood. The hood stays, for 12 triangles: without it the unit visibly
  went flat.
- `LOD2` saves 28 triangles on `LOD1`. It is worth having from about 10 m, and
  at 20 m the two could not be told apart.

At 60 m the locker is about 26 px high; the consumer sets the cull.

## Interior geometry

The validator's hidden faces, 6 of 88, 6 of 68 and 2 of 40, are the closing
faces of the control unit and its hood where they stand in the doors' plate.
Kept: they close the solids.

## Known simplifications

Doors, gaps, locks, keys, louvres and roof seams are painted, with relief in
the normal map. The screen is unlit, so the locker has no emission map. No
cable, lamp or camera.

## Texture set

512 x 512: `albedo_blue_grey`, `albedo_ochre`, `orm`, `normal`, four unique
textures. Painted with `scripts/atlas.py`, 4 x 4 samples a pixel.

- **Density 96 texels/m**, over the catalog's 64: at 64 the 8 mm door gaps
  and the keys fall under half a texel.
- Layout: front, sign, roof, side and back as rectangles, 6 px apart, and five
  flat patches; 472 of 512 rows. Both sides share the side region.
- Relief: door bevels 2 mm, gaps 10 mm deep, louvres 6 mm, cabinet seams 3 to
  4 mm deep, roof seams 6 mm raised, keys 2 mm.
- Colours (sRGB): cabinet 68/71/74, doors 184/186/183, roof 78/81/83, control
  unit 92/95/97. Painted steel, nonmetallic, roughness 0.42 to 0.58.
- Weathering from `scripts/weathering.py`: splash on the plinth and the lowest
  doors, faint runs under the seams.
- Mips 2, 3 and 4 rendered on `LOD1` at 10 m: at mip 2 the sign still reads,
  at mip 3 it is a pale band, at mip 4 the accents blur over their edges. No
  colour from another region leaks in.

## Glazing treatment

Only the control unit's screen, 0.17 x 0.10 m: sRGB 48/51/54, roughness 0.10,
metallic 0, inside the glass band and darker than its housing. A flat fill,
not `scripts/glazing.py`: there is no room behind a display.

## Variant list

- `blue_grey` (default): four doors in a muted blue grey, sRGB 94/108/121.
- `ochre`: the same doors in a muted ochre, sRGB 162/128/70.

Only the accent changes; ORM and normal map are shared.

## Export

One material, `pakettiautomaatti_katos`, on every tier: albedo, ORM
(metallic-roughness and occlusion) and normal at scale 1, read in all three
`.glb` files as external PNGs without a `bufferView`. Opaque, single-sided.
No facts sidecar, as for the other street furniture.

    python3 props/street_furniture/pakettiautomaatti_katos/pakettiautomaatti_katos_atlas.py export
    blender --background --python props/street_furniture/pakettiautomaatti_katos/build.py

`-- variants` renders the colour sheet alone.

## Review status

Done here: the validator; the front, rear, both sides, top and aerial views
beside the 1.8 m figure; a close view against a wall 50 mm behind; the tier
pairs; the mip renders; the bindings and every solid's outward volume read
from the exported files.

Pending in the consumer: its tier switches and filtering, the look against
its shop walls.

## Tooling versions

Blender 5.3.1, run headless; the MCP addon was not used. Python 3 with numpy
2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the textures.
