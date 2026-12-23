# merikontti_yksi

## Style brief

One 20-foot steel freight container standing on a works yard as a store, as
they do behind Finnish workshops and small factories: corrugated sides, a pair
of doors with four galvanised locking bars, corner castings. It has had a long
life: patches rolled over in a darker coat, scrapes, rust along the bottom
rail and in the roof, but nothing broken.

## Category and secondary use

`buildings/industrial/`, a piece of a works yard. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 2.438 × 6.058 × 2.591 m |

The castings set the bounds. Beside a 1.8 m figure it is a little under one and a
half times its height. The pivot is at ground level on the plan's centre, on
every tier.

## Story height

n/a: no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door a person walks through; the facts sidecar's `doors` is empty. The
cargo doors' leaves are 2.3 m high.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof overhang.

## Construction

`scripts/merikontti.py` builds every container with one function.

- `LOD0`: one closed shell for frame, walls, roof and floor: posts and rails
  on the outer planes, corrugated side and rear walls set back in them (waves
  of 0.278 m, 36 mm deep), the door leaves 52 mm back, four fork pockets. Eight
  corner castings, four locking bars with cams, brackets, handles and catches
  are closed solids 2 mm clear of it and of one another.
- `LOD1`: the same shell and castings, three-sided bars and plain handles.
- `LOD2`: the frame with flat walls set back in it; corrugation, castings,
  bars and handles are painted, with their relief in the normal map.
- `LOD3`: a plain box.

The corrugation and the bars are under the 0.25 m relief threshold and
modelled on the near tiers for the shadow they carry along a whole wall. The
doors are the front, toward `-Y`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,644 | 12,000 |
| `LOD1` | 1,164 | 4,000 |
| `LOD2` | 76 | 1,500 |
| `LOD3` | 12 | 500 |

The corrugation takes most of `LOD0` and `LOD1`, the doors' fittings the rest.

## LOD review

Perspective, at the scale of 1920 × 1080, adjacent tiers oblique and from the
side at eye level, and raised from the front and from behind:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × the longest side) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 11 m |
| `LOD1` → `LOD2` | 70 m | 24 m |
| `LOD2` → `LOD3` | 120 m | 48 m |

- `LOD0` → `LOD1`: the bars' brackets and catches go.
- `LOD1` → `LOD2`: the corrugation's shadow under the top rail goes; its
  shading stays, from the normal map.
- `LOD2` → `LOD3`: no visible change.
- `LOD0` was looked at from 200 m too.

Not measured in a consumer.

## Interior geometry

The signed volume, closed edges and clearance of every solid are tested by the
build. The validator counts 162 of
`LOD0`'s 1,644 triangles (9.9 %) and 88 of `LOD1`'s 1,164 (7.6 %) as hidden,
none on `LOD2` and `LOD3`. They are the bars' and brackets' faces toward the
doors and the castings' faces toward the posts, and close their solids.

## Known simplifications

- Closed doors, no inside. The rubber seals, hinges and markings are painted.
- The number and the data panel are strokes that spell nothing; there is no
  owner's name or mark.
- The roof's corrugation is in the normal map on every tier; the underside is
  flat.
- `LOD1` drops the bars' brackets, cams and catches.

## Texture set

- **Files:** six PNGs, 1024²: four albedos, the ORM and the normal map.
- **Density:** 80 texels/m on the near tiers' walls, roof and doors, 64 on the
  far tiers' pictures and 256 on the castings, against the usual 64, as the
  container is seen from close by.
- **Layout:** `scripts/merikontti.py` paints one sheet for `merikontti_yksi`
  and `merikontti_pino_kaksi`, with two boxes' pictures, each worn in its own
  way;
  this one uses the first. `atlas.pad()` fills the rest.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples; weathering by
  `scripts/weathering.py`. Touched-up patches, scrapes, chips that rust and
  run, rust along the bottom rail, on the castings and in the roof's hollows.
- **Relief:** door pressings 22 mm, roof corrugation 18 mm; on the far
  pictures the walls' 36 mm too.
- **Mips:** levels 2, 3 and 4 rendered on `LOD1`: no leak between regions. The
  roof's corrugation fades from mip 3, the markings blur at mip 4.

## Glazing treatment

n/a: no glass.

## Variant list

- `dull_blue` (default): dull blue paint.
- `rust_red`: iron-oxide red.
- `grey`: light grey.
- `faded_green`: faded green.

Four, as containers of several colours stand together in one yard.

## Night lighting

None, and no emission map: it has no glazing and carries no lamp. It is lit by
whatever stands near it.

## Export

- One material, `merikontti_yksi`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 scripts/merikontti.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the
  outline, which is also the plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views, eye-level, raised and near ones beside a 1.8 m
figure; adjacent tiers at both sets of distances; mips 2–4; every colour on
`variants.png`; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
