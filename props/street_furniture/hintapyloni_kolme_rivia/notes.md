# hintapyloni_kolme_rivia

## Style brief

A generic Finnish roadside fuel price pylon (*hintapyloni*) for the road edge
of a filling station: a free-standing flat slab on a concrete foot. From the
top: a lit header with a plain fuel pump mark, three dark price rows (`95`,
`98`, `DI`, each with a red seven-segment price), and a plain dark lower part.
It goes with `huoltamo_tasakatto_pesuhalli` (`brown_cream`) and with a
contemporary station (`graphite_white`).

The header is a light sheet of acrylic with the mark dark on it, so it lights
as one box at night. No company name, emblem or word, and no chain's colour
pair: the finishes are graphite with white and brown with cream. The prices
(1.79, 1.89, 1.69) are invented.

Weathering is the catalog's moderate level: soil splash up the lower part,
faint runs under the header and the joints, dust on the foot. The lit sheet,
labels and displays stay clean.

## Category and secondary use

`props/street_furniture/`, a medium prop (`prop_medium`). No secondary use.

## Footprint

**1.80 x 0.55 m in plan, 6.00 m high**: glTF x ±0.900, y 0 to 6.000,
z ±0.275. The foot sets the plan bounds on every tier.

Against the 1.8 m figure: the figure's head is 0.55 m below the lowest price
row (2.35 m), and the pylon is 3.3 figures tall. The sizes are estimates.

## Construction

One closed solid per tier, authored face by face in `build.py` from the
numbers in `pylon_atlas.py`. The pylon is the same after half a turn, so each
face is written once and made twice.

- **Pivot:** on the ground at the foot's centre, the build origin.
- **Front:** none. Both broad faces (Blender -Y and +Y) are the same and each
  reads left to right for its own viewer, so nothing is mirrored.
- **Foot:** 1.80 x 0.55 x 0.15, plain concrete.
- **Slab:** 1.60 x 0.35, from 0.15 to 4.60.
- **Price rows:** three at a 0.75 m pitch from 4.60 down to 2.35. Each is a
  1.46 x 0.69 panel set 0.04 back into a 0.07 frame, 0.06 between rows.
- **Header:** 4.60 to 6.00, standing 0.05 proud of both faces (0.45 deep), its
  top corners rounded at 0.20.

`build_lod()` refuses an open edge, two neighbours wound against each other,
a face without area, or a signed volume that differs from the one the
dimensions give by more than 1 litre. Measured: 3.3987, 3.6380 and 3.4245 m³
for `LOD0` to `LOD2`, all equal to the calculated ones.

## Per-tier triangle counts

| Tier | Triangles | Band (`prop_medium`) | Split |
| --- | ---: | --- | --- |
| `LOD0` | 196 | 200–800 | foot 18, lower part 8, price rows 104, header 66 |
| `LOD1` | 68 | 40–200 | foot 18, lower part 8, flat rows 8, header 34 |
| `LOD2` | 28 | none | foot 18, slab 10 |

`LOD0` is 4 under the band's floor and is not padded. The slab, foot, recessed
rows, proud header and round corners (6 segments each, 1.7 mm off the true
arc) are all the shape there is; more would not be seen.

## LOD review

Review camera: perspective, **75° vertical FOV**, 1920 x 1080, Cycles, back
faces culled, from 12° and 30° over the horizon; noon, reverse sun, and night
with the emission on; both finishes. 1 m spans 703.7 / d pixels.

- **Switches:** `LOD0` to `LOD1` at **24 m**, `LOD1` to `LOD2` at **48 m**
  (4 and 8 times the height).
- **Pairs rendered:** `LOD0`/`LOD1` at 11 and 24 m, `LOD1`/`LOD2` at 24, 48
  and 60 m.
- **`LOD0` to `LOD1`:** the rows go flat and the corners become two chamfers.
  At 24 m the 0.04 m recess spans about 1 px and the pairs match. At 11 m only
  the recess's edge and the chamfers' facets tell them apart.
- **`LOD1` to `LOD2`:** the header goes flush and its corners square (0.08 m
  on the diagonal, 1.2 px at 48 m). Visible at 24 m, inconspicuous at 48 m.
  The header's colour, the mark, the three dark rows and all lettering stay.
- **`LOD2`'s use:** 40 triangles fewer than `LOD1` for the whole far range.
- **Cull:** about 250 m, where the pylon is 17 px tall. Calculated, not
  rendered.

### Reading distance

From a driver's eye, 1.2 m up and 30 m away, 4 m to the side: a figure is
12 px tall and a label 6 px. All three grades and prices read by day and at
night in both finishes. The far face was rendered too, sunlit in
`brown_cream` and by night in `graphite_white`: it reads the same, not
mirrored. By day in shade the red figures are the faintest part. The scene
has `huoltamo_tasakatto_pesuhalli` and a 1.8 m figure beside the pylon.

## Known simplifications

- The figures are paint: dead segments show faintly on the last two, and the
  prices cannot change.
- The joints between sheets, the skirt and the header's metal edge are
  texture. There is no lock, hatch, cable or anchor bolt.
- Seen well from the side, `LOD0`'s frame covers the first few centimetres of
  a label, as a real recess does.

## Texture set

One 512 atlas at **64 texels/m** on every modelled face, supersampled 4 x 4
(`atlas.SS`), `atlas.pad()` last. No density deviation: price panels at 128
texels/m were tried and looked no different from 64 at 10 and 30 m.

| Region | Pixels (x, y from the bottom left, w, h) | Use |
| --- | --- | --- |
| `FACE` | 6, 6, 102.4 x 374.4 | a whole broad face, foot to top; both faces, every tier |
| `SIDE` | 116, 6, 28.8 x 374.4 | a narrow side at the same rows |
| `RIM` | 152, 6, 117.0 x 28.8 | the header's edge, unrolled |
| `FOOT_TOP`, `FOOT_SIDE` | 152, 42 and 152, 84 | the concrete foot |
| `REVEAL`, `UNDER`, `BOTTOM` | 12 x 12 each, from 152, 100 | flat patches |

- About 22 % of the sheet is claimed. A 256 sheet cannot hold the face's
  374 px in one piece, and one piece is what lets every tier share the same
  texels. Regions stay at least 4 px apart, asserted.
- `LOD2`'s top stretches the 1.83 m `RIM` over 1.60 m.
- **Lettering:** the labels are `scripts/lettering.py`'s, cap 0.27 m. The
  figures are this atlas's own shapes: 0.50 x 0.22 m, bars 0.056 m.
- **Relief for the normal map:** joints 6 mm deep, the skirt 4 mm back, the
  header's edge 4 mm proud, the foot's arrises rounded over 12 mm. Lit sheet,
  labels and displays are flat.
- **Mips:** whole-atlas mips 2, 3 and 4 rendered on `LOD0` and `LOD2` at 24 m,
  day and night, both finishes: no colour from another region at any edge.
  Prices read at mip 2, blur at 3 and are red blocks at 4, with the header and
  the rows still apart.
- **Unique textures:** five at 512: two albedos, and an ORM, a normal map and
  an emission map shared by both finishes.

## Variant list

Two, one for each station it stands beside:

- `graphite_white` (default): graphite sheet (58, 60, 63), grey row frame
  (124, 127, 129), white header (212, 212, 207) with a graphite mark.
- `brown_cream`: brown sheet (76, 56, 44), beige row frame (152, 136, 112),
  cream header (218, 205, 174) with a brown mark.

Shared: displays (23, 24, 26), figures (232, 70, 50), labels (226, 223, 213),
concrete (142, 139, 131).

## Night lighting

- **Map:** `hintapyloni_kolme_rivia_emission.png`, shared by every tier and
  finish. Three luminous regions, all tinted, no glazing: the header's sheet
  (236, 208, 164), falling to about 0.62 of that at its edges, the labels
  (255, 230, 190) and the figures (255, 48, 28). The mark stays dark.
- **Default off:** `emissiveFactor [0, 0, 0]` on all three tiers, the
  `emissiveTexture` binding intact.
- **Reference lit factor:** linear (1, 1, 1), since the map holds the colours.
  A warm factor would redden the header and the labels.
- **Control:** one factor per placed pylon; header, labels and figures cannot
  be lit apart. By day with the emission off the figures show as red paint.
- **`variants.png`:** both finishes at `LOD0`, day over night at the reference
  factor. Light on the ground is the preview's bounce; spill is the consumer's.
- **Checked here:** off and on, on the reimported tiers at the switches.

## Export

One material, `hintapyloni_kolme_rivia`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal map to `normalTexture` at scale 1, emission to `emissiveTexture`. All
are external PNGs with a `uri` and no `bufferView`. The tiers name the default
albedo; `brown_cream` swaps that one file. A street furniture prop ships no
facts sidecar.

`asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied,
original textures kept, no cameras or lights.

Rebuild from the repository root:

```bash
python3 props/street_furniture/hintapyloni_kolme_rivia/pylon_atlas.py export
blender --background --python props/street_furniture/hintapyloni_kolme_rivia/build.py
```

## Review status

Done here:

- `scripts/validate_asset.py ... prop_medium`: 0 FAIL, 1 WARN, `LOD0`'s 196
  triangles under the band's floor (Per-tier triangle counts).
- Signed volume and edge winding on every tier (Construction).
- The six orthographic views, the driver's views, the tier pairs and the mips,
  all on the final export.

Pending in the consumer: switching and culling, its own mips and anisotropic
filtering, its emission control, light spill, and placement: the broad faces
across the road, toward the traffic.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. System Python with numpy
2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the atlas.
