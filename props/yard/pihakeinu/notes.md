# pihakeinu

## Style brief

A Finnish face-to-face garden swing (*vastakkain istuttava pihakeinu*) of the
1950s–70s, painted timber, without a roof. Two benches face each other in one
cradle that swings along the long axis. The cradle hangs on four rigid
wooden hangers from two steel axles. The axles cross between the top beams
of two trapezoid side frames.

- **Side frames:** each has two splayed legs under a top beam and an
  X-brace on its outer face that fills only the frame's top, under the
  beam. Below it the side is open between the legs, with no tie or sill,
  so one walks in over nothing but the 0.19 m floor. The two frames lean in
  toward each other across the width.
- **Cradle:** a slatted floor and two two-seat benches. Each bench has a
  three-slat back leaning outward, side pieces with a front post, and
  armrests.
- **Paint:** the default `red` has a falu-red cradle and hangers in an
  off-white frame; `green` is all mid green with off-white X-braces and
  armrests. Both are weathered at the catalog's moderate level.
- **Weathering:**
  - chalked paint on the upward faces;
  - the paint worn through to grey timber in flecks along the arrises;
  - soil splash up the legs from the feet;
  - scuffed dust on the floor;
  - hand grime on the hangers;
  - faint rust runs under the axle nuts.

Generic: no maker's model, lettering or plate.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

LOD0 bounds (glTF, metres): x −1.300 … 1.300, y 0 … 2.050, z −0.850 … 0.850.
So the swing is **2.60 × 1.70 m in plan and 2.05 m high**, the long axis
along X, the direction the cradle swings.

Against the 1.8 m standing figure (working views): the top beams are just
over its head, the seats at its knee and the backs' tops at its hip. The
way in is through a side frame, between the hangers: the step up is the
floor's 0.19 m, and the X-brace's underside is 1.68 m over the ground at
the lap and about 1.51 m at the hangers, so an adult stoops a little
through the frame, as on a real swing.

| Part | Build frame (m) |
| --- | --- |
| Feet, the ground contact | x ±1.200 … ±1.300 at y ±0.805 … ±0.850 |
| Side frames, outer faces | y ±0.850 at the ground, ±0.725 at the beams' top |
| Top beams, 45 × 145 | x ±0.72, z 1.905 … 2.050 |
| Axles, 25 mm | x ±0.53, z 1.95, y ±0.70 (ends in the beams) |
| Hangers, 45 × 95, plumb | x ±0.53, y ±0.632 … ±0.677, z 0.19 … 2.00; pivots at 0.25 and 1.95 (1.70 apart) |
| X-braces, 22 × 95 | from the beam at x ∓0.62, z 1.975 to the legs at z 1.40; lap at z 1.73 |
| Cradle | x ±0.95 (backs' tops), y ±0.62, z 0.095 … 1.05 |
| Floor top / seat top / armrest top | 0.19 / 0.60 / 0.83 |
| Seat | 1.15 wide, 0.445 deep; seat fronts 0.58 apart (knee room, below) |
| Backs | 17° from vertical, 0.47 along the lean, tops at 1.05 |

## Construction

The pivot is on the ground at the centre of the four feet, which is also the
centre of LOD0's plan bounds, as the yard rule asks. No front: the swing is
symmetric about both vertical planes and no orientation is forced.

Every tier is a set of disjoint closed solids in one mesh, not a boolean
union. The boards meet face to face, as a joiner's boards do:

- the leg tops under the beams;
- the braces on the legs' and beams' outer faces;
- the side pieces on the bearers, the seat and back slats between the side
  pieces, the floor between the bearers, the armrests on the posts.

No two solids share a vertex. `check_contacts()` in `build.py` refuses a
tier where they do, because welding would leave an edge with four faces.
The beams overhang the legs by 20 mm and the bearers stop 3 mm short of the
stiles' back line for this reason. The axles' ends sit 14 mm into the beams,
as bolts in their holes, and the axles pass through the hangers.

The side frames are drawn in their own plane coordinates (x, n, z), with n
out of the frame. `frame_map()` shears them onto the leaning plane
(|y| = 0.8275 − 0.061 z + n), so each member stays a planar-faced box. All
dimensions are in `pihakeinu_atlas.py`, beside the atlas that paints them.

### X-brace

Brace A runs from the beam over the −X leg's top (x −0.62, centre 1.975 m
up) down to the +X leg's centre line at 1.40 m; brace B mirrors it. The X
fills only the frame's top, under the beam, leaving the side open between
the legs to walk in. Both lie on the frame's outer face, 22 mm proud. B is
built as two halves whose ends lie on A's long faces, so the pair reads as
one half-lapped X without the two boards intersecting. There is no tie or
sill: the legs stand on their own feet, braced by the X and the beam.

The X-brace's bolts are painted only where a board is bolted: one at the
crossing (the lap), one over the beam at each upper end and one over the
leg at each lower end, carriage-bolt heads 24 mm across in dark
galvanised steel. Their positions are derived from the geometry
(`BRACE_LAP`, `BRACE_BOLTS`), and `check_layout()` checks the lap bolt is
on the crossing of the two boards' centre lines within 1 mm and the end
bolts lie over the beam and the leg.

### Cradle

- Two side bearers, 45 × 95 (z 0.095 … 0.19), run along X, their tops
  flush with the floor so the side has no step above it. Their ends are
  cut on the stiles' back line.
- The floor slab (top 0.19) lies between them. Its 70 mm boards span
  bearer to bearer and are painted, 20 mm apart.
- Each bench has two side pieces, one extruded 8-point profile each: a
  panel under the seat, the front post up to the armrest and the leaning
  stile.
- The seat slab has five slats painted on it.
- Three back slats, 22 × 95, are modelled with real 55 mm gaps.
- Two armrests sit on the posts, cut on the stile's front line.

### Knee room

The seat fronts are 0.58 m apart, so two people facing each other share
the knee room between them, as on a compact swing of this kind. The owner
accepted it as built; widening it would lengthen the cradle and the frame
past 2.60 m.

The lower pivots (0.25 m) are painted bolts through the hanger into the
side piece's panel under the seat. A modelled lower axle would cross the
floor at shin height.

## Per-tier triangle counts

| Tier | Triangles | Ceiling (yard) |
| --- | --- | --- |
| `LOD0` | 524 | 800 |
| `LOD1` | 180 | 200 |

Where the triangles go:

- **`LOD0`:** the frames take 144: legs 48, beams 24 and X-braces 72. The
  hangers take 48 and the two hexagonal axles 40. The cradle takes
  292: bearers 24, floor 12, side pieces 112, seats 24, back slats 72 and
  armrests 48.
- **`LOD1`:**
  - The legs, braces and hangers become triangular prisms (8 each).
    Each keeps its outer wide face and its plan corners; the apex runs along
    the middle of the inner face.
  - The beams stay boxes. The axles go.
  - The cradle is one 12-point side profile swept across its width (44):
    the back gaps are painted, and the armrests and the posts under them
    go.
- **No `LOD2`.** The yard rule recommends one; this piece ships two tiers
  by the owner's decision. A `LOD2` that kept the X-braces (their loss
  reads at its 10.4 m switch) could only make the beams triangular: 172
  triangles, 8 fewer than LOD1, not worth a third file.

## LOD review

The consumer switches by screen size, at about 1.8×, 4× and 8× the largest
dimension (2.6 m): LOD1 from about 4.7 m. LOD1 is the last tier and is
seen from there out to the consumer's cull distance. The table's distances
do not apply to so small a piece.

Review settings:

- Pairs at 4.7, 10.4 and 30 m, at a 75° vertical FOV, 1920 × 1080,
  perspective.
- Views: side (along Y), end (along X), oblique, and an elevated oblique,
  with a noon sun.
- Renders in `review/review_2026_12_09_pihakeinu/entry/pairs/` (pairs at
  4.7 and 10.4 m) and `pairs4/` (30 m, before the entry change).

Findings:

- **`LOD0`/`LOD1` at 4.7 m:**
  - Frames, X-braces, hangers and the cradle's outline hold.
  - The armrests and front posts go (a 22 mm board at 0.83 m). That is the
    visible loss. Keeping the arms would cost 32–48 triangles more than the
    200 ceiling allows; they were judged less important than the X-brace.
  - Seen end-on, the open space under the seats is a painted shade, not the
    floor seen through.
- **`LOD1` beyond, at 10.4 and 30 m:** it holds the white frame, the red
  cradle, the X-braces and the hangers. An earlier LOD2 with one diagonal
  per side lost the X visibly at 10.4 m and was rejected; one keeping
  both braces saved 8 triangles, so the owner dropped the tier.

No distance overrides and no geometry exceptions. Cull distance is the
consumer's.

## Interior geometry

The validator's hidden-surface test finds 92 of 524 LOD0 triangles hidden
(17.6 %, PASS; 0.1 m² vertical). All are kept contact faces between boards
that rest on one another:

- the floor slab's sides against the bearers;
- the braces' backs where they lie on the legs and beams;
- the leg tops under the beams;
- the side pieces' feet on the bearers;
- the seat and slat ends against the side pieces;
- the armrests' feet on the posts.

There are no partitions or duplicate surfaces. Hidden: LOD1 4 of 180 (the
leg tops under the beams).

## Known simplifications

- The floor and seat slats are painted on one slab each, with dark gaps. The
  back slats are modelled.
- The lower pivots, nuts, washers and the sleeves round the top axle are
  painted on the hangers and beams.
- The cradle hangs at rest, centred and level. Nothing swings; the
  consumer does not animate it.
- The hangers' tops stand 6–12 mm clear of the beams, where a washer would
  be.

## Texture set

One 512 atlas at 64 texels/m, supersampled `atlas.SS` = 4, shared by both
variants:

- `pihakeinu_albedo_red.png` and `pihakeinu_albedo_green.png`;
- `pihakeinu_orm.png`;
- `pihakeinu_normal.png`.

That is four unique 512 PNGs, with no emission.

Layout (`pihakeinu_atlas.py`, shelf-packed, checked by
`atlas.region_problems()` with 6 px between regions):

- **Board strips:** one strip per board kind (leg, beam, brace,
  hanger, bearer, three back slats, arm), shared by the members of that
  kind. U runs along the board from its foot or first end; V runs round its
  section: outer wide face, edge, inner wide face, edge.
- **Faces:**
  - the floor top (U across the boards' length, y);
  - the seat top;
  - the bench side piece's face by (x, z), with an edge strip round its
    outline;
  - patches for end grain, the cradle's underside and the galvanised steel.
- **Far-tier composites:**
  - the cradle's side elevation;
  - the backs' front and rear, with the slats and gaps;
  - the space under the seats' fronts.

  These are painted as LOD0 reads from each side. The gaps are the red in
  shadow (shade 0.42), not black.
- **Unused space:** about 40 % of the sheet is used; the rest is padding.
  The yard texture size is 512, and a 256 sheet would not hold the strips
  at 64 texels/m.

Relief in the height channel:

- rounded arrises 3 mm;
- grain 0.3 mm;
- paint worn to the timber 0.4 mm lower;
- painted slat gaps −6 mm;
- nuts and washers 5–11 mm, the X-brace's bolt heads 5–11 mm.

Mip review: `review_atlas_mips.py` mips 2 and 3, rendered with
`review_asset.py` on every tier (mip 3 at 10 m after the entry change). No colour leaks between the
red and white regions, and no dark seams.

## Variant list

| Variant | Meaning |
| --- | --- |
| `red` (default) | falu-red cradle and hangers, off-white frame and braces |
| `green` | all mid green, X-braces and armrests off-white |

## Export

One material, `pihakeinu`, on every tier:

- albedo → `baseColorTexture`;
- ORM → `metallicRoughnessTexture` and `occlusionTexture`;
- normal → `normalTexture` at scale 1.

All are external PNGs with a `uri` and no `bufferView`, checked by the
validator on every tier.

- No emission (`night_lit=False`): there is no glass and nothing lit.
- `variants.png` is a day-only sheet of both colours.
- The facts sidecar `export/pihakeinu.model.json` (version 4) states:
  - LOD0's bounds;
  - the ground-contact footprint, the rectangle round the four feet,
    ±1.30 × ±0.85;
  - no storeys, dwellings or doors;
  - `hero: false`;
  - the hashes of every file.

The glTF export goes through `asset_build.export_all()`: GLB, selection
only, +Y up, modifiers applied, keep original textures, no cameras or
lights. The image `bufferView`s are stripped afterwards.

Rebuild from the repository root:

```bash
python3 props/yard/pihakeinu/pihakeinu_atlas.py export
blender --background --python props/yard/pihakeinu/build.py
```

The second step builds and exports LOD0 and LOD1, renders `preview.png` and
`variants.png`, saves `source.blend` and writes the sidecar. Two alternative
arguments after `build.py`:

- `-- facts` rewrites the sidecar alone, from a committed tree.
- `-- variants` renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` is FAIL-free, with
  the sidecar written from a clean tree.
- **Six views and the 1.8 m figure:** front, rear, both sides, top and the
  raised aerial, plus eye-level side, end, corner and inside views. Rendered
  for every tier and the green variant (`review/review_2026_12_09_pihakeinu/`).
- **Comparison against the private references:** frame proportions, the X
  under the beam, the red cradle in a white frame, and the end view's
  leaning frames.
- **LOD pairs and mips:** the pairs at 4.7, 10.4 and 30 m, and the mip
  review (Texture set).
- **Entry change:** a before/after comparison of front and oblique views
  at 5 and 10 m on every tier
  (`review/review_2026_12_09_pihakeinu/entry/compare/index.html`), a close
  view of the X-brace's bolts at 2.5 m, and eye-level and inside views with
  the figure (`entry/views/`).
- **Preview sheets:** the catalog `preview.png` and the day-only
  `variants.png`.

Pending in the consumer:

- switch and cull distances;
- its own mip generation and filtering of the thin board strips;
- shadow-map treatment of the 22 mm boards.

## Tooling versions

Blender 5.3.0 (headless, `--background`); no MCP session was used for this
asset.

## Revision log

- 2026-12-09: `LOD2` dropped by the owner's decision (it saved 8
  triangles on `LOD1`); the 0.58 m knee room between the seat fronts
  accepted and recorded.
- 2026-12-09: the way in opened up. The low tie went and no ground sill
  replaced it; the X-brace moved up under the beam (lower ends at 1.40 m,
  not 0.82); the bearers went to 45 × 95 flush with the floor. The
  X-brace's painted bolts now sit only at the crossing and the ends,
  derived from the geometry (one stray bolt had been painted 0.28 m off
  the crossing). Triangles 548/196/172 to 524/180/172.
