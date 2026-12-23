# ostoskarrykatos_kaksi_rivia

## Style brief

The trolley shelter of a shop's car park: a slim steel frame on five pairs of
posts, a ribbed sheet roof falling to one side, a sheet end wall, rails along
the open sides and two rows of trolleys under it. A Finnish sign says what it
is. Generic: no chain's colours or name.

## Category and secondary use

`props/shop_yard/`, a shop yard piece (CLAUDE.md, Props, Shop yard pieces). No
secondary use.

## Footprint

- **Plan bounds** (`LOD0`): 1.75 x 4.95 m, the roof's outline, height 2.35 m;
  every tier has the same.
- **Ground contact** (the sidecar's footprint): the rectangle round the posts,
  1.69 x 4.87 m.
- **Against the 1.8 m figure:** the sign's lower edge is at 1.83 m, clear of
  the figure's head; the upper rail at 0.86 m.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds.
- **Front:** the open short end with the sign, toward Blender's `−Y`; the
  closed end wall is at `+Y`.
- **Parameters** (`scripts/ostoskarryt.py`): frames 1.20 m apart (`FRAMES`), a
  roof falling 0.13 m across, rails at 0.06, 0.47 and 0.86 m; a row of twelve
  trolleys and one of ten (`ROWS`), so the rows end unevenly.
- **Method:** disjoint closed solids in one mesh. The trolleys are the
  family's simpler ones: each row one hull with real handles, legs and castor
  wedges.
- **Open sides:** clear panels are left out, not imitated; no cutout.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 776 | 800 | frames, three rails a side, two rows with every handle and leg |
| `LOD1` | 200 | 200 | posts and rails as three-sided bars, two rails a side, each row a basket block, a narrower leg block and a handle deck |
| `LOD2` | 128 | — | posts as four-sided slivers, one rail a side, the rows without their decks |

The two rows take most of `LOD0`. `LOD2` saves 72 triangles over `LOD1`, keeps
every post but the rear pair, the roof, end wall and sign.

## LOD review

The consumer switches by screen size, at about 1.8 and 4 times the largest
dimension: 8.9 m to `LOD1` and 19.8 m to `LOD2`. Adjacent tiers were compared
at those distances at a 75° vertical FOV, 1920x1080, eye height 1.6 m, oblique
from the side and from the open end.

- **`LOD0`/`LOD1`:** the legs become a painted block under the baskets and the
  handles a striped deck, the largest change of the piece; the frame and sign
  hold.
- **`LOD1`/`LOD2`:** the lower rail and the handles' colour go.
- **`LOD2` at 40 m:** frame, sign and two grey rows still read.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

81 of 776 triangles on `LOD0`, 27 of 200 on `LOD1` and 10 of 128 on `LOD2` are
hidden in the validator's sampled test: basket faces inside the next one, bar
ends in the posts, the blocks' tops and bottoms where they stack. They are
closure faces of separate closed solids.

## Known simplifications

- **Painted, not modelled:** the wire, the sheet's ribs, the sign's lettering.
- **Left out:** clear side panels, a gutter, base plates, a lamp.

## Texture set

- **Size and density:** one 512 atlas, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last, shared by the trolley family and written into each
  piece's `export/`. Generator: `scripts/ostoskarryt.py`, on
  `yard_timber.Sheet`; 492 of 512 rows used, regions 4 px apart.
- **Density deviation:** the wire lattice needs far more than 64 texels/m:
  basket sides, noses, handles and legs 256, the flap 224, wheels 384, the far
  tiers' whole rows 160, the basket floor and the sign 128. The shelter's far
  rows are at 64 and its roof at 52.
- **Relief** (`atlas.normal_map()`, OpenGL): the wires over the gaps, the
  seat's slots, the roof's ribs.
- **Weathering** (`scripts/weathering.py`, moderate): dirt and a trace of
  rust; the gaps stay clean.
- **Mips:** the whole atlas was forced to mips 2 to 4: mip 2 on `LOD1` at 19.8
  m keeps the rows apart from the frame, mips 3 and 4 on `LOD2` at 40 m keep
  rows, wall and sign as even fields. Flat patches map to one point and never
  leave mip 0.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the normal
  map both variants share; ORM and normal are identical in both pieces of the
  family. No emission.

## Variant list

Two, the frame's finish with matching handles:

- `anthracite` (default): painted steel (66, 69, 72), green handles.
- `aluminium`: a light metal grey (160, 163, 164), grey handles.

`variants.png` is a day-only row of both: the piece has no light.

## Export

One material, `ostoskarrykatos_kaksi_rivia`, on every tier: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal to `normalTexture` at scale 1, traced in each GLB. The PNGs are
external, each image a `uri` without a `bufferView`. The tiers reference
`anthracite`; `aluminium` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or
lights. The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 scripts/ostoskarryt.py export props/shop_yard/ostoskarrykatos_kaksi_rivia
blender --background --python props/shop_yard/ostoskarrykatos_kaksi_rivia/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_shop_yard` without a FAIL.
- **Solids:** the signed volume of every loose solid in every exported tier is
  positive, so none faces inward.
- **Six views** beside the 1.8 m figure, and a raised corner.
- **LOD pairs and mips** as under LOD review and Texture set; the previews
  looked at.
- **Critique rounds:** `LOD1`'s rows read as blocks down to the ground, so the
  leg block is narrower and darker; its handles had lost their colour; `LOD2`
  had dropped the sign and a frame, which popped.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, and how the piece meets its paving.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
