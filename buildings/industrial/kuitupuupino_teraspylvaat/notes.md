# kuitupuupino_teraspylvaat

## Style brief

A pulp mill's wood pile (*kuitupuupino*): a load of thin round timber, spruce,
pine and birch mixed, lying front to rear between steel posts, as it stands in
rows on the wood yard of a Finnish pulp mill of the 1990s and later. About 2,130
pale ends face the front and 2,170 the rear, 0.10–0.20 m thick and packed as logs
settle, each with its bark ring and some with a drying crack. The top rises to
one long, low crown right of the middle and falls away to the left, where a few
logs lie on the rest; the white bark of the birches stands out in it. Three
square posts in weathered blue-grey paint hold each end, on two cross beams and
three low bearers.

The pile is made to stand in rows. The front and the rear are two different
stacks, so two piles one behind the other, or one turned round, do not repeat
each other. Beside the saw log pile on the same frame it is told by its finer,
greyer ends, the birch on top and the single crown.

## Category and secondary use

`buildings/industrial/`, as part of a pulp mill. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is under the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 13.60 × 5.10 × 4.20 m |
| The load | 13.16 m between the posts, logs 4.7–5.1 m long |

The steel sets all three: the end beams the plan, the posts the height. The
load's highest log reaches 3.95 m, its low left part about 3.4 m; beside a 1.8 m
figure the pile is a little over twice its height. The pivot is at ground level
on the plan's centre, on every tier.

## Story height

n/a: a pile has no storey. The facts sidecar's `storeys` is empty.

## Door leaf height

n/a: no door. The facts sidecar's `doors` is empty. The logs carry the scale:
0.10–0.20 m thick, 5 m long.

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
- **Top logs** (`LOD0`): 101 single tapered logs, six-sided, front to rear:
  the full top row of 70 and 31 lying in its notches.
- **Proud ends** (`LOD0` 42 a side, six-sided; `LOD1` 26, five-sided): logs
  standing 0.05–0.16 m out of the front and the rear, less the 0.05 m by which
  `LOD1`'s face stands farther out.

Every modelled log is 0.11–0.20 m thick, as the painted ones are.

`facade_atlas.py` names the logs: their thickness, bark, seeds and the crest of
the top row. `scripts/log_stack.py`, shared with `tukkipino_teraspylvaat`, lays
them out, paints them and builds the frame and the tiers. Mesh and picture read
the same positions, so an end keeps its place, size and colour whichever carries
it.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 4,776 | 12,000 |
| `LOD1` | 2,164 | 4,000 |
| `LOD2` | 696 | 1,500 |
| `LOD3` | 160 | 500 |

About 2,000 of `LOD0`'s are the top logs and 1,700 the proud ends. `LOD2` spends
nearly all of its count on the uneven top. The thinner logs make the top row
longer than the saw log pile's, hence the slightly higher counts.

## LOD review

Perspective, 1920 × 1080, `review_asset.py`, back faces culled, adjacent tiers
from the front, oblique and (75°) from behind, by day, and at 50° by night too:

| Switch | 50° vertical FOV | 75° (1.8, 4 and 8 × 13.6 m) |
| --- | ---: | ---: |
| `LOD0` → `LOD1` | 35 m | 24.5 m |
| `LOD1` → `LOD2` | 70 m | 54 m |
| `LOD2` → `LOD3` | 120 m | 109 m |

- `LOD0` → `LOD1` is the most visible step: the top logs become a folded
  sheet, so the shadow under the top row goes and the front's mean rises about
  5 % (2–3 % oblique and from behind; 7–8 % by moonlight). At 24.5 m the pile is about 420 px wide.
- `LOD1` → `LOD2` is within about 1 % in mean and keeps the outline.
- `LOD2` → `LOD3` smooths the top edge to its crown. The painted top is darkened
  by 13 % for the shade between the logs (`top_shade`), which keeps the mean
  within 3 % by day, front and oblique; by moonlight the oblique view still
  lightens about 10 % and the front darkens about 5 %. The pile is about 115 px
  wide there.

Not measured in a consumer.

## Interior geometry

The faces between the solids are kept closure faces: the logs' undersides, the
load's dark top under the top row (`LOD0`), the inner ends of the proud logs
and the posts' feet over the beams. They close each solid and face gaps of a
few millimetres to a few centimetres. The validator's hidden-surface test counts
842 of `LOD0`'s 4,776 triangles (18 %) as hidden and warns; they are these.

## Known simplifications

- The logs under the top row are a picture on a flat face, 0.17 m inside the
  plan; only the proud ends cast shadows on it.
- The load's ends behind the posts are flat from `LOD1`.
- `LOD0`'s logs have six sides and no branch stubs.

## Texture set

- **Files:** three 1024² PNGs: the albedo, the ORM and the normal map.
- **Density:** the front and the rear 64 texels/m; the load's top 48, its ends
  32 and the beams 52 (deviations: seen from above, behind the posts, and
  thin). Log bark 64 along the log and about 90 round it.
- **Layout:** front, rear, post, beam, side, top, nine bark strips that wrap
  round a log, and four flat patches. `atlas.pad()` fills the rest.
- **Painting:** `scripts/log_stack.py` on `scripts/atlas.py` at 4 × 4 samples;
  the wood by `scripts/roundwood.py`, which packs the logs and paints ends and
  bark.
- **Relief:** log ends stand forward of the gaps between them at slightly
  different depths, with a raised bark ring; bark furrows a few millimetres.
- **Mips:** levels 2, 3 and 4 rendered on `LOD1`, `LOD2` and `LOD3`: no
  leak between regions. The ends turn to a grain at mip 2 and to an even tone
  at mip 4.

## Glazing treatment

n/a: no glass.

## Variant list

- `pulpwood` (the only one): pulp timber, 0.10–0.20 m, birch among the spruce and
  pine; the ends a little paler and greyer than saw timber's.

One load, one variant: saw timber is another pile, `tukkipino_teraspylvaat`, on
the same frame.

## Night lighting

None, and no emission map: a pile of logs has no glazing and carries no lamp.
It is lit by whatever stands near it.

## Export

- One material, `kuitupuupino_teraspylvaat`, on every tier; base colour, ORM
  (occlusion and metallic-roughness) and normal map bound by external URI.
  Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the frame's outline,
  which is also the plan bounds; no doors, storeys or dwellings.

## Review status

Done here: the six views; four piles as they stand in rows, raised and from eye
level, and one beside the saw log pile at 60 m; adjacent tiers at both sets of
distances by day, at the 50° ones by night; mips 2–4; signed volume and edge
winding of every exported tier (all solids closed and facing outward);
`validate_asset.py`.

Pending in the consumer: tier switches, filtering and compression.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
