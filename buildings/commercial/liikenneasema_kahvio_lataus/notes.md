# liikenneasema_kahvio_lataus

## Style brief

A contemporary Finnish roadside service station of the 2010s and 2020s in one
model: a food shop with a cafe, clad in dark sheet cassettes with vertical
battens over a long glazed front; a high, thin canopy on four boxed columns
over four pump islands; three charging bays beside the shop with their posts
and power cabinets. A generic composite: no brand, mark, chain colours or
prices. The signs are `KAHVIO` on the shop and `LATAUS` on the power cabinets.

The model brings no paving, kerbs, painted lines or price pylon. A pylon is a
prop of its own.

## Category and secondary use

`buildings/commercial/`: a food shop and cafe. Secondary use: a filling station
and charging bays, all in the one model.

## Hero/landmark status

None. Ordinary ceilings and one 1024 atlas.

## Footprint

**27.00 x 30.00 m** (x -13.50 to 13.50, z -15.00 to 15.00 in the exported
frame, street toward `+Z`), 5.80 m high at the ladder's rails, 5.60 m at the
canopy's top. The shop is **18.00 x 11.00 m**, the canopy **19.00 x 14.00 m**.

The sidecar's footprint is the shop alone. Everything that stands on the
ground, as plan corners (x, z) in the exported frame:

| Solid | x | z | Height |
| --- | --- | --- | --- |
| Shop walls | -4.50 .. 13.50 | -15.00 .. -4.00 | 4.80 |
| Entrance eave (clear 3.28) | 1.10 .. 7.90 | -4.00 .. -2.80 | 3.46 |
| Canopy (clear 4.80) | -5.50 .. 13.50 | 1.00 .. 15.00 | 5.60 |
| Island 1 | -3.00 .. 2.00 | 3.55 .. 4.75 | 0.15 |
| Island 2 | 6.00 .. 11.00 | 3.55 .. 4.75 | 0.15 |
| Island 3 | -3.00 .. 2.00 | 11.25 .. 12.45 | 0.15 |
| Island 4 | 6.00 .. 11.00 | 11.25 .. 12.45 | 0.15 |
| Charging posts | -13.50 .. -13.20, -10.50 .. -10.20, -7.50 .. -7.20 | -10.15 .. -9.70 (cable included) | 2.10 |
| Power cabinets | -11.00 .. -8.00 | -12.95 .. -12.05 | 2.20 |
| Wall ladder | -4.68 .. -4.50 | -14.25 .. -13.75 | 5.80 |

On each island, from its centre (cx = -0.50 or 8.50, cz = 4.15 or 11.85):

| Solid | x | z | Top |
| --- | --- | --- | --- |
| Column | cx -0.30 .. +0.30 | cz -0.20 .. +0.20 | the soffit, 4.80 |
| Pump, hoses included | cx +0.84 .. +1.76 | cz -0.43 .. +0.43 | 2.17 |
| Payment post | cx -1.475 .. -1.125 | cz -0.13 .. +0.13 | 1.62 |
| Bin | cx -2.16 .. -1.74 | cz -0.21 .. +0.21 | 1.12 |
| End guards | cx -2.32 .. -2.24 and +2.24 .. +2.32 | cz -0.42 .. +0.42 | 0.96 |

The island's corners are cut off by 0.35 m up to `LOD2`.

## Story height

One storey, floor at grade. Walls 4.80 m to the parapet, roof deck at 4.35 m,
glazing head and shop ceiling at 3.20 m: a retail ground floor under a deep
batten field, taller than the 3.0-3.3 m of a dwelling. The canopy's soffit is
at 4.80 m, its fascia 0.60 m high.

## Door leaf height

- **Entrance:** a sliding pair, 2.00 x **2.30 m** clear, between fixed side
  lights; a transom line and a 0.90 m glazed transom over it up to 3.20 m.
- **Service door, rear:** a steel leaf 1.00 x **2.10 m**, no transom.

## Window sills

Cafe, shop and side windows: sill 0.30 m, head 3.20 m, in 1.60 m panes with a
thin transom at 2.30 m, level with the door's head.

## Eave overhang

None on the shop: a flat roof behind a parapet. The entrance has an eave 6.80 m
long and **1.20 m** deep, over people waiting at a sliding door. The canopy's
soffit folds up 0.20 m over its outer 0.35 m to the fascia's foot.

## Construction

- **The shop** is one closed solid, meshed directly: walls, recessed openings,
  the sign's tray (0.12 m) and the entrance eave standing out of the front,
  coping, parapet and deck.
- **The canopy and its columns** are another: soffit in four quarters round the
  columns, folded edge, fascia, rim, a deck 0.14 m under the rim. Each column
  ends 0.02 m over its island. At `LOD3` the columns are boxes of their own,
  0.02 m under the soffit.
- **Everything else** is a closed solid of its own, 0.02 m or more from its
  neighbours, so nothing is unioned. `build_lod()` refuses an open or inverted
  one.
- **Pumps:** a hose tower beside a lower cabinet, one on the +X half of each
  island, the same on both faces; the display carries blank segments, no
  figures.
- **Charging posts:** slim, corners cut, a wider dark cap, one hanging cable.
- **Roof plant:** a louvred box 3.0 x 2.0 x 1.2 m, three cowls, a hatch.
- **Wall ladder:** `scripts/roof_safety.py`'s lean ladder on the -X wall at
  z -14.0. Under 8 m, so no cage; a flat deck, so nothing more.
- **No gutter, so no downpipes:** the roof and the canopy drain inward.
- **Lanes:** `lanes_clear()` clips every triangle of every tier against the
  four passages and the three bays up to 4.80 m; the build fails if one enters.

### Weak points of the plan

The shop is small for its kind. The 4.80 m clear height, the lane widths and
the island sizes follow common practice, not a checked code. Access for a tank
lorry was not checked.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | ---: | ---: | --- |
| `LOD0` | 4,830 | 12,000 | eight-sided guards, five-sided hoses with nozzles, cables, ten-sided cowls |
| `LOD1` | 2,046 | 4,000 | square guards, three-sided hoses and cables, uncut post corners |
| `LOD2` | 1,006 | 1,500 | hoses, nozzles, cables and the columns' number plates go; the bin is one box |
| `LOD3` | 498 | 500 | flat openings and sign; guards, cowls, hatch and rear louvre go; islands and posts are boxes |

The islands take 3,500 of `LOD0`; the shop shell is under 200. `LOD3` has two
triangles to spare.

## LOD review

Authoring review in Blender, 1920x1080, faces culled from behind. Not a
consumer measurement.

- **75° vertical FOV:** pairs at 54, 120 and 240 m (1.8, 4 and 8 times the
  30 m depth), front, oblique, eye-level back and rear, by day and night, and
  from the street at eye level by day and night.
- **50° vertical FOV:** pairs at 35, 70 and 120 m, the same views.
- **Second colours:** `larch_graphite` at 70 and 120 m under a reversed sun,
  `burgundy_light_grey` at 240 m.
- **Kept to `LOD3`:** the canopy at its true height with fascia and fold, all
  four columns, islands, pumps with their two heights, payment posts, bins,
  charging posts, cabinets, roof plant, ladder rails, eave, parapet, signs.
- **Visible transition:** at 120 m and 50° the cowls and the roof hatch, light
  on a dark roof, are seen to go at `LOD3`; at 240 m and 75° they are a few
  faint pixels. Prefer `LOD3` from about 150 m where a table distance is used.

## Interior geometry

The hidden-surface test flags 3.0-5.2 % of a tier: the undersides of what
stands 0.02 m over the deck and the islands, and the hoses' faces toward the
pump. All are closure faces of small solids and are kept. No partitions and no
duplicate surfaces.

## Known simplifications

- The room behind the glass (shelves of goods, chilled cabinet, counter, menu
  boards, tables, lamps) is painted.
- Texture carries cassettes, battens, mullions, the soffit's strips and lamps,
  louvres, keypads, displays, roof seams, drains and pads.
- The charging posts are mounted without a plinth, cabinets and posts without
  cable covers.
- No canopy over the charging bays.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the soffit 32, the shop's roof and
  the canopy's top 16 texels/m.
- **Layout:** three bands that tile in U over 16 m (cassette wall with V the
  height from the ground, battens, canopy fascia), then glazing, soffit, roofs,
  signs, pump, posts and cabinets, and flat cells; the map is in
  `facade_atlas.py`. `check_regions()` and `check_bands()` fail the bake on an
  overlap or a stray id. `atlas.pad()` fills the gutters last.
- **Mirroring:** the soffit is a quarter, the islands' top a half. Side windows
  use half of a front window's picture.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** frames 18 mm, letters 30-40 mm, the fascia's
  rolled edge 12 mm, soffit seams 8 mm, pump panels 6 mm, with the cassettes'
  joints and the battens.
- **Lettering:** `scripts/lettering.py`, capitals 0.72 m (`KAHVIO`) and 0.28 m
  (`LATAUS`). `LATAUS` stands off the middle so that the charging post in front
  leaves it clear.
- **Weathering:** `scripts/weathering.py` at the moderate level: splash on the
  plinth and wall, runs under the flashing, silt at the drains, soil on both
  roofs. Glass, lamps and letters stay clean.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD1` to `LOD3`
  at 70, 120 and 240 m, front, oblique, rear and back, beside the full atlas.
  See Review status.

## Glazing treatment

`glazing.rooms()` on the finished albedo, then the shop's goods and furniture
over it at the glass's own roughness, so the panes read as a stocked room. The
validator measures **sRGB 69 (linear 0.057)** in all four variants, 0.32x the
trim round it: inside the Style Direction band, at its bright end, since a shop
is lit by day. Roughness 0.05 to 0.12, metallic 0.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Cassettes | Battens | Canopy, columns, eave |
| --- | --- | --- | --- |
| `graphite_white` (default) | graphite | grey | white |
| `bronze_grey` | bronze brown | lighter bronze | light grey |
| `larch_graphite` | dark warm grey | larch | graphite |
| `burgundy_light_grey` | dark burgundy | burgundy | light grey |

Pumps, posts, cabinets, soffit and roofs stay the same.

## Night lighting

- **Mask:** `liikenneasema_kahvio_lataus_emission.png`, shared by every tier and
  colour. Glazing and the glazed doors in neutral grey by
  `glazing.night_rooms()`, the goods darker in front of the lit back wall.
- **Luminous fixtures, coloured:** the soffit's recessed lamps and the eave's
  (255, 243, 210), `KAHVIO` (255, 240, 204), `LATAUS` and the strip on each
  charging post (206, 234, 255). The brief asks for a lit forecourt and signs.
- **Reference lit factor:** linear (1.0, 0.94, 0.82).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor for windows, signs and lamps together.
- **`variants.png`:** four colours at `LOD0`, day above night at the reference
  factor, camera and exposure fixed. Light on the ground is the preview's
  bounce, simulated; light under the canopy is the consumer's.
- **Pending in the consumer:** real light from the soffit, distant filtering
  under emission.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier. One mesh and one material slot a tier;
albedo, ORM (metallic-roughness and occlusion), normal map at scale 1 and
emission bound on all four.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. The
charging post at x -13.50 holds the west bound on every tier. Front faces `-Y`
in Blender, `+Z` in the glTF frame.

The facts sidecar `export/liikenneasema_kahvio_lataus.model.json`:

- **footprint:** the shop, 18.00 x 11.00 m; **storeys:** 198.00 m2 at 0.00;
- **doors:** `main`, the entrance at x 4.50, z -4.00, facing `+Z`; `service` at
  x 10.50, z -15.00, facing `-Z`; both floors 0.02 m;
- **passages**, all stated 4.80 m clear:

| Id | Mouth (x, z) | Direction | Width | Length | Open at the far end |
| --- | --- | --- | ---: | ---: | --- |
| `lane_a` | 13.50, 0.80 | `-X` | 5.50 | 27.00 | yes |
| `lane_b` | 13.50, 8.00 | `-X` | 6.50 | 27.00 | yes |
| `lane_c` | 13.50, 13.725 | `-X` | 2.55 | 27.00 | yes |
| `charging` | -9.50, 15.00 | `-Z` | 8.00 | 24.60 | no |

`charging` lies under open sky. Its last 5.50 m are the three bays, 3.00 m wide
from x -13.50 to -4.50, z -9.60 to -4.10. `lane_c` needs about 3.5 m kept free
in all, part of it outside the model.

Rebuild:

```bash
cd buildings/commercial/liikenneasema_kahvio_lataus
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN.
- `check_layout()`, `check_regions()`, `check_bands()` and `lanes_clear()` on
  all four tiers.
- Every solid of every exported tier: closed, wound outward, positive volume;
  the same bounds on all four.
- The six views, two aerials, and eye-level views from the street, both
  entries, a driver's seat, the shop front and the charging bays, by day and
  night.
- The LOD pairs above. Mip levels 2 to 4: no colour leaks between regions; the
  battens and soffit strips go flat at level 3, `KAHVIO` reads to level 3.

Pending, outside this repository:

- Consumer import, passages, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the battens
  and the soffit strips are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1**, headless. A known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
