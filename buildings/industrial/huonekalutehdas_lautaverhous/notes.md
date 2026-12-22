# huonekalutehdas_lautaverhous

## Style brief

A Finnish furniture factory of about 1970–1995 in painted vertical boards: a
long low hall with its eave to the street and an office wing in front of its
left end. A generic composite, not any real works.

What it has to be known by, from any side:

- **two galvanised chip silos** with conical tops and cyclones, a caged ladder
  and a bent duct, standing clear beside the right end wall;
- **yellow stacks of boards** in the open store between them and the hall;
- **painted boards** with white casings, corner boards and fascias;
- ordinary daylight windows in a row, not high factory lights;
- the sign HUONEKALUTEHDAS in wooden letters on the wing's gable.

## Category and secondary use

`industrial/`. The office wing is part of the works, not a second use.

## Hero/landmark status

None: ordinary ceilings, one 1024 atlas.

## Footprint

**46.28 × 27.48 m** over everything, 11.50 m high (the cyclones' outlets).
Build frame: x from the left to the right as seen from the street, y from the
front to the rear, the hall's front left corner at the origin.

| Part | x | y | Height |
| --- | --- | --- | --- |
| Hall | 0–36 | 0–15 | eaves 4.80, ridge 6.68 (soffit) |
| Office wing | 0–11 | −11–0 | eaves 3.90, ridge 5.28 (soffit) |
| Dock house | 13.9–18.1 | −1.6–0 | 4.30–4.44, its floor 1.20 |
| Dock stair | 11.8–13.9 | −3.07–0 | landing 1.20 |
| Board store | 36–42 | 5–15 | 3.80 at the right, 4.40 at the hall |
| Silos | centred on 44.28 | 8 and 12 | 3.2 m across; eaves 8.0, cone 9.05 |

The plan bounds are set by the hall's left rake (x −0.40), the silos
(x 45.88), the canopy (y −11.90) and the wall ladder (y 15.58). Every tier
keeps all four.

## Story height

One storey. The hall is a single workshop 4.8 m to the eaves, ordinary for
woodworking with ducted extraction; the wing is one office storey of 3.9 m at
the eaves under a pitched roof, its floor 0.24 m over the ground.

## Door leaf height

| Door | Leaf (w × h) | Opening |
| --- | --- | --- |
| Office entrance | 1.00 × 2.10 m, boarded with a light | 1.20 × 2.25 m |
| Rear door, dock's side door | 0.96 × 2.10 m | 1.10 × 2.20 m |
| Board door, in the store | 3.60 × 3.60 m, a pair of boarded leaves | the same |
| Dock door | 2.60 × 2.60 m, from the dock's floor | the same, inside the shelter |

A white casing 0.12 m wide goes round every opening but the dock's.

## Window sills

All windows are 2.40 × 1.20 m, two lights with small top lights, sill 1.20 and
head 2.40 m from the ground; from the wing's floor that is 0.96 and 2.16 m, the
head level with the entrance leaf. Two louvres of 1.20 × 0.80 m stand high on
the hall's rear.

## Eave overhang

Eaves and rakes 0.40 m on the hall and the wing, as one 0.20 m slab with
soffit, fascia and gutter. The store 0.30 m at the side and 0.40 m at the ends;
the dock house 0.10 m.

## Construction

`build.py` builds hall, wing and dock house as closed boxes whose walls are
tiles of the board band cut round their openings. Roof slabs, the store, the
dock's fittings, stair, canopy, downpipes, silos and duct, roof ladder and
walkway are unioned with them (`asset_build.union(snap=SNAP)`), so no wall is
left between the volumes. The fans, vents and the duct's drops stand 2 mm clear
of the sheet, which saves cutting them into it. The wall ladder, the silo's
caged ladder, the snow guards and the stair's rails go in after the cleanup,
checked for clashes by `roof_safety.append(check=True)`.

- **Boards:** 0.20 m wide with battens over the joints, on a 0.40 m concrete
  plinth, a drip board at 2.70 m. The band holds eighty boards, each its own
  tone. Every 4 m or so of wall starts at another board, above and below the
  drip board apart, so the band's 16 m repeat never shows.
- **Roofs:** 1:4, both. The hall's ridge runs along the street; the wing's runs
  into the hall's slope and ends on it at y 1.9, in **two true valleys** that
  reach the hall's eave 2.3 m either side of the wing's ridge. No pipe or
  snow guard stands in them.
- **Entrance:** two risers of 0.12 m, a pent canopy of 2.6 × 0.9 m with a lamp
  in its fascia, the sign over it: letters 0.60 m high, straight on the boards.

### Silos and duct

Two silos of ringed sheet on low concrete feet, 0.8 m apart, each one turned
solid with its cone and cyclone. The extract main, 0.55 m across, lies along
the hall's roof behind the ridge on five drops, rises at 45° past the gable and
enters the front cyclone; a 0.40 m branch goes on to the rear one. The front
silo's ladder stands on the side toward the street, 9 m with a cage.

### The board store

A lean-to on the hall's right gable, open to the street between the hall, one
white post and the right wall. It stands on a slab with its top at 0.02 m, has
dark boards on its inner faces and shelters the hall's board door. Six piles of
packed boards, two or three packs high, stand clear of that door.

### The dock

A raised box on a hall that stands at grade: concrete to its floor at 1.20 m,
boards above. The door stands inside a black shelter of 3.4 × 3.1 m, 0.25 m
proud, over two bumpers and a leveller's lip. Its roof fits under the hall's
eave, which sets those heights.

The stair stands between the dock house and the wing: seven risers of 0.171 m
up toward the hall, then a landing to the right, to the dock's side door. Its
handrail is on the left going up, since the landing opens to the right; a
second rail guards the landing's street edge. Nothing stands in front of the
dock over 6 m (x 13–19).

### Roof safety equipment

The hall's six fans stand in a row on the rear slope, so the full kit is there:
a lean wall ladder on the rear wall at x 18, 5.9 m and therefore without a
cage, a roof ladder above it, and a walkway of 21 m along the fans' downslope
side. Snow guards run over the stair and the dock and over the rear door. All
take the gutter's colour.

### Downpipes

Eleven: two on the hall's front, four on its rear, two on each side of the
wing, one on the store's right wall.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,784 | 12,000 |
| `LOD1` | 3,732 | 4,000 |
| `LOD2` | 1,492 | 1,500 |
| `LOD3` | 494 | 500 |

At `LOD0` the pipes take 836, the ladders, cage, walkway, guards and rails
about 1,800, the silos and ducts 890, the fans 336. That is more than a plain
factory of this size has.

| | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | --- | --- | --- | --- |
| Openings | recessed | recessed | flush | one picture a wall |
| Board tiles | every 4 m or so | the same | whole walls | the same pictures |
| Silos, sides | 16 | 12 | 8 | 8, the cyclone 6 |
| Cyclones' outlets | yes | yes | square | none |
| Duct, sides | 12 | 8 | 6 | 4 |
| Duct's drops | yes | yes | none | none |
| Silo's ladder | ladder, cage | thinner | ladder | none |
| Downpipes | 8-sided | 4-sided | straight bars | none |
| Wall ladder | all rungs | every second | every fourth | bare rails |
| Roof ladder, walkway | posts, all rungs | every second rung | every sixth | none |
| Snow guards | posts, two rails | thinner | one rail | none |
| Fans | drums on curbs | the same, 8-sided | square blocks | wedges, broad side to the rear |
| Dock stair | treads, rails | treads, rails | treads | one slope |
| Shelter | pads round the door | the same | the same | painted |
| Board piles | six | six | four | three |
| Vents on the wing | 8-sided | 5-sided | 3-sided | none |

On `LOD3` the parts that stand against a wall are 2 mm clear of it, and the
store is one solid with its bay sunk into the front.

## LOD review

Perspective camera, 1920 × 1080, faces culled from behind: front, oblique, rear
and side views under noon sun and at night, lit (`scripts/review_asset.py`);
the two later switches at 50° also with the sun behind; and from 1.7 m eye
height off a front and a rear corner at 75°.

| Switch | 50° vertical FOV | 75°, by screen size (1.8, 4 and 8 × 46.3 m) |
| --- | --- | --- |
| `LOD0` → `LOD1` | 35 m | 83 m |
| `LOD1` → `LOD2` | 70 m | 185 m |
| `LOD2` → `LOD3` | 120 m | 370 m |

Mean pixel difference over the frame cropped to the building, of 255, the
largest of the views:

| Pair | 50°, day | 75°, day | Night, either |
| --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 0.72 | 0.89 | 0.18 |
| `LOD1`/`LOD2` | 2.66 | 1.18 | 0.86 |
| `LOD2`/`LOD3` | 2.02 | 0.97 | 0.61 |

With the sun behind, at 50°, the largest are 3.92 and 2.10, both from the right;
from eye height at 75° no pair passes 0.9.

- `LOD1`/`LOD2`: the largest difference, from the right at 70 m, is the silos'
  shading going from twelve facets to eight, and the cage going. The reveals'
  shadows and the stair's rails go too.
- `LOD2`/`LOD3`: at 120 m and 50° the two vents, the walkway, the silo's
  ladder, the cyclones' outlets and, in the shade of the left side, the two
  downpipes are seen to go on a close look, and the silos lose the glint of
  their corrugation. The silos, cyclones, duct, stacks, valleys, sign,
  casings and corner boards stay. No distance override.

Consumer switching and performance are not measured here.

## Interior geometry

The validator's hidden-surface test finds:

- 464 of 5,784 triangles at `LOD0` (8.0 %, 129 m² of it vertical), 270 at
  `LOD1` and about a hundred at `LOD2`. The area is the store's: its walls behind the piles
  and the faces the piles turn to one another 0.1 m apart. The rest is
  brackets, bar ends and pipe backs.
- 56 of 494 at `LOD3` (11.3 %, 225 m² vertical): the same and the 2 mm slots
  between the hall and the store, the dock house and the stair. They are faces
  of closed solids and are kept; joining the parts to the walls costs more
  triangles than it removes.

A void between the wing's roof and the hall's sheet is filled: the wing's slab
is solid where it runs on into the hall.

## Known simplifications

- No interior shows: the doors are shut and the glass is opaque.
- Painted, not modelled: battens, drip board, casings, corner boards, gutters,
  roof seams, the silos' corrugation and flanges, the sign's letters (relief in
  the normal map), the leveller's pit, the packs' bearers and straps.
- The cyclones have no legs; they stand on the silos' cones.
- The silos have no hatch or discharge.

## Texture set

One set of 1024 × 1024 PNGs for every tier: ORM, normal map, emission and three
albedos, six unique textures in all.

- **Density:** 64 texels/m on the walls, windows, doors, dock and sign.
  Deviations: 48 on the board door and the silos, 32 along the stacks' sides,
  24 on the store's inside, 21–40 on the cones, cyclones and fans, 20 on the
  corner boards' height; the roof band 64 along the eave and 12 up the slope;
  12–16 on `LOD3`'s wall pictures and 12 up its silos.
- **Layout** (`facade_atlas.py`): the board band at the bottom, V the height
  from the ground; doors, windows, silo sheet, stacks and sign above; then the
  roof and eave bands. Bands wrap in U every 16 m. Floor slabs, flat patches
  and `LOD3`'s wall pictures at the top. A gable's tip samples the boards
  lower down.
- **Far pictures** (`far()`): `LOD3`'s walls and silos are composed from
  the finished maps, filtered in linear values, so the rings and the windows
  keep their places.
- **Supersampling:** `atlas.SS` = 4.
- **Relief** in the height channel: battens 20 mm, casings 22 mm, roof seams
  32 mm, drip board 34 mm, letters 35 mm, silo corrugation ±8 mm and flanges
  50 mm, gutters 60 mm in radius.
- **Padding:** 2 px round regions, then `atlas.pad()`.
- **Weathering:** moderate. Splashed plinths and wall feet, faint runs under
  the drip board, faded paint, tyre dirt on the board door and the dock, rain
  marks and a little rust on the galvanised plant.
- **Mip review** (`scripts/review_atlas_mips.py`), every colour by day and the
  default at night: mip 2 on `LOD1` at 70 m, mip 3 on `LOD2` at 120 m
  and mip 4 on `LOD3` at 240 m show no wrong colour from a neighbour. `LOD3`'s
  wall pictures blur when forced to mip 4, a stress case only: at 240 m and 50°
  their density calls for about mip 2.

## Glazing treatment

`scripts/glazing.py`, `rooms()` on the finished albedo, base (50, 54, 57). The
entrance's light drew a level under the 45–70 band and is raised 1.25 times in
linear light (`ENTRY_GAIN`).

Measured inside the panes, the same in every variant: median sRGB (49, 53, 56),
5th to 95th percentile 46–64, single texels 42–69, roughness 0.08, metallic 0.
The casings are sRGB (225, 222, 212) in the default colour.

## Variant list

| Name | Boards | Casings | Roof | Letters |
| --- | --- | --- | --- | --- |
| `straw_yellow` (default) | straw yellow | white | pale grey | dark brown |
| `light_grey_boards` | light grey | white | graphite | near-black |
| `dark_brown_boards` | dark brown | cream | pale grey | cream |

Albedo only; the doors follow each scheme. The silos, duct, stacks and concrete
are the same in all.

## Night lighting

Night-lit, `_emission.png` on every tier.

- **Glazing**, neutral grey through `glazing.night_rooms()`: every window and
  the lights in the entrance, dock, side and rear doors.
- **The lamp** in the canopy's fascia, an even warm white, sRGB
  (255, 206, 140): the mask's only coloured pixels. The sign is not lit.
- **Default state:** factor zero. **Reference lit factor:** linear (1.0, 0.92,
  0.80).
- **Control:** one control for the whole building, lamp and windows together;
  shared window UVs rule out single windows.
- `variants.png`: day over night for the three colours, fixed exposure. No
  separate light spill was simulated.
- Checked lit on all four exported tiers: the same windows and lamp on each.
- Pending in the consumer: intensity, and off/on in its own scenes.

## Export

```
python3 facade_atlas.py export                       # the six PNGs
blender --background source.blend --python build.py  # tiers, previews, sidecar
```

Textures first. `blender --background --python build.py` builds from an empty
scene; `-- facts` and `-- variants` do one thing alone.

GLB through `asset_build.Asset.export_all()` (`+Y` up, kept original textures,
placeholder `bufferView`s stripped, emission factor zeroed). Traced on all four
files: one opaque material; albedo to `baseColorTexture`, ORM to
`metallicRoughnessTexture` and `occlusionTexture`, normal map at scale 1,
emission with factor 0.

### Facts sidecar

The pivot is build (22.74, 1.84, 0). The footprint is the outline of hall, wing
and dock house, with the open store's two walls as an L 0.15 m thick: its floor
is not indoors. One storey of 634.24 m², the hall and the wing inside 0.2 m
walls. Five doors: `office` (main) at the wing's floor, 0.24 m; `boards` and
`rear` on 0.02 m floor slabs; `dock` and `dock_side` at the dock's floor,
1.20 m, which is no listed storey, so their `storey` is null.

## Review status

Checked here:

- `scripts/validate_asset.py`: no FAIL; the one WARN in a working tree is
  `source.dirty`, until the sidecar is written from a commit.
- Six orthographic views, raised three-quarter views and close views of the
  dock, entrance, store, roof plant, valleys and silos. Corrected after them:
  a closed void under the wing's ridge, rings that changed size and a cap that
  turned pointed between the silos' tiers, a glaring slope in place of the
  stair, blank wall over the wing's roof on the far tiers, `LOD3` fans that
  read as arrowheads, and glass rougher than its band.
- Tier pairs at the distances above by day and night, mip stress renders in
  every colour.
- Every solid of every exported tier: closed, wound one way, positive volume.
- The sign at 60 m; the building beside two other factories of the catalog at
  120 and 300 m.

Pending in the consumer: tier switching, mip filtering and compression, night
intensity, frame time and memory.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Textures: system Python
3.14, numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0.
