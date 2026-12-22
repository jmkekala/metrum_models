# turvevoimala_kuljetinsilta_nouseva

## Style brief

The sloping conveyor gallery (*nouseva kuljetinsilta*) of a Finnish peat-fired
plant's fuel side, of the 1980s to 2010s: a closed box of ribbed sheet with a belt
inside, climbing 8.6 m over 30 m, on a light steel truss and slim A-frames. Used
and dusty, not derelict: peat sifts out along the box's bottom seam and lies on
the steel, the concrete and the low end.

It is one of two pieces, with `turvevoimala_kuljetinsilta_vaaka`, that meet end to end in any order, and
the fuel store's ridge housing has the same section. The form follows general
practice for belt galleries, not a particular plant. No sign.

## Category and secondary use

`buildings/industrial/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

30.00 × 4.96 m overall, 12.00 m high: the box 30.00 × 3.00 m, the trestles' concrete
blocks to z ±2.48. The low end is at −X, the high end at +X. The pivot is on the ground at the plan's centre.

The sidecar's footprint is one outline: the strip under the box, widened to the
blocks at each trestle. Most of that strip is open underneath.

## Story height

n/a: no occupied floor. The box is 3.00 m high, for one belt with a walkway beside it.

## Door leaf height

n/a: no door in the sense of the catalog. The inspection hatch near the low end is
painted: 0.90 × 1.30 m, its foot about 1.4 m over the ground, set on the slope as
the sheet is.

## Window sills

n/a: no windows, as is usual on such galleries.

## Eave overhang

None. The top is flat and its edge flashings are flush with the sides, so that
the section is the same at every joint.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart (`scripts/mill_build.py`),
each tested for closed edges and an outward volume. Members are sheared upright
to the slope, not turned, so that their ends lie flat on what they meet.
Everything is built by `scripts/turve_silta.py`.

- **Slope:** 8.600 m in 30.000 m of plan, 16.0°, about as steep as a belt can carry
  peat. The box's underside is at 0.400 m at the low end and 9.000 m at the high one.
- **Low end:** a concrete bearing 2.80 × 0.50 m under the box at x −13.6.
- **Truss:** 0.46 m deep under the box, measured upright, from x −12.8 to +14.4.
- **Trestles** at x −2.4 (its cap beam's top 3.55 m up) and x +12.0 (7.68 m).
- **Clear height:** the box's underside passes 5.50 m at x +2.79. From there to the
  high trestle's blocks at x +11.55 nothing hangs lower than 5.04 m, and it rises
  with the slope to 7.55 m; nothing stands in between. Under the free end, from
  x +12.45 on, 7.80 m. Between the low trestle's blocks and the 5.50 m mark: 3.68 m.
- **Fire main:** a dry riser with its red cabinet on the low trestle's front leg,
  on the side away from the open bay.
- **Lamps** at x +4.8 and +9.6, between the truss's chords.
- **Trestles:** two H-section legs 0.28 m wide, splayed across the gallery from
  z ±1.00 under the cap to z ±2.05, with ties and crossed braces; each leg on its
  own block, 0.90 × 0.86 × 0.60 m, with a worn yellow band.

### Docking

- The end faces are upright and flat, exactly on x −15.000 and +15.000 on every tier.
- The section there is 3.000 m wide, centred on z 0, and 3.000 m high measured
  upright: 9.000 to 12.000 m at a high end, 0.400 to 3.400 m at a low one.
- A collar 0.15 m wide lies flush inside each end, so two make one flashing 0.30 m
  wide at a joint. The ribs, one every 0.25 m, count from the end plane.
- Checked on the exported files of every tier, sloping to level, level to level and
  level to a sloping piece turned 180°: the faces' corners are the same points,
  their areas both 9.000 m², with no gap and no overlap. The mean colour of the
  sheet beside a joint differs by at most 5 of 255 levels.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,904 | 12,000 |
| `LOD1` | 1,440 | 4,000 |
| `LOD2` | 680 | 1,500 |
| `LOD3` | 428 | 500 |

`LOD0`: truss 1,212, trestles 484, lamps 88, fire main 72, box 36, bearing 12. The truss and
braces are modelled though thinner than the relief threshold: they are seen
against the sky, and so is the ground through them.

- `LOD1`: three-sided truss bars and braces, a fire main with fewer sides.
- `LOD2`: the legs are boxes with their web painted on, bars are slivers of four
  triangles, no wind bracing under the box.
- `LOD3`: every second panel of the truss's zigzag, no ties across, no shoes.

The box, its end faces, the chords, legs, blocks and lamps stay on every tier.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, Cycles on the
CPU, back faces culled; front (12° up) and oblique (30° up), at 75° also nearly
along the gallery (12° up). The share of the picture, cropped to the gallery, that
changes by more than 24 of 255 levels, and the pixels that change by more than 60,
the most in any view:

| Pair | 50° | 75° |
| --- | --- | --- |
| `LOD0`/`LOD1` | 0.23 %, 563 px at 35 m | 0.14 %, 45 px at 54 m |
| `LOD1`/`LOD2` | 0.36 %, 102 px at 70 m | 0.04 %, 0 px at 120 m |
| `LOD2`/`LOD3` | 0.17 %, 0 px at 120 m; by night 0.04 %, 7 px | 0.11 %, 0 px at 240 m |

The 50° distances are the table's, the 75° ones 1.8, 4 and 8 times the 30 m length.
From 1.7 m eye height at the 75° distances, three galleries in a row change in at
most 0.03 % of the whole frame. What moves is the truss's bars and the web's shadow
in the legs; no part of the outline goes.

## Interior geometry

The validator's sampled test marks 19–24 % of the triangles on the near tiers and
under 5 % on the far ones, with less than 1 m² of them upright. They are the ends of
bars and legs, 2 mm from what they meet, and the undersides of plates: closure
faces of the disjoint solids. The box is empty.

## Known simplifications

- Ribs, flashings, the collar and its bolts, the floor's beams and the hatch are
  texture.
- No gusset plates, bolts or anchor bolts; the bars stop 2 mm short of each other.
- The truss stops 1.3 m inside each end, and the end faces are closed sheet, not
  openings: no belt is modelled.
- No access ladder or walkway outside: the gallery is walked inside.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask. Painted
once by `scripts/turve_silta.py`, 4× supersampled, and the same bytes as
`turvevoimala_kuljetinsilta_vaaka`'s under this name.

- **Density:** 64 texels/m on the sheet, the end faces, the legs and the concrete.
  Deviations: the floor seen from below 32; the fire main's cabinet 96. On the slope
  the sheet's 64 are per metre of plan, 4 % fewer along it.
- **Layout:** three full-width bands, the side and the top (each wraps in U every
  16 m) and the floor (every 32 m); then the end face, the collar in a picture five
  times its width, the sloping piece's lowest 3 m of side, front and rear, the
  concrete, the legs and flat patches. Gutters of 6 px or more, filled by
  `atlas.pad()`.
- **Peat:** `scripts/weathering.py`'s settled-dust field in sRGB (113, 88, 66). On the
  box it lies along the bottom seam and runs from the top edge; only the lowest
  3 m of the sloping piece follow the height over the ground.
- **Relief:** ribs 35 mm, flashings 45 mm, end frame 30 mm, hatch 30 mm, floor beams
  30 mm.
- **Mips:** levels 3 and 4 rendered at 60 m on `LOD0` and `LOD3` of the sloping piece.
  At level 4 the ribs blur into a plain wall and a faint line shows where its lowest
  3 m begin; flashings, collars, hatch and steel keep their tone.

## Glazing treatment

n/a: no glass.

## Variant list

The peat set's colours (`PEAT` in `scripts/mill_kit.py`), so one name dresses the
whole fuel side. The flashings change with the sheet; steel, concrete, lamps and
the peat stay.

- `light_grey` (default): light grey sheet, dark grey flashings.
- `faded_green`: chalky green sheet, greenish dark grey flashings.
- `dull_red`: dull red sheet, graphite flashings.

## Night lighting

- **Mask:** `_emission.png` holds one flat patch, warm white (255, 206, 140), for the
  two lamps under the box; no glazing. Bound on every tier with the factor zero.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the whole mask at once, so both lamps together.
- **Spill:** not simulated: the ground under the lamps stays dark in the preview.
  Pending in the consumer: intensity, schedule and light on the ground.

## Export

- One material, `turvevoimala_kuljetinsilta_nouseva`, on every tier; base colour,
  ORM (occlusion and metallic-roughness), normal map (scale 1) and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 scripts/turve_silta.py export` (writes both galleries' sets),
  then `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. No doors or storeys. One passage across the
  plan states the open bay under the high part: 8.75 m wide, centred on x +7.17, 5.04 m clear.

## Review status

Done here:

- The six views and close views with a 1.8 m figure; one round of changes after
  critique (more peat on the sheet and the low end, a box beam for the open cap
  beam that read as a gap from the side, quieter bolts and rust specks).
- The joints, measured on the exported files and rendered as a row of three; the
  clear heights measured on every exported tier; the tier comparisons above; mips;
  every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, lamp
intensity and light on the ground, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Previews rendered by EEVEE on
a software OpenGL driver. System Python with numpy, scipy and Pillow for the
textures.
