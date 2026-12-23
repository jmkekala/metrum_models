# hautausmaan_vesipiste

## Style brief

The water point of a Finnish churchyard: a tap on a tarred timber post over a
hewn granite trough, and beside it a rack of the same timber where four green
watering cans hang by their handles for anyone to borrow. In daily summer use
and looked after. It belongs with `hautausmaan_tyokaluvaja` and a rendered
church: the shed's granite and tarred boards, no text or sign.

## Category and secondary use

`props/cemetery/`. No secondary use.

## Footprint

2.10 x 0.60 x 1.175 m (width x depth x height) on `LOD0`. The trough is
0.64 x 0.46 m and 0.42 m high; the tap is 0.88 m over the ground, high enough
for a can on the trough's rim; the rail is 1.10 m up. Against the 1.8 m
figure the tap is at the hip and the rail at the lower chest.

The sidecar's footprint is one outline that takes in the trough, the tap's
post behind it and the rack from post to post; between the posts the ground
under the cans is open.

## Construction

Separate closed solids that stand on the ground or run a few millimetres into
their neighbour: trough, tap post, tap, rack, and for each can a body, handle
and spout. A can is about 10 litres, 0.22 m across and 0.265 m high, and hangs
from an iron hook with its mouth leaning 24° to the front, each turned a few
degrees its own way. One of the four is an older, paler green. Handles and
spouts are thin solids: nothing is cut out.

Pivot on the ground at the centre of the plan bounds. Front toward `-Y`, the
side people come from: the trough's long side, the cans' mouths and spouts.

The bounds are held on every tier by the trough (left and front), the tap's
post (back) and the rack's right post. The cans' spouts stay inside them.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Solids |
| --- | ---: | ---: | ---: |
| `LOD0` | 386 | 400 | 23 |
| `LOD1` | 146 | 150 | 16 |
| `LOD2` | 88 | 90 | 12 |
| `LOD3` | 60 | 60 | 7 |

On `LOD0` well over half goes to the four cans. The far tiers spend what they
have on the cans too, since four green shapes on a dark rack are what the
piece is known by.

## LOD review

Compared at the consumer's camera, perspective, 1920x1080, 75° vertical FOV,
at 1.8, 4 and 8 times the length: 3.8 m, 8.4 m and 16.8 m; face-on, oblique
from above, from eye level and from behind, under a high and a low sun.

- `LOD0` to `LOD1`: the water is painted level with the rim instead of sunk
  0.09 m, which shows as a paler, higher water from eye level; the spouts lose
  their roses, the bent handles become blades, the hooks go, and rack and rail
  become one bent bar.
- `LOD1` to `LOD2`: a can becomes a wedge from foot to handle, the dark mouth
  and the handle painted on its slope. The outline fills out between rim and
  handle; from behind it is the most visible change of the set.
- `LOD2` to `LOD3`: spouts and tap go, the tap some 4 px high there.

## Interior geometry

The undersides of trough and posts are kept as closure faces. Tap, hooks,
rail, handles and spouts run a few millimetres into what carries them; their
buried ends are kept.

## Known simplifications

No drain, pipework or water jet: the supply is taken to run inside the post.
The cans are open to a shallow dark cone, not hollow. Bands, spout seats and
the timber's grain are painted.

## Texture set

512 x 512, three textures: `albedo_green`, `orm`, `normal`. Painted with
`scripts/atlas.py`, 4 x 4 samples a pixel; layout and strips by
`scripts/yard_timber.py`'s `Sheet`.

- **Density 128 texels/m**, twice the catalog's 64: a can is only 0.22 m
  across, and the whole piece still leaves part of the sheet free.
- Layout: three timber strips wrapping in U; the trough's four sides and top;
  two cans unrolled, their mouths, and their far-tier slopes; flat patches.
  Gutters of 8 px.
- Relief in the normal map: stone grain about 0.5 mm with arrises worn 6 mm,
  the cans' moulded bands 3–4 mm.
- Colours (sRGB): granite 124/121/116, tarred timber 58/48/40, cans 56/96/66
  and 92/122/84, tap and cap 142/134/112 at metallic 0.8, water 46/52/51 at
  roughness 0.08.
- The far tiers' can slopes are matt (roughness 0.92 against the cans' 0.50):
  one flat slope to a can would otherwise flash white in the sun all at once.
- Weathering: soil and algae at the trough's foot, some lichen on its rim,
  runs under it, soil on the cans' feet, timber bleached a little.
- Mips 2, 3 and 4 rendered on `LOD1`, `LOD2` and `LOD3` at their switches: the
  stone's grain evens out, the painted handles soften, and the cans stay
  green; no colour leaks between regions seen.

## Variant list

- `green`: green cans, granite and tarred timber.

One variant: green cans are what such a rack holds, and stone and timber
follow the shed.

## Export

One material, `hautausmaan_vesipiste`, on every tier: albedo, ORM
(metallic-roughness and occlusion) and normal at scale 1, traced in all four
`.glb` files to external PNGs without a `bufferView`. Opaque, single-sided,
unlit. No `variants.png`: one variant, no emission.

    python3 props/cemetery/hautausmaan_vesipiste/hautausmaan_vesipiste_atlas.py export
    blender --background --python props/cemetery/hautausmaan_vesipiste/build.py

`-- facts` rewrites the sidecar alone.

## Review status

Done here: the validator; the six views and the 1.8 m figure; the tier pairs;
the mip renders; the bindings and the outward faces of every solid read from
the exported files.

Pending in the consumer: its tier switches and filtering.

## Tooling versions

Blender 5.3.1, run headless; the MCP addon was not used. Python 3 with numpy,
scipy and Pillow for the textures.
