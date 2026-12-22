# puutavarakuivaamo_kolme_kammiota

## Style brief

The drying kiln (*kuivaamo*) of a Finnish sawmill of the 1990s and later:
three chambers side by side in one flat-roofed body of dark ribbed sheet, with
the fan level a step higher and set back behind a lower deck, and two rows of
galvanised vents on it. In front of the chambers stands an open canopy on four
posts. Under it wait loads of pale, stickered boards on rail trolleys, two
before the left chamber and one before the right; the middle bay is empty and
shows its lifting door. The canopy's pale fascia carries the sign `KUIVAAMO`
in letters 0.70 m high. Behind the body lies a low annex with the control room
and the heat plant, two heating pipes rising from it.

Finnish and Nordic, in no particular mill's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a sawmill. No secondary use; the control
room belongs to the kiln.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 15.20 × 17.20 × 9.42 m, the vents' hoods the highest |
| Body | 15.00 × 8.60 m; lower deck's parapet 6.50 m, fan level's 8.00 m |
| Annex | 8.70 × 3.30 m, parapet 3.60 m |
| Canopy | 15.20 × 5.30 m, fascia 5.12 to 6.07 m |

The canopy sets the front and both sides of the plan, the annex the rear, on
every tier. The pivot is at ground level on the plan's centre.

## Story height

One storey. The annex is 3.6 m to its parapet, about 3.0 m inside. The
chambers are one tall room each under the fan level, as a kiln's are; they have
no upper floor to walk on.

## Door leaf height

- **Entrance:** 1.0 × 2.1 m, to the control room, in the annex's right wall
  near the body, under a small canopy with a lamp; a light in the leaf, no
  fanlight. Recessed 0.25 m on `LOD0`/`LOD1` on a concrete floor slab 0.02 m
  high (`scripts/door_floor.py`), painted flat after that.
- **Chamber doors:** three lifting panels, 4.6 × 4.6 m, not walked through.
  They hang flat on the front, painted, with their stiffeners, clamps and
  lifting eyes. The lifting rail over them is modelled to `LOD2`, its carriage
  to `LOD1`.

## Window sills

Sill 0.90 m, head 2.10 m, level with the entrance's head: one window
1.2 × 1.2 m beside the entrance and two of 1.8 × 1.2 m in the annex's rear.
The chambers have none.

## Eave overhang

None: flat roofs behind parapets, 0.30 m over their decks. The canopy ends in
its fascia, its roof 0.35 m below the fascia's top.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart (`scripts/mill_build.py`),
tested on every tier with each solid's signed volume and closed edges. The
body with its two decks is one solid, the annex another; nothing is unioned.

- **Chambers:** 5.0 m each. The whole front of one, from the slab to the
  canopy's roof, is one picture in the atlas.
- **Slab:** the canopy's floor, 0.02 m high over its whole plan, with two
  rails to each chamber. The chamber doors stand on it.
- **Loads:** three packages of 4.3 × 1.5 × 1.12 m on a trolley 0.32 m high,
  each a little askew on the next on `LOD0`. Boards and stickers are painted by
  `scripts/sawn_timber.py`.
- **Vents:** twelve, four to a chamber, 0.64 m square under a pyramid hood.
- **Ladder:** a wall ladder with a safety cage up the rear wall
  (`scripts/roof_safety.py`, lean), clear of the annex. The roofs are flat, so
  there is no roof ladder and no walkway.
- **Downpipes:** none; the decks drain inside.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,770 | 12,000 |
| `LOD1` | 1,438 | 4,000 |
| `LOD2` | 1,064 | 1,500 |
| `LOD3` | 500 | 500 |

The ladder with its cage and the vents take the most on the near tiers. On
`LOD3` the vents take 144, the body 132 and the annex 88. The kiln is a plain
box; its doors, boards and sheet are painted.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique, from the side and from behind, by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 17.2 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 31 m |
| `LOD1` → `LOD2` | 70 m | 69 m |
| `LOD2` → `LOD3` | 120 m | 138 m |

- `LOD0` → `LOD1`: the packages of a load line up, fewer rungs and hoops.
- `LOD1` → `LOD2`: the annex's windows and door go flat, the rail's carriage
  goes, the vents' hoods lose their skirt.
- `LOD2` → `LOD3` is the most visible step. The vents become boxes 0.12 m
  lower and a little wider, the decks rise level with their parapets, the two
  loads in a row become one block, the two heating pipes one casing, and the
  ladder, the entrance's canopy with its lamp, the canopy's beams, the rail
  and the annex's louvre go. The mean changes by less than 1 %.
- The vents, the open front with its timber, the sign, the three lamps and the
  lit windows keep their places on every tier.

Not measured in a consumer.

## Interior geometry

The validator counts 257 of `LOD0`'s 1,770 triangles (14.5 %) as hidden. They
are closure faces between solids 2 mm apart, kept because they close each
solid. The largest are the annex's front and the body's rear wall behind it,
31 m² each; the rest are the slab under the trolleys, the packages' tops and
undersides, and the feet of vents and posts.

## Known simplifications

- The chamber doors are painted on the front wall, with no opening behind.
- Boards and stickers are painted; a load is a box.
- The canopy's roof has no gutter; its rear edge ends at the wall.
- The sheet's ribs are texture, so the silhouette of a corner is straight.
- `LOD3` draws the boards down over the trolley.

## Texture set

- **Files:** six 1024² PNGs: three albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the concrete, the chamber fronts, the loads, the
  openings and the sign. Deviations: the sheet 64 across its ribs and 40 along
  them, the canopy's slab 40, a load's top 32, the roofs 20.
- **Layout:** two full-width bands that wrap in U (concrete, sheet), then the
  chamber front, two long sides of a load and its end, the slab, windows,
  louvre, entrance, vent, sign, fascia, roofs, flat patches and the ladder's
  paint on rows of its own. `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` and `scripts/sawn_timber.py` on
  `scripts/atlas.py` at 4 × 4 samples; the sign by `scripts/lettering.py`;
  weathering by `scripts/weathering.py`.
- **Relief:** ribs, flashings and casings, the lifting panels' stiffeners
  (0.06 m), boards and the gaps between their layers; the glass is flat.
- **Mips:** levels 2 and 3 rendered on `LOD2` and level 4 on `LOD3` in all
  three colours: no leak between regions. The sign reads at mip 3 and blurs at
  mip 4.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Mean base colour sRGB 53, 56,
58; mean roughness 0.11, metallic 0; about a quarter of the trim's luminance in
every colour.

## Variant list

The sawmill's colours, on the sheet, trim, sign and entrance. Concrete,
galvanised sheet, steel and timber stay.

- `red_sheet` (default): dark red sheet, off-white trim.
- `dark_green_sheet`: dark green, off-white trim.
- `grey_blue_sheet`: grey-blue, light grey trim.

One uniform colour a building, matching the mill's other buildings of the same
variant name.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the annex's windows and the entrance's light; bound on every tier with the
  factor zero.
- **Luminous fixtures:** four lamps, three under the canopy's fascia, one
  before each chamber, and one over the entrance (to `LOD2`), warm white
  (255, 206, 140), in one patch. They share the mask's one control. The sign is
  not lit.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; the two rear windows share one picture.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `puutavarakuivaamo_kolme_kammiota`, on every tier; base colour,
  ORM (occlusion and metallic-roughness), normal map and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls of
  the body and the annex; the canopy lies in front of it within the bounds. One
  storey, 142 m². Two doors: the entrance, and the middle chamber's lifting
  panel as a `vehicle` door on the canopy's slab. The outer two panels are not
  stated, because loads stand before them.

## Review status

Done here: the six views, raised and eye-level ones; adjacent tiers at both
sets of distances by day and night; mips 2–4 in all three colours; signed
volume and edge winding of every exported tier (all solids closed and facing
outward); the sign read from 70 m in front; the kiln among the mill's other
buildings by day and night; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
night lighting's intensity.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
