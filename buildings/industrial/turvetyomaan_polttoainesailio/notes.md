# turvetyomaan_polttoainesailio

## Style brief

The fuel tank (*polttoainesäiliö*) of a Finnish peat works, of the 2000s or
2010s: a lying steel cylinder on two saddles in an open steel bund, under a small
sheet roof on four posts, with the pump cabinet at its right end, all on one
concrete pad. Used and dusty, but in working order: brown peat lies on the pad,
at the foot of all that stands on it and thinly on the tank and the roof, and
diesel has dripped before the pump.

The tank belongs to a set with a machine hall and a staff cabin. The three are
designed from general practice for sheet halls and site equipment, not after
particular installations. The only lettering is DIESEL on the tank's two sides.

## Category and secondary use

`buildings/industrial/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall, the pad | 5.96 × 2.96 × 2.47 m |
| Roof | 4.84 × 2.86 m, 2.47 m high at the front, 2.18 m at the rear |
| Bund | 3.90 × 2.20 × 0.65 m |
| Tank | 1.60 m across, 3.20 m long, about 6 m³ |

The pad sets the plan's bounds and the roof's front edge the height on every
tier; nothing passes over the pad's edge. The pivot is at ground level on the
pad's centre.

## Story height

n/a: no occupied floor.

## Door leaf height

n/a: no door. For scale, the pump cabinet is 1.53 m high and the bumper posts
1.00 m, over a pad 0.12 m high, against a 1.8 m figure.

## Window sills

n/a: no window.

## Eave overhang

The roof passes its posts by 0.13 m front and rear, 0.30 m at the left end and
0.58 m at the right, where it shelters half of the pump cabinet. Less than the
usual 0.3–0.6 m front and rear: the roof stays inside the pad.

## Construction

Disjoint closed solids in one mesh, at least 2 mm apart
(`scripts/mill_build.py`), each tested for closed edges and an outward volume.
Nothing is unioned.

- **Pad:** 0.12 m of concrete with one joint, its top at 0.12 m.
- **Bund:** an open tray with a rim 0.06 m wide, 0.62 m deep inside, on every
  tier: as a tray it costs 28 triangles, and its dark inside shows from above
  beside the tank.
- **Tank:** a cylinder with dished ends, 28, 20, 16 and 12 sides by tier, its
  corner radius raised so that it keeps its width; two saddles in the bund. A
  manhole, a red filler cap and a suction pipe over the end to the pump.
- **Roof:** ribbed sheet 0.07 m thick, falling 1:10 to the rear, on two beams and
  four posts 0.08 m square with a brace each; the lamp hangs under it over the
  pump. The slope is under 1:8 and nothing on it is serviced.
- **Pump cabinet:** 0.70 × 0.55 × 1.53 m with a hood; the hose hangs in a loop
  before its door to the nozzle in its holster.
- **Around it:** a fire extinguisher's box on the front right post, and three
  bumper posts along the pad's right end, at both corners and between them.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,056 | 12,000 |
| `LOD1` | 798 | 4,000 |
| `LOD2` | 592 | 1,500 |
| `LOD3` | 438 | 500 |

`LOD0`: tank 332, hose 164, roof with posts and lamp 148, bumper posts 132,
manhole and pipes 132, saddles 40, nozzle 32, bund 28, cabinet 24, pad and
extinguisher box 12 each.

- `LOD1`: fewer sides on the tank, hose, pipes and posts.
- `LOD2`: the same again, one ring less in the dished ends, a plainer nozzle.
- `LOD3`: a twelve-sided tank and three-sided pipes; the saddles and the
  braces go.

The bund, roof, posts, beams, lamp, cabinet and extinguisher box are the same on
every tier.

## LOD review

Exported tiers, `scripts/review_asset.py`, perspective, 1920×1080, Cycles on the
CPU, back faces culled: front, oblique (30° up) and rear; at 75° near eye level
(1.5° up) too.

| Pair | Distance at 50° | Distance at 75° |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 35 m | 10.7 m |
| `LOD1`/`LOD2` | 70 m | 23.8 m |
| `LOD2`/`LOD3` | 120 m | 47.7 m |

The first column is the table's distances; the second 1.8, 4 and 8 times the
6 m length, for a consumer that switches by screen size, and the stricter one: the
asset is then 1.5 to 2 times as large on the screen. Under a front and a rear sun
(`LOD0`/`LOD1` at 75° the front sun only) and by night. The most that any view
changes:

| Pair | Pixels over 60 of 255 | Pixels over 30 | Largest change |
| --- | ---: | ---: | ---: |
| 50°, all three pairs | 0 | 2 | 47 |
| 75°, `LOD0`/`LOD1` | 0 | 20 | 46 |
| 75°, `LOD1`/`LOD2` | 1 | 12 | 65 |
| 75°, `LOD2`/`LOD3` | 0 | 7 | 54 |

By night no pixel changes by more than 13. The braces' loss at `LOD3` is the
only vanishing, and they are under a pixel wide there. A first `LOD3` without the
manhole and the filler lost ten pixels over the tank, so they stay.

## Interior geometry

There is no closed interior. The hidden faces are kept closure faces of the
disjoint solids: the undersides of what stands on the pad and the parts of the
pad beneath them, the ends of posts and beams, and the cabinet's top under its
hood.

## Known simplifications

- The sheet's ribs, the bund's stiffeners, the tank's welds and straps, the
  purlins, the cabinet's panel, keys and louvres and the posts' base plates are
  texture.
- The pump's suction pipe has no valves, and the lamp no cable.
- The cabinet's rear shows its side's louvres, stretched to its width.
- The two sides of the tank share one picture.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m on the pad and the roof. Deviations, for parts that are
  read near: the tank, the bund and the bumper posts 96, the cabinet's front and
  sides and the extinguisher box 128, the roof posts 72.
- **Layout:** single regions only, no band that wraps, 12 px apart and filled by
  `atlas.pad()`; 14 flat patches of 24 px. About half of the sheet is free.
- **Tank:** one picture unrolled from the underside to the top, laid on the front
  and, turned end for end, on the rear, so that the lettering reads from both.
- **Peat:** `scripts/weathering.py`'s settled-dust field in sRGB (113, 88, 66), at
  the hall's level, V counted from the pad; on the pad it is thick at the edges
  and against the bund and the cabinet, and worn before the pump.
- **Relief:** ribs 35 mm, one every 0.25 m; the bund's stiffeners 35 mm and rim
  40 mm; purlins 50 mm; tank straps 8 mm; the cabinet's seams 6–20 mm.
- **Mips:** levels 2, 3 and 4 rendered at 23.8 m and 75°. At level 3 the word is
  still readable, at 4 it and the roof's ribs are gone; no region takes on its
  neighbour's colour.

## Glazing treatment

n/a: no glass. The cabinet's counter window is painted as a plate.

## Variant list

The peat works' colours (`PEAT` in `scripts/mill_kit.py`), so one name dresses
the hall, the cabin and the tank. The roof, posts and beams take the set's trim
colour and the tank its own paint; bund, pump, posts and peat stay.

- `light_grey` (default): dark grey roof, muted ochre tank, black lettering.
- `faded_green`: greenish dark grey roof, dull green tank, pale lettering.
- `dull_red`: graphite roof, grey-white tank, dark grey lettering.

## Night lighting

- **Mask:** `_emission.png` holds one luminous fixture, the lamp under the roof,
  warm white (255, 206, 140), one flat patch; bound on every tier with the factor
  zero. There is no glazing.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night row
  only.
- **Control:** the one lamp.
- **Spill:** not simulated beyond the preview renderer's own, which is faint; the
  pump is lit only if the consumer adds a light there. Pending in the consumer:
  intensity and schedule.

## Export

- One material, `turvetyomaan_polttoainesailio`, on every tier; base colour, ORM
  (occlusion and metallic-roughness), normal map (scale 1) and emission bound by
  external URI. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the pad; no storeys and
  no doors.

## Review status

Done here:

- The six views, an aerial from the rear and close views of the pump and the bund
  with a 1.8 m figure; two rounds of changes after critique (the braces' ends, the
  glare in the bund, the tank's and the pump's colours, the bumper posts' bands).
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`; the bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. `preview.png` was rendered
with software OpenGL. System Python with numpy, scipy and Pillow for the
textures.
