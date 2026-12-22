# turveauma_puoliksi_peitetty

## Style brief

A stockpile (*auma*) of milled peat at a Finnish peat works, of the present day,
half covered (*puoliksi peitetty*) and being loaded out: a long heap with a
rounded crown, its left two thirds under black sheet that is held down with wet
peat, its right third open. A wheel loader has dug the right end, which stands
as a dark, scalloped face over a slumped toe.

The sheet shows only where the peat has slid off it or was never spread: along
the foot, at the overlaps, near the crown, and in a broad band where its end is
folded back. The heap is uneven, with small slides, lumps and pale splinters of
root, so that it reads neither as a smooth loaf nor as bare earth. No tyres lie
on it. Generic, in no particular site's likeness.

## Category and secondary use

`buildings/industrial/`, as part of a peat works. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Bounds, every tier's plan | 49.84 × 19.84 m |
| Height | 5.90 m at `LOD0`, 5.86–5.93 at the others |
| Foot line, the sidecar's footprint | 49.84 × 19.84 m, 60 points |

The foot line sets the four sides on every tier. The loose lumps lie inside the
plan's rectangle, some of them outside the foot line.

## Story height

n/a: a heap has no storey.

## Door leaf height

n/a: no door.

## Window sills

n/a: no window. The size is read from the bucket's scallops, about 3 m wide.

## Eave overhang

None: no roof.

## Construction

Frame: x along the heap, its dug end at +X; the front toward -Y; the pivot is
the plan's centre on the ground.

- **One height field for every tier** (`auma_shape.py`, numpy only, one seed):
  nominal slopes of 38.5° under a crown rounded over about 5 m. With the mounds,
  the slides and the flattened foot the middle of the flanks is mostly 25–42°,
  about 36° in the median. The crown runs from 5.08 m, at the dug end, to
  5.87 m, and wanders in plan.
- **Left end:** half a cone round the crown's end.
- **Sheet's end:** folded back at about x 8.3, a band 2.5 m wide over the whole
  section.
- **Cut:** seven bucket widths between cusps, each dug to its own depth. The
  face is about 77° steep and 2–4 m high in the middle, over a toe at about 39°
  that spills out to the foot line.
- **Mesh:** one closed solid. The upper side is a constrained triangulation: the
  foot, the cut's rim, the foot of its face, the crown and the borders of every
  run of bare sheet are edges; between them each tier adds the points where it
  is farthest from the height field until its share of triangles is spent. The
  underside is flat on the ground.
- **Normals:** corner normals are taken from the height field, so that the tiers
  are lit alike; the cut's rim is a hard edge.
- **Loose pieces:** 48 lumps and 14 splinters of root at `LOD0`, closed solids
  of their own, strewn before the cut and rolled down in a few places.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 7,108 | 12,000 |
| `LOD1` | 2,298 | 4,000 |
| `LOD2` | 834 | 1,500 |
| `LOD3` | 466 | 500 |

The upper side takes about 5,200, 1,900, 760 and 410 of them. The count is high
for a plain form because every bump of the heap is outline or shading; there is
no flat face to spare.

## LOD review

Perspective, 1920×1080, raised oblique from the front and from behind, and eye
level, in a high and a low sun. The share of the picture's pixels that change by
more than 24 levels, the largest of the views:

| Switch | 50° | 75° |
| --- | --- | --- |
| `LOD0` to `LOD1` | 1.0 % at 40 m | 0.01 % at 90 m |
| `LOD1` to `LOD2` | 0.3 % at 70 m | 0.00 % at 200 m |
| `LOD2` to `LOD3` | 0.06 % at 120 m | 0.00 % at 400 m |

The 75° distances are 1.8, 4 and 8 times the 49.84 m length.

- `LOD1` drops the splinters and keeps 16 larger lumps.
- `LOD2` drops the lumps on the ground and three small runs of bare sheet
  (`slip2`, `slip5`, `crown1`).
- `LOD3` drops three more (`slip4`, `slip6`, `foot5`). The fold, the overlaps,
  the cut and the uneven crown stay on every tier.
- **Biggest step:** `LOD0` to `LOD1` at 40 m and 50°, where the lumps before the
  cut thin out and the cut's rim turns coarser.
- At `LOD3` the rim is a jagged line when it is seen nearer than its switch.

## Interior geometry

None hidden in the validator's sampled test on any tier. Kept: the flat
undersides of the heap and of each loose piece, which close them on the ground.

## Known simplifications

- The torn edges and folds of the sheet, the small clods and most splinters are
  texture; the sheet has no thickness of its own.
- The heap meets the ground in a sharp line. Thin spill round the foot is left to
  the ground it stands on.
- The heap stays as it is; there is no loader, truck or track.
- No door, recess or roof, so no floor slab, downpipe or roof safety equipment.

## Texture set

- **Files:** three 1024² PNGs: one albedo, one ORM and one normal map, shared by
  every tier.
- **Density:** below the usual 64 texels/m, since some 1,000 m² of heap without
  a repeat in sight has to fit one sheet. The peat has 34 in plan, so about 27
  down a slope; the bare sheet 48; the cut's face 34 down and about 32 along; the
  toe 29.
- **Layout:** the covered skin is a band the width of the atlas that wraps in U
  every 30 m, V from the foot to the crown; three strips of bare sheet wrap every
  21 m, their edges peat like the skin's, so a torn edge is texture and the
  mesh's border does not show; then single pictures of the open skin, the face
  and the toe, and flat patches for roots and undersides. The open skin's rear
  reads the front's picture the other way. `atlas.pad()` fills the rest.
- **Painting:** `peat_atlas.py` on `scripts/atlas.py` at 4 × 4 samples. Peat is
  three tones mixed sample by sample: dry (122, 94, 76), middle (88, 67, 55) and
  wet (54, 42, 36). The sheet is (37, 38, 41) at roughness 0.44; peat has
  0.84–0.96. Metallic 0 throughout.
- **Weathering:** painted with the peat; `scripts/weathering.py` has nothing for
  loose ground.
- **Relief:** clods up to about 50 mm, grain, the sheet's folds and its edge.
- **Mips:** level 2 on `LOD1`, levels 3 and 4 on `LOD2`, front and rear. The
  colours hold, the strips stay apart from the peat, and no seam shows.

## Glazing treatment

n/a: no glass.

## Variant list

- `brown_peat` (default and only one): brown milled peat, paler where it is dry,
  under black sheet. The material has one colour, so there is no second.

## Night lighting

None, by the brief: the heap has neither glass nor lamp, so it ships no emission
mask and no `variants.png`.

## Export

- One material, `turveauma_puoliksi_peitetty`, on every tier; base colour, ORM
  (occlusion and metallic-roughness) and normal map bound by external URI.
  Opaque. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 peat_atlas.py export`, then
  `blender --background --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the foot line; no
  doors, storeys, dwellings or passages.

## Review status

Done here: the six views; raised, straight-down and eye-level ones in high and
low sun; near views of the cut, the foot and the fold; adjacent
tiers at both sets of distances; mips 2–4; closed edges and outward faces of
every solid; the bounds of every exported tier; `validate_asset.py`.

Known weak points: the crown looks rather level from square in front; the grain
is drawn out where the foot is steepest and on the left end's cone; the bare
sheet can glint pale in some suns; the larger lumps look a little like stones
from near by.

Pending in the consumer: tier switches, filtering and compression, and how the
foot sits on its ground.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14 with numpy,
scipy and Pillow for the textures.
