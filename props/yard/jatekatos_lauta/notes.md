# jatekatos_lauta

## Style brief

A housing company's waste shelter: walls of upright boards with gaps between them, a strip left open above, a thin single-pitch sheet roof on timber posts, and a wide doorway without a gate, through which the containers stand in a row. Lightly weathered and cared for. Generic: no maker's or waste company's design, name or mark. It makes a set with `pyorakatos_lauta`.

## Category and secondary use

`props/yard/`, a yard piece for a housing company's yard. No secondary use.

## Footprint

- **Plan bounds** (every tier): 5.00 x 2.50 m, glTF x -2.500..2.500, z -1.250..1.250; height 2.300 m.
- **Ground contact** (the sidecar's footprint): the walls' outline, 4.719 x 2.219 m, x ±2.359, z ±1.109. The floor inside is the consumer's ground.
- **Heights:** the roof falls from 2.30 m at the front edge to 2.05 m at the back (1:10). Walls 1.65 m, so the open strip is 0.52 m high at the front wall and 0.29 m at the back.
- **Doorway:** 2.28 m wide, open to the roof, in the middle of the long front; a 1.22 m flank on either side.
- **Against the 1.8 m figure:** the walls reach the eyes, the roof's front edge is 0.50 m over the head.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, which is the walls' centre too.
- **Front:** authored. The doorway and the containers' lids face Blender `-Y`, glTF `+Z`.
- **Parameters** (`jatekatos_lauta_atlas.py`): walls 0.06 m thick, 38 boards long, 18 deep and 10 a flank, so each begins and ends on a whole board; posts 0.09 m; plates 0.05 x 0.12 m; roof 0.12 m thick; overhang 0.14 m all round, below the 0.3-0.6 m default, as on such small shelters.
- **Containers:** two of 660 l, the size, proportions and body colour of `props/street_furniture/jateastia_660l_pari`, and two of 240 l (0.57 x 0.73 x 1.07 m), 0.18 m apart in one row, none behind another.
- **Method:** the walls are one closed solid, a C in plan; roof, posts, plates and containers are closed solids of their own that run a few millimetres into their neighbours. No boolean. The open strip, the doorway and the space inside are real on every tier.
- **Shared code:** `scripts/pihakatos.py` holds the boards, roof, colours and solids both shelters use, on `scripts/yard_timber.py`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 708 | 800 | walls 44, roof 16, eight posts 96, two plates 24, containers 528 with collars, arched lids, push bars and wheels |
| `LOD1` | 196 | 200 | posts three-sided, plates painted on the soffit, containers as tapered blocks 56 with the 660 l ones' front castors 16 |
| `LOD2` | 156 | - | the four posts between the corners four triangles each, flat lids, no castors |

## LOD review

Rendered from the exported files at the consumer's 75° vertical FOV and 1080p pixel scale, face-on, oblique and from the rear above, at 1.8, 4 and 8 times 5.00 m.

- **`LOD0`/`LOD1` at 9 m:** the plates' shadow line under the eaves softens, and the lids' arch and the push bars go in the shade. Walls, strip, posts and castors hold.
- **`LOD1`/`LOD2` at 20 m:** no visible change but the front castors, dark on dark. All eight posts stay: without the middle ones the strip visibly changed.
- **40 m:** the two cannot be told apart. `LOD2` saves 40 triangles.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The inside is modelled because the doorway and the strip show it: inner wall faces, soffit, containers. The validator's sampled test reports 98 of 708 triangles hidden on `LOD0`, 26 of 196 on `LOD1` and 14 of 156 on `LOD2`. The large area it names is the inner back wall, whose few triangles have their centres behind a post; the rest are closure faces where posts, plates, push bars and wheels meet their neighbours, kept because cutting them would cost more than it hides.

## Known simplifications

- **The gaps between the boards are painted dark on both faces,** so no light comes through them. Real boards would not fit `LOD1`. The open strip and the doorway light the inside instead.
- Painted, not modelled: the boards' rails, the dark line where the boards end over the ground, rafters, standing seams, the containers' ribs, grips and sorting plates, whose lines are no words.
- The 660 l containers' castors are plain solids that reach up into the tub as their forks; the lids do not open.
- No gutter, as on most such shelters, so no downpipe. The roof is no steeper than 1:8 and carries nothing.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face, supersampled at `atlas.SS` = 4, `atlas.pad()` last. The layout check refuses regions that overlap or stand under 4 px apart.
- **Regions:** two bands that wrap in U every 8 m, the boards' outer and inner faces, V the height from the ground; bands for the fascia and for posts and plates; the roof; half the soffit, mirrored about the middle; front and side of each container size, a lid each; ten flat patches.
- **Boards:** 94 mm on a 125 mm pitch, 6 px and a 2 px gap: a truer 20 mm gap does not hold at this density.
- **Relief** (`atlas.normal_map()`, OpenGL): gaps 20 mm deep, inner rails 45 mm, rafters 50 mm, standing seams 25 mm, container panels 10 mm, collars and lid ribs 12 mm.
- **Weathering** (`scripts/weathering.py`, moderate): soil and a little green at the boards' feet, slightly bleached paint, runs on the sheet, splash on the containers, dust on their lids.
- **Mips:** whole-atlas mip 2 at 9 m, 3 at 20 m and 4 at 40 m, far coarser than those distances call for. The gaps blur into an even, slightly darker board colour; no leaks or dark seams.
- **Unique textures:** 5 PNGs at 512: three albedos, and the ORM and the normal map all variants share.

## Variant list

Three, one more than a prop's usual two: the shelters serve terraces and blocks of timber and of brick, and the yard rules allow a housing company's shelters three.

- `red_ochre` (default): boards (122, 58, 46), posts and fascia (116, 55, 44); for timber terraces.
- `dark_grey`: boards (74, 76, 77), posts and fascia (68, 70, 71); for recent timber blocks.
- `brown`: boards (92, 70, 54), posts and fascia (86, 65, 50); for brick blocks.

The roof sheet is dark grey in all three, a shade apart. Only the albedo differs; names and colours are the same on both shelters, so one name dresses the pair. `variants.png` is a day-only row: the prop has no light.

The containers are the same in every variant: tubs (88, 91, 93), lids dull green, blue, brown and grey.

## Export

One material, `jatekatos_lauta`, on every tier: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture` at scale 1. The PNGs are external, each image a `uri` without a `bufferView`. The tiers reference `red_ochre`; another variant swaps that one file. Exported by `asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or lights. The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 props/yard/jatekatos_lauta/jatekatos_lauta_atlas.py export
blender --background --python props/yard/jatekatos_lauta/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants` renders the sheet alone. After a change to `scripts/pihakatos.py` rebuild both shelters.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py props/yard/jatekatos_lauta prop_yard` without a FAIL.
- Six views, both raised corners and eye level with the 1.8 m figure; every closed solid of every tier faces outward.
- From 3 m at eye height through the doorway and past the end, and from the doorway itself, in `red_ochre` and `dark_grey`.
- LOD pairs, distance and mips as above; `preview.png` and `variants.png`; beside a terrace, a timber block and a brick block of the catalog, a variant each.
- **Critique round:** the 660 l tubs floated over their wheels, now carried by forks; far containers stood on a dark skirt that read as a plinth, now clear of the ground on castors; posts that vanished at the second switch now stay.

Pending in the consumer: switch and cull distances, its own mip generation and filtering, shadows inside the shelter, and how the paving runs in.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
