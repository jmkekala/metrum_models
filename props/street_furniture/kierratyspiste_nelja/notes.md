# kierratyspiste_nelja

## Style brief

A present-day Finnish recycling point as it stands at the edge of a shop's or a housing area's parking: four collection containers in a row, for glass, metal, cardboard and clothes, left to right. Three are graphite steel boxes with coloured lids and a lifting bracket, the fourth an upright pale cabinet with a hatch. The materials are told apart by the openings (three round holes, one square hole under a visor, two wide slots, a tipping hatch) and one muted colour each, with the words LASI, METALLI, KARTONKI and VAATTEET. Weathered but cared for. Generic: no maker's, operator's or charity's name, mark or colours.

## Category and secondary use

`props/street_furniture/`, class `prop_medium`. No secondary use. The four containers are also assets of their own (`keraysastia_lasi`, `keraysastia_metalli`, `keraysastia_kartonki`, `keraysastia_vaatteet`).

## Footprint

Bounds **5.99 x 1.60 m in plan, 1.98 m high**, the same plan on every tier.

Ground contact: the rectangle round all the skids, **5.65 x 1.36 m**, x ±2.825, z ±0.68 (glTF), centred on the pivot. Only the skids touch the ground on `LOD0`; the ground between the containers is the consumer's.

Against the 1.8 m standing figure: the three lids' crowns are at the shoulder, the clothes cabinet's roof just over the head, and every opening at chest height.

## Construction

Built by `scripts/kierratyspiste.py`; `build.py` names the piece. The set is the single containers' own solids, placed with 0.12 m between neighbours and every front on one line; their dimensions are in the singles' notes. Each tier is closed solids in one mesh, no boolean, no two sharing a vertex.

- **Pivot:** on the ground at the centre of the skids' common rectangle, which is the plan bounds' centre too.
- **Front:** authored. The openings and words face Blender -Y, glTF +Z.

| Container | Centre x (m) | Size (m) |
| --- | --- | --- |
| `keraysastia_lasi` | -2.195 | 1.60 x 1.50 x 1.75 |
| `keraysastia_metalli` | -0.735 | 1.08 x 1.50 x 1.75 |
| `keraysastia_kartonki` | +0.825 | 1.80 x 1.60 x 1.80 |
| `keraysastia_vaatteet` | +2.420 | 1.15 x 1.15 x 1.98 |

## Per-tier triangle counts

| Tier | Triangles | Band (`prop_medium`) | What it is |
| --- | --- | --- | --- |
| `LOD0` | 596 | 200–800 | glass 248, metal 104, cardboard 136, clothes 108: openings recessed, hatch, visor, channels and skids modelled |
| `LOD1` | 176 | 40–200 | 40 + 40 + 48 + 48: openings, visor and skids painted on boxes that reach the ground; lids, hood and brackets stay |
| `LOD2` | 108 | none | tapered boxes with the lids' slopes, brackets of four triangles, the hood painted on the wall |

`LOD1` cannot keep the recesses: they need more than the 24 triangles left under its ceiling.

## LOD review

Rendered from the exported files at the consumer's 75° vertical FOV and 1080p pixel scale, noon light, back faces culled, square on and from 40° off the front at 30° elevation.

- **Switches** by the screen-size rule, 1.8, 4 and 8 times 5.99 m: about 10.8, 24 and 48 m.
- **`LOD0` / `LOD1` at 10.8 m:** outlines, colours and words the same. The openings turn from black to a very dark grey, and the light under the boxes goes. This is the visible change of the set, small but there.
- **`LOD1` / `LOD2` at 24 m:** the clothes hood loses its shadow and the brackets their straight tops; hard to see.
- **`LOD2` at 48 m** against `LOD0`: no difference but slightly paler openings. `LOD2` is the last tier; it saves 68 triangles on `LOD1`.
- **Proposed cull:** about 200 m, where the row is about 21 px wide.

## Interior geometry

The validator's hidden-surface test reports 38 of 596 triangles on `LOD0`, 9 of 176 on `LOD1` and 0 of 108 on `LOD2`: the skids' tops, the brackets' feet, the hood's and hatch's closing backs, and the cabinet wall's large triangles whose centres lie behind the hood, which make up most of the vertical area it prints. All are closing faces of solids in contact, kept because a union would cost more triangles than it hides. The openings end in dark closed recesses.

## Known simplifications

- Ribs, plates, welds, the door's joint, hinges and lock are in the textures.
- The brackets are closed housings, their hook holes painted. Bottom hatches are not shown.
- Only the fronts carry words and sorting plates.

## Texture set

One 512 x 512 atlas for the whole family, painted once by `scripts/kierratyspiste.py` and written into each member's `export/` under its own name, so identical files can be merged by hash. **64 texels/m**, no deviation. 298 of 512 rows are used. Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last. The layout check refuses regions that overlap or stand too close.

| Region | Size (px) | For |
| --- | --- | --- |
| `f_lasi`, `f_metalli`, `f_kartonki`, `f_vaatteet` | 98 x 68, 64 x 68, 111 x 94, 66 x 118 | the four fronts, words and plates included |
| `side`, `back` | 98 x 94, 111 x 94 | the steel boxes' sides and backs, shared by the three |
| `w_vaatteet` | 68 x 118 | the cabinet's sides and back |
| `s_lasi`, `s_metalli` | 98 x 33, 64 x 33 | the lids' front slopes with their openings painted |
| `l_lasi`, `l_metalli`, `l_kartonki`, `l_vaatteet` | 98 x 54, 91 x 54, 116 x 103, 74 x 74 | the lids' other slopes, crowns and roofs |
| `hood`, `hatch`, `bracket` | 52 x 29, 43 x 15, 24 x 17 | the clothes hood and hatch, the lifting bracket |
| ten flat patches | 8 x 8 each | openings, undersides, channel, lid edges, skids |

**Relief heights** for the normal map (`atlas.normal_map()`, OpenGL): pressed ribs 14 mm, rubber collars 12 to 14 mm, the painted channel 20 mm, hinges and lock 12 mm, label plates 4 mm, sorting plates 3 mm, the door's joint 6 mm deep.

**Words** come from `scripts/lettering.py`. The sorting plates' lines are bars too fine to be words.

**Weathering** (`scripts/weathering.py`, moderate): light grime and chalked paint overall; splash, runs and a little rust at the box's foot, on regions whose V is height from the ground; dust on the lids; hand dirt round the openings; faint rust on the bracket and skids.

**Mips:** the set was rendered with whole-atlas mips 2, 3 and 4 (`review_atlas_mips.py`), both variants, `LOD1` oblique at 12 and 24 m. Words blur away at mip 2 to 3, as they should at that size. Lids, plates and openings keep their own colours to mip 3; at mip 4 the openings fade into the lids. No gutter colour or dark seam shows. The members share the atlas, so the singles were not rendered apart.

**Unique textures:** 4 PNGs at 512: 2 albedo, one ORM and one normal map, shared by both variants and by the whole family.

## Variant list

Two, the bodies alone changing. Lids, plates and words keep their colours, since they tell the materials apart:

- `grey` (default): graphite steel boxes (92, 95, 97), the clothes cabinet pale grey (176, 175, 167).
- `green`: dark green boxes (74, 90, 78), the clothes cabinet grey green (124, 138, 118).

Fixed in both (sRGB): glass green (98, 140, 92), metal ochre (188, 148, 72), cardboard blue (78, 106, 138), clothes brick red (142, 79, 68); rubber (52, 52, 53), skids and bracket (70, 72, 73). Metallic is 0 throughout, everything being painted; roughness 0.54 to 0.62 on paint, 0.80 on rubber. ORM and normal map are shared.

`variants.png` shows both at `LOD0` in daylight; there is no emission, so no night row.

## Export

One material, `kierratyspiste_nelja`, on all three tiers: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal map to `normalTexture` at scale 1. All are external PNGs with a `uri` and no `bufferView`, opaque, single-sided, no factor set; traced in all three GLBs. Every tier names the `grey` albedo; `green` swaps that one file. No emission and no facts sidecar (street furniture ships none).

glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; the image `bufferView`s are stripped afterwards.

Rebuild from the repository root, textures first:

```bash
python3 scripts/kierratyspiste.py export props/street_furniture/kierratyspiste_nelja
blender --background --python props/street_furniture/kierratyspiste_nelja/build.py
```

The second step builds and exports the tiers, renders `preview.png` and `variants.png` and saves `source.blend`; with `-- variants` it renders `variants.png` alone.

A palette or layout change is the whole family's: name all five folders in the first command and rebuild each.

## Review status

Done here:

- `scripts/validate_asset.py props/street_furniture/kierratyspiste_nelja prop_medium`: 0 FAIL, 0 WARN.
- Six views (front, rear, both sides, top, aerial) and eye level beside a 1.8 m figure, `LOD0` in both variants.
- Every closed solid of every exported tier has a positive volume, so all face outward; no two share a vertex.
- Orientation on the reimported GLB: the front toward glTF +Z.
- Adjacent tiers at the switch distances, and mips 2 to 4 (LOD review, Texture set).
- `preview.png` and `variants.png`, the standard catalog setup.

Pending in the consumer: real switch and cull distances, its own mip generator, compression and anisotropic filtering, shadows under the boxes, and placement.

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
