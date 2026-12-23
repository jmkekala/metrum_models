# pyorateline_kaaret

## Style brief

The bicycle rack of a Finnish school yard, empty: eight plain galvanised
hoops, high and low by turns, on two square rails lying on the ground. Runs
bolt together end to end along a wall or a path, which is how such racks fill
a yard. Generic: no manufacturer's design.

## Category and secondary use

`props/street_furniture/`. For schools, blocks of flats, shops and stations
alike. No secondary use.

## Footprint

- **Size:** 4.00 x 0.52 x 0.80 m (glTF x -2.000..2.000, z -0.260..0.260).
  Both tiers have the same plan bounds.
- **Against the 1.8 m figure:** the high hoops reach mid-thigh, 0.80 m, the
  low ones 0.62 m.
- **With bicycles** it takes about 1.8 m across, each front wheel standing
  between the rails; the consumer keeps that clear.

## Construction

- **Pivot:** on the ground at the centre of the rails' outline, the ground
  contact, which is also the plan bounds' centre.
- **Front:** none; both sides are alike.
- **Repeating it:** 4.000 m from pivot to pivot along `X`. The rails end flat
  on the planes `x = ±2`, the hoops stand 0.50 m apart with half a pitch at
  each end, and high and low alternate across the joint.
- **Parameters** (`pyorateline_kaaret_atlas.py`): hoops of 27 mm tube, 0.48 m
  wide at the foot and 0.32 m at the top; rails 40 mm square, their axes 0.48
  m apart.
- **Method:** closed solids from `yard_timber.Kit`, the hoops' feet inside
  the rails. The gaps are real, no cutout.

## Per-tier triangle counts

`prop_medium`: eight separate hoops cannot meet the small class's 80
triangles at `LOD1`.

| Tier | Triangles | Band | What it keeps |
| --- | ---: | ---: | --- |
| `LOD0` | 760 | 200–800 | six-sided hoops, their corners bent in two steps |
| `LOD1` | 184 | 40–200 | three-sided hoops with square corners, both rails |

**No `LOD2`** (optional): a three-sided hoop of three lengths is 20
triangles, the fewest that keep its legs and top from every direction, so a
further tier could only drop hoops.

## LOD review

The consumer switches by screen size: about 1.8 times the largest dimension,
so about 7.2 m to `LOD1`. `scripts/review_asset.py` at 75° vertical FOV,
1920x1080, faces culled from behind: both tiers at 7.2 m, front and oblique,
noon; at 16 and 40 m, front and oblique, noon and reverse sun.

- **7.2 m:** the hoops' corners turn square, a change of about two pixels,
  seen obliquely if looked for. The bend was tightened to lessen it.
- **16 m:** alike.
- **40 m:** the tubes are half a pixel wide and draw as a faint outline over
  the rails, alike on both tiers.

No distance overrides. Culling is the consumer's; beyond about 60 m little
is left to see.

## Interior geometry

The validator's sampled test finds 64 of 760 triangles hidden on `LOD0` and
16 of 184 on `LOD1`: the hoops' ends inside the rails, closure faces of
separate closed solids.
## Known simplifications

- **Painted, not modelled:** the weld shadow at the hoops' feet and the
  rails' fixing bolts.
- **Left out:** separate wheel clamps, the plates that join two runs,
  anchors.

## Texture set

- **Size and density:** one 256 atlas at 64 texels/m, supersampled at
  `atlas.SS` = 4, `atlas.pad()` last. Generator:
  `pyorateline_kaaret_atlas.py`, on `scripts/yard_timber.py`'s `Sheet`.
- **Regions:** a strip for the tube and one for the rail, which wrap in U;
  the sheet is exactly 4 m long, so a rail's strip runs it once and meets
  itself at the next run. One flat patch for the ends.
- **Relief** (`atlas.normal_map()`, OpenGL): bolts 6 mm.
- **Weathering** (`scripts/weathering.py`, moderate): zinc's mottle, dirt on
  the rails, a trace of rust.
- **Mips:** whole-atlas mips 2 and 3 on `LOD1` at 16 m: one grey throughout,
  nothing leaks.
- **Unique textures:** 3 PNGs at 256: one albedo, the ORM and the normal map.
  No emission.

## Variant list

One, as the brief names the finish:

- `galvanised`: weathered zinc, a dull light grey (138, 141, 139),
  nonmetallic as on the catalog's chain-link fence.

With one variant and no light there is no `variants.png`.

## Export

One material, `pyorateline_kaaret`, on both tiers: albedo to
`baseColorTexture`, ORM to `metallicRoughnessTexture` and `occlusionTexture`,
normal to `normalTexture` at scale 1. The PNGs are external, each image a
`uri` without a `bufferView`. Exported by `asset_build.export_all()`: GLB, +Y
up, keep original textures, no cameras or lights. Street furniture ships no
facts sidecar.

Rebuild from the repository root:

```bash
python3 props/street_furniture/pyorateline_kaaret/pyorateline_kaaret_atlas.py export
blender --background --python props/street_furniture/pyorateline_kaaret/build.py
```

## Review status

Done here:

- **Validator:** `scripts/validate_asset.py … prop_medium` without a FAIL or
  WARN.
- **Six views** with the 1.8 m figure; every loose solid's volume checked
  positive.
- **Two runs end to end,** rendered: the rails meet flush and the hoops'
  pitch and turns carry on.
- **LOD pairs, distance and mips** as under LOD review and Texture set;
  `preview.png` looked at.
- **Critique round:** the hoops' corners were wide enough to jump at the
  switch, and the rails' bolts too dark; both are eased.

Pending in the consumer: switch and cull distances, its own mip generation
and filtering.
## Tooling versions

Blender 5.3.1 (headless, `--background`); no MCP session was used.
