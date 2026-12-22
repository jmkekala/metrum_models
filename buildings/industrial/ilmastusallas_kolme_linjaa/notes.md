# ilmastusallas_kolme_linjaa

## Style brief

An open aeration basin (*ilmastusallas*) of a Finnish wastewater plant of about
2015–2025: a low wall of pale cast concrete round a dark, still first zone and
three long lanes of milk-chocolate brown water, bubbling finely, its tan foam in
broken threads and gathered at the outlet end. Galvanised walkways with railings
lie on the inner walls; a stainless air header runs along the outlet end with a
drop pipe and a valve to each lane. It is built with the parts of the round
settling basin (`selkeytysallas_pyorea`) and stands beside it as one plant.

From above it reads by the pale grid round brown water, one dark cell across its
end. The size is read from what does not grow with the basin: 1.1 m railings, the
stair's risers, the lifebuoys. Finnish and Nordic, in no particular plant's
likeness.

## Category and secondary use

`buildings/industrial/`, as part of a wastewater plant. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 30.00 × 15.00 m |
| Height | 4.50 m on every tier, over the lamps; the wall 1.80, the railings 3.06 |
| Wall at the ground, the sidecar's footprint | 29.25 × 13.33 m |
| Still first zone, inside | 5.33 × 12.53 m |
| Each lane, inside | 22.78 × 3.94 m |

The coping sets the left side, the foot of the air pipe the right, the stair the
front and the return pipe's sleepers the rear, on every tier. The sidecar's
footprint leaves the stair and the pipes out.

## Story height

n/a: no occupied floor. The wall is 1.80 m high.

## Door leaf height

n/a: no door. The scale is set by the stair's 0.178 m risers and the 1.1 m
railings.

## Window sills

n/a: no window.

## Eave overhang

None. The wall's coping stands 0.10 m out of it, 0.20 m high.

## Construction

Frame: the middle of the plan bounds at x = y = 0, z up; that is also the pivot.
The water runs from −X to +X, the stair is on the front. Disjoint closed solids in
one mesh, 2 mm apart where they stand on each other (`scripts/mill_build.py`,
`scripts/basin_kit.py`).

- **Basin:** one solid of planar faces: the outer wall, 0.40 m thick under a 0.50 m
  coping, the inner walls of 0.35 m, the wet inside and four water faces. Wall top
  1.80 m, water 1.45.
- **Walkways:** 1.10 m clear between two girders that rise 0.10 m over the deck as
  toe boards, all one section; deck at 1.96 m. One crosses from the stair to the rear over the
  cross wall; two run from it along the walls between the lanes and end short of
  the header, within reach of the valves. The outer walls have none.
- **Air:** a stainless header 0.40 m thick on saddles on the outlet end's wall, its
  riser outside the front corner. The branches, 0.17 m thick, leave it beside the
  walkways' ends, so they are not evenly spaced.
- **Still zone:** one cell across all three lanes, with two mixer davits on the
  cross walkway: post, arm, winch, hoist line and the mixer's guide mast.
- **Return sludge pipe:** along the rear wall on concrete sleepers and over it into
  the still zone, so that the rear is not blank.
- **Stair:** eleven risers of 0.178 m, going 0.26, 0.90 m wide, along the front wall
  to a landing at the deck's height. Railed on the right going up and across the
  landing.

No side is the front: it stands turned either way. In the catalog's frame the
stair is at the front left.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,236 | 12,000 |
| `LOD1` | 2,680 | 4,000 |
| `LOD2` | 1,322 | 1,500 |
| `LOD3` | 498 | 500 |

`LOD0`: air pipes 1,032, walkways and their railings 1,016, stair 320, lamps and
fittings 308, return pipe 284, davits 184, basin 92. The basin itself is flat
faces, so the tier stays far under its ceiling.

`LOD3`: walkways 100, basin 76, air pipes 74, davits 72, fittings 72, stair 60,
return pipe 44. It has no room for another part.

## LOD review

Perspective, 1920×1080, single-sided faces culled; front, oblique, rear and level
from behind, noon; `LOD0` from 100 m also raised and straight down, with the sun
from either side; oblique at night.

- **50°:** 35, 70 and 120 m. **75°:** 54, 120 and 240 m (1.8, 4 and 8 times the
  30 m length).
- **Railings** are the cost and thin before they go. Walkways: a post every 1.5 m on
  `LOD0` and `LOD1`; every 3 m, thinner, on `LOD2`; the top rail alone on `LOD3`.
  The stair's own railing thins one tier earlier.
- `LOD1` has fewer sides on the pipes and valves.
- `LOD2` makes the flight a slab with painted treads and drops the valves' wheels,
  the pipes' flanges and the davits' struts.
- `LOD3` has the wall flush with its coping, no valves, saddles, winches or hoist
  lines, no railing across the walkways' ends, one sleeper, and a plate for the
  one lifebuoy it keeps.
- **Share of the rendered frame changed by more than 24 levels**, largest of the
  four views: `LOD0`/`LOD1` 0.2 %, `LOD1`/`LOD2` 1.8 %, `LOD2`/`LOD3` 2.2 % at 50°
  (from the front); 0.1, 0.6 and 0.4 % at 75°.

## Interior geometry

The validator finds 9–15 % of the triangles hidden on the tiers, 498 of `LOD0`'s,
which is a `WARN` there. The largest are the inner walls' tops and the undersides of
the walkways 2 mm over them; the upright ones, 5–14 m², are the wet sides of those
walls behind the girders. The many small ones are the ends of posts, rails and
pipes where one stands on another. Kept: each closes its solid. The walkways are one
section, so nothing lies buried between their girders.

## Known simplifications

- **The raised wall is a design choice.** Real basins of this kind mostly lie
  nearly flush with the ground, 4–5 m deep. This one stands on level ground with
  nothing under it, so its visible top is a 1.8 m wall. No measured example of
  such a wall height was found.
- **The water is opaque,** a face of the closed shell 0.35 m under the wall top.
  No bottom, diffusers or mixers. Foam and bubbles are a still picture with a few
  millimetres of ripple in the normal map; nothing moves. No reflection is
  painted; the renderer adds the sky.
- The grating's mesh, the formwork joints and the foam are texture. The grating is
  opaque.
- The header's end stands without a blower; its riser ends at the ground.
- Inlet and outlet are not shown: they would lie under the water or the ground.
- No cables, and no chain at the landing's open side.

## Texture set

- **Files:** four 1024² PNGs: one albedo, one ORM, one normal map and one emission
  mask, shared by every tier.
- **Density:** 64 texels/m on walls, coping, grating and the flight. Deviation: the
  water 38 texels/m, as the lanes are 23 m long and each has its own picture; its
  sharp edges are solids.
- **Layout:** four bands the width of the sheet that wrap in U (wall, coping, wet
  inside, grating), over them the three lanes, the still zone, the flight and flat
  patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/basin_kit.py` and `scripts/mill_kit.py` on
  `scripts/atlas.py` at 4 × 4 samples. Weathering by `scripts/weathering.py`, as on
  the round basin.
- **Relief:** tie holes 10 mm, the grating's frames 4 mm, the aerated water's ripple
  about 3 mm. The still water is flat.
- **Mips:** levels 1 to 3. The foam's threads soften into a mottled brown at level 3 and the
  foam at the outlet end stays; no region leaks into another.

### The aerated water

`basin_kit.froth()` over `basin_kit.water()`. Rising bubbles clear the surface over
unevenly spaced wells and push the foam into threads between them; the borders are
bent by slow noise and most of them broken, since closed cells read as crazy
paving. Foam is mixed in finer than a pixel, so that it thins out softly: in
coarser crumbs it read as lichen on soil. In the gathered foam at the outlet end
the wells still show. Each lane has its own wells, spacing, tone and foam: a skewed
mat at the front lane, the deepest at the middle one, a narrow one at the rear lane
with more along its walls.

## Glazing treatment

n/a: no glass. The water is not glazing and is not in the emission mask. Measured
albedo and roughness: the aerated lanes sRGB (111, 90, 69) at 0.32 in the median,
the gathered foam up to (183, 169, 143) at 0.62, the still zone (61, 51, 40) at 0.10
(0.086–0.118). No sky or reflection is painted.

## Variant list

- `pale_concrete` (default, the only one): pale cast concrete, brown water,
  galvanised and stainless steel.

One variant, because concrete, water and bare steel are the same whatever colour
the plant's buildings have.

## Night lighting

- **Mask:** `_emission.png`, bound on every tier with the factor zero. There is no
  glazing in it.
- **Luminous fixtures:** three warm white lamps (255, 206, 140) from one patch, on
  2.6 m posts: at the stair's head and on each long walkway. Every tier keeps them.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the whole mask at once.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `ilmastusallas_kolme_linjaa`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. No doors, storeys or dwellings.

## Review status

Done here: the six views, raised and eye-level ones with a 1.8 m figure; adjacent
tiers at both sets of distances; the lamps lit on every tier; mips 1–3; closed
edges and signed volume of every solid; bounds and texture bindings of every
exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, the water's
sky reflection, and the night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
