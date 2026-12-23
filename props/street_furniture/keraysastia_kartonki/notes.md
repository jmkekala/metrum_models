# keraysastia_kartonki

## Style brief

A collection container for cardboard, the widest of the family: a steel box with a folded channel, two wide low slots above it and a flat hipped blue lid over them. A folded bracket on top takes the lifting hook, two skids keep the box off the ground. The word KARTONKI on a blue plate and a sorting plate under it.

A present-day Finnish recycling point's container, one of a family of four that share one atlas and tell their materials apart by the opening's shape and one muted colour each; the four also stand in a row as `kierratyspiste_nelja`. Weathered but cared for. Generic: no maker's or operator's name or mark.

## Category and secondary use

`props/street_furniture/`, class `prop_medium`. No secondary use.

## Footprint

Bounds **1.80 x 1.60 m in plan, 1.80 m high**, the same plan on every tier.

Ground contact: the rectangle round the two skids, **1.50 x 1.36 m**, x ±0.750, z ±0.680 (glTF), centred on the pivot. On `LOD0` to `LOD2` only the skids, 0.10 m wide along the depth, touch the ground.

Against the 1.8 m standing figure: the slots run from 1.20 to 1.43 m, at the figure's chest; the lid's edge (1.53 m) is at the shoulder and the bracket's top level with the head's.

## Construction

Built by `scripts/kierratyspiste.py`; `build.py` names the piece. Each tier is a few closed solids in one mesh, no boolean: the box with its lid is one lofted solid with the openings cut into its front faces, the bracket and the two skids stand in shallow contact with it.

- **Pivot:** on the ground at the centre of the skids' rectangle, which is the plan bounds' centre too.
- **Front:** authored. The openings and words face Blender -Y, glTF +Z.
- **Parameters:** Foot 1.64 x 1.40 m, body 1.72 x 1.52 m, channel from 1.10 to 1.16 m, lid 1.80 x 1.60 m from 1.46 to 1.53 m, rising to a 1.48 x 0.92 m crown at 1.64 m. Two slots 0.67 x 0.23 m, 0.20 m apart, 0.30 m deep. Skids 0.10 x 0.10 m. Bracket 0.34 x 0.15 m at its foot.

## Per-tier triangle counts

| Tier | Triangles | Band (`prop_medium`) | What it is |
| --- | --- | --- | --- |
| `LOD0` | 136 | 200–800 | everything modelled |
| `LOD1` | 136 | 40–200 | the same mesh as `LOD0` |
| `LOD2` | 104 | none | the openings are painted on their faces; all else stays |

`LOD0` stays under the band's floor of 200: the container is a few folded plates, every opening, edge and skid is already modelled, and more triangles would not show. It is not padded. `LOD1` is the same mesh under its own file name: it already fits `LOD1`'s ceiling, and its next saving, the painted opening, shows at the 1.8x switch.

## LOD review

Rendered from the exported files at the consumer's 75° vertical FOV and 1080p pixel scale, noon light, back faces culled, from 25° off the front near eye level.

- **Switches** by the screen-size rule, 1.8, 4 and 8 times the largest dimension: about 3.2 m, 7.2 m and 14.4 m.
- **`LOD0` / `LOD1` at 3.6 m:** the same mesh, so nothing changes. Painted openings were tried here and refused: in sun a painted black reads dark grey beside a recess, and the change showed.
- **`LOD1` / `LOD2` at 8 m:** outline, colours, words and shadow the same; the openings turn from black to a very dark grey, the one visible change.
- **`LOD2` at 14 m** against `LOD0`: only that change. `LOD2` is the last tier; it saves 32 triangles on `LOD1`.
- **Proposed cull:** about 90 m, where the container is about 14 px.

## Interior geometry

The validator's hidden-surface test reports 6 of 136 triangles on `LOD0`, 6 of 136 on `LOD1` and 6 of 104 on `LOD2`: the skids' tops and the bracket's foot. All are closing faces of solids in contact, kept because a union would cost more triangles than it hides. The openings end in dark closed recesses; no inside shows.

## Known simplifications

- Ribs, plates, welds and folded edges are in the textures.
- The bracket is a closed housing, its hook hole painted. The bottom hatches are not shown.
- Only the front carries words and a sorting plate.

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

One material, `keraysastia_kartonki`, on all three tiers: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal map to `normalTexture` at scale 1. All are external PNGs with a `uri` and no `bufferView`, opaque, single-sided, no factor set; traced in all three GLBs. Every tier names the `grey` albedo; `green` swaps that one file. No emission and no facts sidecar (street furniture ships none).

glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; the image `bufferView`s are stripped afterwards.

Rebuild from the repository root, textures first:

```bash
python3 scripts/kierratyspiste.py export props/street_furniture/keraysastia_kartonki
blender --background --python props/street_furniture/keraysastia_kartonki/build.py
```

The second step builds and exports the tiers, renders `preview.png` and `variants.png` and saves `source.blend`; with `-- variants` it renders `variants.png` alone.

A palette or layout change is the whole family's: name all five folders in the first command and rebuild each.

## Review status

Done here:

- `scripts/validate_asset.py props/street_furniture/keraysastia_kartonki prop_medium`: 0 FAIL, 1 WARN: `LOD0` is under the class's 200-triangle floor (Per-tier triangle counts).
- Six views (front, rear, both sides, top, aerial) and eye level beside a 1.8 m figure, looked at in the set, which is the same solids; this piece alone in the tier renders.
- Every closed solid of every exported tier has a positive volume, so all face outward; no two share a vertex.
- Orientation on the reimported GLB: the front toward glTF +Z.
- Adjacent tiers at the switch distances, and mips 2 to 4 (LOD review, Texture set).
- `preview.png` and `variants.png`, the standard catalog setup.

Pending in the consumer: real switch and cull distances, its own mip generator, compression and anisotropic filtering, shadows under the box, and placement.

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
