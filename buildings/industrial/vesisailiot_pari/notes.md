# vesisailiot_pari

## Style brief

The two clear-water tanks (*alavesisäiliöt*) of a Finnish water works of about
2010–2025: closed round drums of pale cast concrete side by side, each with a
roof that falls gently from its middle to a thin dark flashing, a locked hatch,
two mushroom vents and a railed ladder head. Between them stands a small boarded
valve house with one steel door, from which a pipe with a valve runs into either
tank.

They have to read as drinking water, kept shut: roofed, clean, locked, nothing
open. What tells them from oil tanks is the cast concrete with its formwork
joints, the locked plate over each ladder's lower rungs and the boarded house;
from settling basins, the pale unbroken roofs.

## Category and secondary use

`buildings/industrial/`, as part of a water works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 29.90 × 13.40 m |
| Height | 5.82 m, over the hatch railings; the roof's edge 4.60, its middle 4.96 |
| Each tank | 13.00 m across at the wall, 13.20 at the flashing, 13.40 at the slab |
| Valve house | 3.00 × 3.00 × 2.80 m |

The slabs under the tanks set all four sides. Ladders, overflow pipes and
gullies stand in the corners the circles leave free. The sidecar's footprint is
the tanks' walls and the house as one outline; it bridges the gaps of 0.4 m or
so between them.

## Story height

The valve house has one storey, 2.80 m to the top of its walls: a small
technical room without a ceiling void. The tanks have no occupied floor; their
walls are 4.34 m high under the flashing.

## Door leaf height

2.10 m, one steel leaf 1.00 m wide in the valve house's front, no transom. The
only door; the hatches are not doors.

## Window sills

n/a: no window. A louvre 0.80 × 0.50 m sits high in the house's rear wall, its
foot at 1.75 m.

## Eave overhang

None. The tank roofs end in a flashing 0.10 m out from the wall, whose edge
drips clear of the concrete; the valve house has a flat felt roof 0.12 m under
a dark coping.

## Construction

Frame: the origin midway between the tanks' middles, z up; that is also the
pivot. The front (−Y) is the valve house's door side. Disjoint closed solids in
one mesh, 2 mm or more apart (`scripts/mill_build.py`, `scripts/basin_kit.py`).

- **Tanks:** one tank placed twice at x = ±8.25, turned differently so that they
  are no mirrored or turned copies of each other. One turned solid of 64, 48, 32
  and 24 sides: slab 0.20 m high, wall, flashing 0.26 m high, roof. The counts
  are multiples of four, so every tier has corners on the axes and the same plan
  bounds.
- **Roof:** falls 0.36 m over 6 m, about 1:17. No gutter, so no downpipes: rain
  runs over the drip edge. At this slope the wall ladder alone is enough.
- **On each roof:** a hatch 1.1 m square on a cast curb, with a lid, hinge bar
  and lock; two mushroom vents 0.72 m across; a railing 1.1 m high, bent round
  the edge on both sides of the ladder and in past the hatch.
- **Ladders:** `scripts/roof_safety.py`, lean, 4.6 m to the roof's edge, so no
  cage. A locked galvanised plate covers the rungs from 0.45 to 2.45 m. The
  right tank's ladder is at the rear. The left one stands toward the front, by
  the valve house: it is reached from the house's door, and it shows a person's
  scale from the front.
- **Overflows:** a pipe from under each roof's edge down the outer rear wall,
  open over a small gully.
- **Valve house:** boards on a 0.25 m concrete foot, the door recessed 0.15 m on
  its 0.02 m floor slab (`scripts/door_floor.py`), a lamp over it and a switch
  cabinet beside it.
- **Pipes:** 0.34 m across at 0.62 m height, from each side of the house through
  a bend and a gate valve square into the tank.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,264 | 12,000 |
| `LOD1` | 2,948 | 4,000 |
| `LOD2` | 1,468 | 1,500 |
| `LOD3` | 492 | 500 |

`LOD0`: tanks 1,784, vents 624, railings 528, ladders 448, pipes 440, overflows
208, hatches 96, house 88, ladder plates 48. The two round shells are most of
it; there is little else to model.

`LOD3`: tanks 284, railings 56, vents 32, overflows 28, pipes 28, hatches 24,
house 24, ladders 16.

## LOD review

Perspective, 1920×1080, single-sided faces culled; front, oblique, rear and
aerial, each with the sun from the front and from behind.

- **50°:** 35, 70 and 120 m. **75°:** 54, 120 and 240 m (1.8, 4 and 8 times the
  29.9 m width).
- **Roundness:** the sides leave the circle by 0.01, 0.01, 0.03 and 0.06 m.
- `LOD1` thins the round parts, the rungs and the railings' lower rail.
- `LOD2` has the roofs meet in a point, one rail on fewer posts, a quarter of
  the rungs, and the door flat.
- `LOD3` leans the wall out to the slab's edge and paints the slab on its foot,
  has the flashing flush, plain prisms for the vents, one box for each hatch, the
  ladders as two rails without plates, the railings without posts, and the
  valve house's front and rear as pictures, switch cabinet included. The valves and
  gullies go.
- **Share of the rendered frame changed by more than 24 levels**, largest of the
  eight pictures: `LOD0`/`LOD1` 0.12 %, `LOD1`/`LOD2` 0.28 %, `LOD2`/`LOD3`
  1.6 % at 50° (front, sun from the front); 0.04, 0.05 and 0.24 % at 75°.
- **Visible limitation:** at 120 m and 50° the shadow line under the flashing and
  the slab's sunlit ledge get thinner at the change to `LOD3`. Modelled, the
  ledges would cost up to 288 triangles, over the ceiling.

## Interior geometry

The validator finds 2–8 % of the triangles hidden, at most 6.2 m² of them
upright. By area most are the undersides that close the hatch curbs, their lids,
the vents and the posts just over the roof. The upright area is the back of the
two ladder plates (2.2 m²), the house's front, where one triangle of 1.8 m² has
its middle behind the switch cabinet and shows round it, and the ends of pipes,
gullies and brackets against the tanks. Kept: each closes its solid.

## Known simplifications

- **Sizes are design estimates** for a small works, not measurements of a built
  example. Such tanks are often partly banked with earth; these stand free on
  level ground with nothing under them.
- Formwork joints, tie holes, the roofs' fields, the non-slip mat at the ladder
  head, the boards and the louvre are texture. The louvre is flat on every tier:
  it faces the narrow gap at the rear.
- No lightning conductors, cables, level gauges, intruder alarm or signs.
- The overflow pipes have no flap or insect screen.

## Texture set

- **Files:** six 1024² PNGs: three albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m up the walls and on the house. Deviations: 75 round
  the tanks, where the band goes round three times; the tank roofs 44, as each is
  13 m across, nearly even and seen from the ground only at a slant; the house's
  felt 40.
- **Layout:** the tank wall as a band the width of the sheet that wraps in U;
  over it one roof from above for both tanks, the boards, the house's front and
  rear whole for the last tier, door, felt, louvre, floor slab and flat patches;
  on top the flashing as a second wrapping band, and the steel's strip
  (`PIPE_STRIP`). `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` and `scripts/basin_kit.py` on
  `scripts/atlas.py` at 4 × 4 samples. Weathering by `scripts/weathering.py`:
  splash at the wall's foot, runs under the flashing, light dirt on the roofs.
  The wall's lowest 0.20 m is the slab, painted for the last tier; the slab hides
  it on the others.
- **Mips:** levels 1 to 4 (`LOD1` at 1, `LOD2` at 2, `LOD3` at 3 and 4). Concrete,
  flashing, boards and door keep their colours and no region leaks into another.
  At level 4 the flashing's edge on the roof is soft.

## Glazing treatment

n/a: no glass. Nothing in the emission mask is glazing.

## Variant list

- `greyed_pine` (default): greyed pine boards, grey door, dark grey trim and
  flashing.
- `dark_boards`: dark brown boards, lighter grey door, near-black trim and
  flashing.
- `light_cassette`: pale grey cladding, blue-grey door, trim and flashing. On this
  small house it keeps the boards' joints instead of the set's flat cassettes, as
  the relief is shared by every colour.

The names and palettes are the water works set's (`mill_kit.WATER`), so one name
dresses the whole works. Only the house, its trim and the flashing change; the
concrete and the galvanised steel stay.

## Night lighting

- **Mask:** `_emission.png`, bound on every tier with the factor zero. There is no
  glazing in it.
- **Luminous fixture:** the lamp over the valve house's door, warm white
  (255, 206, 140), a solid of its own on every tier.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `vesisailiot_pari`, on every tier; base colour, ORM (occlusion
  and metallic-roughness), normal map and emission bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. One storey of 6.76 m² (the valve house),
  no dwellings, one entrance, the main door.

## Review status

Done here: the six views, raised and eye-level ones with a 1.8 m figure; adjacent
tiers at both sets of distances; the lamp lit on every exported tier; mips 1–4;
closed edges and signed volume of every solid; bounds and texture bindings of
every exported tier; `validate_asset.py`.

`dark_boards` was seen on `LOD0` only and `light_cassette` on `LOD0`, `LOD2` and
`LOD3`; they share the geometry and UVs.

Pending in the consumer: tier switches, filtering and compression, and the night
lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
