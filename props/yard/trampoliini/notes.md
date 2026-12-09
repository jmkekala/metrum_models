# trampoliini

## Style brief

A round garden trampoline with a safety net, 3.66 m (12 ft) across, as it
stands on a Finnish back-yard lawn from the 2000s on. Generic: no maker's
name, logo or label.

- **Bed:** a black jumping mat inside a padded spring cover: a PVC foam
  pad ring about 0.27 m wide and 13 mm thick over the springs and the frame
  ring, its top 0.885 m above the ground. Its skirt hangs to 0.795 m. The
  72 springs and the frame ring are painted on the pad's underside, not
  modelled.
- **Legs:** four galvanised W-legs in 38 mm tube, each standing under two
  poles.
- **Poles:** eight straight poles in foam sleeves of the pad's colour, from
  the W-legs' uprights to 2.72 m, about 1.84 m above the mat, under black
  foam caps (crown 2.74 m).
- **Net:** black PE mesh in eight straight runs between the poles, an
  octagon from above. It has a dark top hem 0.06 m deep that sags 0.05 m
  between the poles, a 0.12 m skirt where it meets the pad, and a slim zip
  seam beside one pole.
- **Finish:** the pad and the sleeves are muted, sun-faded PVC, in green or
  blue. The legs are dull galvanised and the net is black. Weathering is at
  the catalog's moderate level:
  - grass-soil splash up the legs;
  - dust on the mat where it is walked;
  - grime toward the pad's seams;
  - a faint fade on the pad's crown.

The net is an **approved alpha cutout** (owner, 2026-12-09), drawn as a
coarser, even diamond mesh rather than true 4 cm cells: see Texture set.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces). No secondary
use.

## Footprint

LOD0 bounds (glTF, metres): x −1.860 … 1.860, y 0 … 2.740, z −1.860 …
1.860. So the trampoline is **3.72 × 3.72 m in plan** (the pad's outer
edge; the poles stand inside it) **and 2.74 m high**. Against the 1.8 m
standing figure, the mat is at hip height (0.885 m) and the net's top is
about a metre over the figure's head. Every tier keeps these plan bounds.

The sidecar footprint is the ground-contact outline: the octagon through
the eight poles' feet (circumradius 1.8845 m), which the W-legs' bases
join.

## Construction

Built by `build.py` from `trampoliini_atlas.py`'s constants. Each tier is a
set of disjoint closed solids in one mesh (no boolean): the bed, four legs
and the net ring. `check_contacts()` asserts that no two solids share a
vertex. Each tier is triangulated and asserted closed, with no zero-area
face and its lowest point at z = 0.

- **Bed:** one thin closed disc of n sides (LOD0 32, LOD1 16) from the
  skirt's foot (0.795) to the pad's top (0.885). It has a vertex on each
  axis, for the bounds, and at every pole angle, so the net's corners and
  the poles sit on flat edges. The mat, the pad, its seams and the net
  foot's shadow are painted on the top, and the springs and frame on the
  underside, both mapped in plan. The skirt band is shaded smooth.
- **Legs and poles (merged members):** each W-leg and its two poles are one
  swept, mitred tube (42 mm; LOD0 8 sides, LOD1 3). It runs from one pole's
  top down to the ground, 0.26 m along it, up over the W's middle (0.28 m)
  and back down, along the ground again and up the next pole. The poles
  stand at 22.5° + k·45°, 3.5 mm outside the pad's edge. LOD0 closes each
  top with a foam-cap dome; LOD1 has a flat top at the cap's crown. The
  section's lowest corner is lowered to the ground.
- **Net:** a closed wedge ring of eight runs at r = 1.855 m, inside the
  poles. It stands 1 mm over the pad. Each run is 4 mm thick at its foot
  and closes to a shared edge at 2.70 m. Each run's outer and inner faces
  carry one whole cutout panel, mapped by position so both sides read the
  same; the foot face samples a clear texel. The hem, its sag, the skirt
  and the zip door are painted in the alpha, not modelled. One-sided faces
  on a closed slab are seen from both sides, never `doubleSided`
  (CLAUDE.md, Cutouts).
- **Material slots:** slot 0 `trampoliini` (opaque) for everything but the
  net; slot 1 `trampoliini_cutout` (MASK) for the net's faces.
- **Pivot:** on the ground at the bed's centre, the centre of LOD0's plan
  bounds (asset_build's default; the yard rule).
- **Front:** none authored, as CLAUDE.md says for a trampoline. The zip door
  lies in the run facing Blender −Y (glTF +Z), from the pole at 247.5° to
  the one at 292.5°. Its zip is 0.10 m from that run's +X pole.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Where they go |
| --- | ---: | ---: | --- |
| `LOD0` | 620 | 800 | bed 124 (32 sides), four W-legs 448 (8 sides, 6 bends, two cap domes each), net 48 |
| `LOD1` | 188 | 200 | bed 60 (16 sides), four U-legs 80 (3 sides, flat tops), net 48 |

**No LOD2** (recommended, not built; a deviation from the brief's
estimate of about 70). Any LOD2 that keeps the identity needs the eight
poles, the octagonal net and a bed with a vertex at every pole and on
each axis, the plan bounds. That is the LOD1 already: 16 + 48 + at least
24 for the poles alone, about 150–170, against 188. The saving is not a
useful reduction, and dropping the poles or the net would change the
silhouette at a 30 m switch.

## LOD review

- **Switches:** consumer screen-size rule, 1.8, 4 and 8 times the largest
  dimension (3.72 m): `LOD1` from about 6.7 m. `LOD1` is the last tier
  and is seen from there to culling.
- **Camera:** the consumer's, 75° vertical FOV, 1920 x 1080, Cycles
  (`review/review_2026_12_09_trampoliini/review_distances.py`). Distances
  were 3, 6.7, 15, 30 and 60 m, from face-on at eye level (1.6 m), grazing
  (about 22° off the plane of a run) and raised (about 25°), on a lawn,
  with a 1.8 m figure.
- **Six views and eye-level views** (`build.py -- views`) for both tiers:
  bed, legs, poles, net and door read correctly. The W-legs flatten to U-legs
  at `LOD1`; at 6.7 m the W's middle is about 9 px and the change is not
  seen against the shadowed lawn.
- **Net through the mips:** the mips were written with
  `review_atlas_mips.py` and the mip used at each distance (face-on, about
  279 texels/m up the net) was approximated:
  - **Mips 0–1, near (under 7 m):** an even diamond mesh, its cords
    swelling and thinning slightly in soft patches. The zip reads as a
    seam beside its pole.
  - **Mip 2, about 15 m:** a regular stipple of the diamonds. The poles,
    the hem and the pad all read through it.
  - **Mip 3, from about 20 m:** the diamonds no longer resolve. The dither
    shows as a small, regular puzzle-like pattern of kept texels, the
    weakest stage. Rendered at 15 m it is pessimistic: there the GPU
    blends mips 2 and 3.
  - **Mips 4–5, 30–60 m:** a fine, even dark lace, about half kept. It is
    see-through, with the hem and the poles on top, with no streaks and
    neither solid nor gone.
- **Earlier versions of the net:**
  - The first export warped the lattice into folds. Near, it read as a
    tangle of crossing cords; far, as vertical streaks.
  - It was replaced by the even lattice with dithered cord widths (owner,
    2026-12-09).
  - Two alternatives were rendered and rejected. Banded widths gave a
    cage of bars from mip 3; a random width gave camouflage blotches.
  - Before and after sheets are in
    `review/review_2026_12_09_trampoliini/compare/`.

## Interior geometry

16 triangles flagged hidden by the validator (LOD0 2.6 %, LOD1 8.5 %): the
net's foot faces, 1 mm over the pad and facing it, eight runs x 2. They
are the slab's closure faces, kept so the net is a closed shell. No other
hidden or buried surface.

## Known simplifications

- **Poles and legs merged:** a real pole bolts beside a leg upright that
  stands under the frame ring. Here pole and upright are one tube just
  outside the pad, which saves a second tube a pole and keeps both tiers
  alike.
- **Springs and frame ring** are painted on the pad's underside and skirt,
  not modelled.
- **Net:**
  - It is a coarse veil of about 9 x 11 cm diamonds with heavy cords, not
    the real 4 cm mesh of 2 mm cord, which no 512 texture or alpha test
    holds past a few metres.
  - The runs are flat chords with no slack or billow.
  - The hem's sag and the zip seam are painted on the flat run.
- **No ladder**, no anchor kit, no labels.

## Texture set

- **Opaque atlas**, 512, at 64 texels/m except the strips, with
  supersampling `atlas.SS` = 4 and `pad()` last:
  - the bed's top (`BED_TOP`, 240 px plan disc, about 64 texels/m) and
    underside (`BED_UNDER`);
  - the skirt band (rows 248–266, half the circumference per 512 px,
    repeated twice round);
  - the member strip (`MEMBER`, U = height) and the base strip (`BASE`,
    U = position along the chord);
  - flat patches for the caps and bare steel.
- **Heights for the normal map:**
  - pad crown 13 mm, its seams −3 mm;
  - mat weave 0.2 mm;
  - the skirt's binding −1.5 mm, its rounded top 4 mm, its seams −2 mm;
  - spring coils 6 mm;
  - frame tube 21 mm;
  - foam sleeve grain 0.4 mm.
  The normal map is OpenGL `+Y`.
- **Cutout set** (slot 1): `trampoliini_cutout_albedo_<variant>.png` (RGBA,
  the same alpha in both; the colour under the holes padded by
  `atlas.cutout()`) and `trampoliini_cutout_orm.png`; no normal map. It is
  512 x 512 with two panels of 256 x 512: panel 0 for the seven plain runs,
  panel 1 for the door run. Each run maps its whole panel.
- **Cutout density:** 180.3 texels/m along a run and 278.9 up it (1.836 m
  over 506 rows, the top 6 rows clear so the slab's top edge samples
  nothing). This is a density deviation from 64 texels/m, needed to hold
  the cords at all.
- **Pattern:**
  - an even diamond lattice of 16 x 32 texels (8.9 x 11.5 cm). Its straight
    cords are 2 texels wide, with their crossings on the mip grid's coarse
    texels.
  - **Cord width** (`DITHER`, `FOLDS`): ±50 % from an 8 x 8 ordered-dither
    (Bayer) matrix on 16-texel cells, interpolated bilinearly so that no
    cord steps, plus ±6 % in four soft bands a run.
    - Near, this is only a slight swelling and thinning of the cords.
    - Down the mip chain the box-filtered alpha is the cords' local
      density. The dither keeps it either side of the cutoff at every
      level's own texel scale, so the net turns to an even fine stipple
      instead of vanishing, filling in or banding.
  - the hem, following its sag, with nothing above it;
  - the skirt with bungee tabs;
  - in panel 1 the zip seam: a 28 mm black webbing tape with the zip's
    grey teeth (6 mm) and a small pull, 1.45 m high, centred 0.10 m from
    the pole.
- **Alpha cutoff 0.265**, chosen from the coverage per mip; 0.5 lost the
  net from mip 2.
  - The validator, which prints the cutoff to two places as 0.26, gives the
    area kept by the alpha test, sampled bilinearly, over the whole
    texture: mip 0 40 %, mip 1 48 %, mip 2 56 %, mip 3 48 %, mip 4 51 %,
    mip 5 50 %.
  - Over the mesh rows alone: 35, 43, 51, 40, 42, 40 % and mip 6 43 %.
  - Mean alpha is 0.33.
  - The sidecar's `cutout` block: file
    `trampoliini_cutout_albedo_green_pad.png`, `alpha_cutoff` 0.265,
    `coverage` 0.3752, `texels_per_m` [180.3, 278.9], `cell_px` [512, 512],
    `cell_m` [2.8397, 1.8358]. The cell is the whole two-panel texture,
    because the dither and the panels do not repeat inside it.
- **Unique textures:** 7 PNGs at 512, all external:
  - `trampoliini_albedo_green_pad.png`
  - `trampoliini_albedo_blue_pad.png`
  - `trampoliini_orm.png`
  - `trampoliini_normal.png`
  - `trampoliini_cutout_albedo_green_pad.png`
  - `trampoliini_cutout_albedo_blue_pad.png`
  - `trampoliini_cutout_orm.png`
- **Mip review:** face-on, grazing and raised at 15, 30 and 60 m on mips 2
  to 5, and near at 3–7 m (LOD review). Consumer filtering, alpha to coverage and
  coverage-preserving mips are pending.

## Variant list

Two, the pad and pole sleeves only; legs galvanised, net, mat and caps
black in both:

- `green_pad` (default): muted sun-faded green PVC.
- `blue_pad`: muted faded blue PVC.

## Export

- **Material bindings, traced on both tiers:**
  - slot 0, opaque, binds albedo (the variant), ORM as `metallicRoughness`
    and occlusion, and the normal map at scale 1;
  - slot 1 is `trampoliini_cutout` with `alphaMode` `MASK`, `alphaCutoff`
    0.265, the cutout albedo and the cutout ORM, and no normal map. It is
    not double-sided.
- **Export options:** `asset_build.Asset.export_all()`'s glTF export: +Y up,
  external images with no `bufferView` (`strip_embedded_images()`) and no
  compression. Unlit: no emission map.
- **Rebuild:** from the repository root, textures first:

```bash
python3 props/yard/trampoliini/trampoliini_atlas.py export
blender --background --python props/yard/trampoliini/build.py
blender --background --python props/yard/trampoliini/build.py -- facts   # the sidecar alone, from a committed tree
```

`python3 props/yard/trampoliini/trampoliini_atlas.py coverage` prints the
alpha test's coverage per mip and cutoff.

## Review status

Completed here:

- `validate_asset.py ... prop_yard`: no FAIL; the cutout approval,
  bindings, closed welded shells, bounds and coverage pass.
- Six views and eye-level views on both tiers with a 1.8 m figure.
- Consumer-camera renders at 3, 6.7, 15, 30 and 60 m, face-on, grazing and
  raised.
- Mip stress renders of the net at mips 1–5, and both variants on
  `variants.png`.
- The net's rework (an even mesh and a slim zip seam):
  - before and after sets with `review_asset.py` at 4, 7, 15, 30 and
    60 m, front and oblique, on both tiers;
  - compared with `review_compare.py` in
    `review/review_2026_12_09_trampoliini/compare/`.

Pending in the consumer:

- the alpha test's look under its own mip generation and filtering;
- alpha to coverage, if used;
- shadows from the MASK material;
- the `LOD1` switch distance;
- the net seen against varied backgrounds.

## Tooling versions

Blender 5.3.0, headless (`--background`); no MCP session used. System
Python 3 with numpy, scipy and Pillow for the textures.
