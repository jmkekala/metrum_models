# kuormalavapino

## Style brief

Ten empty timber pallets of the common 1200 x 800 mm size stacked at a loading
door, each a few millimetres off the one below. Pine greyed by a few seasons
outdoors, blocks a shade darker. No brand burnt into the blocks.

## Category and secondary use

`props/shop_yard/`, a shop yard piece (CLAUDE.md, Props, Shop yard pieces). It
suits any works, shop or farm yard.

## Footprint

- **Plan bounds** (`LOD0`): 1.216 x 0.817 m, 16 mm over a pallet's own size
  from the shifts, height 1.44 m; every tier has the same.
- **Ground contact** (the sidecar's footprint): the lowest pallet, 1.20 x 0.80
  m.
- **Against the 1.8 m figure:** the stack ends at the figure's armpit.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds.
- **Front:** none.
- **Parameters** (`scripts/lastauspiha.py`): 0.144 m a pallet, ten of them
  (`PALLETS`), shifts up to 10 mm either way (`pallet_offsets()`).
- **Method:** disjoint closed solids in one mesh. A pallet is a deck on three
  runners, so the short ends are really open and light falls through the
  stack; the long sides' slots are painted dark. Every other pair of pallets
  lies turned, so the grain does not repeat up the stack.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 480 | 800 | ten decks, thirty runners |
| `LOD1` | 120 | 200 | ten boxes, the ends painted too |
| `LOD2` | 60 | — | five boxes, two pallets each |

Forty boxes of twelve triangles. The open ends cost 360 triangles and are what
makes the stack read as pallets near by. `LOD2` halves `LOD1`.

## LOD review

The consumer switches by screen size, at about 1.8 and 4 times the largest
dimension: 2.6 m to `LOD1` and 5.8 m to `LOD2`. Adjacent tiers were compared
at those distances at a 75° vertical FOV, 1920x1080, eye height 1.6 m,
oblique, a long side and an end in view.

- **`LOD0`/`LOD1`:** the open ends turn from real to painted; the outline and
  the shifts stay.
- **`LOD1`/`LOD2`:** every second shift goes.
- **`LOD2` at 11.5 m:** the ten layers and their slots still read.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

114 of 480 triangles on `LOD0`, 36 of 120 on `LOD1` and 16 of 60 on `LOD2` are
hidden in the validator's sampled test: tops and bottoms where one pallet lies
on the next. All are horizontal closure faces of separate closed solids.

## Known simplifications

- **Painted, not modelled:** the long sides' slots, the gaps between the deck
  boards, nails.
- **Left out:** the cross boards' ends under the deck, stamps on the blocks.

## Texture set

- **Size and density:** one 512 atlas, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last, shared by the roll cages, the pallet stack and the baler
  and written into each piece's `export/`. Generator:
  `scripts/lastauspiha.py`, on `yard_timber.Sheet`; 498 of 512 rows used,
  regions 4 px apart.
- **Density deviation:** sides and ends at 128 texels/m, the deck 96, runner
  sides 64, over the usual 64: these pieces stand at arm's length from a
  walking figure and one sheet holds them all.
- **Relief** (`atlas.normal_map()`, OpenGL): gaps 8 mm and slots 4 mm deep;
  the grain is colour alone.
- **Weathering** (`scripts/weathering.py`, moderate): the pine is dusted and
  greyed.
- **Mips:** the whole atlas was forced to mips 2 to 4: mip 2 on `LOD1` at 5.8
  m keeps every slot; on `LOD2` at 11.5 m mip 3 keeps them softly and mip 4,
  coarser than that distance uses, blurs them. Flat patches map to one point
  and never leave mip 0.
- **Unique textures:** 3 PNGs at 512, identical in the family's three pieces.
  No emission.

## Variant list

One, `weathered_pine`: greyed pine (154, 143, 125). Pallets of this kind are
never painted.

## Export

One material, `kuormalavapino`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1, traced in each GLB. The PNGs are external, each
image a `uri` without a `bufferView`. Exported by `asset_build.export_all()`:
GLB, +Y up, keep original textures, no cameras or lights. The facts sidecar
(version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 scripts/lastauspiha.py export props/shop_yard/kuormalavapino
blender --background --python props/shop_yard/kuormalavapino/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shop_yard` without a FAIL.
- **Solids:** the signed volume of every loose solid in every exported tier is
  positive, so none faces inward.
- **Six views** beside the 1.8 m figure, and a raised corner.
- **LOD pairs and mips** as under LOD review and Texture set; the previews
  looked at.
- **Critique round:** the pine was too yellow and is greyed; the slots were
  flat black and now show the lit boards at their foot; the topmost pallet
  ended 1 mm lower on `LOD0`.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, and how the piece meets its paving.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
