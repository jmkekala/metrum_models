# syvakeraysastia

## Style brief

One deep waste container of a Finnish housing company's yard: most of
it is under the ground, and what shows is a wide low drum clad in upright
staves on a pale foot ring, under a black domed lid with a filling hatch and a
lifting loop. The single serves a small company or lengthens a row.

Cared for: splash on the foot, dust and a few leaf stains on the lid. The label
is blank under a muted field of colour: no text, symbol, maker's mark or waste
company's colours.

## Category and secondary use

`props/street_furniture/`, a medium prop (`prop_medium`). No secondary use.

## Footprint

1.70 m wide, 1.70 m deep and 1.20 m high, the lid's rim at
0.86 m, waist height on the 1.8 m figure. In the exported frame x ±0.850,
y 0 to 1.200, z ±0.850; every tier reaches 1.200.

**Ground contact:** the drum's foot, 1.63 m across: a rectangle of
1.63 x 1.63 m centred on the pivot. Nothing is modelled below the
ground, where most of the real container is.

## Construction

- Built by `scripts/syvakerays.py`, which holds the geometry, the atlas and
  the layout checks of both pieces, `syvakeraysastia` (one) and
  `syvakerays_kolme` (three); this folder's `build.py` only names the piece.
- **Pivot:** on the ground at the drum's centre, also the plan bounds'
  centre. Every tier keeps it and `LOD0`'s plan bounds.
- **Front:** authored; hatch and label face Blender −Y, exported +Z.
- **Pitch 2.00 m**, 0.30 m between lids. A longer row adds `syvakeraysastia`
  at 2.00 m from the last container's centre.
- Closed solids: the drum and lid turned as one (drum radius 0.815, rim 0.850
  from 0.80 to 0.86 m, dome to 1.115 m), the hatch slab, the loop. Hatch and
  loop are sunk into the lid, not unioned.
- Each tier has corners on both plan axes; the ten-sided one is drawn out 5 %
  in depth to reach.

## Per-tier triangle counts

| Tier | Triangles | Band | Split |
| --- | ---: | --- | --- |
| `LOD0` | 230 | 200–800 | sixteen-sided drum and lid 190, hatch 20, loop 20 |
| `LOD1` | 158 | 40–200 | twelve-sided 118, hatch 20, loop 20 |
| `LOD2` | 74 | none | eight-sided 46, hatch 20, loop plate 8 |

`LOD2` halves `LOD1` and keeps every part.

## LOD review

Perspective, 75° vertical FOV, pixels of a 1920x1080 frame, noon sun, each view
face-on, oblique and from above. A consumer that switches by screen size does
so at about 1.8, 4 and 8 times the largest dimension (1.70 m), so adjacent tiers
were compared there: `LOD0`/`LOD1` at 3.1 m, `LOD1`/`LOD2` at 6.8 and 13.6 m.

At 3.1 m the outline goes from sixteen corners to twelve; hatch, loop, rim and
label stay. At 6.8 m `LOD2` has eight corners, seen in the foot ring and the
rim, and the rim's underside is gone; the raised hatch stays, since painted
flat it was seen to vanish there.

Proposed switches: `LOD1` from 3.1 m, `LOD2` from 6.8 m. Culling is the
consumer's.

## Interior geometry

The hidden-surface test reports 18, 14 and 10 triangles (7.8, 8.9 and 13.5 %):
the hatch's underside and the loop's feet inside the lid. Kept as closure
faces.

## Known simplifications

Staves, metal bands, label, ribs and the hatch's grip are painted. The rim's
underside shows on `LOD0` and `LOD1` only.

## Texture set

One 512 sheet for both pieces, written into each `export/` under its own name,
at 96 texels/m: one and a half times the catalog's 64, so that a band once
round a drum (5.12 m) fills the sheet's width and wraps without a seam.
Supersampled 4 x 4 (`atlas.SS`), `atlas.pad()` last; 456 of 512 rows used.

- `mixed`, `board`, `bio`: a drum each, V its height from the ground to the
  rim, 48 staves round. They differ in the label's field and the wear. This piece
  uses `mixed`.
- `lid`: the lid from above, hatch and ribs in place; patches for the loop,
  the undersides and the hatch's edge.

Relief: stave edges 5 mm with 4 mm joints, bands and ring 3 to 12 mm, label
7 mm, lid ribs 4 mm. Four unique 512 PNGs: two albedo, ORM and normal map
shared.

Mips 2 to 4, of the whole atlas, rendered on `LOD0`, `LOD1` and `LOD2` at the three
switch distances, each two or more levels coarser than that distance samples
(mip 2 falls due at about 29 m, mip 3 at 59 m, mip 4 at 117 m). The staves are
an even tone from mip 3 and the foot ring's edge softens. At mip 4 the bands'
6 px gaps no longer part them: the black rim greys toward the next band's pale
foot, on a container about 10 px wide by then.

## Variant list

- `graphite` (default): dark grey staves.
- `brown`: brown staves, for timber and brick yards.

Lid, foot ring and labels are the same in both. The label's field is grey for
mixed waste, blue for cardboard, green for bio waste, all muted.

## Export

One material, `syvakeraysastia`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, the normal map to
`normalTexture` at scale 1. Read back from all three `.glb`
files: external PNGs, no `bufferView` on an image, opaque, single-sided, no
custom attribute. The tiers reference the default albedo; another variant is
the same mesh with that one file swapped. No facts sidecar.

    python3 scripts/syvakerays.py export
    blender --background --python props/street_furniture/syvakeraysastia/build.py

The first step writes the textures (system Python with scipy and Pillow), the
second the tiers, `preview.png`, `variants.png` and `source.blend`; with
`-- variants` it renders `variants.png` alone. Export options are
`asset_build.export_all()`'s.

The first step writes both pieces' textures; rebuild both after it.

## Review status

Done here:

- `scripts/validate_asset.py ... prop_medium`: 0 FAIL, 0 WARN.
- Six views beside a 1.8 m figure, an eye-level view and close views; one
  critique round with fixes.
- Adjacent tiers at the three switch distances (LOD review).
- Mips 2, 3 and 4 against the full-size textures, noon light, default variant
  (Texture set).
- Every tier's `.glb` read back: each loose solid closed and facing outward,
  plan bounds and ground level the same on every tier, bindings traced.
- `preview.png` and `variants.png` looked at.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, texture compression.

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless, `-t 4`, Cycles on the CPU; the MCP
addon was not used. System Python 3.14.10 with numpy 2.5.5, scipy 1.18.1 and
Pillow 13.0.0 for the atlas.
