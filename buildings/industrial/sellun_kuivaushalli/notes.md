# sellun_kuivaushalli

## Style brief

The drying hall (*kuivaushalli*) of a Finnish pulp mill of the 1990s and later,
where the pulp web is dried, cut and baled: a taller machine hall and, in line
with it towards the street, a lower bale store. Both are steel halls clad in
insulated sheet panels with flat roofs behind low parapets, on a dark ribbed
foot and a cast concrete kerb.

What says drying machine is on the roof: a long heat recovery box under three
round exhaust ducts, a row of four hoods and a plant room, tied together by
ducts lying on the felt. Big louvres stand high in the long walls, in darker
fields set back between the corners. The street wall has the mill's sign, three
loading doors and a small entrance with an office window on each side. Finnish
and Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a pulp mill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 23.50 × 31.60 × 15.40 m, the exhaust ducts the highest |
| Bale store | 22.10 × 11.40 m, 8.20 m high |
| Machine hall | 23.20 × 19.60 m, 12.20 m high |

The sides of the plan are set, on every tier, by the entrance's canopy (front),
the pipe stubs (left) and the machine hall's walls (right and rear). The walls
stand 0.60 m behind the front plane and 0.30 m inside the left one. The store
is 1.10 m narrower than the hall on the right, which leaves the caged ladder
its place inside the plan. The pivot is at ground level on the plan's centre.

## Story height

One floor, on the ground, through both halls. The roof is 7.85 m over it in the
bale store and 11.85 m in the machine hall, as the bale stacks and the drying
machine need; the usual 3.0–3.3 m does not apply. The high windows light the
halls and belong to no upper floor.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, front, under a small canopy; a light in the leaf,
  no fanlight.
- **Loading doors:** three, 3.0 × 3.2 m, front, sectional doors with a row of
  lights, a lamp over each and rubber bumpers beside it.
- **Service doors:** 1.0 × 2.1 m, no light, one in the store's right wall and
  one in the hall's rear wall.

All are at grade and recessed on `LOD0`/`LOD1` (0.25, 0.30 and 0.20 m) on
concrete floor slabs 0.02 m high (`scripts/door_floor.py`), and painted flat
after that. There is no raised dock.

## Window sills

All windows are 1.2 × 1.2 m.

- Office windows by the entrance: sill 1.00 m, head 2.20 m, about level with
  the door leaf.
- High windows in the right and rear walls: sill 4.60 m, head 5.80 m.
- Hall wall over the store's roof: sill 9.00 m, 1.15 m over that roof.

## Eave overhang

None: flat roofs behind parapets, which are flush with the walls.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **Halls:** one closed shell with the step between the two, both parapets
  (0.35 m high, 0.25 m thick) and the openings cut into it.
- **Walls:** a cast kerb to 0.50 m, dark ribbed sheet to 3.40 m, then panels in
  courses of 1.20 m and a flashing of 0.40 m. In the hall's right, rear and
  left walls a darker field, 0.30 m deep, stands back from 3.40 to 10.60 m.
- **Front:** a sign board 11.4 × 1.6 m, the canopy at 2.70 m, four lamps and
  six rubber bumpers. Only the canopy reaches the front plane.
- **Roof:** the heat recovery box is 10.6 × 2.8 × 1.0 m; the exhaust ducts
  stand on it, 1.36 m across, open at the top round a dark flue 1.0 m deep. The
  hoods are 2.8 × 2.2 × 1.15 m with louvred sides under a flat cap; the plant
  room is 6.4 × 4.8 × 2.3 m with two fans. Round parts are drawn slightly
  outside their circle, so that they do not grow thinner at a switch.
- **Pipe entry:** in the left wall, middle 9.60 m up and 13.60 m behind the
  front plane (exported `x = -11.75`, `y = 9.60`, `z = 2.20`): a plate and three
  insulated stubs, 0.60, 0.40 and 0.28 m across, that end closed on the plan's
  left side, where a pipe rack may take them on.
- **The way up:** a caged wall ladder on the store's right wall by the hall's
  corner, and a wall ladder from the store's roof to the hall's
  (`scripts/roof_safety.py`, lean). Both roofs are flat, so there is no roof
  ladder or walkway. The gutters are inside: no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,236 | 12,000 |
| `LOD1` | 2,472 | 4,000 |
| `LOD2` | 1,262 | 1,500 |
| `LOD3` | 466 | 500 |

At `LOD0` the roof's plant takes 1,312, the ladders 814, the halls with their
openings 810, the front's fittings 156 and the pipe entry 144. Two plain boxes
with flat walls need no more.

## LOD review

Perspective, 1920 × 1080, back faces culled, adjacent tiers from the front,
oblique, grazing and from eye level (1.7 m), by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 31.6 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 57 m |
| `LOD1` → `LOD2` | 70 m | 126 m |
| `LOD2` → `LOD3` | 120 m | 253 m |

- `LOD0` → `LOD1`: fewer sides on the round parts, every second rung and hoop.
  Not visible.
- `LOD1` → `LOD2`: windows, doors and louvres go flat, the ducts lose their
  collars and the ladders most rungs. The most visible step: at 70 m and 50° the
  loading doors lose the shadow of their reveals, and from eye level the right
  wall's windows, seen at a slant without their casings' depth, turn paler.
- `LOD2` → `LOD3`: the ladders, bumpers, fans and the hoods' projecting caps
  go, the lamps become paint, the pipe entry a box, and each large wall one
  picture. At 120 m and 50° the hoods are seen to get smaller when the tiers
  are laid side by side.
- The step between the halls, both parapets, the set-back fields, the three
  ducts, the hoods, the plant room, the canopy, the sign and the lit windows
  keep their places on every tier.

Not measured in a consumer.

## Interior geometry

The validator counts 339 of `LOD0`'s 3,236 triangles (10.5 %) as hidden, 218 on
`LOD1`, 141 on `LOD2` and 60 on `LOD3`. They are closure faces between solids
2 mm apart: the largest are the floors of the heat recovery box and the plant
room, and the sign's back with the wall behind it. They are kept because they
close each solid. Nothing is modelled inside the halls.

## Known simplifications

- The panels' joints and grooves, the foot's ribs, casings and louvre blades
  are texture.
- The loading doors have no dock levellers or shelters.
- The pipe stubs end closed; the rack that would carry them on is not modelled.
- The parapets have no railing and the ladders no gates.
- No steam or smoke.

## Texture set

- **Files:** five 1024² PNGs: two albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the openings, the sign and across the walls.
  Deviations, all because the walls are long and share one sheet: foot and
  panels 40 up the wall; the ducts about 17 round their girth; the felt 20 by
  4.5; the whole walls of `LOD3` 10.
- **Layout:** four full-width bands that wrap in U every 16 m (the foot, the
  panels, the darker fields' panels, the felt), the sign, a shelf of pictures
  (doors, window, louvre, hood), flat patches, whole walls composed from the
  pictures above for `LOD3`, the duct and the floor slabs, and the ladders'
  paint on rows of its own. `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples;
  the panels, louvre, hood and duct in `facade_atlas.py`. Weathering by
  `scripts/weathering.py`: splash with height on the foot, runs and noise on the
  panels, soot at the ducts' mouths.
- **Relief:** the panels' joints (18 and 12 mm) and grooves (3 mm), the foot's
  ribs, the kerb and flashing (50 mm), casings and door panels; the glass is
  flat.
- **Mips:** levels 2, 3 and 4 rendered on `LOD0`, `LOD2` and `LOD3` in both
  colours. Levels 2 and 3 are clean. At level 4 `LOD3`'s windows and louvres
  dissolve and the sign blurs, and a faint paler line shows across the hall's
  felt where its two halves meet. `LOD3`'s walls reach level 4 face-on only at
  about 1,100 m at 75°, where a window is about one pixel; oblique walls and
  the felt get there sooner.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Mean base colour sRGB 58 in
`white_grey` and 57 in `sand_brown`; mean roughness 0.09, metallic 0; 0.26
and 0.29 times as bright as the trim.

## Variant list

The pulp mill's colours (`PULP` in `scripts/mill_kit.py`) with a tone of their
own for the darker fields. Concrete, felt and steel stay.

- `white_grey` (default): off-white panels, blue-grey foot, fields and trim.
- `sand_brown`: sand panels, brown foot, warm grey-brown fields, dark brown
  trim.

Two restrained treatments, each uniform: the plant is one large installation
and matches the mill's other buildings of the same variant name.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the windows and the doors' lights; bound on every tier with the factor zero.
- **Luminous fixtures:** the sign's letters (226, 206, 168), and warm white
  lamps (255, 206, 140) over the loading doors, under the canopy and over the
  right service door, each in its own patch and in `LOD3`'s pictures. They share
  the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; all windows share one picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `sellun_kuivaushalli`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by external
  URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the halls' outer
  walls, without the canopy, the pipe stubs and the ladder. Its one storey is
  680 m², inside the walls of both halls.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both sets
of distances by day and night; mips 2–4 in both colours; the building among the
mill's others, by day and night in both colours; signed volume and edge winding
of every exported tier (all solids closed and facing outward); the bounds of
every exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
