# pihavalomasto_kolme_valoa

## Style brief

A 12 m light mast for a factory or works yard, of the plain present-day kind:
a tapered steel pole on a round concrete footing, a level crossbar on its top
and three flat LED floodlights side by side, all facing one way and tilted a
little up from level. The dull zinc of the car park poles. No maker's mark;
the number plate is blank strokes.

## Category and secondary use

`props/lighting/`. No secondary use. It stands with the
`pysakointivalaisin_*` car park poles and shares their colours.

## Footprint

2.82 x 1.04 x 12.15 m (width x depth x height), the light at 12.0 m: between
six and seven times the 1.8 m figure.

Ground contact: the footing, a circle 0.60 m across, so a rectangle 0.60 x
0.60 m centred on the pivot.

## Construction

Pivot on the ground at the centre of the footing, on the pole's axis. The
front is authored: the lights face Blender `-Y`, exported `+Z`. Plan bounds
`x` -1.410 to +1.410, `z` -0.300 to +0.737, the same on every tier.

- Pole with its footing: one closed solid. The pole is 168 mm across at the
  foot and 76 mm at the top; the footing 0.15 m high.
- Crossbar: a 0.10 m square tube, 2.40 m long.
- Heads: 0.82 x 0.60 x 0.10 m, 1.00 m apart, 0.18 m of air between them,
  rising 10° toward the front, the lens in the underside.
- Brackets: from inside the crossbar to inside the head.
- The service hatch, 0.70 to 1.20 m up, and the number plate are painted on
  the Blender `+Y` side; the slip joint at 5.60 m, and the base plate with its
  four bolts, are painted too.

`pihavalomasto_atlas.py` holds the sizes.

## Per-tier triangle counts

| Tier | Triangles | Band | Pole sides |
| --- | ---: | ---: | ---: |
| `LOD0` | 404 | 200-800 | 12 |
| `LOD1` | 184 | 40-200 | 8 |
| `LOD2` | 128 | none | 6 |

## LOD review

Perspective, 75° vertical FOV, rendered at the pixel size a 1080p frame gives.
Switches at about 1.8, 4 and 8 times the height: `LOD1` at 22 m, `LOD2` at
48 m. `LOD2` is the last tier and was followed to 200 m.

- `LOD0` to `LOD1` (22 m): the saddle under the crossbar, the footing's
  chamfer and one of each head's two brackets go; the heads are plainer.
- `LOD1` to `LOD2` (48 m): the heads become boxes.
- `LOD2` saves 56 triangles on `LOD1`.

**The pole's width.** Few sides look thinner than a round pole, so each tier's
radius is drawn out: by 1.2 % and 2.6 % on `LOD0` and `LOD1`, by 8 % on
`LOD2`. The pole's contrast against the sky, summed across its width in grey
levels, on its lower / upper part:

| Distance, tiers | Side | Oblique | From behind |
| --- | --- | --- | --- |
| 22 m, `LOD0` | 197 / 157 | 172 / 273 | 356 / 389 |
| 22 m, `LOD1` | 203 / 157 | 179 / 276 | 351 / 381 |
| 48 m, `LOD1` | 88 / 68 | 79 / 62 | 145 / 100 |
| 48 m, `LOD2` | 94 / 70 | 78 / 60 | 152 / 105 |
| 96 m, `LOD1` | 38 / 30 | 35 / 28 | 54 / 41 |
| 96 m, `LOD2` | 41 / 31 | 35 / 28 | 57 / 42 |
| 200 m, `LOD0` | 19 / 13 | 17 / 12 | 25 / 18 |
| 200 m, `LOD2` | 20 / 14 | 18 / 13 | 26 / 19 |

A step changes the pole by -3 to +8 %, and the heads at 48 m by 1 %: it
neither vanishes nor thickens to the eye. At 200 m the pole is under one pixel
wide and faint on every tier; the heads carry the shape.

By night with the emission on, the three lenses are three separate lit shapes
to 100 m and one short bright row at 200 m. `LOD1` and `LOD2` give the same
light at 48 m within 1 %.

## Interior geometry

The validator's hidden faces, 34 of 404, 18 of 184 and 10 of 128, are the ends
of brackets and crossbar inside their neighbours. Kept: they close the solids.

## Known simplifications

The hatch, number plate, slip joint, base plate, bolts, the heads' cooling
fins and the lens are painted. No cable, ladder or lowering gear. The lens is
flat and opaque.

## Texture set

512 x 512: `albedo_galvanised`, `albedo_dark_grey`, `orm`, `normal`,
`emission`, five unique textures. Painted with `scripts/atlas.py`, 4 x 4
samples a pixel.

- 64 texels/m; the heads' top and underside and the footing's top **128
  texels/m**, since the LED rows and the bolts are too fine for 64.
- Layout: the pole unrolled in two halves side by side, V its height, with a
  ring in the mesh at 6.0 m where they meet; crossbar, footing, head top and
  underside, 6 px apart, and four flat patches; 425 of 512 rows.
- Relief: hatch and slip joint 1 to 2 mm, the plate and its bolts, the fins.
- Colours and surfaces are read from `scripts/pysakointivalaisin.py`: dull zinc
  138/141/139, nonmetallic, roughness 0.55; head 74/77/80; concrete
  140/137/129.
- Weathering from `scripts/weathering.py`: splash at the foot, faint runs
  under the slip joint and the saddle, soil on the footing.
- Mips 2, 3 and 4 rendered at the switches by night: each lens stays lit in
  its place, its edge softer from mip 3. Mips 2 and 3 by day: no leak between
  regions.

## Glazing treatment

The lens: glass sRGB 56/58/60 with LEDs of 108/106/101 in it, roughness about
0.10, metallic 0. The glass is inside the band and darker than its housing;
the LEDs are pale chips behind it. Not painted with `scripts/glazing.py`:
there is no room behind it.

## Variant list

- `galvanised` (default): dull zinc pole and crossbar, dark grey heads.
- `dark_grey`: pole, crossbar and heads in one dark grey paint.

ORM, normal map and emission are shared.

## Night lighting

`pihavalomasto_kolme_valoa_emission.png` is bound as `emissiveTexture` on
every tier with the emission factor zero, so the mast ships unlit. The mask
holds the lens alone, in a slightly warm white, the LEDs sRGB 255/232/204 and
the glass between them dimmer. It is coloured, so the validator reports it as
a luminous fixture, not as glazing.

Reference lit factor (1, 1, 1): the colour is in the mask. One control for the
whole mast; the three heads share the lens's texels, so they light together.
`variants.png` shows it with that factor, exposure and camera as in the day
row. No light on the ground is simulated.

Pending in the consumer: brightness against its night exposure, glow, and the
light the mast casts, which is a light of the consumer's.

## Export

One material, `pihavalomasto_kolme_valoa`, on every tier: albedo, ORM
(metallic-roughness and occlusion), normal at scale 1 and emission, read in
all three `.glb` files as external PNGs without a `bufferView`. Opaque,
single-sided. No facts sidecar.

    python3 pihavalomasto_atlas.py export
    blender --background --python build.py

`-- variants` renders the day and night sheet alone.

## Review status

Done here: the validator; the six views beside the 1.8 m figure; the tier
pairs and the pole's width by day; the night views; the mip renders; the
bindings, factors and every solid's outward volume read from the exported
files.

Pending in the consumer: the night checks above, its tier switches, and its
anti-aliasing of a pole under two pixels wide.

## Tooling versions

Blender 5.3.1, run headless; the MCP addon was not used. Python 3 with numpy,
scipy and Pillow for the textures.
