# tukkipino_teraspylvaat

## Style brief

A mill's log pile (*tukkipino*): a load of round timber lying front to rear
between steel posts, as it stands in rows on the yard of a Finnish sawmill or
pulp mill of the 1990s and later. The pale round ends face the front and the
rear, about 730 on each side, mixed in size and packed as logs settle, each
with its bark ring, a hint of year rings and, on some, darker heartwood or a
drying crack. The top is uneven: two low mounds, a dip between them and a few
logs lying on the rest. Three square posts in weathered blue-grey paint hold
each end, on two cross beams and three low bearers.

The pile is made to stand in rows. The front and the rear are two different
stacks with their mounds in different places, so two piles end to end, or one
turned round, do not repeat each other.

## Category and secondary use

`buildings/industrial/`, as part of a sawmill or a pulp mill. No secondary
use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 13.60 × 5.10 × 4.20 m |
| The load | 13.16 m between the posts, logs 5.0–5.1 m long |

The steel sets all three: the end beams the plan, the posts the height. The
load's highest log reaches 3.95 m, the dip between the mounds about 3.35 m;
beside a 1.8 m figure the pile is a little over twice its height. The pivot
is at ground level on the plan's centre, on every tier.

## Story height

n/a: a pile has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door. The facts sidecar's `doors` is empty. The logs carry the scale:
0.18–0.35 m thick, 5 m long.

## Window sills

n/a: no windows.

## Eave overhang

n/a: no roof.

## Construction

Disjoint closed solids in one mesh. Nothing is unioned and nothing touches:
each solid stands at least 2 mm from the next, which `build.py` tests on every
tier (`roof_safety.append(check=True)`), together with each solid's signed
volume.

- **Frame** (every tier): two 0.20 m square beams across the ends, three
  0.20 m posts on each at y −1.95, 0 and +1.95, and, on `LOD0`/`LOD1`, three
  bearers between the beams. `LOD2`/`LOD3` paint the front bearer on the
  load's foot.
- **Load** (every tier): one solid whose front and rear are the two painted
  stacks. On `LOD0` its top stops under the logs of the top row and its ends
  are scalloped where logs lie against the posts; from `LOD1` its top edge
  follows the logs that lie open on top, with three points, then one, over
  each log and a notch between two (`roundwood.skyline()`); `LOD3` keeps
  every fifth log.
- **Top logs** (`LOD0`): 79 single tapered logs, six-sided, front to rear:
  the full top row and those lying in its notches.
- **Proud ends** (`LOD0` 46 a side, `LOD1` 26): logs standing 0.03–0.16 m out
  of the front and the rear.

`facade_atlas.py` holds the positions of all of them and paints the same logs,
so an end keeps its place, size and colour whether the mesh or the picture
carries it.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,636 | 12,000 |
| `LOD1` | 1,876 | 4,000 |
| `LOD2` | 552 | 1,500 |
| `LOD3` | 148 | 500 |

About 1,600 of `LOD0`'s are the top logs and 2,200 the proud ends. `LOD2`
spends nearly all of its count on the uneven top.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique and (75°) from behind, by day and by night:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 13.6 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 24.5 m |
| `LOD1` → `LOD2` | 70 m | 54 m |
| `LOD2` → `LOD3` | 120 m | 109 m |

- `LOD0` → `LOD1` is the most visible step: the top logs become a folded
  sheet, so the shadow under the top row goes and the front's mean rises about
  3 %. At 24.5 m the pile is about 420 px wide.
- `LOD2` → `LOD3` smooths the top edge to its two mounds and lightens the
  oblique top by about 3 %. The pile is about 115 px wide there.
- `LOD1` → `LOD2` is within 1 % in mean and keeps the outline.

Not measured in a consumer.

## Interior geometry

The faces between the solids are kept closure faces: the logs' undersides, the
load's dark top under the top row (`LOD0`), the inner ends of the proud logs
and the posts' feet over the beams. They close each solid and face gaps of a
few millimetres to a few centimetres. The validator's hidden-surface test counts
792 of `LOD0`'s 4,636 triangles (17 %) as hidden and warns; they are these.

## Known simplifications

- The logs under the top row are a picture on a flat face, 0.17 m inside the
  plan; only the proud ends cast shadows on it.
- The load's ends behind the posts are flat from `LOD1`.
- `LOD0`'s logs have six sides and no branch stubs.
- The top row's logs keep one size in both variants (0.18–0.24 m), which lies
  in both loads' range.

## Texture set

- **Files:** six 1024² PNGs: an albedo, an ORM and a normal map for each
  variant. The two loads are different pictures, not colours of one, so
  `pulpwood` has its own `_orm_pulpwood.png` and `_normal_pulpwood.png`;
  `saw_logs`, the default, has the unsuffixed pair, which the tiers reference.
- **Density:** the front and the rear 64 texels/m; the load's top 48, its ends
  32 and the beams 52 (deviations: seen from above, behind the posts, and
  thin). Log bark 64 along the log.
- **Layout:** front, rear, post, beam, side, top, nine bark strips that wrap
  round a log, and four flat patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/atlas.py` at 4 × 4 samples; the wood by
  `scripts/roundwood.py`, which packs the logs and paints ends and bark.
- **Relief:** log ends stand forward of the gaps between them at slightly
  different depths, with a raised bark ring; bark furrows a few millimetres.
- **Mips:** levels 2, 3 and 4 rendered on `LOD1`, `LOD2` and `LOD3` in both
  variants: no leak between regions. The ends stay apart to mip 2 and turn to
  a grain at mip 3.

## Glazing treatment

n/a: no glass.

## Variant list

- `saw_logs` (default): saw timber, spruce and pine, 0.18–0.35 m.
- `pulpwood`: pulp timber, 0.10–0.20 m, with birch among the pine and spruce;
  about three times as many ends.

A consumer that changes the variant changes all three maps. The facts sidecar
names an albedo per variant and one ORM and normal map, `saw_logs`' own; the
other pair is found by its name.

## Night lighting

None, and no emission map: a pile of logs has no glazing and carries no lamp.
It is lit by whatever stands near it.

## Export

- One material, `tukkipino_teraspylvaat`, on every tier; base colour, ORM
  (occlusion and metallic-roughness) and normal map bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the frame's outline,
  which is also the plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views and two raised ones; adjacent tiers at both sets of
distances by day and night; mips 2–4 in both variants; signed volume and edge
winding of every exported tier (all solids closed and facing outward);
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression, and the
change of ORM and normal map with the variant.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
