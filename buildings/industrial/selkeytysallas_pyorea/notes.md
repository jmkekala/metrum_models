# selkeytysallas_pyorea

## Style brief

An open round settling basin (*selkeytysallas*) of a Finnish wastewater plant of
about 2015–2025: a low wall of pale cast concrete, still near-black water, the
overflow plate and the scum board as two thin rings just inside the wall, a
stilling drum round the centre column, and half a scraper bridge from the
column to a wheeled carriage on the wall top. A steel stair climbs to the
bridge's end. Bare galvanised steel throughout.

From above it reads by its circle of dark water, the pale ring round it and the
bridge as a clock hand. The size is read from what does not grow with the basin:
1.1 m railings, the stair's risers, a lifebuoy. Finnish and Nordic, in no
particular plant's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a wastewater plant. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 19.20 × 19.20 m |
| Height | 4.30 m on every tier, over the lamps; the wall 1.50, the bridge's railing 3.00 |
| Wall at the ground, the sidecar's footprint | 19.00 m across, 48 corners |
| Inside the wall | 18.00 m across |

The coping sets the four sides on every tier. The stair (front right) and the
sludge well (rear left) stand in two corners of the bounding square, outside
the wall and inside the bounds; the sidecar's footprint leaves them out.

## Story height

n/a: no occupied floor. The wall is 1.50 m high.

## Door leaf height

n/a: no door. The scale is set by the stair's 0.1875 m risers and the 1.1 m
railings.

## Window sills

n/a: no window.

## Eave overhang

None. The wall's coping stands 0.10 m out of it, 0.20 m high.

## Construction

Frame: the basin's middle at x = y = 0, z up; that is also the pivot. Disjoint
closed solids in one mesh, 2 mm apart where they stand on each other
(`scripts/mill_build.py`, `scripts/basin_kit.py`).

- **Basin:** one turned solid of 48, 40, 32 and 32 sides: the wall, its coping,
  the wet inside, the channel, the overflow plate, the water and the scum board.
  All counts are multiples of eight, so corners lie on the axes (the bounds hold)
  and on the diagonals (the stair and the well stay where they are).
- **Heights:** wall top 1.50 m, water 1.15, the channel behind the overflow 0.95,
  the overflow plate's top 1.24, the scum board's 1.28.
- **Rings:** the overflow plate at 8.40–8.50 m radius, the scum board at
  7.93–8.02. Both are wider than the real plates, so that two pale lines are
  still seen from 100 m.
- **Centre:** a stilling drum 3.5 m across, open at the top, 0.28 m out of the
  water, round a 0.9 m column that carries the bridge.
- **Bridge:** bearing −40° (front right), 1.0 m clear between two girders 0.44 m
  deep that rise 0.10 m over the deck as toe boards; deck at 1.90 m. Railings on
  both sides and at the centre; the rim end is open to the stair. The carriage
  has two wheels on the wall top and the drive box beside the deck. A skimmer
  board hangs under one girder.
- **Stair:** eight risers of 0.1875 m, going 0.26, 0.90 m wide, along the wall
  to a landing at the wall's height at the bridge's end; one 0.2 m step more up
  to the deck. Railed on the right going up and across the landing.
- **Sludge well:** 1.4 × 1.4 × 0.70 m with a steel hatch, a pipe and a valve from
  the wall, in the opposite corner, so that the rear is not blank.

No side is the front: it stands turned either way. In the catalog's frame the
stair is at the front right.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,752 | 12,000 |
| `LOD1` | 2,120 | 4,000 |
| `LOD2` | 1,408 | 1,500 |
| `LOD3` | 492 | 500 |

`LOD0`: basin 1,340, bridge 600, drum and column 284, stair 276, well 252. Half is
the round wall with its rings. A basin has little else to model, so it stays far
under the ceiling.

`LOD3`: basin 260, bridge 108, stair 60, drum 44, well 20.

## LOD review

Perspective, 1920×1080, single-sided faces culled; front, oblique, rear and level
from behind, noon; from 100 m also aerial and straight down, with the sun from
either side; oblique at night.

- **50°:** 35, 70 and 120 m. **75°:** 35, 77 and 154 m (1.8, 4 and 8 times the
  19.2 m across).
- **Roundness:** the sides leave the circle by 0.02, 0.03 and 0.05 m, under 1 px
  at each switch.
- `LOD1` thins the railings' posts and the round parts.
- `LOD2` keeps the railings' top rails without posts and makes the flight a slab
  with painted treads; the wheel on the valve goes.
- `LOD3` paints the rings on the water, closes the drum, drops the carriage's
  wheels, the skimmer and the valve, and has a plate for the lifebuoy.
- **Share of the rendered frame changed by more than 24 levels**, largest of the four views:
  `LOD0`/`LOD1` 0.7 %, `LOD1`/`LOD2` 0.9 %, `LOD2`/`LOD3` 2.5 % at 50° (from behind);
  0.4, 0.6 and 0.9 % at 75°.

## Interior geometry

The validator finds 4–9 % of the triangles hidden, 1–10 m² of them upright. The
largest are the girders' inner sides and the underside of the grating between
them. The rest are undersides that close each solid 2 mm over what it stands on.
Kept: each closes its solid.

## Known simplifications

- **The raised wall is a design choice.** Real basins of this kind mostly lie
  nearly flush with the ground, 4–5 m deep. This one stands on level ground with
  nothing under it, so its visible top is a 1.5 m wall. No measured example of
  such a wall height was found.
- **The water is opaque and still,** a face of the closed shell 0.35 m under the
  wall top. No bottom, scraper arms, ripples or reflections; the renderer adds the
  sky.
- The overflow plate's notches, the wheel track, the grating's mesh, the formwork
  joints and the scum afloat are texture. The grating is opaque.
- The bridge does not turn; the scum gathered ahead of the skimmer shows which
  way it would go.
- No cables, no chain at the landing's open side, no scum trough.
- `LOD3` paints the two rings and the column's top on the water and has the wall
  flush with the coping.

## Texture set

- **Files:** four 1024² PNGs: one albedo, one ORM, one normal map and one emission
  mask, shared by every tier.
- **Density:** 64 texels/m up and down the wall and across its top, 68 along them
  (four times round), 64 on the grating, the flight and the well's lid.
  Deviations: the water 31 texels/m, as it is 18 m across, nearly even, and its
  sharp edges are solids; the last tier's water and drum top 20.
- **Layout:** four bands the width of the sheet that wrap in U (wall, coping, wet
  inside, overflow plate), then the water from above, one radius of it for the
  last tier, that tier's drum top, the well's lid, the grating, the flight and flat
  patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/basin_kit.py` and `scripts/mill_kit.py` on
  `scripts/atlas.py` at 4 × 4 samples. Weathering by `scripts/weathering.py`:
  splash and a green film at the wall's foot, runs under the coping, algae inside.
- **Relief:** tie holes 10 mm, the grating's frames 4 mm, the hatch 12 mm. The
  water is flat.
- **Mips:** levels 1 to 4. The wall, coping and steel keep their colours; no region leaks
  into the water. Painted on a plan of the basin, the last tier's rings ran into
  one grey haze from level 3, so that tier takes a single radius of the water as a
  strip, at one U all round: only the way across the rings sets the level. They
  stay apart through level 2 and merge at 3.

## Glazing treatment

n/a: no glass. The water is not glazing and is not in the emission mask. Measured
albedo and roughness: the still water sRGB (44, 48, 42) at 0.10 (0.086–0.125), the
channel behind the overflow (56, 58, 46) at 0.12. No sky or reflection is painted.

## Variant list

- `pale_concrete` (default, the only one): pale cast concrete, dark water,
  galvanised steel.

One variant, because concrete, water and galvanised steel are the same whatever
colour the plant's buildings have.

## Night lighting

- **Mask:** `_emission.png`, bound on every tier with the factor zero. There is no
  glazing in it.
- **Luminous fixtures:** two warm white lamps (255, 206, 140) from one patch, on
  2.5 m posts on the bridge, at the rim and at the centre. Every tier keeps both.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the whole mask at once.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `selkeytysallas_pyorea`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. No doors, storeys or dwellings.

## Review status

Done here: the six views, raised and eye-level ones with a 1.8 m figure; adjacent
tiers at both sets of distances; the lamps lit on `LOD1`–`LOD3`; mips 1–4; closed
edges and signed volume of every solid; bounds and texture bindings of every
exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, the water's
sky reflection, and the night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
