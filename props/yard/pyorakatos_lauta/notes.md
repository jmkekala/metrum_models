# pyorakatos_lauta

## Style brief

A housing company's bicycle shelter: a thin single-pitch sheet roof on six slim galvanised posts, a low wall of upright boards along the back with daylight over and under it, two rails across each short end, and a rack of six plain hoops. The long front is open. Lightly weathered and cared for. Generic: no maker's design. It makes a set with `jatekatos_lauta`.

## Category and secondary use

`props/yard/`, a yard piece for a housing company's yard. No secondary use.

## Footprint

- **Plan bounds** (every tier): 6.00 x 2.20 m, glTF x -3.000..3.000, z -1.100..1.100; height 2.300 m.
- **Ground contact** (the sidecar's footprint): the rectangle round the posts, 5.68 x 1.92 m, x ±2.840, z ±0.960. Only posts and hoops touch the ground; the floor is the consumer's.
- **Heights:** the roof falls from 2.30 m at the front edge to 2.10 m at the back (1:11). The board wall stands from 0.25 to 1.45 m, with 0.57 m of daylight between it and the roof.
- **Rack:** six hoops 0.75 m wide and 0.80 m high, 0.90 m apart, two bicycles each: twelve places.
- **Against the 1.8 m figure:** a hoop reaches the hip, the board wall the chest, the roof's front edge is 0.50 m over the head.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, which is the posts' centre too.
- **Front:** authored. The open long side faces Blender `-Y`, glTF `+Z`.
- **Parameters** (`pyorakatos_lauta_atlas.py`): posts 0.08 m square at x -2.80, 0 and 2.80; beams 0.05 x 0.10 m; board wall 46 boards long and 0.04 m thick, on the posts' inner side; end rails at 0.40 and 0.80 m; hoops of 48 mm tube. Roof overhang 0.14 m at the front and back, 0.16 m at the ends, below the 0.3-0.6 m default, as on such shelters.
- **Method:** disjoint closed solids in one mesh, each running a few millimetres into its neighbour; no boolean.
- **Shared code:** `scripts/pihakatos.py` holds the boards, roof, colours and solids both shelters use, on `scripts/yard_timber.py`.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 720 | 800 | roof 12, board wall 12, six posts 72, two beams 24, four end rails 48, six round hoops 552 |
| `LOD1` | 200 | 200 | posts and rails three-sided, 80; hoops three-sided with square corners, 96; beams painted on the soffit |
| `LOD2` | 160 | - | every rail, and each hoop's three bars, a crossed sliver of four triangles |

## LOD review

Rendered from the exported files at the consumer's 75° vertical FOV and 1080p pixel scale, face-on, oblique and from the rear above, at 1.8, 4 and 8 times 6.00 m.

- **`LOD0`/`LOD1` at 10.8 m:** the hoops' bends turn square, and face-on the beam's shaded line under the front eave gives way to the soffit. These are the visible changes; the beams do not fit under the ceiling beside the hoops and rails, whose loss would show more.
- **`LOD1`/`LOD2` at 24 m:** the hoops, about 1.4 px thick there, read slightly fainter. All six and both rails stay: three hoops and one rail were tried and the gaps showed.
- **48 m:** no difference beyond the hoops' faintness. `LOD2` saves 40 triangles.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test reports 38 of 720 triangles hidden on `LOD0`, 14 of 200 on `LOD1` and 6 of 160 on `LOD2`: the posts' heads inside the roof, and the ends of beams and rails. They are closure faces of separate closed solids.

## Known simplifications

- **The gaps between the boards are painted dark on both faces,** so no light comes through them; the daylight over and under the wall is real.
- The rack is empty: no bicycles.
- Painted, not modelled: the boards' rails and screws, rafters, standing seams. Base plates and bolts are left out.
- No gutter, as on most such shelters, so no downpipe. The roof is no steeper than 1:8 and carries nothing.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m on every face, supersampled at `atlas.SS` = 4, `atlas.pad()` last. The layout check refuses regions that overlap or stand under 4 px apart.
- **Regions:** bands that wrap in U every 8 m: the boards' front and back faces, V the height from the wall's foot, the fascia, the galvanised steel, and the soffit with a rafter every metre; the roof; three flat patches.
- **Boards:** 94 mm on a 125 mm pitch, 6 px and a 2 px gap, as on the waste shelter.
- **Relief** (`atlas.normal_map()`, OpenGL): gaps 20 mm deep, rails on the wall's back 45 mm, rafters 50 mm, standing seams 25 mm.
- **Weathering** (`scripts/weathering.py`, moderate): slightly bleached paint, runs on the sheet, a dull bloom on the zinc. The wall hangs clear of the ground and takes no splash.
- **Mips:** whole-atlas mip 2 at 10.8 m, 3 at 24 m and 4 at 48 m, far coarser than those distances call for. The gaps blur into an even board colour; at mip 4 the steel takes a slight warm tint from the band beside it.
- **Unique textures:** 5 PNGs at 512: three albedos, and the ORM and the normal map all variants share.

## Variant list

Three, one more than a prop's usual two: the shelters serve terraces and blocks of timber and of brick, and the yard rules allow a housing company's shelters three.

- `red_ochre` (default): boards (122, 58, 46), posts and fascia (116, 55, 44); for timber terraces.
- `dark_grey`: boards (74, 76, 77), posts and fascia (68, 70, 71); for recent timber blocks.
- `brown`: boards (92, 70, 54), posts and fascia (86, 65, 50); for brick blocks.

The roof sheet is dark grey in all three, a shade apart. Only the albedo differs; names and colours are the same on both shelters, so one name dresses the pair. `variants.png` is a day-only row: the prop has no light.

The steel is galvanised (138, 141, 139) in every variant, nonmetallic with roughness 0.55, as the catalog's bicycle rack.

## Export

One material, `pyorakatos_lauta`, on every tier: albedo to `baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`, normal to `normalTexture` at scale 1. The PNGs are external, each image a `uri` without a `bufferView`. The tiers reference `red_ochre`; another variant swaps that one file. Exported by `asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or lights. The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root, textures first:

```bash
python3 props/yard/pyorakatos_lauta/pyorakatos_lauta_atlas.py export
blender --background --python props/yard/pyorakatos_lauta/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants` renders the sheet alone. After a change to `scripts/pihakatos.py` rebuild both shelters.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py props/yard/pyorakatos_lauta prop_yard` without a FAIL.
- Six views, both raised corners and eye level with the 1.8 m figure; every closed solid of every tier faces outward.
- From 3 m at eye height through the open front and past the end, in `red_ochre` and `brown`.
- LOD pairs, distance and mips as above; `preview.png` and `variants.png`; beside a terrace, a timber block and a brick block of the catalog, a variant each.
- **Critique round:** half the hoops and the lower rails vanished at the second switch and now stay on every tier; the beams `LOD1` cannot afford are painted on the soffit.

Pending in the consumer: switch and cull distances, its own mip generation and filtering, how thin bars alias in motion, and shadows under the roof.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used. System Python 3 with numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0 for the atlas.
