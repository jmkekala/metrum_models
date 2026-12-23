# jalkapallomaali_verkko

## Style brief

The small football goal of a Finnish school yard, with its net: a white
painted steel frame that stands freely on a ground frame, so it can be moved
aside, and a white net over the roof, the back and both sides, pulled fairly
straight. Lightly worn: dirt at the feet, scuffs from the ball. Generic: no
manufacturer's design, no lettering.

## Category and secondary use

`props/yard/`, a yard piece (CLAUDE.md, Props, Yard pieces), for a school
yard or a neighbourhood pitch. No secondary use.

## Footprint

- **Plan bounds** (`LOD0`): 3.16 x 1.03 m (glTF x -1.580..1.580, z
  -0.515..0.515), height 2.08 m. Every tier has the same plan bounds.
- **Opening:** 3.00 m between the posts, 2.00 m under the crossbar.
- **Ground contact** (the sidecar's footprint): the ground frame's outline
  with the posts' feet. The ground inside it is open, grass or gravel.
- **Against the 1.8 m figure:** the crossbar clears the head by 0.20 m.

## Construction

- **Pivot:** on the ground at the centre of the plan bounds, 0.48 m behind
  the posts' axis.
- **Front:** the open mouth, toward Blender `−Y`.
- **Parameters** (`jalkapallomaali_verkko_atlas.py`): posts and crossbar 80
  mm; stays 48 mm, level for 0.42 m from the top corners and then down to the
  rear corners; ground frame 60 mm, lying on the ground, its rear bar 0.96 m
  behind the posts; the net's roof sags 55 mm at mid-width.
- **Method:** closed solids from `yard_timber.Kit`: the posts and crossbar
  are one mitred tube, the ground frame another, each stay a third.
- **The net** is one closed slab 3 mm thick: an open box of roof, back and
  two sides, in two skins joined round their rim, single-sided, never
  `doubleSided`. Both skins carry the same texels at the same place, so the
  mesh reads the same from either side. Its edges run inside the tubes and
  the rim samples a hole.
- **The net is an approved alpha cutout** (owner, 2026-12-23; CLAUDE.md,
  Cutouts; `CUTOUT_APPROVED` in `scripts/validate_asset.py`). Everything else
  is opaque.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 356 | 800 | twelve-sided posts and crossbar, eight-sided stays with a bend, the net's sag in four spans |
| `LOD1` | 180 | 200 | eight-sided posts and crossbar, four-sided stays and ground frame, the sag in two spans |
| `LOD2` | 116 | — | square posts and crossbar, three-sided stays and ground frame |

The net takes 84, 52 and 40 of these. The whole frame and the whole net stay
on every tier; `LOD2` saves a third of `LOD1`.

## LOD review

The consumer switches by screen size: about 1.8 and 4 times the largest
dimension, so about 5.7 m to `LOD1` and 12.6 m to `LOD2`. Rendered at 75°
vertical FOV and 1920x1080 on grass before a brick-red wall, from the front,
obliquely at eye level and from above, each with the mip a GPU would take
face-on at that distance (290.9 texels/m): `LOD0` at 3 m; `LOD0`/`LOD1` at
5.7 m, mip 1; `LOD1`/`LOD2` at 12.6 m, mip 2; `LOD2` at 25, 50 and 80 m, mips
3 to 5.

- **5.7 m:** no difference seen but the stays' bend. Every cord is drawn.
- **12.6 m:** alike. The mesh still reads as squares, against grass and wall.
- **25 m:** a fine, slightly uneven grid; grass and wall show through.
- **50 and 80 m:** the mesh no longer resolves. The net is a pale, speckled
  veil inside a clear white frame, neither solid nor gone.

No distance overrides. Cull distance is the consumer's.

## Interior geometry

The validator's sampled test finds 60 of 356 triangles hidden on `LOD0`, 30
of 180 on `LOD1` and 28 of 116 on `LOD2`: the net's rim inside the tubes and
the tubes' ends inside one another, closure faces of closed solids.

## Known simplifications

- **The net's cord is too thick:** 8.9 mm drawn for a real 4 mm, the least
  that lasts through the mips. The mesh, 110 mm square, is true to life.
- **The net is straight** but for the roof's sag: no billow, and no movement.
- **Left out:** net hooks, the weights or ground anchors such a goal needs,
  corner fittings, the goal line.

## Texture set

- **Opaque atlas:** 512 at 64 texels/m, supersampled at `atlas.SS` = 4,
  `atlas.pad()` last. Generator: `jalkapallomaali_verkko_atlas.py`, on
  `scripts/yard_timber.py`'s `Sheet`. One strip runs from one post's foot over
  the crossbar to the other foot, so both feet carry their own dirt; one
  serves the stays and the ground frame; one flat patch. 54 of 512 rows are
  used; the class's sheet size is kept.
- **Relief** (`atlas.normal_map()`, OpenGL): none is painted, since smooth
  tube has none; the class requires the map.
- **Weathering** (`scripts/weathering.py`, light): dirt at the posts' feet
  and on the ground frame, scuffs, a trace of rust.
- **Cutout set** (slot 1): `jalkapallomaali_verkko_cutout_albedo_white.png`
  (RGBA, colour padded under the holes by `atlas.cutout()`) and
  `jalkapallomaali_verkko_cutout_orm.png`; no normal map. A 512 tile that
  repeats in U and V.
- **Cutout density:** 290.9 texels/m, a deviation from 64 that the cords
  need: one mesh is 32 texels, 0.110 m.
- **Pattern:** an even square mesh, cords 2.6 texels wide with a small knot
  at each crossing, 1.5 texels off the tile's origin, which puts each cord
  inside one column of the mip 2 and mip 3 grids. The width swells and thins
  by up to 40 % in an 8 x 8 ordered dither over two-mesh cells. Near, this is
  a slight unevenness; past mip 4, where the alpha is only the cords'
  density, it keeps part of the net over the cutoff.
- **Alpha cutoff 0.163,** just over the tile's mean alpha of 0.155, from
  `coverage`. The area kept at each mip, sampled bilinearly: mip 0 21 %, mip
  1 27 %, mip 2 34 %, mip 3 45 %, mip 4 43 %, mip 5 21 %, mip 6 10 %. At 0.33
  the net was gone from mip 4, at 0.5 from mip 3; at 0.15 it filled in, to 80
  % at mip 6. So it is sensitive: a consumer that changes the alpha
  (compression, another mip filter) should keep the coverage itself.
- **The sidecar's `cutout` block:** cutoff 0.163, coverage 0.1811, 290.8 x
  294.7 texels/m as built (the sag stretches the panels a little). Its
  `cell_px` is the whole tile, 512, since the dither repeats only there; the
  mesh itself repeats every 32 texels.
- **Unique textures:** 5 PNGs at 512: the frame's albedo, ORM and normal map,
  and the net's albedo and ORM. No emission.

## Variant list

One, the owner's choice:

- `white`: white painted steel (206, 207, 201) with an off-white net (204,
  204, 196).

With one variant and no light there is no `variants.png`.

## Export

Two materials on every tier:

- Slot 0, `jalkapallomaali_verkko`, opaque: albedo to `baseColorTexture`, ORM
  to `metallicRoughnessTexture` and `occlusionTexture`, normal to
  `normalTexture` at scale 1.
- Slot 1, `jalkapallomaali_verkko_cutout`: `alphaMode` `MASK`, `alphaCutoff`
  0.163, the cutout albedo and ORM, single-sided.

The PNGs are external, each image a `uri` without a `bufferView`. Exported by
`asset_build.export_all()`: GLB, +Y up, keep original textures, no cameras or
lights. The facts sidecar (version 4) states no storeys, dwellings or doors.

Rebuild from the repository root:

```bash
python3 props/yard/jalkapallomaali_verkko/jalkapallomaali_verkko_atlas.py export
blender --background --python props/yard/jalkapallomaali_verkko/build.py
```

`-- facts` rewrites the sidecar alone, from a committed tree; the atlas
script's `coverage` prints the net's coverage per mip and cutoff.

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_yard` without a FAIL; its
  one WARN is the sidecar's uncommitted tree.
- **Six views** with the 1.8 m figure; every loose solid's volume checked
  positive.
- **The net** against grass and wall at every switch and to 80 m, as under
  LOD review; `preview.png` looked at.
- **Critique round:** the scuffs were dark blotches and are fainter and fewer.

Pending in the consumer: switch and cull distances; the net under its own mip
generation, compression and alpha test, and in shadow; how the ground meets
the frame.

## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
