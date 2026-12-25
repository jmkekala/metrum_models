# metsatyomaan_taukokoppi

## Style brief

The break cabin (*taukokoppi*) of a Finnish logging landing, 2005–2020: a small
sheet-clad site hut on two squared timber skids cut up at the ends like a sledge's
runners, so that a lorry's winch can draw it up and set it down. Open underneath, a
roof falling to the rear, a plain steel door up one grated step under a small canopy,
one broad window beside it and one in the right gable, a stove's short pipe. In use:
mud thrown up on the lowest half metre, algae on the shaded rear, runs under the sills.

It shares the peat works' colours, not their cabin's form. No text and no mark; a
general type, in no particular hut's likeness.

## Category and secondary use

`buildings/industrial/`. No secondary use: a break room.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings, the atlas 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 6.18 × 2.98 × 2.745 m, to the stove pipe's rim |
| Walls | 5.90 × 2.44 m; the roof 2.70 m at its front edge, 2.46 m at its rear |
| Step | 1.10 × 0.36 m |

On every tier the plan's sides are set by the skids' ends, its front by the step, its
rear by the generator lead's box. The pivot is at ground level on the plan's centre.

## Story height

One floor, 0.30 m over the ground: skids 0.125 m, bearers to 0.20 m, a floor frame of
0.10 m. From the floor to the roof's underside 2.32 m at the front and 2.10 m at the
rear. Lower than a house's storey: the whole hut has to travel on a lorry.

## Door leaf height

0.90 × 2.00 m, steel, with a small square light; no transom. Its threshold is at
0.30 m, two risers of 0.15 m up. Its head is at 2.30 m and the casing's at 2.35 m,
0.27 m under the roof.

## Window sills

Both windows: sill 0.95 m and head 1.95 m over the floor (1.25 and 2.25 m over the
ground), just under the door's head.

- Front, 1.50 × 1.00 m, two lights.
- Right gable, 1.00 × 1.00 m, one light.

The rear and the left gable have none, only air grilles.

## Eave overhang

0.10 m at the front, 0.05 m at the rear, 0.04 m at the sides: a transported hut has no
eaves. The canopy over the door stands out 0.36 m.

## Construction

- **Cabin:** one closed shell made face by face (`scripts/mill_build.py`, `Shell`):
  the floor frame flush with the walls, the walls and a roof slab 0.07 m thick that
  falls 1 in 11 to the rear.
- **Everything else** is a closed solid of its own at least 2 mm apart, tested on
  every tier for closed edges, signed volume and contact.
- **Skids:** two of 0.16 × 0.125 m, 6.18 m long, 0.14 m past either wall, their ends
  cut up from 0.18 m in, a steel towing loop on each end. Five bearers lie across them;
  between these one sees under the floor from the front, and between the skids from
  the gables.
- **Openings:** the windows stand 0.07 m back, the door 0.08 m on its own sill at
  0.30 m, so it needs no floor slab. A tier that leaves an opening flat shows the same
  texels in the same place.
- **Step:** one tread 0.15 m up, 1.10 m wide and 0.36 m deep, on two cheeks, 0.06 m
  off the wall. Two risers, so no handrail.
- **Front:** a canopy 1.24 × 0.36 m on two struts, a bulkhead lamp on the handle's
  side, sill flashings 5 cm deep.
- **Stove pipe:** 0.13 m across on the roof's low rear side, open at the top round a
  sooted flue. It is short (0.24 m) to stay within a transport height of 2.75 m, and
  its flue 0.16 m deep, to stay clear of the roof below, not the usual metre.
- The roof is under 1:8 and the pipe is reached from the ground, so there is no roof
  safety kit. No gutter, so no downpipes: such a roof drips over its rear edge.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 504 | 12,000 |
| `LOD1` | 444 | 4,000 |
| `LOD2` | 364 | 1,500 |
| `LOD3` | 200 | 500 |

`LOD0`: skids, bearers and loops 212, stove pipe 96, cabin 76, step 36, canopy 36,
sills 24, lamp 12, lead's box 12. A plain box needs no more, and none is added.

- `LOD1`: fewer sides on the pipe; three-sided struts and loops.
- `LOD2`: no struts, no collar on the pipe; the loops plates.
- `LOD3`: openings flat; no sills or loops; the gap over the skids is their picture.
  Skids with their cut ends, step, lamp, canopy, pipe and box stay.

## LOD review

Exported tiers, Cycles, perspective, 75° vertical FOV, 1920×1080, at 11, 25 and 50 m,
for a consumer that switches by screen size: face-on and oblique from eye level
(1.7 m), raised front and raised rear.

| Pair | Distance | Pixels over 24 levels apart, by view |
| --- | ---: | --- |
| `LOD0`/`LOD1` | 11 m | 12, 10, 26, 12 |
| `LOD1`/`LOD2` | 25 m | 8, 13, 11, 7 |
| `LOD2`/`LOD3` | 50 m | 63, 114, 69, 0 |

- The hut is about 90 × 40 px at 50 m. What moves there is the shadow of the openings'
  heads and the tops of the skids; the step, the lamp and the skids stay.
- By night `LOD1`/`LOD2` at 25 m differ by at most 2 px. At 50 m the panes' edges move by about a pixel in the oblique views
  (136 and 132 px), as the reveal no longer hides a strip of them. Accepted.

## Interior geometry

The validator's sampled test marks about 7 % of the triangles, 0.3 m² of them
vertical. They are kept closure faces of the disjoint solids: the bearers' tops and
undersides, the skids' tops, and the backs of the lamp, canopy and box 2 mm off the
wall. There are no partitions inside.

## Known simplifications

- The ribs, casings, cover strips, frames, grilles, hinges, the lead's socket and the
  grating are texture; the grating is opaque.
- Nothing is modelled behind the glass.
- The step stands loose on the ground, as it does on site.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask. Painted by
`facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m on walls, roof, step and skids. Deviation: 96 on the lamp and
  the lead's box, whose artwork is small.
- **Layout:** each wall is one picture from the floor frame's foot to the roof, its
  openings in place, so nothing repeats; the roof is another. Then a skid's side, the
  small faces and flat patches of 60 × 44 px. Gutters of 6 px or more, filled by
  `atlas.pad()`. More than half of the sheet is free.
- **Relief:** level ribs 10 mm every 0.125 m (8 px), corner flashings 18 mm, cover
  strips 16 mm, casings 20 mm, roof ribs 35 mm every 0.25 m, checks in the skids 6 mm.
- **Mud:** `weathering.py`'s settled-dust field in a forest road's brown (sRGB
  106, 92, 74), fading out within 0.5 to 0.8 m up the walls, on step and skids.
- **Mips:** level 3 rendered at 50 m on `LOD3`, oblique and raised rear: windows, corner
  flashings, lamp, skids and step hold; the ribs fade evenly, without moiré.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night. Base
colour sRGB 46 by the validator's measure (0.024 linear) in every variant, 0.22 of the trim's,
roughness 0.08, metallic 0.

## Variant list

The peat works' colours (`PEAT` in `scripts/mill_kit.py`). Steel, glass, roof sheet,
timber and mud stay.

- `light_grey` (default): light grey sheet, blue-grey edges, casings and door.
- `faded_green`: faded green sheet, dark green-grey edges.
- `dull_red`: dull red sheet, dark grey edges.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on the two
  windows and the door's light; bound on every tier, factor zero.
- **Luminous fixture:** the lamp by the door, front and sides, warm white
  (255, 206, 140), on every tier. The brief asks for it. It shares the mask's one
  control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row only,
  in the catalog's setup.
- **Control:** the whole mask at once. Each window has its own texels, but the factor is
  one.
- **Spill:** the renderer's own from the emissive faces; no light is placed. Pending in
  the consumer: intensity, schedule and spill.

## Export

- One material, `metsatyomaan_taukokoppi`, on every tier; base colour, ORM (occlusion
  and metallic-roughness), normal map and emission bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the walls' outline, not the
  skids'. The floor's area is inside walls 0.10 m thick.

## Review status

Done here:

- The six views and near views with a 1.8 m figure; a second pass after critique
  (coarser, calmer ribs; the skids moved out to the walls and lowered under real
  bearers; a darker, cleaner floor frame).
- The tier comparisons, the night pairs at 25 and 50 m and mip 3 above; every variant by
  day and night at `LOD0`.
- `scripts/validate_asset.py`.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless, on the CPU; the MCP addon was not used. System Python with
numpy, scipy and Pillow for the textures.
