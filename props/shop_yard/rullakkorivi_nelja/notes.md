# rullakkorivi_nelja

## Style brief

Four loaded roll cages waiting by a shop's loading door: one of plastic
crates, two of flattened cardboard on edge, one of crates with cartons on top.
Galvanised tube and wire on castors, worn but whole. Generic crates in muted
grey, green and red-brown; no name on box or crate.

## Category and secondary use

`props/shop_yard/`, a shop yard piece (CLAUDE.md, Props, Shop yard pieces). It
also suits a works' or a restaurant's yard.

## Footprint

- **Plan bounds** (`LOD0`): 2.95 x 0.80 m, height 1.68 m; every tier has the
  same.
- **Ground contact** (the sidecar's footprint): the rectangle round the
  castors, 2.87 x 0.64 m.
- **Against the 1.8 m figure:** the cages' top rails are at the figure's brow,
  the loads at its chest and chin.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds.
- **Front:** the cages' open sides, toward Blender's `−Y`.
- **Parameters** (`scripts/lastauspiha.py`): a cage 0.70 x 0.80 m, 0.05 m
  apart (`CAGE_*`), tube 28 mm, crates 0.24 m high; the order of the loads is
  `LOADS`.
- **Method:** disjoint closed solids in one mesh. Hoops, rails, deck, castors
  and every load are real; the wire is painted over the load on three sides,
  since a loaded cage has nothing to see through.
- **No cutout.**

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 712 | 800 | square tube hoops, rails, deck, six-sided castors, each load in up to three pieces |
| `LOD1` | 196 | 200 | frames and castors as four-sided slivers, one load a cage, the mixed cage its carton |
| `LOD2` | 124 | — | four uprights a cage and the loads, no rails or castors |

The hoops, rails and castors take over two thirds of `LOD0`. `LOD2` saves 72
triangles over `LOD1`.

## LOD review

The consumer switches by screen size, at about 1.8 and 4 times the largest
dimension: 5.3 m to `LOD1` and 11.8 m to `LOD2`. Adjacent tiers were compared
at those distances at a 75° vertical FOV, 1920x1080, eye height 1.6 m,
oblique, from the open side.

- **`LOD0`/`LOD1`:** the steps between the cardboard bundles go and the second
  carton with them.
- **`LOD1`/`LOD2`:** the top rails and castors go; the uprights still stand
  over the loads.
- **`LOD2` at 23.6 m:** four separate loads in their colours.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

84 of 712 triangles on `LOD0` are hidden in the validator's sampled test (12
%), 4 on each other tier: the loads' feet on the deck, bundle sides against
each other, bar ends in the hoops. They are closure faces of separate closed
solids.

## Known simplifications

- **Painted, not modelled:** the wire, the crates' ribs and hand holes, the
  cardboard's edges and straps.
- **Left out:** castor forks and brakes, straps across the open side, the
  hinge of a folding shelf.

## Texture set

- **Size and density:** one 512 atlas, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last, shared by the roll cages, the pallet stack and the baler
  and written into each piece's `export/`. Generator:
  `scripts/lastauspiha.py`, on `yard_timber.Sheet`; 498 of 512 rows used,
  regions 4 px apart.
- **Density deviation:** loads and wire at 138 texels/m, tops 96, cartons 128,
  castors 256, over the usual 64: these pieces stand at arm's length from a
  walking figure and one sheet holds them all.
- **Relief** (`atlas.normal_map()`, OpenGL): crate ribs 8 mm and rims 12 mm,
  wire 4 mm, cardboard edges 3 mm.
- **Weathering** (`scripts/weathering.py`, moderate): dust on everything, a
  trace of rust on the zinc.
- **Mips:** the whole atlas was forced to mips 2 to 4: mip 2 on `LOD1` at 11.8
  m keeps the crates and the straps, mips 3 and 4 on `LOD2` at 23.6 m keep
  each load's colour. Flat patches map to one point and never leave mip 0.
- **Unique textures:** 3 PNGs at 512, identical in the family's three pieces.
  No emission.

## Variant list

One, `galvanised`: zinc cages (158, 161, 162) with crates and cardboard. The
loads give the row its variety; a further colour would only repaint crates.

## Export

One material, `rullakkorivi_nelja`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal to `normalTexture` at scale 1, traced in each GLB. The PNGs are
external, each image a `uri` without a `bufferView`. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or
lights. The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 scripts/lastauspiha.py export props/shop_yard/rullakkorivi_nelja
blender --background --python props/shop_yard/rullakkorivi_nelja/build.py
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
- **Critique rounds:** the cardboard read as sawn boards, so its sheets are
  thinner, paler and uneven, and the mixed cage carries closed cartons; the
  crates were too glossy; the castors hung clear of the deck; `LOD2` had lost
  the carton.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, and how the piece meets its paving.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
