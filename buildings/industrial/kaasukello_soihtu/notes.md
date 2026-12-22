# kaasukello_soihtu

## Style brief

The gas store (*kaasukello*) and flare (*soihtu*) of a Finnish wastewater plant
of the 2010s or 2020s, serving a town of some 25,000 people: a double-membrane
dome 8 m across, a pale and slightly weathered three-quarter sphere of coated
fabric held down on a low concrete ring by a bolted steel ring. A blower in a
small grey box keeps its outer skin tight through a black hose. The gas line
runs along its right side, through a relief pot and a flame trap, to a slim
closed flare on a railed slab in the front right corner.

What tells it from a radar dome or a golf ball is the welded seams running from
the crown alone, without panels or dimples; from a tent, the way it turns under
to a bolted foot; and, from either, the pipework, the hose and the flare with
its heat-stained mouth. Finnish and Nordic, in no particular plant's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a wastewater plant. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 8.96 × 8.96 × 6.00 m, the dome's crown the highest |
| Dome | 8.00 m across at 2.00 m, 7.42 m at its foot; concrete ring 7.90 m, 0.40 m high |
| Flare | 0.60 m across, mouth at 5.50 m; slab 1.90 × 1.90 × 0.15 m; rail top 1.25 m |
| Gas line | 0.22 m, its middle 0.96 m up; relief pot 1.35 m, its vent to 3.02 m |
| Blower, control cabinet | 0.90 × 0.60 × 0.85 m and 0.60 × 0.32 × 1.34 m, on their pads |

The sides are set, on every tier, by the dome's widest ring (left and rear) and
the flare's slab (front and right). The pivot is at ground level on the plan's
centre.

## Story height

n/a: no occupied floor.

## Door leaf height

n/a: no door. Against a 1.8 m figure the control cabinet is chest-high and the
guard rail 1.10 m over the slab.

## Window sills

n/a: no window. The round port in the fabric, 0.48 m across and 4.6 m up, is for
looking at the inner skin and is painted black rubber, not glass.

## Eave overhang

n/a: no roof. The dome overhangs its concrete ring by 0.05 m.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), tested on every tier with each solid's signed volume
and closed edges. Nothing is unioned.

- **Dome:** concrete ring, clamping ring and fabric in one solid of 80, 60, 40
  and 20 sides by tier: a sphere of 4.00 m radius, its middle 2.00 m up, closed
  in a point at 6.00 m. The side counts are multiples of 4, so corners lie on
  the plan's axes and the bounds hold exactly, and of the 20 strips of fabric, so
  every seam runs along an edge. A ring lies at the widest height on every
  tier. The fabric is shaded smooth throughout, the rings below it sharp.
- **On the fabric:** the port, the air inlet's collar at the front left, and at
  the rear the outlet that holds the pressure, a bent pipe.
- **Air:** the blower's box on a pad and its hose, 0.20 m, up and over.
- **Gas:** out of the ground at the rear right, through the relief pot, past the
  dome's own pipe, which leaves the concrete ring, a stop valve with a yellow
  wheel and the flame trap, and between the rails into the flare. The pipe's
  size and the steels match `madattamo_torni`'s.
- **Flare:** a shroud open at the top to 1.0 m down, with a flanged foot, a thin
  pilot line, and a lamp on its front. No flame.
- **Rail:** round the slab, open 0.80 m on the left, by the control cabinet.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,508 | 12,000 |
| `LOD1` | 2,790 | 4,000 |
| `LOD2` | 1,438 | 1,500 |
| `LOD3` | 498 | 500 |

The dome takes 2,878, 1,678, 878 and 318 of them: its outline is what the
tiers are spent on. At `LOD0` the gas line takes 628, the hose and blower 308,
the flare 286, the port and collars 232 and the rail 152.

## LOD review

Perspective, 1920 × 1080, back faces culled, adjacent tiers from the front,
oblique and rear under two sun directions, and at the 75° distances from both
sides at eye level:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 9 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 16 m |
| `LOD1` → `LOD2` | 70 m | 36 m |
| `LOD2` → `LOD3` | 120 m | 72 m |

- **Outline:** the most a side of the dome cuts inside the true circle is 0.3,
  0.5, 1.2 and 4.9 cm by tier in plan, and up to 6 cm between `LOD3`'s levels:
  about 0.6 px at its nearest switch, and less on the other tiers. No corners
  were seen at any switch; enlarged, `LOD3`'s show.
- `LOD0` → `LOD1`: fewer sides only. No difference was found side by side.
- `LOD1` → `LOD2`: the port loses its steel rim, the pipe its stands, the
  flare its pilot line and foot flange, the rail its middle posts.
- `LOD2` → `LOD3`: the clamping ring and the ledge become one slope in a darker
  steel, so that it is no brighter than the steps were; the flare has 5 sides;
  the port, the valve's wheel, the relief pot and the lamp become simple
  prisms; the rail keeps its top bar without the opening; the collars, the
  flame trap, the pads and the dome's own gas pipe go. The trap's loss can be
  seen from the right when the tiers are laid side by side at 72 m and 75°.
- In the cropped frames at most 0.51 % of the pixels change by more than 24 of
  255 levels at any switch, 0.06 % by more than 60.

Not measured in a consumer.

## Interior geometry

The validator counts 108 of `LOD0`'s 4,508 triangles (2.4 %) as hidden, 71 on
`LOD1`, 30 on `LOD2` and 3 on `LOD3`. They are closure faces between solids a
few millimetres apart: the undersides of the blower, the cabinet and the flare
on their pads, and pipe ends at what they join. They are kept because they
close each solid. Nothing is modelled inside the dome.

## Known simplifications

- The dome is always full; the inner skin that rises and falls is not seen.
- Seams, the slight swell of the fabric between them, bolts, the flare's
  hoops and air slots and the cabinets' fronts are texture.
- The gas line leaves the ground at the plan's edge and joins nothing there.
- No flame, cables, earthing, lightning mast or safety zone, and no lettering:
  one warning triangle on the control cabinet.
- The distances between the gas store, the flare and the blower are what the
  size allows, not a real plant's safety distances.

## Texture set

- **Files:** four 1024² PNGs: one albedo, one ORM, one normal map and one
  emission mask, shared by every tier.
- **Density:** 64 texels/m along the fabric's strips, on the flare, its slab and
  the concrete's height. Deviations: 81 round the dome at its widest, more
  toward the crown as the strips narrow; the crown's picture 72; the blower's
  and the cabinet's fronts 96.
- **Layout:** three full-width bands that wrap in U and go twice round the dome
  (the fabric from its foot to 74° up, the clamping ring, the concrete ring),
  then the crown from above, the shroud unrolled, the slab, the two fronts and
  flat patches. The seams are painted wider toward the crown, so they stay
  9 cm on the mesh. The fabric runs on 48 px past its upper edge: it is
  squeezed to about a quarter there and so read from coarse mips early.
  `atlas.pad()` fills the rest.
- **Painting:** `scripts/mill_kit.py` on `scripts/atlas.py` at 4 × 4 samples.
  The flare's heat colours are an ordered dither of three steels, blended by the
  downsampling.
- **Weathering:** `scripts/weathering.py`, with height: a grey film and faint
  runs from the crown, a little green where the fabric turns under, a splashed
  ring. The fabric averages sRGB 208, 208, 201.
- **Relief:** the fabric's swell (12 mm), its seams (4 mm), bolts and hoops
  (20 mm), the cabinet's door (12 mm).
- **Mips:** levels 3, 4 and 5 rendered on `LOD0` and `LOD3`. Levels 3 and 4 are
  clean. At level 5 the seams average out and the crown's edge shows faintly.

## Glazing treatment

n/a: no glass.

## Variant list

- `pale_concrete` (only): white fabric, pale concrete, galvanised and blue-grey
  steel. The plant's basins and tanks have the same single colour; nothing here
  takes the colour of the buildings' facades.

## Night lighting

- **Mask:** `_emission.png`, bound on every tier with the factor zero. There is
  no glazing in it.
- **Luminous fixture:** one warm white lamp (255, 206, 140) on the front of the
  flare's shroud, 2.62 m up, over the slab, on every tier. Its flat patch, with
  the padding round it, is the mask's only lit region.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once, so the one lamp.
- **Spill:** not simulated. Pending in the consumer: intensity and schedule.

## Export

- One material, `kaasukello_soihtu`, on every tier; base colour, ORM (occlusion
  and metallic-roughness), normal map and emission bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. It lists no storeys, dwellings or
  doors. The footprint is the concrete ring and the flare's slab as one outline,
  bridging the 0.4 m between them; the blower, the cabinet and the pipes are
  left out.

## Review status

Done here:

- Validator: 0 FAIL.
- Six views of `LOD0`, plus eye level, the crown, the flare, the blower and the
  gas line.
- Adjacent tiers at the six switch distances under LOD review, in two sun
  directions, and from eye level at the three 75° ones.
- Texture bindings and factors read from every tier's file.
- All four tiers at night with the lamp lit, at 36 m.
- Atlas mips 3–5 on `LOD0` and `LOD3`.

Not done here:

- The asset beside the other buildings of its set.

Pending in the consumer: tier switching by screen size, its own mip filtering
and texture compression, and the emission's control.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
