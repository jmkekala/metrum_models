# pysakointivalaisin_kaksivartinen

## Style brief

A car park light pole of the plain present-day kind: a slim tapered steel pole
on a low concrete collar, two short arms opposite each other and a flat LED head on each. Dull zinc or dark
grey paint, a little soil at the foot. No maker's mark; the number plate is
blank strokes.

## Category and secondary use

`props/lighting/`. No secondary use. `pysakointivalaisin_yksivartinen` is its one-armed sibling.

## Footprint

0.35 x 1.94 x 6.11 m (width x depth x height), the light at 6.0 m: more than three
times the 1.8 m figure.

Ground contact: the collar, a circle 0.35 m across, so a rectangle 0.35 x
0.35 m centred on the pivot.

## Construction

Pivot on the ground at the centre of the collar, on the pole's axis. The arms
point to Blender `-Y` and `+Y`, exported `+Z` and `-Z`: plan bounds `z` -0.969
to +0.969, `x` -0.175 to +0.175.

- Pole with its collar: one closed solid. The pole is 125 mm across at the foot
  and 60 mm at the top; the collar 0.10 m high with a 15 mm chamfer.
- Arm: 48 mm across, rising 5° outward, its ends inside the pole and the head.
- Head: 0.50 x 0.27 x 0.095 m on the arm's line, the lens in its underside.
- The service hatch, 0.60 to 1.00 m up, and the number plate are painted on
  the Blender `+Y` side.

Built by `scripts/pysakointivalaisin.py`, which holds both poles.

## Per-tier triangle counts

| Tier | Triangles | Band | Pole sides |
| --- | ---: | ---: | ---: |
| `LOD0` | 316 | 200-800 | 12 |
| `LOD1` | 124 | 40-200 | 8 |
| `LOD2` | 84 | none | 6 |

## LOD review

Perspective, 1920x1080, 75° vertical FOV, back faces culled, at 1.8, 4 and 8
times the height: 11 m, 24.5 m and 49 m, by a high sun and a sun from behind.
Views: oblique from above, at 11 m and 24.5 m; the other views and 49 m were
looked at on the one-armed pole, whose parts these are.
- `LOD0` to `LOD1` (11 m): the sleeve at the arm, the collar's chamfer and the
  head's upright edge go. The head's outline is a little plainer.
- `LOD1` to `LOD2` (24.5 m): the head becomes a box with sloping sides,
  slightly blunter at its rear.
- `LOD2` saves 40 triangles on `LOD1`; a car park shows many poles at once.

**The pole's width.** Few sides look thinner than a round pole, so each tier's
radius is drawn out: by 1.2 % and 2.6 % on `LOD0` and `LOD1`, right on average
(125 mm at the foot), and by 15.5 % on `LOD2`, where the foot measures 125 to
144 mm, 138 on average, and is never under its true width. At 60 m, where the
foot is 1.5 px and the top 0.7 px wide, the pole's contrast summed across its
width was measured on the one-armed pole's renders, as grey levels:

| View | `LOD0` | `LOD1` | `LOD2` |
| --- | ---: | ---: | ---: |
| side | 56.9 | 57.9 | 59.5 |
| oblique | 38.8 | 39.7 | 41.9 |

It neither vanishes nor thickens to the eye; `LOD2` is 3 to 6 % stronger than
`LOD1`.

By night with the emission on, on the two-armed pole: at 8 m and 24 m both
lenses are lit shapes. At 60 m, from eye level, the lens that tilts toward the
viewer is a point of two or three pixels, and the
other, tilted 5° the other way, is out of sight.

## Interior geometry

The validator's hidden faces, 22 of 316, 10 of 124 and 4 of 84, are the arm's
ends inside the pole and the head. Kept: they close the solids.

## Known simplifications

The hatch, the number plate, the head's cooling ribs and the lens are painted.
No door lock, bolts or cable. The lens is flat and opaque.

## Texture set

512 x 512: `albedo_galvanised`, `albedo_dark_grey`, `orm`, `normal`,
`emission`, five unique textures, the same files as `pysakointivalaisin_yksivartinen`'s.
Painted with `scripts/atlas.py`, 4 x 4 samples a pixel.

- 64 texels/m; the head's top and underside **128 texels/m**, since the LED
  rows fall under two texels at 64.
- Layout: the pole unrolled, V its height from the ground, beside the arm, the
  collar and the head, 6 px apart, and three flat patches; 412 of 512 rows.
- Relief: the hatch and its joint and the number plate 1 to 2 mm, the ribs.
- Colours (sRGB): dull zinc 138/141/139, nonmetallic, roughness 0.55, as
  weathered zinc is a mineral skin; head 74/77/80; concrete 140/137/129.
- Weathering from `scripts/weathering.py`, at the foot and the collar.
- Mips 2, 3 and 4 rendered on the two-armed `LOD1` at 24.5 m by day and by
  night: no visible change by day, the lens stays lit in its place.

## Glazing treatment

The lens: glass sRGB 56/58/60 with LEDs of 108/106/101 in it, 68/69/70 on
average, roughness 0.10, metallic 0. The glass is inside the band and darker
than its housing; the LEDs are pale chips behind it. Not painted with
`scripts/glazing.py`: there is no room behind it.

## Variant list

- `galvanised` (default): dull zinc pole and arm, dark grey head.
- `dark_grey`: pole, arm and head in one dark grey paint, sRGB 72/75/78.

ORM, normal map and emission are shared.

## Night lighting

`pysakointivalaisin_kaksivartinen_emission.png` is bound as `emissiveTexture` on every
tier with the emission factor zero, so the pole ships unlit. The mask holds
the lens alone, in a slightly warm white: the LEDs sRGB 255/232/204, the glass
between them at 0.62 of that in linear light. It is coloured, so the validator
reports it as a luminous fixture, not as glazing.

Reference lit factor (1, 1, 1): the colour is in the mask. One control for the
whole pole; both heads share the lens's texels, so they light together. `variants.png` shows it with that factor, exposure and
camera as in the day row. The lens faces down, so the raised catalog camera
sees little of it. No light on the ground is simulated.

Pending in the consumer: brightness against its night exposure, glow, and the
light the lamp casts, which is a light of the consumer's.

## Export

One material, `pysakointivalaisin_kaksivartinen`, on every tier: albedo, ORM
(metallic-roughness and occlusion), normal at scale 1 and emission, read in
all three `.glb` files as external PNGs without a `bufferView`. Opaque,
single-sided. No facts sidecar.

    python3 scripts/pysakointivalaisin.py export props/lighting/pysakointivalaisin_*
    blender --background --python props/lighting/pysakointivalaisin_kaksivartinen/build.py

The first line writes both poles' textures. `-- variants` renders the day and
night sheet alone, from a wider frame than the catalog's so that its narrow
tiles hold their labels.

## Review status

Done here: the validator; the front, side, aerial and underside views, beside the 1.8 m
figure; the tier pairs; the width at 60 m; the night views; the mip renders;
the bindings, factors and every solid's outward volume read from the exported
files.

Pending in the consumer: the night checks above, its tier switches, and its
anti-aliasing of a pole under two pixels wide.

## Tooling versions

Blender 5.3.1, run headless; the MCP addon was not used. Python 3 with numpy
2.5.5, scipy 1.18.1 and Pillow 13.0.0 for the textures.
