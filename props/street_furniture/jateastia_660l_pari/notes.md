# jateastia_660l_pari

## Style brief

Two 660 litre wheeled waste containers side by side, as they stand behind a shop or by a block's waste point: moulded plastic tubs that widen upward to a collar, arched lids closed, a push bar front and back, a lifting pin at each end and four castors each. A plain sorting plate on the front, without words. Weathered but cared for. Generic: no maker's or operator's name, mark or moulded lettering.

## Category and secondary use

`props/street_furniture/`, class `prop_medium`. No secondary use.

## Footprint

Bounds **2.68 x 0.775 m in plan, 1.165 m high**, the same plan on every tier. One container is 1.265 x 0.775 m over its pins and lid; 0.15 m between the two.

Ground contact: the rectangle round the eight wheels, **2.26 x 0.44 m**, x ±1.130, z ±0.221 (glTF), centred on the pivot. Only the wheels touch the ground.

Against the 1.8 m standing figure: the collar (0.93 to 0.99 m) is at the hip, the lid's top (1.165 m) at the waist, the push bar (0.875 m) at the hand.

## Construction

Built by `build.py` from the dimensions in `jateastia_660l_pari_atlas.py`, on `scripts/yard_timber.py`'s kit. Each tier is closed solids in one mesh, no boolean, no two sharing a vertex. Tub and lid are one solid: rectangles stitched upward, then the lid's outline from the lip over to the hinge, its ends leaning in. Castors, pins and push bars are solids of their own in contact with it.

- **Pivot:** on the ground midway between the two containers, the centre of the eight wheels and of the plan bounds.
- **Front:** authored. The lids' lips and the sorting plates face Blender -Y, glTF +Z.
- **Parameters:** tub 1.00 x 0.53 m at its foot (0.20 m up), 1.17 x 0.69 m under the collar, collar 1.225 x 0.745 m from 0.925 to 0.985 m; wheels 0.16 m across, 0.045 m wide, 0.80 x 0.38 m apart; pins 35 mm square at 0.955 m; bars 24 mm square, 0.50 m long.

## Per-tier triangle counts

| Tier | Triangles | Band (`prop_medium`) | What it is |
| --- | --- | --- | --- |
| `LOD0` | 584 | 200–800 | 292 a container: tub and lid 52, four wheels 112, four forks 48, two pins 24, two push bars 56 |
| `LOD1` | 200 | 40–200 | 100 a container: tub and lid 36, the collar flush, and four five-sided wheels 64; no forks, pins or bars |
| `LOD2` | 72 | none | 36 a container: a tapered box with a three-faced lid 20, and each castor a tetrahedron, 16 |

## LOD review

Rendered from the exported files at the consumer's 75° vertical FOV and 1080p pixel scale, noon light, back faces culled, from 25° off the front at 12° elevation and 40° off at 35°.

- **Switches** by the screen-size rule, 1.8, 4 and 8 times 2.68 m: about 4.8, 10.7 and 21.4 m.
- **`LOD0` / `LOD1` at 4.8 m:** the push bars flatten into a painted line and lose their shadow, and the tub's sides run straight to the collar. The bars' loss is the visible change; they do not fit under `LOD1`'s ceiling with the wheels, whose loss would show more.
- **`LOD1` / `LOD2` at 10.7 m:** the castors turn from wheels to dark points; outline, lid and gap under the tub hold. One dark block for all four castors was tried and refused: it closed the gap.
- **`LOD2` at 21 m** against `LOD0`: no visible change but the bars. `LOD2` is the last tier; it saves 128 triangles on `LOD1`.
- **Proposed cull:** about 100 m, where the pair is about 19 px wide.

## Interior geometry

The validator's hidden-surface test reports 124 of 584 triangles on `LOD0`, 0 of 200 on `LOD1` and 0 of 72 on `LOD2`. On `LOD0` they are small: the wheels' upper halves inside their forks, the forks' tops in the tub's floor, and the ends of pins and bars against the wall, about 0.2 m² of it vertical. They are closing faces of solids in contact, kept because cutting eight wheels to their forks would cost more triangles than it hides.

## Known simplifications

- Panels between ribs, the lid's ribs, grips and hinges are in the textures.
- The forks are solid blocks, the wheels all point the same way, and brakes are left out.
- The gap between lid and collar is a fold, not an opening; the lids do not open.

## Texture set

One 256 x 256 atlas at **64 texels/m**, no deviation; 128 of 256 rows are used. Supersampling `atlas.SS` = 4, box-filtered in linear light; `atlas.pad()` last. The layout check refuses regions that overlap or stand too close. Both containers sample the same texels.

| Region | Size (px) | For |
| --- | --- | --- |
| `front`, `back` | 79 x 51 each | the long walls, collar included; the sorting plate on the front |
| `side` | 48 x 51 | both ends |
| `lid` | 79 x 50 | the lid from above, projected down |
| `wheel` | 12 x 12 | tyre and hub |
| six flat patches | 8 x 8 each | underside, body, lid ends and lip, steel, tread, dark |

The lid's upright lip samples a flat patch: seen from above it has no depth on the `lid` region.

**Relief heights** for the normal map (`atlas.normal_map()`, OpenGL): wall panels 10 mm deep, lid ribs 12 mm, collar 12 mm, grips 12 mm deep, hinges 10 mm, hub 6 mm.

**Weathering** (`scripts/weathering.py`, moderate): chalked plastic, splash at the tub's foot and short runs under the collar (V is height there), dust on the lid and hand dirt at its grips.

**Mips:** rendered with whole-atlas mips 2, 3 and 4 (`review_atlas_mips.py`), both variants, `LOD1` oblique at 6 and 11 m. Body, lid and plate stay apart to mip 3; at mip 4 the plate blurs into the wall. No gutter colour or dark seam shows.

**Unique textures:** 4 PNGs at 256: 2 albedo, one ORM and one normal map, shared by both variants.

## Variant list

Two:

- `grey` (default): dark grey tub (88, 91, 93), dull green lid (84, 112, 86).
- `green`: green tub (70, 98, 76), muted brown lid (108, 87, 69).

Fixed in both (sRGB): steel (138, 140, 139), rubber (44, 44, 45), plate (204, 203, 195); the plate's head takes the lid's colour. Metallic is 0 throughout; roughness 0.58 on the tub, 0.55 on the lid, 0.50 on the steel, 0.85 on rubber. ORM and normal map are shared.

`variants.png` shows both at `LOD0` in daylight; there is no emission, so no night row.

## Export

One material, `jateastia_660l_pari`, on all three tiers: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal map to `normalTexture` at scale 1. All are external PNGs with a `uri` and no `bufferView`, opaque, single-sided, no factor set; traced in all three GLBs. Every tier names the `grey` albedo; `green` swaps that one file. No emission and no facts sidecar (street furniture ships none).

glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights; the image `bufferView`s are stripped afterwards.

Rebuild from the repository root, textures first:

```bash
python3 props/street_furniture/jateastia_660l_pari/jateastia_660l_pari_atlas.py export
blender --background --python props/street_furniture/jateastia_660l_pari/build.py
```

The second step builds and exports the tiers, renders `preview.png` and `variants.png` and saves `source.blend`; with `-- variants` it renders `variants.png` alone.

## Review status

Done here:

- `scripts/validate_asset.py props/street_furniture/jateastia_660l_pari prop_medium`: 0 FAIL, 0 WARN.
- Six views (front, rear, both sides, top, aerial) and eye level beside a 1.8 m figure, `LOD0`; the `green` variant at eye level.
- Every closed solid of every exported tier has a positive volume, so all face outward; no two share a vertex.
- Orientation on the reimported GLB: the front toward glTF +Z.
- Adjacent tiers at the switch distances, and mips 2 to 4 (LOD review, Texture set).
- `preview.png` and `variants.png`, the standard catalog setup.

Pending in the consumer: real switch and cull distances, its own mip generator, compression and anisotropic filtering, shadows under the tubs, and placement.

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
