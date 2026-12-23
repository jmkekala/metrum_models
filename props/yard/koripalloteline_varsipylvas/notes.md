# koripalloteline_varsipylvas

## Style brief

The basketball hoop of a modern Finnish school yard: one stout steel post
bolted to the ground, an arm that carries a plain white backboard clear of
it, and a bare ring at full height. Municipal and vandal-proof, outdoors all
year. No net, by the owner's decision: a net would need alpha. Generic: no
manufacturer's design, no lettering.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces), for a school
yard or a street court. No secondary use.

## Footprint

- **Plan bounds** (`LOD0`): 1.80 x 2.13 m (glTF x -0.900..0.900, z
  -1.066..1.066), height 3.95 m. Every tier has the same plan bounds.
- **Ground contact** (the sidecar's footprint): the 0.42 m foot plate alone.
  The ground under the board and the ring is open.
- **Heights:** the ring's rim 3.05 m, the backboard 2.90 to 3.95 m, the post
  3.42 m, the brace from 2.10 m on the post.
- **Against the 1.8 m figure:** the lowest part clear of the post, the
  brace, starts 0.3 m over the head.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, which lies
  between the post and the ring: 0.44 m behind the board's face and 0.86 m in
  front of the post.
- **Front:** the board's face toward Blender `−Y`.
- **Parameters** (`koripalloteline_varsipylvas_atlas.py`): board 1.80 x 1.05
  x 0.03 m; ring 0.45 m inside, of 22 mm bar, 0.15 m from the board; post 150
  mm, its axis 1.30 m behind the board's face; arm 90 mm, brace 64 mm, two
  stays 42 mm; foot plate 0.42 m square with four gussets.
- **Method:** closed solids from `yard_timber.Kit`, tubes ending inside what
  carries them. The ring is a closed loop with one corner toward `−Y`; its
  outer edge is the same on every tier, which keeps the plan bounds.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 384 | 800 | eight-sided post, gussets, six-sided tubes, the steel frame behind the board, a ring of 18 sides with struts |
| `LOD1` | 168 | 200 | six-sided post, four-sided arm and brace, a ring of 12 sides; the frame painted |
| `LOD2` | 128 | — | square post, three-sided tubes, a ring of 8 sides |

The ring takes 144 triangles of `LOD0`, 72 of `LOD1` and 48 of `LOD2`: it is
what the prop is known by. `LOD2` saves a quarter of `LOD1` and drops
nothing.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 7.1 m to `LOD1` and 15.8 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind: `LOD0`/`LOD1` at 7.1 m and `LOD1`/`LOD2` at 15.8 m, front and
oblique at noon, rear in reverse sun; `LOD1`/`LOD2` at 40 m, rear.

- **`LOD0`/`LOD1`:** the gussets go, and from behind the board's frame turns
  flat. The ring stays round.
- **`LOD1`/`LOD2`:** no visible difference; the ring's eight sides do not
  show.
- **40 m:** alike; both stays, the arm and the brace are still drawn.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test finds 80 of 384 triangles hidden on `LOD0`, 18
of 168 on `LOD1` and 12 of 128 on `LOD2`: closure faces of separate closed
solids, mostly the frame's bars against the board, tube ends inside the post
and the board, and the post's foot in its plate.
## Known simplifications

- **Painted, not modelled:** bolts in the board and the foot plate; on
  `LOD1` and `LOD2` the frame behind the board.
- **Left out:** the net and its hooks, the padding some posts carry,
  foundations, the court's lines.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m, supersampled at
  `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `koripalloteline_varsipylvas_atlas.py`, on `scripts/yard_timber.py`'s
  `Sheet`.
- **Regions:** strips for the post (U = height from the ground), the tubes,
  the board's frame and the ring; the board's face and back and the foot
  plate as unique rects; flat patches for ends and edges. 169 of 512 rows are
  used; the class's sheet size is kept.
- **Marks:** a 50 mm border and a 0.59 x 0.45 m target whose lower line
  stands on the ring's height, charcoal (66, 68, 70) on white (204, 204,
  196).
- **Relief** (`atlas.normal_map()`, OpenGL): bolts 4 mm on the board and 12
  mm on the plate, the painted frame 12 mm.
- **Weathering** (`scripts/weathering.py`, moderate): dirt and a trace of
  rust on the steel, splash at the post's foot, the ring's paint knocked, the
  board a little duller where the ball lands.
- **Mips:** whole-atlas mips 2 and 3 on `LOD2` at 15.8 m: at mip 2 the
  border and the target read clearly, at mip 3 they blur. The ring's red
  first showed on the board's edge at mip 3, so its strip lies away from the
  board and the post.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the normal
  map both variants share. No emission.

## Variant list

Two, the steel's finish; board and ring are the same:

- `galvanised` (default): weathered zinc (138, 141, 139), nonmetallic as on
  the catalog's chain-link fence.
- `green`: dark green paint (52, 74, 62).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `koripalloteline_varsipylvas`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal to `normalTexture` at scale 1. The PNGs are external, each image a
`uri` without a `bufferView`. The tiers reference `galvanised`; `green` swaps
that one file. Exported by `asset_build.export_all()`: GLB, +Y up, keep
original textures, no cameras or lights. The facts sidecar (version 4) states
no storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/yard/koripalloteline_varsipylvas/koripalloteline_varsipylvas_atlas.py export
blender --background --python props/yard/koripalloteline_varsipylvas/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` without a FAIL; its
  one WARN is the sidecar's uncommitted tree.
- **Six views** with the 1.8 m figure; every loose solid's volume checked
  positive.
- **LOD pairs, distance and mips** as under LOD review and Texture set;
  `preview.png` and `variants.png` looked at.
- **Critique round:** the board's frame took the ring's red from a
  neighbouring strip, the ring's mount was a heavy block and the ring too
  coarse; all three are put right.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the paving meets the foot plate.
## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
