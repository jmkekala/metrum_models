# varasto_lauta

## Style brief

A family's garden shed of the 1970s–1990s, the board-clad kind that stands
behind a Finnish detached house and takes its colours: a small gable roof in
concrete tiles, horizontal boarding, white corner and barge boards, and a
wide double door boarded in a chevron in the front gable. One small
four-pane window on one side, a louvred vent high in each gable, a plank
ramp for the lawnmower. The sill beam stands on stones over a dark gap.
Painted and kept up, lightly weathered. Generic: no kit maker's design.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

- **Plan bounds** (`LOD0`): 3.00 x 3.60 m (glTF x -1.500..1.500, z
  -1.800..1.800), height 2.810 m; under 4.0 m on every axis. Every tier has
  the same plan bounds.
- **Ground contact** (the sidecar's footprint): the body, 2.40 x 3.00 m. The
  ramp, 1.50 x 0.28 m, lies under the front overhang and is not part of it.
- **Heights:** walls 2.08 m at the eaves, tiles 2.77 m and the ridge tile
  2.81 m at the top.
- **Door:** two leaves in an opening 1.50 x 2.00 m, foot 0.08 m and head
  2.08 m over the ground, no transom.
- **Window:** 0.60 x 0.50 m in the +X wall, sill 1.15 m, head 1.65 m.
- **Against the 1.8 m figure:** the door's head is 0.28 m over the figure's,
  the eave's edge just over it.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, the roof's,
  which is the body's centre too.
- **Front:** authored. The door gable faces Blender `−Y` (glTF `+Z`).
- **Parameters** (`varasto_lauta_atlas.py`): body `HW` 1.20, `HD` 1.50; roof
  `RX` 1.50, `RY` 1.80 (0.30 m over every wall), `PITCH` 27°, 0.08 m thick;
  barge boards 0.15 x 0.028 m; door and window recesses 0.05 m.
- **Method:** the walls, the roof slab between the barge boards, the four
  barge boards mitred on the ridge, the ridge tile and the ramp are closed
  solids unioned into one (`yard_timber.Fuse`), so no face is buried. The
  ridge tile stops 5 mm inside the barge boards' faces.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 166 | 800 | door and window recessed, the ridge tile flat-topped |
| `LOD1` | 146 | 200 | the window flat |
| `LOD2` | 124 | — | the door flat, the ridge tile a plain ridge |

The walls, the roof with its soffit, the barge boards and the ramp stay on
every tier: they are the shed's outline and its white lines. Far under the
ceilings, as the massing is one small gable.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 6.5 m to `LOD1` and 14.4 m to `LOD2`.
`scripts/review_asset.py` at 75° vertical FOV, 1920x1080, faces culled from
behind, front, oblique and rear, noon and reverse sun: `LOD0`/`LOD1` at 6.5
m, `LOD1`/`LOD2` at 14.4 m; `LOD0`/`LOD2` at 40 and 100 m, oblique and rear.

- **`LOD0`/`LOD1`:** the flat window reads as the recessed one.
- **`LOD1`/`LOD2`:** the flat door loses only the thin shadow of its head.
- **100 m:** white boards, pale door and tiled roof hold; the two tiers
  cannot be told apart.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

No hidden triangles on any tier in the validator's sampled test. No interior
is modelled: the door is closed and the glass opaque.

## Known simplifications

- **Painted, not modelled:** corner boards, casings, hinges, handle, hasp,
  vents, tile courses, the stones and the gap under the sill, the soffit's
  boards.
- **No gutters,** as on most such sheds, so no downpipes. No chimney, so no
  roof safety equipment.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face,
  supersampled at `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `varasto_lauta_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`: strips
  that wrap in U (a board's length) with V round the section, unique rects
  shelf-packed above them, 8 px flat patches, 5 px apart.
- **Regions:** four walls (V is height from the ground), the roof slope and
  the soffit (both slopes share them), the ramp; strips for the barge board,
  the fascia and the ridge tile, the ridge tile's girth squeezed 12 % onto
  its strip.
- **Relief** (`atlas.normal_map()`, OpenGL): board grooves 8 mm, corner
  boards and casings 20–24 mm, sill 32 mm, door frame 16 mm, chevron grooves
  6 mm, tile rolls 28 mm and laps 20 mm; glass flat.
- **Weathering** (`scripts/weathering.py`, moderate): soil splash and the
  stones' green film at the foot, chalked paint, dust under the eaves, runs
  under the sill, hand and boot marks on the door, dirt and a little moss
  toward the eaves.
- **Mips:** the whole atlas at mip 2 on `LOD1` at 14.4 m: no roof or trim
  leak, white boards hold.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the
  normal map both variants share. No emission.

## Glazing treatment

The window's four panes are painted with `glazing.rooms()` on the finished
albedo. Measured over the glass texels: mean sRGB (53, 56, 58), range 42–70,
both variants alike; the casing round it about (212, 208, 198). Roughness
0.06, metallic 0. Not night-lit: a garden shed has no light in it, so there
is no emission map.

## Variant list

Two, in the paints of the 1970s–1990s houses it stands behind:

- `red` (default): red-ochre boards (126, 54, 44), white trim (212, 208,
  198), greyed white door (178, 173, 160), brown-red tiles (108, 72, 60).
- `brown`: dark brown boards (92, 64, 47), the same white trim, a lighter
  brown door (112, 80, 57), dark grey tiles (74, 68, 64).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `varasto_lauta`, on every tier: albedo to `baseColorTexture`,
ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to
`normalTexture` at scale 1. The PNGs are external, each image a `uri`
without a `bufferView`; the validator checks this on every tier. The tiers
reference `red`; `brown` swaps that one file. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras
or lights. The facts sidecar (version 4) states no storeys, dwellings or
doors.

Rebuild from the repository root:

```bash
python3 props/yard/varasto_lauta/varasto_lauta_atlas.py export
blender --background --python props/yard/varasto_lauta/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` without a FAIL or
  WARN, the sidecar written from a clean tree.
- **Six views,** both raised corners and eye level with the 1.8 m figure.
- **LOD pairs, distance and mips** as under LOD review and Texture set;
  `preview.png` and `variants.png` looked at.
- **Critique round:** the ridge tile ran past its strip and showed a pale
  line; the tiles were as red as the boards and are browner; the brown door
  was too orange; the ramp vanished at the first switch and now stays on
  every tier.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the lawn meets the prop's foot.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
