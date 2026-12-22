# hakekasa_kuljetin

## Style brief

The chip pile (*hakekasa*) of a Finnish pulp mill of the 1990s and later, with
the belt gallery (*kuljetin*) that feeds it: an oblong cone of light wood chips
against a concrete push wall, its foot trodden flat, and over it a sheet-cased
belt that ends in a small house on a platform above the crest. The wood comes in
through the front plane from the building before it, and chips leave through a
low concrete culvert at the right.

The size is read from the 1.1 m railing, the 1.2 m windows and the ladder. The
chips are pale yellow-brown with dark bark flecks, so that they are not taken
for sand. Finnish and Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a pulp mill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 30.80 × 17.80 m |
| Height | 12.70 m with the floodlight's mast, 11.95 at `LOD3` without it |
| Slab, the sidecar's footprint | 30.80 × 17.80 m, 0.02 m high |

The slab sets the four sides on every tier; nothing leaves it.

## Story height

n/a: no occupied floor. The houses round the belts are 4.4, 5.2 and 2.9 m high.

## Door leaf height

n/a: no door. The two openings on the outer planes are closed dark faces for the
buildings that stand there, not doors.

## Window sills

1.2 × 1.2 m windows in the houses, sills 3.5 m (first), 4.0 (second) and 9.1 (at
the head) over the ground, 1.1–1.8 m over the houses' undersides: they light a
belt, not a room.

## Eave overhang

None. The houses' flashings are flush with their walls, and each gallery's
casing carries its own low ridge.

## Construction

Frame: x along the front from its left end, y back from the front plane, z up;
the pivot is the slab's centre on the ground. Disjoint closed solids in one
mesh, 2 mm apart where they stand on each other (`scripts/mill_build.py`); the
pile, the culvert, the push wall and the legs that stand in the chips are one
exact union.

- **Pile:** one height field for every tier (`height()` in `facade_atlas.py`): a
  crest from (10.0, 10.55) at 6.9 m down to (15.6, 10.3) at 5.1 m, 38° on every
  side, uneven by up to 0.3 m, with a trodden foot about a metre wide past the
  cone. The tiers sample it with fewer rays and rings.
- **Push wall:** 24.4 m long, 2.5 m high, with buttresses behind.
- **Belt:** it climbs in two flights. From the first house on the front plane a
  short one goes right to the second house, at the plan's right front corner; from
  there the long one comes back over the yard to the head over the crest. Both
  rise 17° along the belt. The way in is in the middle of the front, so one
  straight flight from it to the crest would have to be far steeper.
- **Trestles:** at x 22.0 and 16.0, and a pair of legs under the head at 9.9;
  legs 0.26 m thick. One leg stands on the culvert.
- **The way in,** on the plane y = 0: a dark face x 16.75–20.85, z 2.55–5.25, in
  the first house's front.
- **The way out,** on the plane x = 30.8: the culvert's end, y 7.0–10.0 and 2.4 m
  high, with a dark opening 2.4 × 1.8 m in a 0.3 m frame.
- **Ladder:** `scripts/roof_safety.py`'s lean wall ladder up the second house's
  rear, 6.8 m, so without a cage.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,838 | 12,000 |
| `LOD1` | 1,234 | 4,000 |
| `LOD2` | 780 | 1,500 |
| `LOD3` | 484 | 500 |

The pile with its wall and culvert takes about 690 at `LOD0` and 190 at `LOD3`;
the houses 240 and 120.

## LOD review

Perspective, 1920×1080, front, oblique, rear and eye level, noon and night.

- **50°:** 35, 70 and 120 m. **75°:** 55, 123 and 246 m (1.8, 4 and 8 times the
  30.8 m width).
- `LOD1` has a coarser pile and thinner railings.
- `LOD2` sets the windows and louvres flush and drops the trestles' braces and
  the railing's lower rail.
- `LOD3` drops the railing, the ladder, the louvres, the wall's buttresses, the
  belt's drive and the mast, and has three-sided legs.
- **Biggest step:** `LOD1` to `LOD2` at 70 m and 50°, from behind, where the
  louvres go flush and the pile's shading turns coarser: 0.8 % of the picture's
  pixels change by more than 24 levels. At 123 m and 75° it is 0.4 %.

## Interior geometry

The validator finds 12–17 % of the triangles hidden, 44 m² of it upright at
`LOD0`–`LOD2` and 36 at `LOD3`. They are the undersides that close each solid
2 mm over the slab, the buttresses' faces against the wall, and the galleries'
ends against the houses' walls. Kept: each closes its solid. The pile's back and
the wall's face behind it are merged away.

## Known simplifications

- The chips, the scattered ones on the slab, the wheel tracks, ribs, seams,
  louvres and the galleries' windows are texture.
- The belt itself, its rollers and the chips that fall from the head are not
  modelled.
- The pile stays as it is; there is no loader.
- The slab replaces a floor under the open undersides; no opening is recessed at
  grade.

## Texture set

- **Files:** five 1024² PNGs: two albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the concrete, the galleries and the openings.
  Deviations: the pile 28, seen from above, so about 22 down its slope; the slab
  17; the houses' sheet 34 up the wall; the way in 14 and the culvert's end 24,
  which stand against other buildings; the bark heap 28.
- **Layout:** two bands the width of the sheet that wrap in U every 16 m (the
  galleries' casing with a window every 4 m, the concrete), the slab and the pile
  from above, the houses' sheet, single pictures, flat patches and the rails'
  strip. The pile's picture and its foot on the slab come from the same height
  field as the mesh. `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples.
  Weathering by `scripts/weathering.py`; the chips stay out of it.
- **Relief:** ribs, casings, louvres, joints and the loose chips; the glass is
  flat.
- **Mips:** levels 2, 3 and 4 in both colours, level 2 on `LOD0` and the others
  on `LOD2`. The flecks fade into the chips' colour at level 3, and the pile keeps
  its colour. With every texture forced to level 4 the dark roofs take the chips'
  tone from the neighbouring patches; the roofs sample one point of their patch,
  so in use they stay on the sharpest level.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Measured base colour sRGB 49 in
both colours, 0.23 of the trim's linear level; roughness 0.08 in the panes,
metallic 0.

## Variant list

The pulp mill's colours (`PULP` in `scripts/mill_kit.py`), on the houses, the
galleries and their trim. Chips, bark, concrete, roofing and steel stay.

- `white_grey` (default): off-white sheet, grey trim.
- `sand_brown`: sand sheet, dark brown trim.

Two restrained treatments that match the mill's other buildings of the same
variant name.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the houses' and the galleries' windows; bound on every tier with the factor
  zero.
- **Luminous fixtures:** four warm white lamps (255, 206, 140) from one patch:
  two under the head's platform and two on the second house. `LOD3` keeps one
  under the platform.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; the windows of a kind share one picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `hakekasa_kuljetin`, on every tier; base colour, ORM (occlusion
  and metallic-roughness), normal map and emission bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the slab; no doors,
  storeys, dwellings or passages.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both sets
of distances by day and night; the scene with the mill's neighbouring buildings
in both colours and its joins with the two it touches; mips 2–4 in both colours;
closed edges, signed volume and folded faces of every exported tier; the bounds
of every exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
