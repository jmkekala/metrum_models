# madattamo_torni

## Style brief

The sludge digester (*mädättämö*) of a Finnish wastewater plant of the 2010s
or 2020s, serving a town of some 25,000 people: one upright insulated vessel
11 m across in dark smooth sheet between standing seams, on a low concrete
foot, with a shallow cone roof. A galvanised stair winds up its front to a
railed platform in the middle of the roof, where the mixer's drive and the gas
dome stand. The gas pipe comes over the eave and down the right side to a low
pump and heating house of light ribbed sheet, from which two jacketed heating
pipes rise into the vessel.

What tells it from an oil tank or a grain silo is the upright seams, the stair
in three flights, the platform in the middle instead of a rail round the edge,
and the pipes between the vessel and its house. Finnish and Nordic, in no
particular plant's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a wastewater plant. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 14.00 × 13.00 × 12.55 m, the gas dome's relief valve the highest |
| Vessel | 10.94 m across the cladding, 11.06 m at the eave's flashing; eave 10.15 m, cone 10.78 m, platform floor 11.00 m |
| Roof fittings | railing to 12.10 m, mixer to 11.95 m, relief valve to 12.55 m |
| House | 5.00 × 3.88 × 3.20 m |

The sides are set, on every tier, by the concrete pad at the stair's foot
(left), the house's right wall (right), the lamp over its door (front) and the
flange of the vessel's manhole (rear). The pivot is at ground level on the
plan's centre.

## Story height

The house has one floor, its roof at 3.05 m behind a coping at 3.20 m. The
vessel has no storeys and the platform is not a floor.

## Door leaf height

One steel door, 1.0 × 2.1 m, in the house's front, with a light in the leaf
and no fanlight. Recessed 0.20 m on `LOD0`/`LOD1` on a concrete floor slab
0.02 m high (`scripts/door_floor.py`) and painted flat after that. It is the
building's only door, so the sidecar states it as the main entrance.

## Window sills

One window beside the door, 1.2 × 1.2 m, sill 0.90 m, head 2.10 m, level with
the door leaf. A louvre 1.0 × 0.8 m in the right wall, sill 1.60 m.

## Eave overhang

The vessel's eave is a flashing 0.06 m proud of the cladding, as insulated
vessels have. The house has a flat roof behind a coping, flush with the wall.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **Vessel:** one turned solid of 48, 24, 16 and 12 sides by tier. Each polygon
  is drawn slightly outside the circle so that its outline is on average as
  wide as the round vessel's. Shaded smooth round, sharp at its rings.
- **House:** a 5 × 3.88 m box whose inner rear corner is cut off where it stands
  against the vessel, about 0.09 m clear of the cladding. From the front, the
  right and the rear it reads as a plain box built against the tank.
- **Stair:** 0.85 m wide, 0.17 m off the cladding, three flights of 20 risers of
  0.183 m, going 0.253 m in the middle of the tread, two landings between and one on
  top; it starts at the left front and passes about 3 m over the house's roof. Rail
  at 1.10 m over the line of travel on the outer side, on both sides where it
  rises past the eave. Brackets to the vessel's wall.
- **Platform:** eight-sided, 4.2 m across, 0.20 m thick, on legs, reached from
  the top landing by a catwalk 0.93 m wide.
- **Pipes:** gas (0.22 m, with a flame trap over the roof), two heating pipes
  (0.34 m), two sludge pipes at the foot between the house and the vessel, and
  the overflow's riser (0.40 m) from a concrete sump at the rear left.
- **House's fittings:** the boiler's flue and, at the rear, a wall ladder.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,470 | 12,000 |
| `LOD1` | 3,212 | 4,000 |
| `LOD2` | 1,352 | 1,500 |
| `LOD3` | 460 | 500 |

At `LOD0` the stair takes 1,930 (57 treads and three landings are 740 of
them), the pipes 740 and the vessel 668. `LOD0` stays far below its ceiling: the
vessel is one plain cylinder and nothing repeats but the treads. `LOD1` keeps
every part of `LOD0`, with fewer sides and posts.

## LOD review

Perspective, 1920 × 1080, back faces culled, adjacent tiers from the front,
oblique, rear, left and grazing, under two sun directions and at night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 14 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 25 m |
| `LOD1` → `LOD2` | 70 m | 56 m |
| `LOD2` → `LOD3` | 120 m | 112 m |

- `LOD0` → `LOD1`: 48 sides become 24, half the platform's posts and of the
  ladder's rungs go. No difference was found side by side.
- `LOD1` → `LOD2`: the stair becomes one ribbon with painted treads, so the gaps
  between them close and its shadow is solid; that is the most visible step.
  Its rails and two posts a flight stay, as do the platform's. The brackets
  and the ladder's rungs go; the door, window and louvre go flat.
- `LOD2` → `LOD3`: 16 sides become 12, the stair's and the platform's railings
  go, the house's coping closes flat, the mixer and the flue become tapered
  posts and one sludge pipe of two stays. The railings' loss can be seen when
  the tiers are laid side by side at 120 m and 50°.
- The stair's line, the platform, the gas pipe, the heating pipes, the riser, the
  four lamps and the lit window keep their places on every tier.

Not measured in a consumer.

## Interior geometry

The validator counts 273 of `LOD0`'s 4,470 triangles (6.1 %) as hidden, 143 on
`LOD1`, 52 on `LOD2` and 23 on `LOD3`. They are closure faces between solids a
few millimetres apart: the bottoms of the mixer and the gas dome on the platform, the
ends of pipes at the walls they enter, the backs of lamps, and the manhole's
neck. They are kept because they close each solid. Nothing is modelled inside
the vessel or the house.

## Known simplifications

- The treads and decks are solid plates; their grating is a flat colour.
- The railings have no toe boards, the stair's foot no gate.
- The cladding's seams and laps and the roof's hatches are texture.
- No cables, instruments or warning signs, and no steam or smoke.
- The eave has no snow guards over the house.

## Texture set

- **Files:** six 1024² PNGs: three albedos, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m on the house, its openings and the concrete.
  Deviations, because an 11 m vessel shares the sheet: the cladding about 60
  round the vessel and 40 up it; the vessel's roof 24; the house's roof 22; the
  far tiers' stair 48 and house walls 28.
- **Layout:** three full-width bands that wrap in U (the cladding from foot to
  eave and the concrete foot, each twice round the vessel; the house's wall from
  the ground to the coping), then the vessel's roof from above, the openings,
  the two walls with openings composed whole for `LOD2` and `LOD3`, a length of
  stair, the floor slab and flat patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples.
  Weathering by `scripts/weathering.py`, with height, since every band runs up
  from the ground once.
- **Relief:** the standing seams (25 mm), the cladding's laps (8 mm), the
  sheet's ribs (35 mm), casings, coping and door; the glass is flat.
- **Mips:** levels 2, 3 and 4 rendered on `LOD0`, `LOD2` and `LOD3`. Levels 2
  and 3 are clean. At level 4 the seams and the sheet's ribs average out, the
  roof's hatches blur and `LOD3`'s painted door and window dissolve; those
  walls reach level 4 face-on only at about 400 m at 75°, where the window is
  2 px.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on every pane. Measured over
the mask's glass texels in all three variants: mean sRGB 44, 46, 47 (linear
0.023), roughness 0.11, metallic 0, at 0.25–0.29 of the trim's level.

## Variant list

The water and wastewater set's colours (`WATER` in `scripts/mill_kit.py`), on
the vessel's cladding, the house's sheet, trim and door. Concrete, galvanised
steel and the pipes' jackets stay.

- `greyed_pine` (default): graphite-grey vessel, light grey house, dark trim.
- `dark_boards`: near-black vessel, graphite house, black trim.
- `light_cassette`: blue-grey vessel and house, dark blue-grey trim.

The names are the set's, after its main facades' boards; this model has none.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  the window and the door's light; bound on every tier with the factor zero.
- **Luminous fixtures:** warm white lamps (255, 206, 140) over the door and, on
  the vessel's wall, at the stair's foot and its two landings, on every tier.
  They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `madattamo_torni`, on every tier; base colour, ORM (occlusion
  and metallic-roughness), normal map and emission bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the vessel's and the
  house's outer walls as one outline, bridging the joint between them. The one
  storey is the house's floor inside its walls.

## Review status

Done here:

- Validator: 0 FAIL.
- Six views of `LOD0`, plus eye level, the crown, the house and the foot.
- Adjacent tiers at the six switch distances under LOD review, by day, in
  reversed sun and at night.
- Atlas mips 2–4 on `LOD0`, `LOD2` and `LOD3` in the default variant.
- All three variants by day and night at `LOD0` (`variants.png`).

Not done here:

- Mips and the lower tiers in `dark_boards` and `light_cassette`.

Pending in the consumer: tier switching by screen size, its own mip filtering
and texture compression, the emission's control, and the asset beside the other
buildings of its set.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
