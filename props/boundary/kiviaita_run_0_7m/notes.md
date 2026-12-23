# kiviaita_run_0_7m

## Style brief

A filler: a straight piece of the wall, 0.70 m long, that makes an open gate up to a 5.00 m cell.

The low churchyard wall (*kiviaita*): grey natural granite, dry-stacked, 0.90 m
high and 0.60 m thick with a slight batter, large stones low, flat ones on top,
some lichen and a little moss. Quiet and cared for, not ruined. Six pieces:
two runs without piers (10 and 5 m), this filler, a squared block pier for
corners and free ends, and the two sides of an open 3.50 m gate.

Generic: no lettering, date, cross or ornament on any piece.

## Category and secondary use

`props/boundary/`, the dry-stone wall family (`kiviaita_*`). No secondary use.

## Footprint

0.700 x 0.600 m in plan (the foot), 0.900 m high; against a 1.80 m standing figure the crown is at its hip. The crown is 0.90 m at both ends and dips to 0.885 m at the cap joint between.

`LOD0` bounds (glTF): x -0.350 ... 0.350, y 0 ... 0.900, z -0.300 ... 0.300. The sidecar's footprint, the outline at the ground [x, z]: (-0.350, -0.300), (0.350, -0.300), (0.350, 0.300), (-0.350, 0.300).

## Construction

Built by `scripts/kiviaita.py`, shared by the family; `build.py` names the piece (`Filler(0.70, window=0)`) and nothing else. One closed solid lofted through the stations of the crown: the battered faces (0.30 m half thickness at the ground, 0.25 m at the shoulder, 0.79 m up), a chamfer to the crown's 0.38 m flat, and the two ends. The stations sit on the joints and backs of the painted cap stones (`CAPS`), so mesh and picture undulate together; the piece is the first 0.70 m of the atlas's window 0.

- **Pivot (attachment point):** on the ground, on the wall's centre line, midway between the two joint planes, x = -0.35 and +0.35.
- **Front:** none: both faces are finished alike.
- **Its two ends differ.** The **-X end** carries the joint picture and continues any run. The **+X end** has the joint's section but a cut picture, and goes into the gate post, never against a run: a cut through the middle of the piece, with a joint picture at both ends, showed as a break in the stones.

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
- **Gate cell with the filler.** One filler between a gate piece's joint plane
  and the next run makes the gate's 4.30 m up to 5.00 m. Beside
  `kiviaita_gate_left` it is laid at the line's yaw, its pivot 0.75 m from the
  gate piece's (0.40 + 0.35); turned 180 degrees it serves
  `kiviaita_gate_right`, 0.75 m on the other way. One per gate, on either side.
  The run beyond follows on, straight, so the leaf's 1.76 m of wall is there.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (`prop_boundary`) |
| --- | --- | --- |
| `LOD0` | 28 | 200 |
| `LOD1` | 28 | 120 |
| `LOD2` | 28 | 80 |
| `LOD3` | 28 | 48 |

The same mesh on every tier: two segments of the wall's section and the two ends. Dropping the one station between the ends would save a few triangles and lose the dip at the cap joint, which the piece's near switches would show.

## LOD review

Review camera: perspective, 75 degree vertical FOV, 1920 x 1080, noon sun, faces culled from behind. The consumer's likely screen-size switches are at about 1.6, 3.6 and 7.2 m (1.8, 4 and 8 times 0.90 m). The four tiers are one mesh, so nothing changes at any switch and no pair was rendered. No distance override. Culling is the consumer's.

## Interior geometry

The two end faces and the bottom are kept closed. Where it meets a run, the two ends lie face to face and are hidden; at a gate the end shows as a narrow strip beside the post, which is narrower than the wall, and is painted as end stones.

## Known simplifications

The single stones, their bellies and the open joints are texture and normal map; the mesh has the wall's section and the crown. No stone lies loose beside the wall.

## Texture set

One 512 x 512 atlas at 64 texels/m, shared by all six pieces: painted once by `scripts/kiviaita.py export` and written into each piece's `export/` under its own name. Supersampling `atlas.SS` = 4; `atlas.pad()` last. This piece samples the first 0.70 m of window 0, front, crown and back, and the end region.

- **Three windows** of 5 m (320 px), one above another, each the wall's whole section unfolded: up the front, over the crown, down the back, so a cap stone is one stone on all three. Front and back of a window differ. Every window's stones at its two ends are the same (this piece reaches one of them), and the picture is painted 11 px past each joint plane, so filtering at a joint reads the neighbour's stones.
- **Unique regions** in the column right of them: the pier's two faces, cap and cap edge, the post's two faces and top, a run's end. Above: the iron strip and two patches.

Relief for the normal map: a stone's belly 15 mm over its edge, the open joints 18 mm below it, tooling on the hewn faces about 1 mm. Lichen in two tones, moss in the beds, soil at the foot (`scripts/weathering.py` fields); none of it near a joint plane, where it would mirror.

Mips: reviewed on the family's test line, without this piece, whose texels are the 10 m run's own: rendered with whole-atlas mips 2, 3 and 4 at eye level, at the gate and from above. The stones soften to courses at mip 3 and to a mottled grey at mip 4; no gutter leak, no seam at the joint planes, and the wall and hewn granite keep their tone apart. Mip 4 falls on the wall beyond about 175 m. The iron strip stays dark at every level. The consumer's own filtering is pending.

Unique textures per piece: 4 PNGs at 512 (2 albedo, ORM, normal), identical across the six pieces.

## Variant list

- `grey_granite` (default): greys from (110, 110, 110) to (146, 144, 138) with a few browner stones; hewn granite (143, 142, 138).
- `red_granite`: the same stones in a warmer reddish grey, (112, 107, 105) to (149, 139, 132); hewn granite (148, 134, 127).

The iron is black paint, (40, 41, 43), in both. Two, since a churchyard has one stone; the second for districts of red granite.

## Export

One material, `kiviaita_run_0_7m`, on every tier: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture` at scale 1, all external PNGs without a `bufferView` (traced in the four GLBs). Unlit, so no emission; `variants.png` is a day row. glTF export by `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights.

Rebuild from the repository root:

```bash
python3 scripts/kiviaita.py export props/boundary/kiviaita_*
blender --background --python props/boundary/kiviaita_run_0_7m/build.py
blender --background --python props/boundary/kiviaita_run_0_7m/build.py -- facts
```

## Review status

Done here (renders under `review/night_2026_12_21/kirkkomaa/renders/kiviaita/filler/`):

- `scripts/validate_asset.py` as `prop_boundary`: 0 FAIL.
- The six views, `preview.png` and `variants.png` looked at.
- Two 5.00 m gate cells laid from the exported files by the joint rule, the filler beside `kiviaita_gate_left` in one and, turned, beside `kiviaita_gate_right` in the other, between 10 and 5 m runs: eye level, from the street and from the yard. No break at the run's end, no gap at the post, nothing in the opening.

Pending in the consumer: switch and cull distances, its mips and anisotropic filtering, the faces of two ends that lie on one plane inside the wall, the obstacle rectangles, and performance (n/a here).

## Tooling versions

Blender 5.3.1 (hash 6dba84d904e6), headless; the MCP addon was not used. System Python 3 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the atlas.
