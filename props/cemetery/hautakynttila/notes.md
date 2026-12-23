# hautakynttila

## Style brief

A grave candle of the plain cylindrical kind: a milky plastic cover over a
white candle, closed by a pierced metal lid. Set on a grave or in the snow of
a memorial grove, by day a small pale cylinder, by night a warm light. Quiet
and used: a faded cover, dull brass, a little soil at the foot. No text,
symbol or picture on it.

## Category and secondary use

`props/cemetery/`. No secondary use.

## Footprint

0.104 x 0.104 x 0.240 m (width x depth x height), the lid's diameter. The
cover stands on the ground on a circle 0.094 m across, the sidecar's
footprint. Against the 1.8 m figure it reaches the middle of the shin.

## Construction

One closed solid of revolution on every tier: foot, cover, lid, a low crown.
The lid is 5 mm wider than the cover, a step that `LOD0` models; from `LOD1`
one wall widens evenly from the foot to the lid. The ring round the lid, its
holes, the bead at the cover's top and foot and the candle's upper edge seen
through the cover are painted, the raised ones in the normal map as well.

Pivot on the ground on the candle's axis, which is the centre of the plan
bounds. No front. Every tier has corners on both plan axes, so all four keep
`LOD0`'s bounds; the six-sided `LOD2` is stretched a little in depth for it.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Sides |
| --- | ---: | ---: | ---: |
| `LOD0` | 94 | 100 | 12 |
| `LOD1` | 30 | 37 | 8 |
| `LOD2` | 22 | 22 | 6 |
| `LOD3` | 14 | 15 | 4 |

The ceilings are a quarter of the class's 400/150/90/60, as for a single
stone.

## LOD review

Compared at the consumer's camera, perspective, 1920x1080, 75° vertical FOV,
at 1.8, 4 and 8 times the height: 0.43 m, 0.96 m and 1.92 m, face-on and
oblique from above, under a high and a low sun. At any distance a player
stands from it, it is therefore on `LOD3`.

- `LOD0` to `LOD1`: the lid's step goes; the painted edge keeps the line.
- `LOD1` to `LOD2`: no change seen beyond a slightly plainer outline.
- `LOD2` to `LOD3`: from the corner view the square plan is up to about a
  quarter narrower than the round one, at some 80 px of height. Seen side by
  side; not disturbing in the distance views.

By night, all tiers at 3, 10 and 30 m with the emission on: at 3 m the cover
glows with a brighter flame in it, at 10 m it is a small warm light, at 30 m
a warm point of about 5 px. No tier differs from the others there.

## Known simplifications

The cover is opaque: the candle inside it is a painted tone by day. The lid's
holes are painted dark, not cut. No handle.

## Texture set

512 x 512, four textures: `albedo_white`, `orm`, `normal`, `emission`. Painted
with `scripts/atlas.py`, 4 x 4 samples a pixel.

- **Density 1,600 texels/m**, far over the catalog's 64: the whole candle is
  wrapped once round the sheet, whose size the class sets. At 64 texels/m it
  would be 15 texels high.
- Layout: one band 512 px round by 371 px high, wrapping in U, its V the
  height from the ground; the lid's crown as a disc; two flat patches for the
  foot and the lid's underside. The rest is `atlas.pad()`'s.
- Relief in the normal map: the lid's ring and hole edges and the cover's
  beads, all under 2 mm.
- Colours (sRGB): cover 203/199/189, candle 216/207/188, lid 126/108/78 at
  metallic 0.75, holes 38/33/27. The cover is milky plastic, roughness 0.40,
  not glass, so the glazing band does not apply.
- Weathering: soil splash at the foot, a faded field under the lid, tarnish.
- Mips 2, 3 and 4 rendered on `LOD1`, `LOD2` and `LOD3` at their switches by
  day and by night: the lid's edge and the glow stay in place, the holes blur
  into a faint row by mip 4; no colour leaks from the lid into the cover.

## Variant list

- `white`: the white cover, the usual one.

One variant. A red cover would need an emission map of its own, since the
glow's colour is in the mask, and at 10 m it is no more than another point of
light.

## Night lighting

`hautakynttila_emission.png` is bound as `emissiveTexture` on every tier with
the emission factor zero, so the candle ships unlit. The mask holds the glow
in its own colours: three soft flames round the band, so that one shows from
any side, the warm cover round them, the candle below in a deeper amber, and
the lid's holes. The lid is black. All of it is coloured, so the validator
reports it as a luminous fixture, not as glazing.

Reference lit factor (1, 1, 1): the colour is in the mask. One control for
the whole candle. `variants.png` shows it with the factor on, exposure and
camera as in the day row; the faint light on its ground is the renderer's
from the emissive surface, not a lamp. In the consumer the glow lights
nothing by itself.

Pending in the consumer: brightness against its night exposure, glow, any
flicker, and whether a distant candle keeps a pixel.

## Export

One material, `hautakynttila`, on every tier: albedo, ORM (metallic-roughness
and occlusion), normal at scale 1 and emission, traced in all four `.glb`
files to external PNGs without a `bufferView`. Opaque, single-sided.

    python3 props/cemetery/hautakynttila/hautakynttila_atlas.py export
    blender --background --python props/cemetery/hautakynttila/build.py

`-- variants` renders the day and night sheet alone, `-- facts` rewrites the
sidecar alone.

## Review status

Done here: the validator; the six views; the tier pairs by day; the night
views at 3, 10 and 30 m; the mip renders; the bindings, factors and outward
faces read from the exported files.

Pending in the consumer: the night checks above, its tier switches and
filtering.

## Tooling versions

Blender 5.3.1, run headless; the MCP addon was not used. Python 3 with numpy,
scipy and Pillow for the textures.
