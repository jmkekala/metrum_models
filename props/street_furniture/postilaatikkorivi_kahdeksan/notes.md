# postilaatikkorivi_kahdeksan

## Style brief

The shared mailbox row at the mouth of a Finnish housing company's yard or a
private road: eight plain sheet-steel boxes, each household's own, bolted side
by side to one galvanised stand of three posts and two rails, all at one
height. Sloping lids with a lip over the front, a lock, a name plate on most.
Kept in use for years: chalked lids, dust, runs under the lips, a little rust
at some seams, no two boxes quite the same tone.

Nothing is readable: the plates are blank, with no name, number, mark or post
company's colours.

## Category and secondary use

`props/street_furniture/`, a medium prop (`prop_medium`). No secondary use.

## Footprint

2.80 m wide, 0.265 m deep, 1.30 m high. In the exported frame x −1.400 to
1.400, y 0 to 1.300, z −0.0225 to 0.2425. The boxes' lids top out at 1.28 m,
chest height on the 1.8 m figure; the undersides stand 0.86 m over the ground.

**Ground contact:** the rectangle round the three posts' feet, 2.80 x 0.045 m,
centred on the pivot (each foot 0.045 m square, at x −1.3775, 0 and 1.3775).
The boxes hang over the ground in front of it, to z 0.2425.

## Construction

- **Pivot:** on the ground at the middle of the posts' outline, which is 0.11 m
  behind the plan bounds' centre. Every tier keeps it and `LOD0`'s bounds.
- **Front:** authored; lids and name plates face Blender −Y, exported +Z. The
  back is the stand and the boxes' bolted backs.
- Eight boxes 0.32 x 0.218 x 0.42 m on a 0.34 m pitch, the 20 mm gaps real;
  posts 45 mm square, rails 30 mm at 0.93 and 1.17 m.
- Every part is a closed solid; none shares a vertex with another. The rails
  run into the end posts and through the middle one, not unioned. The boxes
  stand clear of the rails by 6.5 mm.
- Two rows side by side make sixteen boxes: 2.80 m apart the end posts touch.

## Per-tier triangle counts

| Tier | Triangles | Band | Split |
| --- | ---: | --- | --- |
| `LOD0` | 220 | 200–800 | eight boxes of 20, posts 36, rails 24 |
| `LOD1` | 188 | 40–200 | eight boxes of 16, posts 36, rails 24 |
| `LOD2` | 76 | none | one long box 16, posts 36, rails 24 |

`LOD1` runs the lid's lip into the front as a slope. `LOD2` joins the boxes
into one solid with the gaps painted; it saves 112 triangles.

## LOD review

Perspective, 75° vertical FOV, pixels of a 1920x1080 frame, noon sun, each view
face-on, oblique and from above. A consumer that switches by screen size does
so at about 1.8, 4 and 8 times the largest dimension (2.80 m), so adjacent tiers
were compared there: `LOD0`/`LOD1` at 5.0 m, `LOD1`/`LOD2` at 11.2 and 22.4 m.

At 5.0 m the lip's loss shows only as a softer shadow line under the lids. At
11.2 m the gaps are 1.3 px wide and painted dark on `LOD2`, so the row keeps
its rhythm; seen from above, daylight no longer falls through them. Posts and
rails stay on every tier.

Proposed switches: `LOD1` from 5.0 m, `LOD2` from 11.2 m. Culling is the
consumer's.

## Interior geometry

The hidden-surface test reports 10 triangles a tier (4.5, 5.3 and 13.2 %): the
rails' ends and the parts of them inside the posts. Kept; a union would cost
more than it removes.

## Known simplifications

Hinges, bolts, locks, pressed panels and name plates are painted. The lids do
not open. Boxes are alike in shape, which a real row seldom is throughout.

## Texture set

One 512 sheet at 128 texels/m, twice the catalog's 64: the plates and locks are
a few centimetres across and the row is read from arm's length. Supersampled
4 x 4 (`atlas.SS`), `atlas.pad()` last; 220 of 512 rows used.

- `fronts`, `lids`, `backs`: the whole row as it stands, sampled by position,
  so the same picture serves eight solids or one.
- `side0` to `side7`: a side in each box's own paint. Strips for posts and
  rails that wrap in U; patches for cut ends and undersides.

Relief: lip 3 mm, pressed panel line 2.2 mm, lock 4 mm, plate 1.5 mm, bolts
3 mm. Four unique 512 PNGs: two albedo, ORM and normal map shared.

Mips 2 to 4, of the whole atlas, rendered on `LOD0`, `LOD1` and `LOD2` at the three
switch distances, each two or more levels coarser than that distance samples
(mip 2 falls due at about 22 m, mip 3 at 44 m, mip 4 at 88 m). The locks go at
mip 2 and the plates soften to a pale spot at mip 3; at mip 4 the off-white box
bleeds a little into its neighbours. Each box keeps its tone.

## Variant list

- `mixed` (default): dark and mid grey boxes with two green ones and one
  off-white, as households buy their own.
- `grey`: dark and mid grey only, a set the housing company bought together.

The third and the sixth box after the first (counted from exported −X) have
no name plate in either.

## Export

One material, `postilaatikkorivi_kahdeksan`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, the normal map to
`normalTexture` at scale 1. Read back from all three `.glb`
files: external PNGs, no `bufferView` on an image, opaque, single-sided, no
custom attribute. The tiers reference the default albedo; another variant is
the same mesh with that one file swapped. No facts sidecar.

    python3 props/street_furniture/postilaatikkorivi_kahdeksan/postilaatikkorivi_atlas.py export
    blender --background --python props/street_furniture/postilaatikkorivi_kahdeksan/build.py

The first step writes the textures (system Python with scipy and Pillow), the
second the tiers, `preview.png`, `variants.png` and `source.blend`; with
`-- variants` it renders `variants.png` alone. Export options are
`asset_build.export_all()`'s.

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
