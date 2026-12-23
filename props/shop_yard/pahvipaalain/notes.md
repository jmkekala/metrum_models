# pahvipaalain

## Style brief

The upright cardboard baler behind a food shop: a ribbed steel chamber, a feed
opening with cardboard in it over a light grey door with a latch wheel, the
press head and its cylinder on top, a control box at hand height. The sign
says `PAHVI`. Muted green, no maker's colours or name.

## Category and secondary use

`props/shop_yard/`, a shop yard piece (CLAUDE.md, Props, Shop yard pieces). It
also suits a works or a warehouse.

## Footprint

- **Plan bounds** (`LOD0`): 1.55 x 1.10 m, height 2.45 m; every tier has the
  same.
- **Ground contact** (the sidecar's footprint): the rectangle round the two
  skids, 1.24 x 1.07 m.
- **Against the 1.8 m figure:** the feed opening's sill is at 1.07 m, waist
  height, the control box at the chest, the press head over the figure.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds.
- **Front:** the door and the feed opening, toward Blender's `−Y`.
- **Parameters** (`scripts/lastauspiha.py`): the chamber (`BX`, `BY0`, `BY1`,
  `B_TOP`), press head (`HEAD`), cylinder (`RAM`), door (`DOOR`) and feed
  opening (`MOUTH`, 0.16 m deep).
- **Method:** disjoint closed solids in one mesh; the feed opening is a real
  recess in the chamber, closed by a painted back. The guide rails at the
  sides set the width on every tier.
- **No door in the sidecar:** the baler's is not a building's door.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 232 | 800 | recessed opening, twelve-sided cylinder with its collar and hoses, latch, grip, skids |
| `LOD1` | 140 | 200 | recess, eight-sided cylinder, skids, control box |
| `LOD2` | 104 | — | the opening painted flat, one dark base for the skids, a six-sided cylinder |

A plain machine of boxes needs no more. `LOD2` saves 36 triangles over `LOD1`.

## LOD review

The consumer switches by screen size, at about 1.8 and 4 times the largest
dimension: 4.4 m to `LOD1` and 9.8 m to `LOD2`. Adjacent tiers were compared
at those distances at a 75° vertical FOV, 1920x1080, eye height 1.6 m,
oblique, the door side in view.

- **`LOD0`/`LOD1`:** the hoses, collar, latch and grip go.
- **`LOD1`/`LOD2`:** the opening turns from real to painted.
- **`LOD2` at 19.6 m:** green body, light door, dark opening and white sign
  read.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

42 of 232 triangles on `LOD0`, 25 of 140 on `LOD1` and 21 of 104 on `LOD2` are
hidden in the validator's sampled test: the door's back against the chamber,
the chamber's front behind the door, the head's foot on its top, rail and skid
faces against the body. They are closure faces of separate closed solids.

## Known simplifications

- **Painted, not modelled:** the chamber's channels, the door's ribs, hinges
  and latch wheel, the cardboard in the opening, the control box's buttons.
- **Left out:** the bale's straps, a cable and socket, a finished bale beside
  it.

## Texture set

- **Size and density:** one 512 atlas, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last, shared by the roll cages, the pallet stack and the baler
  and written into each piece's `export/`. Generator:
  `scripts/lastauspiha.py`, on `yard_timber.Sheet`; 498 of 512 rows used,
  regions 4 px apart.
- **Density deviation:** the machine at 88 texels/m, its control box 160, over
  the usual 64: these pieces stand at arm's length from a walking figure and
  one sheet holds them all.
- **Relief** (`atlas.normal_map()`, OpenGL): channels 30 mm, door ribs 20 mm,
  the latch wheel 25 mm, buttons 8 to 15 mm.
- **Weathering** (`scripts/weathering.py`, moderate): splash and a little rust
  at the foot, faint runs, chalked paint.
- **Mips:** the whole atlas was forced to mips 2 to 4: mip 2 on `LOD1` at 9.8
  m softens the sign's letters, mips 3 and 4 on `LOD2` at 19.6 m leave the
  sign, door and opening as clear fields. Flat patches map to one point and
  never leave mip 0.
- **Unique textures:** 3 PNGs at 512, identical in the family's three pieces.
  No emission.

## Variant list

One, `green_grey`: a muted green body (72, 92, 80) and light grey doors (150,
154, 152).

## Export

One material, `pahvipaalain`, on every tier: albedo to `baseColorTexture`, ORM
to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1, traced in each GLB. The PNGs are external, each
image a `uri` without a `bufferView`. Exported by `asset_build.export_all()`:
GLB, +Y up, keep original textures, no cameras or lights. The facts sidecar
(version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 scripts/lastauspiha.py export props/shop_yard/pahvipaalain
blender --background --python props/shop_yard/pahvipaalain/build.py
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
- **Critique rounds:** the sign showed mirrored on the back and a sliver of it
  on the flank; the ram was a square block and is a cylinder; the cardboard in
  the opening read as waves; `LOD2`'s foot showed another region of the atlas
  and its opening was a flat brown field.

Pending in the consumer: switch and cull distances, its own mip generation and
filtering, and how the piece meets its paving.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
