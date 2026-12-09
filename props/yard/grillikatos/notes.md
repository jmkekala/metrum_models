# grillikatos

## Style brief

A Finnish back-yard grill shelter (grillikatos) of the kind built behind a detached house since the 1970s: a timber frame under a single-pitch felt roof, closed at the back by a boarded wall and at the sides by half-walls, open toward the yard. A brick grill stands against the back wall, its hollow stack rising through the roof. A plank bench runs along one side half-wall; no table. Painted like the house it stands behind: red ochre (punamulta) boards with white trim under dark grey felt, or a brown stain under black felt. Muted and weathered, in use, not neglected. Generic: no particular builder's design.

## Category and secondary use

`props/yard/` (back-yard pieces of houses; this asset opened the category). No secondary use.

## Footprint

- Plan bounds (roof): 3.00 x 2.60 m (x -1.50..1.50, y -1.30..1.30), height 2.90 m at the stack's crown.
- Ground contact (the sidecar's footprint): the walls' and posts' outer faces, 2.69 x 2.09 m (x -1.345..1.345, y -0.945..1.145).
- Posts on a 2.60 x 2.00 m grid (centres x ±1.30, y -0.90 and 1.10).
- Roof overhang 0.20 m at the sides and back, 0.40 m at the open front.
- Front eave 2.45 m, back eave 1.95 m; headroom under the front beam about 2.10 m.
- Against the 1.8 m standing figure (review views): the figure clears the front beam by about 0.3 m. The bench seat sits at 0.45 m, the hearth slab at 0.85 m (worktop height) and the half-wall caps at 0.95 m.

## Construction

- Pivot: on the ground at the centre of `LOD0`'s plan bounds (Props, Yard pieces), shared by every tier.
- Authored front: yes. The open side faces Blender `-Y` (glTF `+Z`), with the high eave over it.

The build has these parts, all closed solids:

- **Posts:** four 90 x 90 mm posts.
- **Front beam:** 90 x 170 mm, running 0.085 m past the posts.
- **Rafters:** four 45 x 145 mm rafters at x ±0.433 and ±1.30, sloping 11° down toward the back.
- **Roof:** a 40 mm board deck under the felt, with a 200 mm fascia round all four edges.
- **Walls:** the boarded back wall at full height up to the roof boards, and two 0.92 m half-walls under 0.12 x 0.03 m caps.
- **Grill:** the hearth, the hearth slab and the stack.
- **Bench:** seat and legs.

`LOD0` is one exact union (`asset_build.union(..., snap=SNAP)`), then welded at 1e-5, dissolved with UV delimits and given recalculated normals. `LOD1` and `LOD2` are disjoint closed solids in one mesh. The walls are inset 10 mm from the posts so that no two solids share a vertex. The build checks the shared vertices, open edges and zero-area faces of every tier.

The authored parameters, all in `grillikatos_atlas.py` beside the atlas layout:

- `PITCH`, `Z_FRONT`, `ROOF_X` and `ROOF_Y0`/`ROOF_Y1`;
- the post, beam and rafter sections;
- `HALF_TOP`/`CAP_TOP`, the `HEARTH_*`, `FIRE_*`, `STACK_*` and `BENCH_*` constants.

Every tier derives from these.

### Brick grill

- **Hearth:** 1.00 x 0.60 m against the back wall, its top 10 courses (0.781 m) high, under a 0.03 m-overhung concrete slab to 0.85 m.
- **Fire opening (`LOD0`):** 0.56 m wide and 4 courses high, from course 5 to course 9, recessed 0.40 m into a sooted chamber. The grate bars, steel lintel and ash door are painted.
- **Stack:** 0.52 x 0.39 m in brick, through the roof to 2.90 m.
- **Flue:** open at the top round a 0.09 m wall (`asset_build.open_stack`). It sinks 0.75 m to a sooted floor at 2.15 m, clear of the roof deck (whose felt meets the stack's front face at 2.07 m). The stack stands 0.83 m above the felt at its front face; `check_layout()` asserts at least 0.8 m.
- **Flashing:** a painted band where the stack meets the felt.

The hollow chimney rule holds on every tier.

### Frame simplified from the brief

- The posts stand 2.00 m apart front to back, not 2.2 m. With a 2.60 m roof this keeps the brief's 0.40 m front overhang and 0.20 m back overhang.
- There is no beam over the back posts. The back wall carries the rafters, and the back posts run up to the roof boards. An earlier pass had a white back beam on `LOD0` only, and it popped at the `LOD1` switch.

### Roof safety

None. The stack is serviced from the ground: the roof's low eave is 1.95 m and its pitch about 1:5. Roof safety equipment is a building rule and is not applied here.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 642 | 800 | everything: the recessed fire opening, bench seat on three legs, fascia, rafters, beam, caps, hollow stack |
| `LOD1` | 184 | 200 | the roof as one slab with the fascia and soffit painted on it (no rafters), flat fire opening (painted), half-walls to the cap's height with the cap painted, no separate hearth slab, seat on two legs, front beam, hollow stack |
| `LOD2` | 160 | — | as `LOD1` with the bench as one box (its ends mapped onto the painted seat edge, shadow and leg strip) |

Most of `LOD0`'s triangles go to the union's splits round the stack, which passes through the roof deck, and to the fire chamber's recess.

`LOD2` saves only 13 % on `LOD1`. The hollow stack alone is 28 triangles, and the white posts, beam and half-wall caps carry the identity at every distance (Appearance Across LODs). It is still recommended for the yard class: it is cheap, keeps the plan bounds, and is reviewed at its switch.

## LOD review

The consumer switches by screen size: about 1.8x, 4x and 8x the largest dimension (3.0 m), so 5.4, 12 and 24 m. Review settings:

- Pairs rendered at those distances at 75° vertical FOV, 1920x1080, perspective.
- Views: face-on, oblique, eye level and rear; noon sun.
- Variant: `red`; `brown` checked at `LOD0` on `variants.png`.
- Renders in `review/review_2026_12_09_grillikatos/lod1/` and `lod2/`.

Findings at each switch:

- **`LOD0`/`LOD1` at 5.4 m:** the flat fire opening reads as the recessed one (dark chamber, painted grate). The single roof slab with its painted fascia matches the boarded edge. Nothing pops.
- **`LOD1`/`LOD2` at 12 m:** the bench box first showed a pale solid end toward the open front. Its end faces were remapped onto the bench's front strip, so it now reads as seat over shadow and leg.
- **`LOD0`/`LOD2` at 24 m:** silhouette, stack, white frame and the dark grill mouth all hold.

No distance overrides and no geometry exceptions. Cull distance is the consumer's.

## Interior geometry

The validator's sampled hidden-surface test:

- `LOD0`: 9 of 642 triangles (1.4 %): the flue's floor, 0.75 m down the stack, and small closure faces where the half-wall meets the back wall behind the bench.
- `LOD1`: 48 of 184 (26 %).
- `LOD2`: 45 of 160 (28 %).

On `LOD1` and `LOD2` these are the contact faces of the disjoint solids. Each is a closed shell that meets its neighbour face to face: the back wall's front behind the hearth and stack, the half-wall faces behind the bench, and the posts' inner faces against the walls. They are kept deliberately. Removing them would need the union, which put `LOD1` at 260 triangles, 60 over its ceiling. The test passes on every tier.

## Known simplifications

- **No floor or paving** (owner's decision, 2026-12-09): the consumer's ground or paving runs in under the shelter.
- **No smoke hood and no fire box** (owner's decision, 2026-12-09): the grill's mouth opens straight under the stack.
- **No firewood and no loose items.**
- **Painted, not modelled:** the grate, lintel, ash door, the battens on the felt, board-and-batten joints and the fascia's felt drip are painted, with relief in the normal map.
- **Lower tiers:** on `LOD1` and `LOD2` the fire opening, rafters, fascia and caps are painted. `LOD1`'s seat stands on two legs, and on `LOD2` the bench is one box.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m, supersampled at `atlas.SS` = 4.
- **Generator:** `grillikatos_atlas.py`, using `atlas.Canvas`, `brickwork.paint` and `weathering.Weather`.
- **Regions:** roof felt top, soffit (boards, rafter stripes, soot round the stack), post faces, board-and-batten wall, stack (four faces with the crown, soot and flashing band), hearth (four faces and top), bench top and front, fascia, beam, rafter, cap, slab, grate, plus 10 x 10 flat patches for the far tiers.
- **Layout checks:** `check_layout()` checks ownership and each region's size against its geometry.
- **Padding:** `atlas.pad()` runs last.
- **Relief heights (m):**

  | Relief | Height |
  | --- | ---: |
  | roof battens (rounded caps) | 0.030 |
  | wall battens | 0.018 |
  | ash door and frame | 0.008–0.015 |
  | stack crown | 0.008 |
  | flashing | 0.006 |
  | slab and cap arrises | 0.003–0.004 |
  | brick arris | 0.003 |
  | fire chamber and soot | -0.010 |

- **Roughness:**

  | Surface | Roughness |
  | --- | ---: |
  | felt | 0.88 |
  | paint | 0.60–0.80 |
  | brick | 0.86 |
  | mortar | 0.92 |
  | concrete | 0.90 |
  | soot | 0.96 |
  | iron | 0.72 |
  | flashing | 0.52 |

  Metallic is 0 throughout: the iron is rusted and sooted, and the flashing painted.
- **Weathering:** moderate, from `weathering.py`:
  - general grime and faded paint on boards, trim and bench;
  - roof dirt toward the low eave, with runs down the slope below the stack;
  - splash at the feet of the boarding, posts and hearth, and dust under the roof;
  - runs under the stack's crown and the fascia's drip, and salt bloom low on the stack above the roof;
  - wear on the seat.

  Soot over the fire mouth and round the flue is painted with the regions.
- **Mip review** (`scripts/review_atlas_mips.py`, mips 2–4, `review_asset.py --texture-dir`; `LOD1` and `LOD2` at 25 and 50 m, front, oblique and rear, noon):
  - At mip 4 the brick turns to an even red-brown and the roof battens fade. Neither leaks into a neighbour region.
  - The white trim keeps its edge, the fire mouth stays dark, and the soffit's soot does not bleed onto the fascia.
  - A faint warm tint appears along the roof edge at mip 4. It is the fascia's felt drip averaging with the trim, acceptable at that footprint.
- **Unique textures:** 4 PNGs at 512, about 4 MB uncompressed in memory, plus 1 MB per further variant:
  - 2 albedos (`red`, `brown`);
  - 1 ORM;
  - 1 normal map.

## Variant list

Both variants share the same red brick grill and concrete slab.

- `red` (default): red ochre boards, off-white trim (posts, beam, fascia, caps), dark grey felt, grey-weathered bench.
- `brown`: brown stain on every board, darker brown trim, black felt, a browner bench.

The two finishes follow the houses behind which a shelter stands: punamulta with white, or a uniform stain.

## Export

One material, `grillikatos`, on every tier:

- albedo → `baseColorTexture`;
- ORM → `metallicRoughnessTexture` and `occlusionTexture`;
- normal → `normalTexture` at scale 1.

All external PNGs with a `uri` and no `bufferView`, checked by the validator on every tier.

- No emission (`night_lit=False`): there is no glazing, and no lit regions.
- `variants.png` is a day-only sheet.
- The facts sidecar `export/grillikatos.model.json` (version 4) states:
  - `LOD0`'s bounds;
  - the ground-contact footprint;
  - no storeys, dwellings or doors;
  - `hero: false`;
  - the hashes of every file.

glTF export goes through `asset_build.export_all()`: GLB, selection only, +Y up, modifiers applied, keep original textures, no cameras or lights. The image `bufferView`s are stripped afterwards.

Rebuild from the repository root:

```bash
python3 props/yard/grillikatos/grillikatos_atlas.py export
blender --background --python props/yard/grillikatos/build.py
```

The second step builds and exports `LOD0`–`LOD2`, renders `preview.png` and `variants.png`, saves `source.blend` and writes the sidecar. Two alternative arguments after `build.py`:

- `-- facts` rewrites the sidecar alone, from a committed tree.
- `-- variants` renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` is FAIL-free (results under the commit that rewrote the sidecar from a clean tree).
- **Six views and the 1.8 m figure:** front, rear, both sides, top and the raised aerial, plus eye-level, corner and inside views (`review/review_2026_12_09_grillikatos/`).
- **LOD pairs and mips:** the pairs at 5.4, 12 and 24 m, and the mip review (Texture set).
- **Brown variant:** checked by day.
- **Preview sheets:** the catalog `preview.png` and the day-only `variants.png`.

Pending in the consumer: switch and cull distances, its own mip generation and anisotropic filtering, shadow-map treatment of the open sides, and how its ground or paving meets the wall feet under the shelter.

## Tooling versions

Blender 5.3.0 (headless, `--background`); no MCP session was used for this asset.
