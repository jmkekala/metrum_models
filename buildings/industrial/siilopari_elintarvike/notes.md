# siilopari_elintarvike

## Style brief

Two outdoor silos of a food works, for flour, sugar or malt: smooth welded
shells on closed skirts, flat cones, a filling pipe up the front of each to a
coupling a tanker's hose reaches, a filter housing on top, railings, a walk
between the roofs and one caged ladder behind. Clean and washed, with thin
runs from the rim. No lettering.

`elintarviketehdas_panel_skirt` has silos of its own; this pair suits other
food works or a larger site.

## Category and secondary use

`buildings/industrial/`, as equipment of a food works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall, and on the ground: the slab | 7.30 × 4.40 m, 0.20 m high |
| Height | 12.64 m to the filters, 12.60 m to the railings |
| A silo | 3.00 m across, 11.50 m to the rim, 0.50 m apart |

The front, Blender `-Y`, has the filling pipes and the skirts' doors; the
ladder is at the rear of the left silo, its cage inside the slab. The pivot is
at ground level on the plan's centre, on every tier.

## Story height

n/a: a silo has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

Each skirt has a painted steel door, 0.84 × 2.0 m, on the slab. It opens on
machinery, not on a floor, so the facts sidecar lists none and `doors` is
empty.

## Window sills

n/a: no windows.

## Eave overhang

None: the shell runs up to the cone's rim.

## Construction

Disjoint closed solids in one mesh (`scripts/mill_build.py`).

- **A silo** is one turned solid, smooth round: shell, a level rim 0.30 m wide
  and a 15° cone. 40, 28, 20 and 12 sides, each tier's radius raised so that
  its outline is on average as wide as the round one's.
- **On top:** a filter housing 0.60 m across, a twelve-sided railing 1.1 m high,
  open toward the other silo, and a walk between the two with rails.
- **The filling pipe,** 0.12 m, 0.17 m off the shell on clips, from the
  coupling 1.2 m up over the rim, under the knee rail and into the cone.
- **The ladder** and its safety cage are `scripts/roof_safety.py`'s lean kit,
  the wall taken as the line touching the round shell. It keeps every
  second rung and hoop on `LOD1`, every fourth rung and third hoop on `LOD2`;
  on `LOD3` its bare rails and the cage's back strap stay. The pipes' clips go
  from `LOD2`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,626 | 12,000 |
| `LOD1` | 1,672 | 4,000 |
| `LOD2` | 1,214 | 1,500 |
| `LOD3` | 476 | 500 |

On `LOD0` the silos take 816, the ladder 722, the pipes 568 and the tops 508. On
`LOD3` a third goes to the railings, which stand against the sky.

## LOD review

Perspective, 1920 × 1080, Cycles, adjacent tiers obliquely, raised, from the
side and from behind:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 12.64 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 23 m |
| `LOD1` → `LOD2` | 70 m | 51 m |
| `LOD2` → `LOD3` | 120 m | 101 m |

The outline is not seen to turn angular against the sky at any switch, and the
filling pipes stay on every tier. The ladder thins by tier (`Construction`); the
railings lose posts and knee rail at the third switch only, where they are
under a pixel wide. At 200 m `LOD3` matches `LOD0`.

Not measured in a consumer.

## Interior geometry

The validator counts 7.6–9.9 % of each tier as hidden: the silos' undersides on
the slab and the filters' on the cones. They close each solid.

## Known simplifications

- Welds, doors, hatches, level probes and the bolted foot are painted.
- The second silo is the first's picture mirrored.
- The railing has no gate where the ladder lands.
- The skirts are closed; no hopper or conveyor is modelled.

## Texture set

- **Files:** five 1024² PNGs: three albedos, the ORM and the normal map.
- **Density:** 64 texels/m; the slab's top 56 (deviation, to fit).
- **Layout:** one shell unrolled, its two ends carried into each other's
  gutter; a roof and the slab from above, the slab's edge, the filter, flat
  cells and `PIPE_STRIP`, the full rows the ladder's kit takes its paint from.
  `atlas.pad()` fills the rest.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples with materials of
  `scripts/mill_kit.py`; weathering by `scripts/weathering.py`: runs from the
  rim and the flange, a splashed foot, a little green on the slab.
- **Relief:** welds 3 mm, the flange 20 mm, the door 18 mm, a hatch 40 mm.
- **Mips:** levels 2, 3 and 4 rendered: the door and hatches soften
  from level 3; no colour crosses between regions, and the shell shows no seam.

## Glazing treatment

n/a: no glass.

## Variant list

- `aluminium` (default): bare sheet, dulled.
- `off_white`: painted.
- `cream`: painted.

Pipes, filters, ladder and railings stay bare metal in all three. The ORM is
shared, so the bare sheet's metallic is held at 0.15.

## Night lighting

None, and no emission map: silos have no glazing and these carry no lamp.
They are lit by the yard's.

## Export

- One material, `siilopari_elintarvike`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the slab, which is also the
  plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views and eye-level ones; the tops close up; adjacent tiers at
the 75° distances against the sky; 200 m; mips 2–4; the three variants; signed
volume of every loose solid of every exported tier; `validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
