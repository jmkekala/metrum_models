# tienvarsipino_tukki_vajaa

## Style brief

A roadside timber stack (*tienvarsipino*) with less than half of its logs
left: softwood saw logs at a forest road, spruce and pine, fresh to a few weeks
old. The logs, 5 m long and
0.16–0.34 m thick, lie at right angles to the road, their pale sawn ends to the
road and to the forest, on two bearer logs laid along the stack. No posts and no
steel: both ends slope at about 56°, log by log, as loose round logs settle.
Spruce bark is grey-brown; pine bark goes from thick grey plates at the butt to
thin orange bark toward the top; both are scuffed by the harvester. No painted
marks, numbers or cover.

`tienvarsipino_tukki_taysi` is the same stack full. The two replace each other
in place: same pivot, same plan bounds, same bearers, same textures. This one
is the full stack with logs taken off from above: a log is left only where both
logs it rests on are left, so all of these are the full stack's own, in the
same place with the same ends.

The stack stands alone or up to nine side by side, about 6.5 m apart, also
mirrored. The front and the rear show the two ends of the same logs, so their
outlines and ends differ, and no log stands out from the rest.

## Category and secondary use

`buildings/industrial/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 6.30 × 5.10 × 1.13 m |
| The logs on the ground row | 6.0 m wide, 5.0–5.1 m long |

The bearers set the width and the outermost two logs the depth, on both sizes
of the stack. It has an uneven top, two to four logs high, at 0.7–1.13 m, about
hip height on the figure of 1.8 m. 54 logs, about 13 m³ of solid wood. The
pivot is at ground level on the plan's centre, on every tier.

## Story height

n/a: a stack has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door. The facts sidecar's `doors` is empty. The logs carry the scale.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof.

## Construction

Disjoint closed solids in one mesh. Nothing is unioned and nothing touches,
which the build tests on every tier (`roof_safety.append(check=True)`), together
with each solid's signed volume.

- **Layout** (`scripts/tienvarsipino.py`, shared with `tienvarsipino_tukki_taysi`):
  logs are laid one by one, each in the lowest free notch between two others
  inside a sloping envelope (`SLOPE`, `TOPS`, `SEED`), so every log rests on two.
  The rear is the same logs' other ends, laid again with the other radii and
  pushed clear.
- **Bearers:** two logs 0.20 m high along X at y ±2.10, six-sided on `LOD0`,
  five-sided on `LOD1`, square on `LOD2`; on `LOD3` the core's foot stands for
  them.
- **Open logs** (`LOD0`): the 24 logs a ball rolled over the stack can
  touch, six-sided and tapered, their ends up to 0.11 m uneven.
- **Core:** on `LOD0` a solid under the open logs, 0.02–0.13 m behind their
  ends, its front and rear painted with the log ends. From `LOD1` its edge is the
  stack's own outline: two points a log, then the 22 (`LOD2`) and 12 (`LOD3`)
  points that carry most area, the slopes' steps weighted over the top.
- **Proud ends:** 2 inner logs a side stand out of the core's face, those
  that clear it by 15 mm or more on `LOD1`.

### The gap under the logs

It is real through `LOD2`: the core starts 0.206 m over the ground and the
bearers lie 0.35 m behind the log ends, so from the road the bearer's shaded
bark fills the gap and no ground shows through. It costs no triangle beyond the
bearers. `LOD3` closes it with a foot painted as that shaded bearer.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 684 | 12,000 |
| `LOD1` | 276 | 4,000 |
| `LOD2` | 116 | 1,500 |
| `LOD3` | 52 | 500 |

480 of `LOD0`'s are the open logs. Many stacks are in view at once, so the
counts are kept far under the ceilings.

## LOD review

Perspective, 1920 × 1080, 75° vertical FOV, back faces culled, by day. Adjacent
tiers at the distances a consumer switching by screen size shows them:

| Switch | Distance | Mean change of the picture, front / oblique |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 11 m | +1.2 % / +3.1 % |
| `LOD1` → `LOD2` | 25 m | −0.4 % / −1.5 % |
| `LOD2` → `LOD3` | 50 m | +0.3 % / +1.1 % |

- `LOD0` → `LOD1` is the most visible step: the shadows between and under the
  open logs go, and the log ends on the slope become flush with the rest. Also
  compared from eye level at 11 m from the front and the rear.
- `LOD1` → `LOD2` keeps the outline to within a few centimetres.
- `LOD2` → `LOD3` keeps the larger steps of the slopes; the gap under the logs
  becomes a painted dark foot.

The suggested table distances (35, 70 and 120 m at 50°) lie beyond these and
were not rendered. Not measured in a consumer.

## Interior geometry

Kept closure faces: the open logs' undersides, the core's dark top under them
(`LOD0`) and the inner ends of the proud logs. The validator counts 41 of 684
`LOD0` triangles (6.0 %) as hidden; they are these.

## Known simplifications

- The inner logs are a picture on a flat face. Along the edge of that face on
  `LOD0` some painted ends are cut by the core's straight edges.
- Seen exactly along the logs, thin slits of light show between the open logs
  and the core on `LOD0`.
- Logs have six sides and no branch stubs; butts are not flared.
- The bearers have one flat end colour.

## Texture set

- **Files:** three 1024² PNGs: albedo, ORM and normal map. Byte-identical to
  `tienvarsipino_tukki_taysi`'s: the two share one atlas.
- **Density:** 64 texels/m throughout; the bearers' bark is stretched along
  them to 52.
- **Layout:** the full stack's front and rear, of which the low stack shows the
  lower part; each size's open logs unrolled from foot to foot, for `LOD1` to
  `LOD3`; twelve bark strips that wrap round a log; three flat patches.
  `atlas.pad()` fills the rest.
- **Painting:** `scripts/tienvarsipino.py` on `scripts/atlas.py` at 4 × 4
  samples; ends and bark by `scripts/roundwood.py`.
- **Relief:** log ends stand forward of the gaps at slightly different depths;
  bark furrows a few millimetres; on the unrolled logs, each log's roundness.
- **Mips:** level 2 on `LOD2` and level 3 on `LOD3` rendered: the ends stay
  apart at level 2 and turn to a grain at level 3; no leak between regions.

## Glazing treatment

n/a: no glass.

## Variant list

- `spruce_pine` (the only one): spruce and pine saw logs, fresh to a few weeks
  old.

## Night lighting

None, and no emission map: a stack of logs has no glazing and carries no lamp.

## Export

- One material, `tienvarsipino_tukki_vajaa`, on every tier; base colour, ORM (occlusion
  and metallic-roughness) and normal map bound by external URI. Exported by
  `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`. After a change to
  `scripts/tienvarsipino.py` rebuild both sizes.
- **Facts sidecar:** `build.py -- facts`. The footprint is the plan bounds; no
  doors, storeys or dwellings.

## Review status

Done here: the six views; adjacent tiers at 11, 25 and 50 m; eye-level pairs at
11 m; mips 2 and 3; a row of nine, full and low, some mirrored, from about 30 m;
signed volume and clearance of every solid; `validate_asset.py`.

Pending in the consumer: tier switches, the swap between full and low,
mirroring, filtering and compression.

## Tooling versions

Blender 5.3.1, headless, Cycles on the CPU; the MCP addon was not used. Python
3.14 with numpy, scipy and Pillow for the textures.
