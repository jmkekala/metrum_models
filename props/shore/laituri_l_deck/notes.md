# laituri_l_deck

## Style brief

The deck dock of a 2010s–20s lakeside villa: a walkway wide enough for two
that opens into a large deck turned to one side, narrow boards with a shadow
gap over a deep clean frame, slim coated steel piles, a plain box bench and a
bathing ladder in the sheltered corner. Oiled light softwood or grey-stained
boards, well kept.

## Category and secondary use

`props/shore/`, a shore piece (CLAUDE.md, Props, Shore pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 4.40 x 8.80 m (glTF x -1.000..3.400, z
  -8.800..0.000), y -1.850..1.050. Off centre: the pivot is on the walkway's
  axis. The ladder stands inside the L's corner and adds nothing. Every tier
  has the same plan bounds.
- **Deck outline** (the sidecar's footprint): an L, the walkway 2.00 x 5.60 m
  and the head 4.40 x 3.20 m, reaching out to `+X`.
- **Against the 1.8 m figure:** seat 0.45 m and grab post 0.90 m over the
  deck, knee and hip; two people pass on the walkway.

## Construction

- **Pivot:** on the shore line at the middle of the root, on the ground at
  the shore edge. In Blender the dock runs toward `+Y`; nothing lies behind
  `y = 0`.
- **Front:** none authored; the class's frame alone gives its direction. The
  head turns to `+X`.
- **Deck height:** top 0.150 m over the ground at the shore edge, level, no
  step. The consumer sets the height over its own water.
- **Piles:** five, 0.15 m round, at (x, metres out) (-0.90, 5.72), (0.90,
  5.72), (3.29, 5.72), (-0.90, 8.68) and (3.29, 8.68); feet at y -1.850. The
  one at the head's inner corner rises 0.90 m over the deck as the ladder's
  grab post. The walkway spans from the bank to the first pair.
- **Ladder:** on the head's landward edge at x 2.62, 0.44 m wide, 40 mm rails
  65 mm off the edge, curled over 0.16 m high onto the deck, down to y
  -1.250 (1.0 m under a water 0.40 m below the deck); five flat steps.
- **Bench:** 1.80 x 0.40 m, a closed box 30 mm inside a seat of three 128 x
  45 mm boards, along the head's outer side.
- **Parameters** (`laituri_l_deck_atlas.py`): boards 94 x 28 mm on a 100 mm
  pitch, 6 mm gaps, 50 mm over the frame; frame timbers 195 x 45 mm; an open
  joint of 10 mm between walkway and head.
- **Method:** closed solids that run a few millimetres into each other
  (`scripts/laituri.py` on `scripts/yard_timber.py`'s `Kit`), no booleans.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 568 | 600 | boards as two slabs, twelve frame timbers, piles eight-sided, the bench's boards and box, the ladder with five steps |
| `LOD1` | 232 | 250 | deck and frame one L each, piles five-sided, the seat one slab, three-sided rails, four steps |
| `LOD2` | 112 | 120 | piles three-sided, the ladder's rails bare bars |
| `LOD3` | 48 | 48 | deck and frame one solid; each pile four triangles; the bench its seat over sides that lean in to a keel; no ladder |

On `LOD3` a pile is a three-sided bar that runs out to a point at its foot;
its top and foot stay. The bench is a box, not a slab on legs, because the
last tier can hold a box's outline in eight triangles and not a slab's.

## LOD review

The consumer switches by screen size, at about 1.8, 4 and 8 times the
largest dimension: 15.8, 35 and 70 m. Reviewed there at 75° vertical FOV,
1920x1080, faces culled from behind, with a water plane 0.40 m under the
deck: from over the water at 1.35 m height oblique, from the side and end-on,
raised 30°, from the shore at 1.6 m and raised over the shore, under two sun
directions.

- **`LOD0`/`LOD1`, 16 m:** the open joint and the seat's gaps are painted; the
  ladder's lowest step, under water, goes.
- **`LOD1`/`LOD2`, 35 m:** the ladder's steps and the curl of its rails go,
  light specks about a pixel wide.
- **`LOD2`/`LOD3`, 70 m:** the ladder goes: under half a pixel per rail, and
  only 0.16 m of it stands over the deck. The grab post, every pile and the
  bench stay; the bench's ends narrow to the foot.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

113 of `LOD0`'s 568 triangles are hidden in the validator's sampled test: the
frame timbers' tops against the boards, the piles' heads inside the frame, the
box's top and foot under the seat and on the deck. They are closure faces of
separate closed solids, kept.

## Known simplifications

- **Painted, not modelled:** the gaps between the boards and their ends along
  the sides, screws, knots, the bench's side boards.
- **Not modelled:** the brackets between piles and frame, foot plates on the
  bed.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last, regions 5 px apart.
  Generator: `laituri_l_deck_atlas.py` on `scripts/laituri.py`.
- **Regions:** the deck from above, a strip that wraps in U on 80 boards in 8
  m, so the last 0.8 m repeats the first; the board ends and the far tier's
  side on the same pitch, so gaps run on down the edge; the frame timber; two
  piles opened out, foot to top; the bench's seat and side; the ladder's
  steel; flat patches for sawn ends.
- **Relief** (`atlas.normal_map()`, OpenGL): 6 mm gaps between boards,
  crowned boards, 6 mm between the bench's side boards; steel is flat.
- **Weathering** (`scripts/weathering.py`, moderate): boards bleached and
  their oil worn off along the walkway and over the middle of the head, a
  little dirt and green toward the edges. A pile darkens from y -0.08 to -0.32
  and carries a thin green film about y -0.24, 0.23 to 0.47 m under the deck,
  soft enough for the consumer's own water level.
- **Mips:** the whole atlas at mips 2 and 3 on `LOD1` at 35 m and `LOD3` at
  70 m: no leaks, the board lines blend evenly.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Variant list

Two, in the timber of a modern log villa and its sauna; piles and ladder are
the same on both:

- `light_brown` (default): oiled softwood gone a little pale, deck (146, 121,
  93), worn (160, 144, 122), frame (126, 101, 75), bench (150, 122, 92).
- `grey`: grey-stained boards, deck (124, 123, 119), frame (100, 99, 95).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `laituri_l_deck`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and
`occlusionTexture`, normal to `normalTexture` at scale 1. The PNGs are
external, each image a `uri` without a `bufferView`; the validator checks
this on every tier. The tiers reference `light_brown`; `grey` swaps that one
file. Exported by `asset_build.export_all()`: GLB, +Y up, keep original
textures, no cameras or lights. The facts sidecar (version 4) states no
storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/shore/laituri_l_deck/laituri_l_deck_atlas.py export
blender --background --python props/shore/laituri_l_deck/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone. In `preview.png` and `variants.png` the studio floor
lies at the piles' feet, since a floor at the pivot would hide them.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shore` without a FAIL or
  WARN, the sidecar written from a clean tree.
- **Six views** and both raised corners; the dock at a shore with a water
  plane 0.40 m under the deck and the 1.8 m figure on it, both variants.
- **LOD pairs and mips** as under LOD review and Texture set.
- **Critique round:** a bench on two panels turned into a dark block at
  `LOD3`, so it became a box that every tier can hold; the frames left a hole
  at the joint and now meet over the first piles.

Pending in the consumer: the dock's height over its water, the lake bed's cut
through the piles, how the bank meets the root, switch and cull distances,
its own mip generation and filtering.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
