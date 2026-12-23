# kiviaita_gate_right

## Style brief

The +X side of the open gate: a hewn granite post and one wrought-iron leaf swung fully back along the yard face.

The low churchyard wall (*kiviaita*): grey natural granite, dry-stacked, 0.90 m
high and 0.60 m thick with a slight batter, large stones low, flat ones on top,
some lichen and a little moss. Quiet and cared for, not ruined. Six pieces, the 0.70 m filler
`run_0_7m` beside a gate among them:
two runs without piers (10 and 5 m), a squared block pier for corners and free
ends, and the two sides of an open 3.50 m gate.

Generic: no lettering, date, cross or ornament on any piece.

## Category and secondary use

`props/boundary/`, the dry-stone wall family (`kiviaita_*`). No secondary use.

## Footprint

1.76 x 0.524 m in plan, 1.40 m high, against a 1.80 m standing figure: the post reaches its shoulder, the leaf's points 1.15 m.

| | x | z (- is the yard) | height |
| --- | --- | --- | --- |
| Opening's edge plane (pivot) | 0 | | |
| Post | 0 ... 0.420 | -0.260 ... 0.160 | 0 ... 1.40 |
| Leaf, swung back | 0.060 ... 1.760 | -0.364 ... -0.317 | 0.07 ... 1.15 |

Nothing of the piece lies on the opening's side of x = 0, so the clear width is the distance between the two pivots. The leaf is 0.017 m off the wall's foot at its hinge stile (0.025 m at the rails) and 0.07 m off its shoulder.

`LOD0` bounds (glTF): x 0.000 ... 1.760, y 0 ... 1.400, z -0.364 ... 0.160. The sidecar's footprint, the outline at the ground [x, z]: (0.000, -0.260), (0.420, -0.260), (0.420, 0.160), (0.000, 0.160); the post alone, the leaf being no wall.

## Construction

Built by `scripts/kiviaita.py`, shared by the family; `build.py` names the piece and nothing else. Separate closed solids that touch nothing: the post (0.42 m square, a low pyramid top, its centre line 0.05 m toward the yard; faint half drill marks from the splitting on two of its faces), two pintles let toward the leaf, and the leaf of plain black wrought iron, 1.70 m wide: two stiles, two flat rails at 0.17 and 1.00 m and nine pointed uprights. The bars stand millimetres clear of one another, too close to see.

- **Pivot (attachment point):** on the ground, on the wall's centre line, on the opening's edge plane.
- **Front:** the street face, +Z (Blender -Y): the leaf lies on the yard side. The other hand is the mirror piece, never a 180 degree turn.

Every tier is checked as it is built: each solid closed, facing outward, without zero-area faces, and none meeting another.

### Joint rule

In the exported glTF frame: metres, +Y up, +Z the street, origin at the pivot.

- **Straight joint.** A run of length L fills its joint planes x = -L/2 and
  +L/2 exactly, and brings no pier. At a joint plane every run has the same
  section and the same stones, each its own mirror image about the plane and
  about the wall's centre line, so any run continues any other, also turned
  180 degrees; the joint falls in the middle of whole stones. Turning every
  second run and mixing in 5 m runs breaks the period of a long line.
- **Corner, T, free end.** `kiviaita_corner` centred on the joint point; the
  runs stop on that point and end inside the block.
- **Gate.** `kiviaita_gate_left` with its pivot on the opening's -X edge plane,
  `kiviaita_gate_right` on the +X edge plane, 3.50 m apart, both at the line's
  yaw. The line's joint plane is 0.40 m from each pivot, away from the opening,
  inside the post: a run's pivot is L/2 + 0.40 m from the gate piece's. The
  gate so takes 4.30 m of the line. No corner piece goes on a gate joint. The
  leaf lies along the yard face to 1.76 m from the pivot, so straight wall must
  reach that far.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) |
| --- | --- | --- |
| `LOD0` | 168 | 200 |
| `LOD1` | 118 | 120 |
| `LOD2` | 66 | 80 |
| `LOD3` | 48 | 48 |

`LOD0`: box stiles and rails, three-sided pointed uprights, pintles. `LOD1`: blunt uprights, rails of four triangles, simpler pintles. `LOD2`: every bar four triangles (a twisted flat bar that shows its full width from the front and the back), no pintles. `LOD3`: five wider uprights (0.036 m) for the nine, and a flat post top. The leaf's outline and the post are on every tier.

## LOD review

Review camera: perspective, 75 degree vertical FOV, 1920 x 1080, noon sun, faces culled from behind. Adjacent tiers were compared at the consumer's likely screen-size switches, about 1.8, 4 and 8 times the piece's largest dimension: 3.2, 7 and 14 m, front and oblique, and from the yard side; also from eye level on the test line, every tier at 7 and 14 m. At the catalog table's distances: n/a (all farther than the screen-size switches).

The points of the uprights go at 3.2 m, a slight change. `LOD2` to `LOD3` thins nine uprights to five: visible at 14 m to someone who looks for it, the leaf's outline, weight and darkness staying. That is the ceiling's price (48 triangles). Judged on `kiviaita_gate_left`, its mirror, and in the test line, where both stand. No distance override. Every tier keeps `LOD0`'s plan bounds and pivot. Culling is the consumer's.

## Interior geometry

The bottoms of the post and the bars are kept closed. No solid is buried in another.

## Known simplifications

The leaf has no latch, scrolls or hinge straps. The uprights' points and the pintles go at `LOD1` and `LOD2`. The leaf is fixed open; no closed state is modelled.

## Texture set

One 512 x 512 atlas at 64 texels/m, shared by all six pieces: painted once by `scripts/kiviaita.py export` and written into each piece's `export/` under its own name. Supersampling `atlas.SS` = 4; `atlas.pad()` last. This piece samples `post_a`, `post_b`, `post_top` and the iron strip.

- **Three windows** of 5 m (320 px), one above another, each the wall's whole section unfolded: up the front, over the crown, down the back, so a cap stone is one stone on all three. Front and back of a window differ. Every window's stones at its two ends are the same, and the picture is painted 11 px past each joint plane, so filtering at a joint reads the neighbour's stones.
- **Unique regions** in the column right of them: the pier's two faces, cap and cap edge, the post's two faces and top, a run's end. Above: the iron strip and two patches.

Relief for the normal map: a stone's belly 15 mm over its edge, the open joints 18 mm below it, tooling on the hewn faces about 1 mm. Lichen in two tones, moss in the beds, soil at the foot (`scripts/weathering.py` fields); none of it near a joint plane, where it would mirror.

Mips: the test line rendered with whole-atlas mips 2, 3 and 4 at eye level, at the gate and from above. The stones soften to courses at mip 3 and to a mottled grey at mip 4; no gutter leak, no seam at the joint planes, and the wall and hewn granite keep their tone apart. Mip 4 falls on the wall beyond about 175 m. The iron strip stays dark at every level. The consumer's own filtering is pending.

Unique textures per piece: 4 PNGs at 512 (2 albedo, ORM, normal), identical across the six pieces.

## Variant list

- `grey_granite` (default): greys from (110, 110, 110) to (146, 144, 138) with a few browner stones; hewn granite (143, 142, 138).
- `red_granite`: the same stones in a warmer reddish grey, (112, 107, 105) to (149, 139, 132); hewn granite (148, 134, 127).

The iron is black paint, (40, 41, 43), in both. Two, since a churchyard has one stone; the second for districts of red granite.

## Export

One material, `kiviaita_gate_right`, on every tier: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture` at scale 1, all external PNGs without a `bufferView` (traced in the four GLBs). Unlit, so no emission; `variants.png` is a day row. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/kiviaita.py export props/boundary/kiviaita_*
blender --background --python props/boundary/kiviaita_gate_right/build.py
blender --background --python props/boundary/kiviaita_gate_right/build.py -- facts
```

## Review status

Done here (renders under `review/night_2026_12_21/kirkkomaa/renders/kiviaita/`):

- `scripts/validate_asset.py` as `prop_boundary`: 0 FAIL.
- The six views, `preview.png` and `variants.png` looked at.
- Tier pairs as under LOD review.
- A test line from the exported files by the joint rule: corners, 10 and 5 m runs, one of them turned 180 degrees, the open gate and a side line at 90 degrees, at eye level along and across the wall, from the yard and from above, `red_granite` from the front and at the gate. No seam at the joints and nothing in the opening. Over two equal 10 m runs laid the same way the stones do come round again every 10 m; it shows only when looked for, square to the wall, and goes when one is turned or a 5 m run lies between.

Pending in the consumer: switch and cull distances, its mips and anisotropic filtering, the faces of two runs' ends that lie on one plane inside the wall, the obstacle rectangles, and performance (n/a here).

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the atlas.
