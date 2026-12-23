# lammitystolppa_kaksi_autoa

## Style brief

The car heating post of a Finnish housing company's parking row: a lockable
socket box for two cars on a galvanised tube, standing between two bays.
Curved door, sloping black lid, a hooded cable opening in each cheek, a black
collar where the tube meets the ground. Sound and in use: dulled zinc, splash
and a trace of rust at the foot, runs on the door.

Generic: a blank plate, no maker's mark, number or lettering.

## Category and secondary use

`props/street_furniture/`, a small prop (`prop_small`). No secondary use.

## Footprint

0.20 m wide, 0.21 m deep, 1.10 m high, a little over waist height on the 1.8 m
figure. In the exported frame x ±0.100, y 0 to 1.100, z ±0.105.

**Ground contact:** the foot collar, 0.16 m across: a rectangle of
0.16 x 0.16 m centred on the pivot.

## Construction

- **Pivot:** on the ground on the tube's axis, also the plan bounds' centre.
  Every tier keeps it and `LOD0`'s bounds.
- **Front:** authored; the door faces Blender −Y, exported +Z. The front looks
  at the driving lane; the cable openings look at the two cars.
- Two closed solids: the collar and tube turned as one (collar radius 0.080,
  tube 0.030), and the box, one section from 0.84 to 1.10 m extruded across
  its width. The tube ends 10 mm inside the box.
- One post serves two bays, so a row takes a post at every other bay line.

## Per-tier triangle counts

| Tier | Triangles | Band | Split |
| --- | ---: | --- | --- |
| `LOD0` | 100 | 50–300 | ten-sided tube and collar 76, box 24 |
| `LOD1` | 56 | 12–80 | six-sided 32, box 24 |
| `LOD2` | 36 | none | four-sided 20, box 16 |

`LOD2` saves 20 triangles; it is worth its place where a long parking row has
dozens of posts.

## LOD review

Perspective, 75° vertical FOV, pixels of a 1920x1080 frame, noon sun, each view
face-on, oblique and from above. A consumer that switches by screen size does
so at about 1.8, 4 and 8 times the largest dimension (1.10 m), so adjacent tiers
were compared there: `LOD0`/`LOD1` at 2.0 m, `LOD1`/`LOD2` at 4.4 and 8.8 m.

At 2.0 m the only change is the collar's outline, six corners for ten. At
4.4 m the tube is square and the door's curve two facets: the outline moves
by a pixel or two, and the box, its colours and its shadow stay. The tube's
corner radius grows as its sides go, so it keeps its apparent width.

Proposed switches: `LOD1` from 2.0 m, `LOD2` from 4.4 m. Culling is the
consumer's.

## Interior geometry

The hidden-surface test reports 8, 4 and 2 triangles (8.0, 7.1 and 5.6 %): the
tube's end inside the box, a closure face.

## Known simplifications

Lock, plate, screws, cable openings and the door's joint are painted. No cable
hangs from it.

## Texture set

One 256 sheet at 128 texels/m, twice the catalog's 64: at 64 the whole box
would be 13 texels wide. Supersampled 4 x 4 (`atlas.SS`), `atlas.pad()` last;
199 of 256 rows used.

- `tube` and `collar`: bands with V up the post and U round it, the wear
  following height.
- `face`: door and lid unrolled; `side`, one cheek used on both; `back`;
  patches for the ends and the underside.

Relief: cheek edges 4 mm, door joint 3 mm deep, lock 4 mm, cable hood 5 mm.
Four unique 256 PNGs: two albedo, ORM and normal map shared.

Mips 2 to 4, of the whole atlas, rendered on `LOD0`, `LOD1` and `LOD2` at the three
switch distances, each two or more levels coarser than that distance samples
(mip 2 falls due at about 22 m, mip 3 at 44 m, mip 4 at 88 m). Lock and plate
go at mip 2; from mip 3 the door's black edge fades into the door, so the box
looks softer from the front. Door, cheeks and zinc keep their tones.

## Variant list

- `aluminium` (default): a pale grey door in a black box.
- `green`: a muted dark green door.

## Export

One material, `lammitystolppa_kaksi_autoa`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, the normal map to
`normalTexture` at scale 1. Read back from all three `.glb`
files: external PNGs, no `bufferView` on an image, opaque, single-sided, no
custom attribute. The tiers reference the default albedo; another variant is
the same mesh with that one file swapped. No facts sidecar.

    python3 props/street_furniture/lammitystolppa_kaksi_autoa/lammitystolppa_atlas.py export
    blender --background --python props/street_furniture/lammitystolppa_kaksi_autoa/build.py

The first step writes the textures (system Python with scipy and Pillow), the
second the tiers, `preview.png`, `variants.png` and `source.blend`; with
`-- variants` it renders `variants.png` alone. Export options are
`asset_build.export_all()`'s.

## Review status

Done here:

- `scripts/validate_asset.py ... prop_small`: 0 FAIL, 0 WARN.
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
