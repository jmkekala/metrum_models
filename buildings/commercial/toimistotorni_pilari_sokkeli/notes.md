# toimistotorni_pilari_sokkeli

## Style brief

A Finnish city-centre office tower (*toimistotorni*) of the 1970s: ten storeys,
eight of them a tower on a wider two-storey base. Pale concrete piers stand out
of the tower's walls and run unbroken from the base's roof to the parapet; dark
sheet and glass fill the fields between them, so the building reads upright and
as offices, not flats. The base is a pale frame round large windows; its street
front stands back behind free columns, round one corner. A closed plant floor
with lit letters stands on the roof. The same bay on all four sides. A generic
composite of its type and period.

## Category and secondary use

`commercial/`: offices with an entrance hall on the street. No secondary use,
no dwellings, no shop.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Plan bounds of `LOD0`: **36.60 x 24.00 m**, columns and canopy included. Base
walls 36.00 x 21.60 m (36.60 x 22.20 m over the piers), tower walls 28.80 x
14.40 m (29.40 x 15.00 m over the piers), half a bay in on every side. The
canopy reaches 1.80 m past the piers, so the pivot lies 0.90 m to the street
side of the walls' centre. Height 35.10 m to the parapet, 38.40 m to the plant
floor's roof, 42.40 m to the mast.

## Story height

Ground storey 4.50 m, an entrance hall's height; the other nine 3.30 m, an
office's. Floors at 0.00, 4.50, 7.80, 11.10, 14.40, 17.70, 21.00, 24.30, 27.60
and 30.90 m. Roof deck 34.20 m. The plant floor over it is not a storey.

## Door leaf height

- **Street door:** a glazed pair, 2.00 x 2.30 m, in the second bay from the
  viewer's left; side lights beside it and a transom to 3.20 m over it.
- **Service door:** leaf 1.00 x 2.10 m, in the rear wall.

## Window sills

| Windows | Sill over the floor | Head |
| --- | ---: | ---: |
| Tower, six lights of 1.10 m a bay | 0.90 m | 2.40 m |
| Second storey, four lights of 1.65 m | 0.50 m | 2.70 m |
| Ground storey, sides and rear | 1.00 m | 3.00 m |
| Street front behind the columns | to the floor slab | 3.40 m |

Every sill is under the door's handle or at it, and far under its head.

## Eave overhang

**None:** flat roofs behind parapets, as the type has.

## Construction

- **Module:** bays of 7.20 m, five by three in the base and four by two in the
  tower. Piers 0.60 m wide on the axes, 0.30 m out of the wall plane.
- **Body:** walls, set-back, canopy, both roofs and the plant floor are meshed
  directly as one closed solid, without booleans.
- **Tower, `LOD0` and `LOD1`:** the piers are part of the body; each bay's band
  of windows is one recess, 0.15 m deep, with sill, head and jambs.
- **Tower, `LOD2` and `LOD3`:** flat walls, a storey to a quad, on the same
  atlas band; the piers are closed boxes 0.02 m clear of them, an L at each
  corner (on `LOD3` a triangle with the L's two outer faces).
- **Base:** piers and two pale fascias lie on one plane, windows 0.30 m behind
  them. On `LOD3` a bay is one quad in that plane.
- **Set-back:** the street front and the first bay round the east corner stand
  1.50 m behind the wall line. A `door_floor.py` slab, its top 0.02 m up, fills
  all of it on every tier, with its nosing on the wall line. Five free columns
  stand half before it. The canopy, 7.20 x 1.80 m, runs on from the soffit.
- **Service door:** recessed 0.15 m on its own slab; flat from `LOD2`.
- **Roof:** plant floor 14.40 x 7.20 m, 4.20 m high, two fans, a mast 0.10 m
  square and 4 m high, two hatches, and two cooling units behind the base's rear
  parapet, all 0.02 m clear of what they stand on.
- **Roof access** is by the stair to the plant floor and by hatches, as the
  design has it, so there is no wall ladder. Drains are inside: no gutters or
  downpipes.
- `split_long()` triangulates every face with corners in one line, where the
  exporter's own split leaves triangles without area.
- `check_layout()` holds the storeys against the deck, the tower's place on the
  base, 20 m from the pivot in x and z, the entrance under its soffit, the
  service door clear of the piers, both slabs and the roof fittings' spacing.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 3,314 | 12,000 |
| `LOD1` | 3,282 | 4,000 |
| `LOD2` | 1,188 | 1,500 |
| `LOD3` | 500 | 500 |

The 96 window recesses and the piers' notches in every storey take most of
`LOD0`. It is far under its ceiling because window grid, panels and louvres are
texture; nothing is padded. `LOD1` differs by the fans' sides only, since all of
`LOD0` fits its ceiling. The 12 loose piers cost `LOD2` 176 triangles and
`LOD3` 128.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. At the table's
35, 70 and 120 m, 50 degrees vertical FOV; and at 76, 170 and 339 m, about 1.8,
4 and 8 times the 42.4 m height, where a consumer switching by screen size
would change tier, 75 degrees. Views front, oblique, back, rear, left and right,
each by day and at night; the second and third switch with the sun reversed at
the table's distances. Eye level, 1.7 m, off a street and a yard corner at 76,
170 and 339 m.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The fans' sides, 12 to 8. |
| `LOD1` to `LOD2` | The tower's and the ground storey's windows go flat; the service door goes flat. |
| `LOD2` to `LOD3` | The base's frame goes flat between the columns; the hatches go; the fans and the mast are three-sided. |

Mean absolute difference per pixel in the building's frame, least to most over
the six views, in 1/255:

| Switch | Light | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | --- | ---: | ---: |
| `LOD0`/`LOD1` | day | 0.0 | 0.0 |
| `LOD1`/`LOD2` | day | 0.3-1.6 | 0.2-0.8 |
| `LOD2`/`LOD3` | day | 0.3-1.6 | 0.2-0.5 |
| `LOD0`/`LOD1` | night | 0.0 | 0.0 |
| `LOD1`/`LOD2` | night | 1.2-4.9 | 0.4-2.9 |
| `LOD2`/`LOD3` | night | 0.7-2.7 | 0.4-1.6 |

By day the frame's mean light moves by at most 1.4 % at any switch. From eye level
the pairs differ by 0.2/255 or less.

- Every tier keeps the base's step, the set-back with its columns and slab, the
  canopy, the piers as geometry, the plant floor, its letters, the fans and the
  mast. Windows keep their places and their rooms on every tier.
- **Night:** the lit light in the frame rises by up to 5 % at the second switch,
  most from the rear and above, since flat windows lose the shade of their
  heads; by up to 1.3 % at the third.
- Limits of the switches: at 70 m the window reveals' shadows go in high sun. At
  120 m from above the hatches vanish.

## Interior geometry

No buried partitions. The validator marks as hidden 34 triangles on `LOD0`, 26
on `LOD1`, 80 on `LOD2` and 46 on `LOD3`: the undersides of the roof fittings
and, on the far tiers, the backs of the piers 0.02 m from the walls. They are
kept: joining the piers would cut the walls' quads at every storey.

## Known simplifications

- Window grid, panel joints, vents, louvres, door furniture, soffit boards and
  lamps are in the textures.
- The letters are painted with 0.10 m of relief on the plant floor's sheet, not
  modelled. They stand on the street side only.
- All four tower sides share one band of two bays, shifted and mirrored from
  storey to storey.
- No handrails, blinds, flags, house number, cables or rooftop rails.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

- **Density: 71.1 texels/m on the facade, a deviation from 64:** 1,024 px hold
  exactly two bays, so the band tiles in U on the piers' axes. In V a storey is
  235 rows, 71.2 texels/m. Other deviations: columns 60, fascias 56, tower piers
  37 (one strip for the full height), service bay 34, roof sheet and letters
  32, set-back's slab 35.5, roofs about 8 to 15 on `LOD0`, the last tier's base
  bays 10.4.
- **Layout:** the tower's band at the foot, wrapping in U and V, with 12 px
  gutters that carry its opposite end; the pier strip lying over it; then the
  ground, lobby, second-storey, fascia, entrance, plant and soffit regions,
  slabs, roofs and flat patches; the map is in `facade_atlas.py`.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the rest last.
- **Far bays:** `far_bays()` resamples the two base bays `LOD3` shows from the
  finished near regions, in linear light, so albedo, ORM and mask agree with the
  nearer tiers. Their normal map is flat.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** the metal grid's posts 45 mm and rails 30 mm
  over the panels, sashes 12 mm, joints 8 to 10 mm deep, the stone base 20 mm,
  sheet ribs 35 mm, letters 100 mm, washed concrete about 1 mm.
- **Weathering:** `scripts/weathering.py` at the moderate level: runs down the
  piers and fascias, soil on the stone base and the slabs, faded sheet. The
  tower's band takes noise only, since it repeats at every storey.
- **Mip review:** `review_atlas_mips.py` level 2 on `LOD1` at 70 m, 3 on `LOD2`
  at 120 m, 4 on `LOD3` at 240 m, oblique and rear, every colour by day, and the
  default at night at levels 3 and 4. No colour from a neighbouring region and
  no moire from the metal grid. The levels are harsher than use: at 240 m, 50
  degrees, a metre is about 5 px, so `LOD3`'s base bays need about level 1. At
  level 4 they blur to stains and the letters go soft, while piers, window
  bands and the base's step still read.

## Glazing treatment

`glazing.rooms()` on the finished albedo, two or three neighbouring lights to a
room so the glass reads as offices: the validator measures **sRGB 59 (linear
0.040)** in all four variants, 0.29-0.35x the trim round it. Roughness 0.08,
metallic 0. The glass is the darkest thing on the facade, the sheet between the
windows next.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask. One
restrained treatment a building, as befits a tower:

| Variant | Piers and base | Sheet between the windows |
| --- | --- | --- |
| `pale_bronze` (default) | pale concrete | bronze brown |
| `brown_aggregate` | brown washed aggregate | warm graphite |
| `grey_green` | grey concrete | grey green |
| `light_graphite` | near-white concrete | graphite |

Frames and the plant floor's sheet follow the sheet's colour. Stone base,
soffit, roofs, slabs and letters keep theirs.

## Night lighting

- **Mask:** `toimistotorni_pilari_sokkeli_emission.png`, shared by every tier
  and colour: every window and the entrance glass in neutral grey by
  `glazing.night_rooms()`, joined to rooms as by day.
- **Other luminous regions**, tinted: the letters VAKUUTUS on the plant floor
  (255, 236, 192) and two lamps a bay in the soffit and the canopy
  (255, 234, 188). They share the mask's one control.
- **Reference lit factor:** linear (1.0, 0.90, 0.76).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows share the band, so no
  storey, room or the sign can be lit by itself.
- **`variants.png`:** four colours at `LOD0`, day above night at the reference
  factor, camera and exposure fixed. Light on the ground in the night row is
  the preview's bounce, simulated; spill is the consumer's.
- **Pending in the consumer:** distant filtering under emission, switches when
  lit.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier.

Traced in all four GLBs: one mesh, one opaque material; base colour the default
albedo; metallic-roughness and occlusion the ORM; the normal map at scale 1;
the emission bound with factor zero; external images only. The texture sampler
must repeat: the tower's band and `LOD3`'s mirrored bays run past U = 1.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/toimistotorni_pilari_sokkeli.model.json`:

- **footprint:** the base's wall outline, x -18.00 to 18.00, z -11.70 to 9.90,
  across the open set-back;
- **storeys:** gross areas, 716.0 m2 at 0 (without the set-back), 777.6 m2 at
  4.50 and 414.7 m2 on each of the eight above; none for the plant floor;
  **dwellings** 0;
- **doors:** `entrance` (main) at x -7.20, z 9.90, facing `+Z`, and `service`
  at x 5.40, z -11.70, facing `-Z`, both floor 0.02 m, storey 0. The entrance's
  threshold is on the wall line; the leaves stand 1.50 m behind it.

Rebuild:

```bash
cd buildings/commercial/toimistotorni_pilari_sokkeli
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL and 0 WARN on the committed tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- Every separate solid of every exported tier closed, wound one way, facing
  outward and without a triangle of no area.
- The six views, a second aerial, and views of the entrance, the open corner,
  the facade, the service door, the roof and two sides from eye level.
- The LOD pairs above, by day, at night and from eye level; the mip stress set
  in every colour; every colour at `LOD0` by day and night; the tower between
  `pistetalo_tiilinauhat` and `toimistotalo_ribbon_window` at 150 and 400 m.
- After the first views the sheet between the windows was darkened toward the
  glass, so the fields join between the piers, the gravel got its true scale,
  and every other base bay was mirrored. After the first LOD pairs `LOD3`'s base
  bays were separated and its ground piers closed, and the fans and the mast
  were kept on it. The brown aggregate was muted.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the louvres
  and the sheet's ribs are the finest patterns.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
