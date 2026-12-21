# terassulatto_sheet_hall

## Style brief

A small Nordic electric-arc steel mill: scrap in at one end, finished steel
out at the other. A melt shop of the 1970s in dark trapezoidal sheet, with a
filter plant added in the 1990s. A generic composite, not any real works.

What it has to be known by, from any side:

- the tall melt hall with the **furnace box** standing through its roof;
- the **gas cleaning in reading order**: a fat ribbed duct from the box over
  the hall's edge into the filter house, the fan behind it, the stack last;
- the open **scrap bays** and the door the loader feeds;
- a long low finishing bay on the street and a small two-storey office with
  the sign TERÄSVALIMO.

No company's stripes, marks or colours are used.

## Category and secondary use

`industrial/`. The office strip is part of the works, not a second use.

## Hero/landmark status

None: ordinary ceilings, one 1024 atlas.

## Footprint

**42.00 × 26.00 m** over everything, 22.00 m high (the stack). Build frame: x
from the left to the right as seen from the street, y from the front to the
rear.

| Part | x | y | Height |
| --- | --- | --- | --- |
| Melt hall | 6.0–30.0 | 12.0–25.6 | eaves 13.5, ridge 14.65 |
| Furnace box | 12.0–18.0 | 15.8–21.8 | 17.5 |
| Finishing bay | 12.0–41.7 | 2.0–12.0 | eaves 7.5, ridge 8.43 |
| Office | 0–12.0 | 0.5–7.0 | 7.0 |
| Filter house | 0.8–4.8 | 8.6–16.6 | 4.3–10.5, on legs |
| Fan on its base | 1.1–4.5 | 17.9–21.2 | 3.2 |
| Stack | 2.1–3.3 | 22.8–24.0 | 22.0 |
| Scrap bays | 30.0–42.0 | 19.2–26.0 | walls 2.8 |

The plan bounds are set by the office's left wall (x 0), the bay's rake and
the scrap bays' end wall (x 42), the entrance canopy (y 0) and the hall's rear
eave and the bays' rear wall (y 26). Every tier keeps all of these.

The loader's lane, y 12.0–19.2, is open from the side yard to the scrap door:
**7.2 m** between the finishing bay's wall and the scrap bays (6.8 m under the
bay's eave, which is 7.5 m up).

## Story height

Office: two storeys of 3.20 m. The melt hall and the finishing bay are single
tall rooms (13.5 and 7.5 m to the eaves), as such halls are.

## Door leaf height

| Door | Leaf (w × h) | Opening |
| --- | --- | --- |
| Office entrance | 1.00 × 2.10 m | 1.90 × 2.50 m, with a side light and a transom above the leaf |
| Man door in the finishing bay | 0.86 × 2.08 m | 1.00 × 2.15 m |
| Loading door | 4.00 × 4.50 m | the same: a sectional overhead door |
| Scrap door | 4.50 × 5.00 m | the same: a pair of sliding plate leaves |

## Window sills

- **Office:** 1.80 × 1.40 m, sill 0.90 and head 2.30 m over each floor, the
  head 0.20 m over the entrance leaf. Five upstairs and four beside the
  entrance on the street, two a storey on the left and the rear.
- **Ribbons** under the eaves: 1.50 m high, sill 11.0 m on the melt hall and
  5.0 m on the finishing bay, over the cranes and machines.

## Eave overhang

Eaves 0.40 m, rakes 0.30 m, on both halls; the soffits, fascias and gutters
are modelled as one 0.30 m slab. The office has a parapet instead and the
furnace box a cap 0.12 m out.

## Construction

`build.py` builds the hall, the bay and the office as closed boxes whose walls
are plain rectangles between the atlas's bands and the openings; `heal()`
closes the T-junctions. The gable slabs, furnace box, duct, filter, fan,
stack, scrap bays, heaps, canopy and downpipes are closed solids unioned with
them (`asset_build.union(snap=SNAP)`). After cleanup the thin kits go in as
closed solids that touch nothing, checked for clashes by
`roof_safety.append(check=True)`: ladders, cages, railings, bracing, gallery,
lamps and sign.

- **Roofs:** both gables at exactly 1:8. The bay's rear eave runs into the
  hall's front wall for x 12–30 and stays free over the scrap yard.
- **Wall sheet:** ribs every 0.25 m, painted, over a 0.45 m concrete kerb. The
  sheet repeats every 3.5 m up the wall, with a lap line at z 4.0, 7.5 and
  11.0, as sheet lengths do. A pale 1.0 m band runs under every eave.
- **Raw gas duct:** 1.10 m across, along y 17.4 at z 16.35 from the box's left
  side, on a saddle on the hall's roof, then down over the hall's edge into
  the filter's roof.
- **Filter house:** 4 × 8 × 6.2 m on six legs with X-bracing, two hoppers, a
  screw conveyor and a dust box under them. The clean gas duct (0.84 m)
  leaves its rear wall and drops to the fan.
- **Fan:** inlet box, casing and motor on a concrete base, with a breeching
  into the stack.
- **Stack:** 1.20 m across, plain dark steel with flange rings, hollow for the
  top metre, one gallery at 17.7 m with its gap at the ladder.
- **Scrap bays:** three, 3.6 m wide and 6.5 m deep inside, 0.30 m concrete
  walls. The heaps are faceted height fields, peaks 1.8–2.6 m, about 0.4 m
  lower from `LOD2` on.

### Roof safety equipment

The roofs are 1:8, so `CLAUDE.md` asks for the wall ladder alone: a caged one
up the hall's left gable at the rear corner, passing outside the rake. A short
ladder goes on from the roof up the furnace box. The filter's roof and the
stack's gallery have their own caged ladders. All are the kit's lean form and
take the gutter's colour.

### Downpipes

Eight, from the painted gutters: one at the hall's front (in the courtyard
behind the office), three at its rear, three on the bay's front, one at its
rear.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 7,094 | 12,000 |
| `LOD1` | 3,596 | 4,000 |
| `LOD2` | 1,492 | 1,500 |
| `LOD3` | 498 | 500 |

At `LOD0` the four ladders and three cages take 2,754 and the other thin kits
(railings, bracing, gallery, lamps, sign) 544: 27 % of the tier's ceiling, a
little over the usual quarter for trim. They are what makes the gas cleaning
read as steelwork from the side.

| | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | --- | --- | --- | --- |
| Openings | recessed | recessed | flush | flush, mostly in wall pictures |
| Downpipes | 8-sided | 4-sided | 3-sided | painted on the bay's front |
| Ladders | all rungs | every third | bare rails, hall and stack | none |
| Railings, bracing | all | top rail, bracing | none | none |
| Stack sides | 12 | 8 | 6 | 4 |
| Stack gallery | deck, rails | deck, rail | a plain plate | none |
| Raw duct sides | 12 | 8 | 6 | 4 |
| Filter's legs | 6 | 6 | 6 | 2, tapered |
| Hoppers | 2 | 2 | 2 | one taper |
| Ventilators | box and cap | box and cap | box | box |
| Office parapet | yes | yes | yes | flat roof |

`LOD3` takes five walls from one painted picture each (Texture set), so that
500 triangles still carry every window, door and pier.

## LOD review

Perspective camera, 1920 × 1080, faces culled from behind, front, oblique,
rear and left views, noon sun (`scripts/review_asset.py`).

| Switch | 50° vertical FOV | 75°, by screen size (1.8, 4 and 8 × 42 m) |
| --- | --- | --- |
| `LOD0` → `LOD1` | 35 m | 76 m |
| `LOD1` → `LOD2` | 70 m | 168 m |
| `LOD2` → `LOD3` | **200 m** (reviewed at 120 m) | 336 m |

- `LOD0`/`LOD1`: no visible change; mean pixel difference at most 0.41 of 255
  over the asset's frame.
- `LOD1`/`LOD2`: mean difference up to 1.5 at 70 m. The openings flatten and
  the bracing and railings go.
- `LOD2`/`LOD3`: mean difference up to 3.0 at 120 m and 1.3 at 336 m, with the
  same mean colour within 1 level.
- **Distance override:** at 120 m the stack's gallery, a line about 25 px
  wide and 1 px thick, is seen to go, and so is the office's parapet. Hence
  200 m for the last switch at 50°. At 336 m and 75° the gallery is 5 px wide
  and a quarter of a pixel thick.
- Night at 120 m: the lit windows, ribbons, lamps and the glowing strip match
  between `LOD2` and `LOD3`.

Consumer switching and performance are not measured here.

## Interior geometry

- The validator's hidden-surface test finds 297 of 7,094 triangles at `LOD0`
  (4.2 %, 4.8 m² of it vertical), 75 at `LOD1`, 31 at `LOD2`, none at `LOD3`.
- They are the backs of parts held 1.5 mm off a wall (the sign), the kits'
  bar ends, and wall strips behind downpipes and in the slot between the
  scrap bays' rear wall and the hall. All are closure faces of closed solids
  and are kept.
- The stack is open at the top for 1.0 m and closed by a sooted floor.

## Known simplifications

- No interior shows: the doors are shut and the glass is opaque.
- The scrap bays' floor and the lane are the consumer's ground.
- The filter's bracing is one X a side in each frame along its length only.
- The clean gas duct is a triangle in section at `LOD3`, and the fan, its
  motor and the breeching one block.
- At `LOD3` the rear wall of the hall has no louvres and no downpipes.
- Painted, not modelled: sheet ribs and laps, flashings, gutters, the filter's
  stiffeners and hatches, the ducts' stiffening rings, louvre blades.

## Texture set

One set of 1024 × 1024 PNGs for every tier: ORM, normal map, emission and
three albedos, six unique textures in all.

- **Density:** 64 texels/m on the cladding, bands, ribbons, office windows,
  entrance and man door. Deviations:
  - 40 on the large doors, scrap heaps, filter, furnace box, louvres and
    concrete;
  - 27.5 on the ducts and 24 on the stack;
  - 16 on the office's felt roof;
  - about 14–21 on the hoppers and the fan's casing.
- **Layout** (`facade_atlas.py`): full-width bands at the bottom (cladding
  with its kerb, pale band, ribbon, eave with gutter, roof), which wrap in U
  every 16 m; above them the single regions, floor slabs and flat patches.
- **`LOD3`'s wall pictures** (`FAR`): the office's front and left walls, the
  finishing bay's front (its left half, mirrored) and right gable, and the
  hall's right gable. `far()` composes them from the finished atlas in linear
  light at about 5–10 texels/m, in every map, so they cannot drift from the
  near tiers. The office's rear wall borrows the left one's.
- **Supersampling:** `atlas.SS` = 4; the wall pictures 12 samples a texel.
- **Relief** in the height channel: ribs 35 mm, casings and frames up to
  30 mm, plate door frames 50 mm; gutters 70 mm in radius.
- **Padding:** 2 px round regions, then `atlas.pad()`; 4 px round the wall
  pictures.
- **Weathering:** moderate. Soot under the furnace box's cap and on the roofs,
  rust under the stack's flanges, the filter's stiffeners and the scrap
  door's foot. The repeating bands carry only noise.
- **Mip review** (`scripts/review_atlas_mips.py`): mips 3 and 4 forced at
  120 m on `LOD2` and `LOD3` show no wrong colour from a neighbour on the
  bands and near regions. The wall pictures blur away when forced there, a
  stress case only: at 120 m they are drawn at about mip 0. At 336 m and 75°
  with the mips each tier would use (4 for `LOD2`, 2 for `LOD3`'s pictures),
  the mean colours agree within 0.3 of 255.

## Glazing treatment

`scripts/glazing.py`, `rooms()` on the finished albedo. Measured under the
emission mask: median sRGB (49, 52, 55), 5th to 95th percentile 34–72,
roughness 0.08, metallic 0; 0.29–0.34 of the trim's brightness.

## Variant list

| Name | Cladding | Eave band | Furnace box |
| --- | --- | --- | --- |
| `dark_brown` (default) | dark brown sheet | pale cream-grey | warmer brown |
| `brick_red` | muted brick red | blue-grey | darker red |
| `light_grey` | weathered light grey | darker grey | muted red panel; red doors |

Albedo only; the filter, duct, stack, concrete and scrap are the same in all.
A low works complex in three coherent colours, one to a building.

## Night lighting

Night-lit, `_emission.png` on every tier.

- **Glazing**, neutral grey through `glazing.night_rooms()`: the office's
  windows and glazed entrance, the lights in the loading and man doors, and
  the halls' ribbons at 0.42 of the office's level.
- **Luminous fixtures**, in their own colours: a wall lamp over each of the
  four doors (warm), and one louvred strip, 2.40 × 0.45 m, low on the furnace
  box's front (dim orange). The sign is not lit.
- **Default state:** factor zero. **Reference lit factor:** linear (1.0, 0.88,
  0.72), as the catalog's other works buildings.
- **Control:** one control for the whole building, fixtures included; shared
  window UVs rule out single windows.
- `variants.png`: day over night for the three colours, fixed exposure. No
  light spill was simulated.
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
emission with factor 0; `POSITION`, `NORMAL` and `TEXCOORD_0` only.

### Facts sidecar

The pivot is build (21, 13, 0). The footprint is the outline of the melt hall,
finishing bay and office. The filter's legs, fan, stack and scrap bays' walls
stand outside it but inside the plan bounds. Two storeys: the ground, 663.56
m², and the office's upper floor, 70.76 m². Four doors, all on 0.02 m floor
slabs: `office` (main, facing the street), `loading`, `loading_man` and
`scrap`, facing the side yard. The loader's lane is open ground beside the
hall, not a passage.

## Review status

Checked here:

- `scripts/validate_asset.py`: no FAIL; the one WARN in a working tree is
  `source.dirty`, until the sidecar is written from a commit.
- Six orthographic views, raised three-quarter views and eye-level views of
  the entrance, side yard, lane and fan; corrections made after the first
  round to the ducts' rings at their bends, the large doors' meeting lines,
  the stack's and lamps' colours and the scrap's contrast.
- Tier pairs at the distances above, by day and at night; the other two
  colours at 120 m; mip stress renders.
- An 8 m rigid truck (wheelbase 4.5 m, 2.55 m wide) in an 18 m side yard on
  the right: it drives in from the street, backs through a quarter turn
  square onto the loading door and drives out, by a swept-path sketch, at
  turning radii of 6 to 9 m at the rear axle.

Pending in the consumer: tier switching, mip filtering and compression,
night intensity, frame time and memory.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Textures: system Python
3.14, numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0.
