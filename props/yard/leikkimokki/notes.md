# leikkimokki

## Style brief

A child's playhouse (leikkimökki) for the back yard of a 1940s–50s
rintamamiestalo, of the classic Nordic gable-front kind: a small cabin
whose gable roof runs on forward over an open veranda, carried there on
two square posts. Board-clad railing panels close the veranda's sides and
front either side of a central opening with one step up. A child-scale
door, closed, in the front gable under the veranda roof, with a small light
in its upper part; one four-pane window in each side wall; a louvred vent
high in each gable; a plain back gable.

Vertical board-and-batten cladding in punamulta red or yellow ochre, white
corner boards, casings, barge boards, posts and side plates, black bitumen felt
on the roof, the floor raised on concrete blocks. Muted and lightly
weathered: chalked paint on upward faces, soil splash at the foot, dust in
the cavities, in use rather than neglected. Generic: no particular
builder's or kit design, and not a shrunken house.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`, roof and step included): 2.10 x 3.00 m (glTF
  x −1.05..1.05, z −1.50..1.50), height 2.475 m at the ridge.
- **Ground contact** (the sidecar's footprint): the floor's plan,
  1.80 x 2.60 m, with the step before it, 0.70 x 0.25 m.
- **Cabin:** 1.80 x 1.80 m; the veranda 0.80 m deep in front of it under
  the same roof.
- **Heights:** floor and deck 0.25 m over the ground; walls 1.30 m above
  the floor (eave line 1.55 m); roof 42°, ridge 2.475 m, the eave's lower
  edge 1.415 m; the side plates' underside 1.47 m over the ground; nothing
  crosses the veranda's front below the barge boards (the open gable's
  apex under the roof is 2.36 m); railings 0.60 m above the deck.
- **Door:** leaf 0.65 x 1.45 m, child-scale, from the floor (head 1.70 m
  over the ground); no transom. Its upper light is 0.30 x 0.22 m.
- **Windows:** 0.55 x 0.60 m, sill 0.45 m above the floor (0.70 m over the
  ground), head 1.05 m above the floor.
- **Against the figures** (review views): the 1.8 m figure stands
  shoulder-high to the eave and 0.7 m under the ridge; it would have to
  stoop through the door. A 1.1 m child figure on the deck has its
  head about three quarters up
  the door leaf, its eyes at the windows' head. The
  door is deliberately outside the 2.0–2.4 m band (CLAUDE.md, Props, Yard
  pieces): it is sized to the child, and the sidecar states no door, so no
  consumer scales the catalog by it.

## Construction

- **Pivot:** on the ground at the centre of `LOD0`'s plan bounds (the yard
  rule), 0.05 m in front of the floor's centre because the step reaches
  0.10 m further forward than the back rake. Shared by every tier
  (`asset_build`'s default; the bounds are asserted equal at build time).
- **Front:** authored. The veranda and the door face Blender `−Y`
  (glTF `+Z`).
- **Parameters** (`leikkimokki_atlas.py`): `HW` 0.90, `Y_FRONT` −1.30,
  `Y_CAB` −0.50, `Y_BACK` 1.30, `Z_BASE` 0.13 (floor frame's underside),
  `Z_FLOOR` 0.25, wall 1.30, `PITCH` 42°, `EAVE` = `RAKE` 0.15, roof
  0.085 m thick square to the slope; posts 0.09 m square; railings 0.09 m
  thick to 0.85 m, the opening x ±0.30; step 0.70 x 0.25 x 0.125 m;
  foundation blocks 0.22 m square, 0.14 m high, in three rows of two.

The parts, all closed solids, are unioned with the exact boolean
(`asset_build.union(snap=SNAP)`), then welded, coplanar faces sharing a
mapping merged (`dissolve_limit` at 1e-3 rad, UV delimited), corners left
on straight edges dissolved, triangulated and checked closed:

- **House:** the cabin and the roof as one solid stitched by hand. The
  roof is a chevron prism (felt slopes, plumb fascias, barge-board ends)
  whose underside is open over the cabin: each slope's soffit is the
  region outside the cabin's plan, and the walls rise exactly to its
  edges, the side walls to the eave line and the gables to the ridge, so
  roof and walls share vertices and nothing is cut between them. Door and
  windows are holes lined by reveals (white lining; the door's threshold
  board) and closed 0.05 and 0.06 m back on the walls' own UVs.
- **Deck:** the veranda's floor, filling the plan between the railings and
  the cabin's front wall and out to the front in the opening, meeting
  everything face to face.
- **Railings:** one L-shaped prism a side, side panel and front panel
  together, as thick as the posts, outer faces flush with the walls.
- **Side frames:** one a side, each the post on the railing's corner and
  the plate over it as one prism along X. The plate runs front to back
  along the veranda's side, from the post to the cabin's front wall, which
  it meets face to face, its outer face flush with the side wall and its
  top 0.02 m over the eave line, so it runs into the soffit along its
  outer edge and carries the eave as the side walls' tops do; over its
  inner half the roof's underside shows a small wedge above it, as over
  a real top plate.
- **Step:** one 0.125 m riser, 1 cm clear of the deck so it touches
  nothing.
- **Blocks:** six, `LOD0` only (Per-tier triangle counts).

### The open front

Nothing crosses the veranda's front: the gable is open under the barge
boards, and from every view the door, its light and its head casing show
whole between the posts. The door (head 1.70 m) is taller than the eave
line (1.55 m), which is why it stands in the gable; a beam across the
front could be no higher than the roof over the posts allows (about
1.6 m), so it would cut across the door. No collar tie: none is needed at
this span, and one high in the gable would only add a white bar under the
roof.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 308 | 800 | everything: the floor frame 0.13 m over the ground on six modelled blocks, the door and both windows recessed |
| `LOD1` | 196 | 200 | as `LOD0` with the walls, deck and railings taken to the ground, the gap under the floor and the blocks in it painted on them |
| `LOD2` | 148 | — | as `LOD1` with the door and the windows painted flat |

- `LOD0`: the blocks and the floor frame's undersides are about 110
  triangles (each block is a closed box the floor's underside is cut
  round). The rest: soffit 28, the walls and openings about 80 (reveals
  22), railings and caps 36, side frames 34, roof and barge boards 16,
  deck, step and patches the remainder.
- `LOD1` sits 4 under its ceiling. Getting there took the stitched house
  (no boolean between the cabin and the roof), the L-railings and the
  one-prism side frames; the first build, posts and a front beam as boxes
  through the roof, was 260.
- `LOD2` saves 24 % on `LOD1`, all of it the openings' reveals. The roof,
  posts and plates, railings and step carry the identity at every distance
  and stay. Recommended for the yard class, cheap, and reviewed at its
  switch.
- Far under `LOD0`'s 800: the playhouse is small and the geometry is not
  padded.

## LOD review

The consumer switches by screen size: about 1.8x, 4x and 8x the largest
dimension (3.0 m), so 5.4, 12 and 24 m at 75° vertical FOV.
`scripts/review_asset.py` renders at 50°, so the pairs were rendered at the
same screen size there: 8.9, 19.8 and 39.5 m (x 1.646), 1920x1080, front,
oblique, grazing and rear views, noon and reverse sun, variant `red`
(`review/review_2026_12_09_leikkimokki/lod/`, and after the front beam was
removed `review/review_2026_12_09_leikkimokki/fix_beam/after/`).

- **`LOD0`/`LOD1` at 5.4 m:** the painted gap and blocks read as the
  modelled ones; silhouette, roof, veranda and openings unchanged.
- **`LOD1`/`LOD2` at 12 m:** the flat door and windows read as the recessed
  ones: the casings, the dark glass and the door's light carry them.
- **`LOD2` at 24 m:** silhouette, white posts and trim, the windows and the
  door hold; nothing pops.

No distance overrides and no geometry exceptions. Cull distance is the
consumer's.

## Interior geometry

The validator's sampled hidden-surface test: `LOD0` 3 of 308 triangles
(1.0 %), `LOD1` 2 of 196, `LOD2` 2 of 148. One is a front railing panel's
inner face, in the narrow corner between the railing, the side railing
and the deck, where few of the 40 rays escape; the others are slivers of
the soffit in the wedge over each side plate's inner edge, where it meets
the cabin's front wall (no vertical area). All are exterior surface and
kept. No buried partitions: the house is one stitched solid
and the boolean removes every contact face.

## Known simplifications

- **No interior:** the door is closed and the glass opaque.
- **No ridge cap or felt battens modelled:** the felt's rolls, laps, ridge
  strip and nail heads are painted, with relief in the normal map.
- **Painted, not modelled:** battens, corner boards, casings, sills, the
  door's boards, hinges and knob, the window's sash bars, the gable vents,
  the soffit's boards, purlins and rafters, and the deck boards.
- **No gutters or downpipes:** a playhouse has none. No chimney, so no
  roof safety equipment.
- **Step:** a plain timber block, not a stringer stair.
- **Lower tiers:** from `LOD1` the floor frame stands on the ground and
  the blocks and gap under it are painted; on `LOD2` the openings are
  flat.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, box-filtered in linear light,
  `atlas.pad()` last. Generator: `leikkimokki_atlas.py`.
- **Regions:** front, back and side walls (both side walls share one
  region; V is height from the ground, the gap and blocks painted under
  `Z_BASE`), deck, roof felt, soffit, barge boards, fascia, post columns,
  the plates' underside and top rows, the side frames' faces, step, block, and a railing band
  that wraps in U, each railing face at its own run of U (`BAND_U`) so
  the posts' white feet and the blocks fall in place. Flat 10 x 10
  patches for undersides, reveals, the door sill, railing caps, the gap
  and concrete. `check_layout()` keeps regions 3 px apart and the
  openings clear of the corner boards and the roof.
- **Relief heights** (`atlas.normal_map()`, OpenGL): battens 16 mm,
  casings and corner boards 20 mm, the window's sill board 32 mm, sash
  bars and frames 12 mm, door board grooves 3 mm down, hinges 4 mm, the
  knob 20 mm, deck board joints 10 mm down, felt laps 2.5 mm, nail heads
  4 mm, soffit rafters and purlins 20 mm, posts and plates' edges
  6 mm; glass flat.
- **Weathering** (`scripts/weathering.py`, moderate): grime and fade
  overall, chalking on the railing caps, soil splash from the floor
  frame's underside up the walls and railings, a sheltered band under the
  eaves, runs under the window sills, wear round the door's knob, dirt on
  the posts, the felt's roof band, soil and a green film at the blocks'
  feet, cavity dust after `pad()`. Glass stays clean.
- **Mips:** whole-atlas mips 2 and 3 (`review_atlas_mips.py`), `LOD1` and
  `LOD2` at 19.8 and 39.5 m (50° FOV), oblique and grazing, noon: no roof
  or trim leak, white trim and dark windows hold; the corner boards
  soften at mip 3 without losing their contrast. Consumer filtering is
  pending.
- **Unique textures:** 4 PNGs at 512: two albedos, the ORM and the normal
  map, shared by both variants. No emission.

## Glazing treatment

Painted with `glazing.rooms()` on the finished albedo, from the glass
coverage mask (≥ 0.5), for the four panes of each window and the door's
light. Measured on the exported albedo over the glass texels: mean sRGB
(49, 52, 54), range 39–71 per channel (the brightest the rooms' lit wall
patch), both variants alike; the white casing around it about
(218, 216, 206). Roughness 0.08 (`glazing.ROUGHNESS`) with the atlas's
±0.03 noise: mean 0.116 over the glass texels, metallic 0. Inside the
Style Direction band and darker than its casing. The validator's glazing
measure runs only with an emission map, so these values are measured
here.

## Variant list

Two, in the rintamamiestalo houses' own paints (`scripts/rintamamiestalo.py`),
so one variant name dresses a house and its playhouse alike:

- `red` (default): punamulta red (124, 54, 44), white trim
  (222, 219, 208), a dark green door (72, 80, 68).
- `yellow`: yellow ochre (196, 164, 100), white trim (224, 220, 208), a
  brown door (98, 72, 52).

Fixed in both: black felt (48, 48, 50), soffit wood (138, 122, 100), deck
(116, 104, 90), concrete blocks (148, 146, 140), the gap under the floor
(54, 52, 50), dark metal (40, 40, 41), glass `glazing.BASE`. Only the
albedo differs; the ORM and normal map are shared. `variants.png` is a
day-only row of both.

## Night lighting

None, by the brief: a playhouse has no electricity, so the glazing is not
night-lit and no `_emission.png` ships (`night_lit=False`). This is the
brief-driven exception to the glazed-is-night-lit default.

## Export

One material, `leikkimokki`, on every tier:

- albedo → `baseColorTexture`;
- ORM → `metallicRoughnessTexture` and `occlusionTexture`;
- normal → `normalTexture` at scale 1.

External PNGs with a `uri` and no `bufferView`, checked by the validator
on every tier. The tiers reference the default albedo; `yellow` swaps that
file. glTF export by `asset_build.export_all()`: GLB, +Y up, keep original
textures, no cameras or lights; image `bufferView`s stripped afterwards.
The facts sidecar `export/leikkimokki.model.json` (version 4) states no
storeys, dwellings or doors and the ground-contact footprint.

Rebuild from the repository root:

```bash
python3 props/yard/leikkimokki/leikkimokki_atlas.py export
blender --background --python props/yard/leikkimokki/build.py
```

The second step builds the three tiers, exports them, renders
`preview.png` and `variants.png`, saves `source.blend` and writes the
sidecar. `-- facts` rewrites the sidecar alone, from a committed tree;
`-- variants` renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` FAIL-free, the
  sidecar rewritten from a clean tree.
- **Six views and figures:** front, rear, both sides, top, the raised
  aerial from the front and the rear, eye-level front and side and a
  veranda view, with the 1.8 m figure and two 1.1 m child figures, one on
  the deck at the door (`review/review_2026_12_09_leikkimokki/`). Two
  passes: the first had a 0.22 m front beam and the windows' casings
  under the fascia; the beam was slimmed and the windows lowered.
- **Open front** (owner's feedback: the beam across the veranda's front
  sat right in front of the door): the beam was removed and the eave
  carried on side plates. Before and after with `review_asset.py`
  (`--tiers 0 1 2`, 8.9, 19.8 and 39.5 m, four views, two lights, and
  `--six-views`) compared by `review_compare.py` in
  `review/review_2026_12_09_leikkimokki/fix_beam/compare/` and
  `compare_six/`: only the veranda's front changed; every tier and switch
  re-checked.
- **LOD pairs and mips:** at the screen-size switches (LOD review,
  Texture set).
- **Glazing:** measured (Glazing treatment).
- **Preview sheets:** the catalog `preview.png` and the day-only
  `variants.png`, both variants checked by day.

Pending in the consumer: switch and cull distances, its own mip
generation and anisotropic filtering, and how the lawn meets the `LOD1`
and `LOD2` walls standing on the ground.

## Tooling versions

Blender 5.3.0 (headless, `--background`); no MCP session was used for
this asset.
