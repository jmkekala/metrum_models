# tukkivastaanotto_nosturi

## Style brief

A mill's log intake (*tukkivastaanotto*): the first machines round timber meets
at a Finnish sawmill or pulp mill of the 1990s and later. Read from left to
right in the front view: the debarking house (*kuorimo*), bare concrete below
and ribbed sheet above, with a glazed control room leaning out over the plant;
a lattice-sided conveyor that climbs into it; a round turntable and a stepped
feeder; and a long concrete log table with two heaps of logs on it. A
fixed crane stands on its pedestal in front of the table, parked, its boom
folded out over the logs and the shut grab just above them. The sign says
`KUORIMO`.

Finnish and Nordic, in no particular mill's likeness: the parts are the usual
ones, their order is the one the wood takes.

## Category and secondary use

`buildings/industrial/`, as part of a sawmill or a pulp mill. No secondary
use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 40.00 × 10.80 × 8.47 m |
| Debarking house | 10.40 × 9.40 × 7.00 m to the parapet |
| Log table with its feeder | 19.05 × 5.80 m, deck 1.2 m over the ground |

The kerb along the front, the outlet's casing at the rear, the bark bay on the
left and the table's end wall on the right set the four sides, on every tier.
The boom's elbow is the highest point; the wall ladder ends at 8.0 m. The
pivot is at ground level on the plan's centre.

## Story height

3.30 m from the ground floor to the control storey, which lies over the
right-hand part of the house and has 3.25 m to the roof deck. The left-hand
part, behind the service door, is open from the floor to the roof: the
debarking drum stands there.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, no fanlight, under a small canopy.
- **Service door:** 3.6 × 3.6 m, a sectional door with a row of three lights.

Both face the front, recessed 0.25 and 0.40 m on `LOD0`/`LOD1` on concrete
floor slabs 0.02 m high (`scripts/door_floor.py`), painted flat after that.

## Window sills

The control storey's windows have their sill at 4.20 m and head at 5.40 m,
0.90 and 2.10 m over its floor, level with a door's head there. The bay's glass runs
from 4.15 to 5.55 m and leans out 0.35 m, so the operator looks down on the
conveyor. The ground floor has none.

## Eave overhang

None: a flat deck behind a parapet 0.25 m thick and 0.45 m high, kept on every
tier. A deck needs no roof ladder; the wall ladder at the rear reaches it.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart, which `build.py`
tests on every tier (`roof_safety.append(check=True)`) with each solid's signed
volume and closed edges. Nothing is unioned.

- **House:** walls, parapet, deck and floor are one solid, built face by face
  with every corner shared (`Shell`). The bay, the conveyor's hood, the
  outlet's casing, the canopy and the lamp stand against it.
- **Outlet:** a framed opening 4.0 × 2.6 m in the rear plane, x −19 to −15,
  y 2.6 to 5.2 in the exported frame, where the debarked wood leaves for the
  next building. Closed by a dark face on the plane `z = -5.4`.
- **Conveyor:** a sloped body 1.3 m wide with the lattice painted on its sides,
  side boards on the near tiers, on two trestles of 0.20 m legs.
- **Turntable and feeder:** a disc on a concrete drum, and four steps, each
  with a log on it.
- **Table:** concrete under a steel edge and a deck with chain channels. The
  logs lie across it, front to rear, and move along it to the feeder.
- **Heaps:** as the wood is seen, so it is built. `LOD0` lays the outer logs
  singly over a core with the painted ends; from `LOD1` the core's outline
  runs over the outer logs, with two points, then one, on each; `LOD3` keeps
  every fourth or fifth. Some logs stand proud on the near tiers.
  `facade_atlas.py` places the logs and paints the same ones.
- **Crane:** a concrete base, a column, and an upper house turned 24°, with
  the cab beside the boom. The boom is one bent box 0.36 m wide with two
  cylinders. It stays behind the front plane by its whole counterweight.

### Thin steel

Legs, trestles, cylinders and the hanger are 0.16–0.20 m. Only the gallery's
railing, the stair's rail and the wall ladder are thinner, 0.04–0.06 m, as
lean separate bars; the first two leave after `LOD1`, the ladder's rails after
`LOD2`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,508 | 12,000 |
| `LOD1` | 2,204 | 4,000 |
| `LOD2` | 1,204 | 1,500 |
| `LOD3` | 500 | 500 |

A little over half of `LOD0` is the two heaps. `LOD3` is at its ceiling: the house
with its bay, outlet and bark bay takes about 200, the crane 100, the conveyor
60 and the heaps 48.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique, from behind and (75°) at a grazing angle, by day and
by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 40 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 72 m |
| `LOD1` → `LOD2` | 70 m | 160 m |
| `LOD2` → `LOD3` | 120 m | 320 m |

- `LOD0` → `LOD1`: the outer logs close into a folded sheet and the gallery's
  stair into a ramp; the mean rises about 1 %.
- `LOD1` → `LOD2`: the railing, the conveyor's side boards, the boom's second
  cylinder and the proud logs go, and the grab shuts to one shape. The railing
  is just visible at 70 m.
- `LOD2` → `LOD3` at 120 m is the most visible step: the feeder's steps become
  a slope painted as logs, the gallery loses its legs and stair, the trestles
  become panels, and the canopy and the ladder go. The mean rises about 1 %.
  At 320 m nothing of it shows.
- The lit windows and the lamp keep their places on every tier.

Not measured in a consumer.

## Interior geometry

The validator counts 377 of `LOD0`'s 3,508 triangles (10.7 %) as hidden. They
are closure faces between solids a few millimetres apart: the backs of the
bay, hood and outlet, the heaps' feet on the deck, the table's top under its
steel edge and the logs' undersides. They are kept because they close each
solid.

## Known simplifications

- The debarking drum, the chains and the conveyor's drive are not modelled;
  the hood and the outlet end in dark faces.
- The lattice on the conveyor's sides is painted, so no daylight shows
  through it.
- The bark's chute ends 0.1 m over the heap in its bay, without a flap.
- The gallery has its railing on the outer side only; the feeder guards the
  other.
- The crane's hoses, ladder and lamps are left out.
- Under the outer logs the heaps' ends are a picture on a flat face.

## Texture set

- **Files:** eight 1024² PNGs: five albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the house's openings, the sign, the concrete, the
  heaps' ends and the bark along a log. Deviations: the sheet 64 across its
  ribs and 40 along them, the roof's deck 26, the table's about 10 along its
  length, the far heaps' tops 28, the boom 48, the bark heap about 72 by 17.
- **Layout:** two full-width bands that wrap in U (concrete, sheet), the
  openings, the two heaps' ends, six bark strips, the roof's half (mirrored
  along the house), the lattice, the crane's faces, two floor slabs and flat
  patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples; the logs by
  `scripts/roundwood.py`; weathering by `scripts/weathering.py`.
- **Relief:** the sheet's ribs, casings and flashings, the doors' panels,
  formwork joints, log ends and bark furrows; the glass is flat.
- **Mips:** levels 2, 3 and 4 rendered on `LOD1`, `LOD2` and `LOD3` in all five
  colours, by day and night: no leak between regions. The single logs of the
  far heaps merge to one brown at mip 4.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane, the crane's cab included. Mean
base colour sRGB 46, 49, 51; mean roughness 0.10, metallic 0; about a quarter
of the trim's luminance in every colour.

## Variant list

The mill's colours, on the house's sheet, trim, sign and doors. The concrete,
the wood and the crane's and plant's blue-grey steel stay.

- `red_sheet` (default): dark red sheet, off-white trim.
- `dark_green_sheet`: dark green, off-white trim.
- `grey_blue_sheet`: grey-blue, light grey trim.
- `white_grey`: off-white sheet, grey trim.
- `sand_brown`: sand sheet, brown trim and doors.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the control storey's windows, the bay, the doors' lights and the crane's
  cab; bound on every tier with the factor zero.
- **Luminous fixture:** one lamp over the service door, warm white
  (255, 206, 140), in its own patch. It shares the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; the two single windows share one
  picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `tukkivastaanotto_nosturi`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the debarking
  house's outer wall, the only walls with rooms behind them; the table, the
  crane, the conveyor and the outlet lie outside it, within the bounds. Two
  storeys: the ground floor, 90 m², and the control storey, about 39 m² with
  its bay.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both
sets of distances by day and night; mips 2–4 in all five colours; signed volume
and edge winding of every exported tier (all solids closed and facing
outward); the outlet's opening measured in every exported tier;
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
