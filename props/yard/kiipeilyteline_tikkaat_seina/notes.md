# kiipeilyteline_tikkaat_seina

## Style brief

A climbing frame for the yard of a modern Finnish school: round timber posts
on galvanised shoes, steel rails and rungs, and one coloured laminate wall
with holds. Municipal and plain, in daily use, sound but weathered. Children
go up the leaning ladder, along the monkey bars, and up the wall or the bars
behind it. Generic: no manufacturer's design. No net and no rope, which would
need alpha.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces), for a school or
a public playground. No secondary use.

## Footprint

- **Plan bounds** (`LOD0`): 4.46 x 1.21 m (glTF x -2.228..2.228, z
  -0.605..0.605), height 2.30 m. Both tiers have the same plan bounds.
- **Ground contact** (the sidecar's footprint): the hull of the six shoes and
  the ladder's two feet. The ground between them is open.
- **Heights:** posts 2.30 m, rails and monkey bars 2.10 m, the wall 0.30 to
  1.95 m, the bars behind it at 0.55, 1.10 and 1.60 m, the ladder's rungs
  0.42 m apart from 0.36 m.
- **Against the 1.8 m figure:** the monkey bars are 0.30 m over the head; a
  1.1 m child reaches the wall's middle holds.
- The consumer keeps the fall space round it clear; nothing is modelled for
  it.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, the leaning
  ladder included, so 0.02 m from the build frame's origin.
- **Front:** the wall's face toward Blender `−Y`. The ladder is at the `−X`
  end.
- **Parameters** (`kiipeilyteline_tikkaat_seina_atlas.py`): three pairs of
  110 mm posts at x -1.30, 0.80 and 2.15 m, 1.10 m apart across; shoes 72 mm,
  0.16 m high; rails 48 mm; five monkey bars 0.35 m apart, five rungs and
  three bars of 34 mm; ladder stringers 95 x 45 mm against the end posts'
  inner sides; a 22 mm wall with twelve holds.
- **Method:** closed solids from `yard_timber.Kit`, bars ending inside what
  carries them. The holds are blunt four-sided lumps standing 50 mm out, and
  end inside the posts' line, so they do not set the plan bounds.
- **`LOD1`'s posts** are three-sided with one corner on the frame's diagonal,
  at the round post's own square, which keeps the plan bounds.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 768 | 800 | eight-sided posts, separate shoes, six-sided bars, twelve modelled holds |
| `LOD1` | 196 | 200 | every post, rail, rung and bar three-sided; shoes and holds painted |

The thirteen bars take 260 of `LOD0`, the posts and shoes 288, the holds 144.

**No `LOD2`.** `LOD1` already spends 8 triangles a bar, the fewest that keep
its width from every side. A trial tier of 144 with four-triangle bars faded
the rungs in the oblique view at 17.8 m, and dropping bars would show, so
`LOD1` is the last tier.

## LOD review

The consumer switches by screen size: about 1.8 times the largest dimension,
so about 8 m to `LOD1`. `scripts/review_asset.py` at 75° vertical FOV,
1920x1080, faces culled from behind: `LOD0`/`LOD1` at 8 m, front and oblique,
noon; at 17.8 m (where a third tier would switch) and 40 m, oblique and rear,
reverse sun.

- **8 m:** the holds lose their depth but keep place, shape and colour; the
  shoes widen to the post. The bars look alike.
- **17.8 and 40 m:** no visible difference. Every bar is still drawn at 40 m,
  under a pixel thick.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test finds 186 of 768 triangles hidden on `LOD0`
(24 %, a WARN) and 31 of 196 on `LOD1`. They are the closure faces of
separate closed solids: bar ends inside the posts, rails and stringers, the
rails inside the middle posts, the holds' bases and the wall's side edges
between the posts, the shoes' upper ends. Together 0.3 m2 of upright face.

## Known simplifications

- **Painted, not modelled:** the wall's bolt heads and fixing holes, the
  posts' drying checks; on `LOD1` the shoes and the holds.
- **Left out:** clamps where rails meet posts, the ladder's bolts,
  foundations, the soft fall surface.

## Texture set

- **Size and density:** one 512 atlas at 64 texels/m, supersampled at
  `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `kiipeilyteline_tikkaat_seina_atlas.py`, on `scripts/yard_timber.py`'s
  `Sheet`.
- **Regions:** strips for the post (its first 0.16 m the painted shoe), the
  steel and the stringer, wrapping in U; the wall's face and back as unique
  rects; flat patches for ends, caps, the wall's edge and the holds. 192 of
  512 rows are used; the class's sheet size is kept.
- **Relief** (`atlas.normal_map()`, OpenGL): painted holds 12 mm, bolt heads
  5 mm, fixing holes -3 mm, drying checks -4 mm, stringer arrises 3 mm.
- **Weathering** (`scripts/weathering.py`, moderate): posts and stringers
  greyed, a little dirt on the steel, ground splash on the wall, whose V is
  height from the ground. The holds are clean.
- **Mips:** whole-atlas mips 2 and 3 on `LOD1` at 17.8 m: at mip 2 the holds
  stay separate spots; at mip 3 they blur, with no colour leaking between
  regions.
- **Unique textures:** 4 PNGs at 512: two albedos, and the ORM and the normal
  map both variants share. No emission.

## Variant list

Two, the wall's laminate in two tones of one hue; timber, steel and holds are
the same:

- `green` (default): dark green (72, 98, 78) over sage (122, 138, 98).
- `blue`: slate blue (62, 86, 106) over pale blue grey (118, 138, 146).

Only the albedo differs. `variants.png` is a day-only row of both: the prop
has no light.

## Export

One material, `kiipeilyteline_tikkaat_seina`, on both tiers: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal to `normalTexture` at scale 1. The PNGs are external, each image a
`uri` without a `bufferView`. The tiers reference `green`; `blue` swaps that
one file. Exported by `asset_build.export_all()`: GLB, +Y up, keep original
textures, no cameras or lights. The facts sidecar (version 4) states no
storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/yard/kiipeilyteline_tikkaat_seina/kiipeilyteline_tikkaat_seina_atlas.py export
blender --background --python props/yard/kiipeilyteline_tikkaat_seina/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; `-- variants`
renders the sheet alone.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` without a FAIL; one
  geometry WARN, explained under Interior geometry.
- **Six views,** both raised corners and eye level with the 1.8 m figure;
  every loose solid's volume checked positive.
- **LOD pairs, distance and mips** as under LOD review and Texture set;
  `preview.png` and `variants.png` looked at.
- **Critique round:** the timber was too orange and is greyer; the holds were
  small equal pyramids and are larger and uneven; the third tier went.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering, and how the ground meets the shoes.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
