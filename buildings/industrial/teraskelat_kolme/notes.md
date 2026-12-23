# teraskelat_kolme

## Style brief

Three hot-rolled steel coils in a row on a works' yard, their eyes to the
front, each on a cradle of timber chocks: the stock of a sheet-metal shop or a
section maker. Blue-grey mill scale, rust starting at the strip's edges, steel
straps round and through each coil, a blank tag. Bare hot-rolled steel may stand
outdoors; coated coils would be under cover.

## Category and secondary use

`buildings/industrial/`, as stock on a works' yard. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 5.90 × 1.80 × 1.95 m |
| On the ground: the cradles | 5.51 × 1.80 m |
| Coils | 1.80, 1.80 and 1.65 m across, 1.25 m wide, eye 0.61 m |

The eyes face the front (Blender `-Y`) and the rear; the front carries the
proud laps. A coil on its cradle is a little taller than a 1.8 m figure. For a
longer row, set copies end to end. The pivot is at ground level on the plan's
centre, on every tier.

## Story height

n/a: stock has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof.

## Construction

Disjoint closed solids in one mesh (`scripts/mill_build.py`).

- **A coil** is a turned ring, smooth round, its eye a real hole right through
  on every tier. Its sides are fours, so a corner stands at each side, foot
  and top and every tier keeps the same extents: 32, 24, 16 and 12.
- **Proud laps:** on `LOD0` a bundle of laps stands 24–34 mm out of each front
  end, as a coil that has slipped a little on the reel.
- **The strip's loose end** springs up to 83 mm off the two right-hand coils,
  through `LOD2`.
- **A cradle:** two timber chocks, their sloping faces square to the coil 32°
  from its foot, 12 mm clear, on two steel ties 75 mm high; from `LOD2` the
  chocks reach the ground.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,768 | 12,000 |
| `LOD1` | 808 | 4,000 |
| `LOD2` | 544 | 1,500 |
| `LOD3` | 360 | 500 |

The coils take 1,536 on `LOD0`, half of it the proud laps.

## LOD review

Perspective, 1920 × 1080, Cycles, adjacent tiers obliquely, raised, from the
side and from behind:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 5.9 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 11 m |
| `LOD1` → `LOD2` | 70 m | 24 m |
| `LOD2` → `LOD3` | 120 m | 47 m |

At the first switch only the proud laps flatten into the picture of the end. At
the second the ties go and the chocks reach the ground, at the third the loose
ends go; each is a pixel or two there. At 200 m `LOD3` matches `LOD0`.

Not measured in a consumer.

## Interior geometry

The validator counts one hidden triangle on `LOD0` and none after it. The
chocks' undersides on the ground are kept as closures.

## Known simplifications

- Single laps, 3–6 mm thick, are finer than a texel: the ends show bundles of
  laps a shade apart, and some open gaps.
- Straps, seals and the tag are painted; the tag's lines are not writing.
- The rear ends are the front ends' pictures mirrored.

## Texture set

- **Files:** four 1024² PNGs: two albedos, the ORM and the normal map.
- **Density:** the wound ends 160 texels/m, everything else 96 (deviations:
  the ends are what the asset is recognised by).
- **Layout:** three ends; each coil's outside unrolled, its seam underneath;
  the eye's wall, the loose end, the chocks and flat cells. `atlas.pad()`
  fills the rest.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples; weathering by
  `scripts/weathering.py`: dust on top, rust in thin runs down the ends.
- **Relief:** bundles of laps about 1 mm, open gaps 6 mm, straps 4 mm, the
  chocks' joints 12 mm.
- **Mips:** levels 2, 3 and 4 rendered: the straps and laps soften
  to an even grey at level 4; no colour crosses between regions.

## Glazing treatment

n/a: no glass.

## Variant list

- `mill_scale` (default): fresh blue-grey scale, rust at the edges.
- `light_rust`: some months outdoors, an even brown bloom.

## Night lighting

None, and no emission map: stock has no glazing and carries no lamp.

## Export

- One material, `teraskelat_kolme`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the row's outline from above,
  which is also the plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views and eye-level ones at 3 m; adjacent tiers at the 75°
distances; 200 m; mips 2–4; both variants; signed volume of every loose solid
of every exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
