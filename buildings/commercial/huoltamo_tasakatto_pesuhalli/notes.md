# huoltamo_tasakatto_pesuhalli

## Style brief

A small Finnish roadside filling station (*huoltamo*) of about 1975-1989,
all in one model: a low flat-roofed shop and cafe with a deep dark fascia and
a front glazed from a low base nearly to the soffit, a taller one-bay wash
hall at its left end, and before them a thin flat canopy on four columns over
two pump islands. Painted light brick, one dark sheet colour for every
fascia. The signs are generic words: `HUOLTAMO` (service station) on the
canopy, `KAHVIO` (cafe) on the shop, `PESU` (wash) on the hall. The shop has
to read from the street past the pumps: goods, posters, a cafe counter and
pendant lamps stand behind its glass. A generic composite of its type and
period, with no brand, emblem or chain's pair of colours.

## Category and secondary use

`commercial/`. A filling station with a shop and cafe; secondary use a
one-bay vehicle wash.

## Hero/landmark status

Ordinary building, no budget exception.

## Footprint

Plan bounds of `LOD0` **18.0 x 26.5 m** (x ±9, z ±13.25), height 5.6 m (the
chimney). What stands on the ground, as corners (x, z) in the exported frame,
`+Z` toward the street:

| Part | Outline | Height (m) |
| --- | --- | ---: |
| Shop with the wash hall (the sidecar's `footprint`) | (-9, -3.25), (7, -3.25), (7, -11.25), (-3, -11.25), (-3, -13.25), (-9, -13.25) | 3.6 shop, 4.6 hall |
| Island A, nearer the shop | (-2, 2.75), (6, 2.75), (6, 3.75), (-2, 3.75) | 0.15 |
| Island B, toward the street | (-2, 9.75), (6, 9.75), (6, 10.75), (-2, 10.75) | 0.15 |
| Gas cage | (5.3, -3.23), (6.5, -3.23), (6.5, -2.57), (5.3, -2.57) | 1.5 |
| Air and water cabinet | (-2.975, -3.23), (-2.475, -3.23), (-2.475, -2.95), (-2.975, -2.95) | 1.3 |
| Wall ladder's rails, behind the shop | (-0.75, -12.03), (-0.25, -12.03), (-0.25, -11.97), (-0.75, -11.97) | 4.6 |

Each island's outline holds everything on it: two columns 0.25 m square at
x = -1.6 and 5.6, two pumps 0.9 x 0.6 m, 1.7 m high over the kerb, at
x = -0.6 and 4.6, and a bin 0.4 m square at x = 2.0. The canopy, x -5 to 9
and z 0.25 to 13.25, touches the ground only through its columns.

The sidecar's footprint takes one ring, so it states the shop with the hall;
the islands, the cage, the cabinet and the ladder are listed here alone.

## Story height

One storey. The shop's roof edge is at 3.6 m, its deck at 3.45 m, its soffit
at 2.8 m. The wash hall is 4.6 m high, for its 3.0 m door and a band in line
with the canopy, whose soffit is at 4.0 m and top at 4.65 m.

## Door leaf height

- **Entrance:** a glazed leaf 1.0 x 2.1 m in a 1.2 m frame, a transom light
  over it up to the shop front's head at 2.7 m.
- **WC door,** right side, and **service door,** rear: plain leaves
  1.0 x 2.1 m in 1.1 x 2.15 m openings.
- **Wash door:** a closed sectional door 3.0 x 3.0 m with a row of lights.

## Window sills

- **Shop front and its return round the corner:** foot 0.30 m on the concrete
  base, head 2.7 m, glazed to the floor in effect.
- **Windows** of the shop's side and rear and the hall's long side: 1.5 x
  1.35 m, sill 1.35 m, head 2.7 m, in line with the shop front's. High, for
  store rooms and a wash bay, and below the 1.4 m limit.

## Eave overhang

The shop's roof slab projects **0.6 m** on its three free sides, its fascia
0.8 m deep. The hall has none: its band stands flush in the wall plane.

## Construction

The hall, the shop, the shop's roof slab, the chimney, the vents and the wall
ladder are unioned into one closed solid; the canopy, columns, islands,
pumps, sign bars and bins into a second (`asset_build.union()` with
`snap=asset_build.SNAP`). The gas cage, the air cabinet and the hoses are
closed solids of their own, 0.02 m or more clear of everything.

- **Shop front:** a brick pier, two lights of 1.175 m, the entrance, four
  lights of 1.425 m, a 0.20 m corner post, and two more lights round the
  corner. One recess 0.15 m deep that comes down to the ground at the door.
- **Roofs:** felt on sunk decks behind a 0.25 m rim, inside drains, so no
  gutter and no downpipes. The canopy's felt falls to a sheet-lined gutter
  with two drains along its middle.
- **Canopy:** a slab 0.65 m thick, never a block: its ribbed soffit is a
  face at 4.0 m on every tier. The soffit and the roof are each drawn once
  for half the canopy and mirrored about its long middle line; a seam holds
  the halves apart in the coplanar cleanup.
- **Sign bars:** a 1.575 m bar out from each column over its own pump, 2.6 to
  2.9 m up, inside the island's outline. A bar from column to column would
  hide `KAHVIO` from a street-level eye.
- **Chimney:** 0.8 m square, open, its flue 1 m deep.
- **Access:** a wall ladder on the shop's rear wall in the fascia's metal
  (`scripts/roof_safety.py`). Flat roofs need no roof ladder or walkway.
- **Floors:** `scripts/door_floor.py`'s slab, top 0.02 m, in all four doors.

### Lanes

Four open ways, in the sidecar as passages, 4.0 m clear, nothing inside them
on any tier. `check_lanes()` clips every triangle of every tier against them.

| Id | Mouth (x, z) | Direction | Width | Length | Far end |
| --- | --- | --- | ---: | ---: | --- |
| `lane_shop` | (9, 0.5) | -X | 4.5 | 18.0 | open |
| `lane_middle` | (9, 6.75) | -X | 6.0 | 18.0 | open |
| `lane_street` | (9, 12.0) | -X | 2.5 | 18.0 | open |
| `wash_bay` | (-6, 13.25) | -Z | 3.0 | 16.5 | the wash door |

`lane_street` is as wide as the plan bounds let it be; about 3.5 m wants to
stay free on the ground there, past the canopy's edge. Paving, kerbs, painted
lines and a price sign are not part of the model.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 1,612 | 12,000 |
| `LOD1` | 1,328 | 4,000 |
| `LOD2` | 898 | 1,500 |
| `LOD3` | 500 | 500 |

The building is a few plain boxes under flat roofs, so it stays far under
its ceilings; the ladder and the hoses take the largest shares of `LOD0`.
`LOD3` uses its whole ceiling on the sunk roofs, the ladder's rails and the
four pumps, which would otherwise be seen going.

## LOD review

Review camera: perspective, 1920x1080, faces culled from behind. 50 degrees
vertical FOV at 35, 70 and 120 m; 75 degrees at 48, 106 and 212 m, 1.8, 4 and
8 times the 26.5 m depth, where a consumer switching by screen size would
change tier. Views front, oblique and rear in noon and reversed sun, at 75
degrees also by night; and a street-level eye, 1.6 m up, at the 75-degree
distances by day and night.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The ladder's rungs and the hoses thin. |
| `LOD1` to `LOD2` | The hoses go, the pumps become plain boxes with the same drawing, the ladder thins again. |
| `LOD2` to `LOD3` | Openings lie flush, the ladder keeps only its rails, the hall's long side is one small drawing, and every part is a solid of its own 0.02 m clear of the next. |

Mean difference between the pair over the asset's crop, of 255, and the share
of its pixels off by more than 40:

| Switch | 50 degrees | 75 degrees | Street-level eye |
| --- | --- | --- | --- |
| `LOD2`/`LOD3`, day | 0.15-0.31, at most 0.20 % | at most 0.17, 0.00 % | 0.17, 0.01 % |
| `LOD2`/`LOD3`, night | not rendered | at most 0.29, 0.06 % | 0.17, 0.02 % |

The two nearer switches differ less than that. The far tiers were compared in
the other three colours too, with the same result. No distance override.

## Interior geometry

No buried partitions. The validator's hidden-surface test marks two triangles
on `LOD0` to `LOD2`, the back of the air cabinet 0.02 m off the wall, and 41
on `LOD3` (66 m2 of them vertical): the closure faces between solids that
stand 0.02 m apart there, such as the shop's lid under its roof slab and the
walls between shop and hall. They are kept: joining the parts costs more
triangles than the tier has.

## Known simplifications

- Brick, sheet joints, mullions, the soffit's ribs and lamps, the pumps'
  panels and displays, the door's sections and all lettering are in the
  textures.
- Goods, posters, counter and lamps behind the glass are painted on it.
- The pumps are generic, their displays blank; they show no prices.
- The gas cage is an opaque box with its bars and bottles painted on.
- The canopy's drains have no visible pipes: they run inside the columns.
- The roofs' lightning protection and aerials are left out.
- `LOD2` and `LOD3` have no hoses, `LOD3` no rungs.

## Texture set

One 1024 atlas. Seven PNGs, all 1024 x 1024: four albedos and one shared ORM,
normal map and emission mask.

| Region | Density (texels/m) |
| --- | ---: |
| Walls, fascias, signs, shop front, doors, windows, cage, cabinet, slabs | 64 |
| Pumps | 96 |
| Pump islands' tops | 40 |
| Canopy's soffit | 32 |
| Canopy's roof | 24 |
| Shop's and hall's roofs | 20 |
| `LOD3`'s hall side | 12 |

- **Deviations:** the large plain surfaces overhead and on the roofs are
  sparser so that one sheet holds them, the pumps denser as they are seen
  close. The soffit and the roofs are drawings, not tiles, with their lamps,
  drains and joints in place.
- **Layout:** six bands that tile in U (wall, three fascias, kerb, metal), the
  unique regions packed above them by `pack()`; `facade_atlas.py`'s docstring
  has the map. `check_regions()` fails the bake on an overlap. `atlas.pad()`
  fills the gutters last.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** sheet joints -6 mm, frames 30 mm, door
  leaves 45 mm, soffit ribs 35 mm, letters 50 mm, brick faces from
  `scripts/brickwork.py`.
- **Weathering:** `scripts/weathering.py` at the moderate level: splash at
  the base, runs down the fascias, blotches on the felt, spots round the
  drains and the pumps.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD0` and
  `LOD3` at 30 m, and from the forecourt by day and night: no leaks between
  regions. The signs stay legible at level 3 and not at level 4.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures **sRGB 55
(linear 0.035)** in all four variants, 0.26-0.28x the trim round it.
Roughness about 0.08, metallic 0. Inside the Style Direction band.

The shop front is a shopfront by brief: shelves with goods, four posters, two
paper banners, the counter, pendant lamps and strip lights are painted over
its glass as part of the lit room, lighter than the glass and at roughness
0.10. The glass between them stays in the band.

## Variant list

Four, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Brick | Fascias, doors, pump heads |
| --- | --- | --- |
| `brown_cream` (default) | cream | dark brown |
| `burgundy_grey` | light grey | muted burgundy, grey doors |
| `olive_cream` | cream | dark olive |
| `graphite_white` | off-white | graphite |

One dark colour to a building with pale letters, so none of them pairs two
signal colours as a chain does.

## Night lighting

- **Mask:** `huoltamo_tasakatto_pesuhalli_emission.png`, shared by every tier
  and colour: all glazing, the entrance and the wash door's lights in neutral
  grey by `glazing.night_rooms()`.
- **Luminous fixtures,** about 40,800 coloured pixels: the three signs'
  letters (255, 232, 196), the sign bars (250, 228, 190), the soffit's lamps
  (222, 238, 255) and the strip lights, goods, posters and lamps behind the
  shop's glass in tints of their own. They share the mask's one control.
- **Reference lit factor:** linear (1.0, 0.92, 0.80).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building; no lamp, sign or window can be
  lit by itself.
- **`variants.png`:** four colours at `LOD0`, day above night at the
  reference factor. Light on the ground in the night row is the preview's
  bounce, simulated; spill, the forecourt's lighting included, is the
  consumer's.
- **Checked here:** off and on, on reimported tiers, at the switches.
- **Pending in the consumer:** its own emission control and distant filtering
  under emission.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier.

Checked by the validator on all four tiers: one mesh, one material slot;
external images only; the emission bound and default off; the normal map
bound at scale 1.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/huoltamo_tasakatto_pesuhalli.model.json`:

- **footprint:** the shop with the hall (Footprint);
- **storeys:** one, 140 m2: the shop 80, the hall 60; **dwellings** 0;
- **doors:** `entrance` (main) at (0.5, -3.25) and `wash` (vehicle) at
  (-6, -3.25), both facing `+Z`; `wc` (service) at (7, -8) facing `+X`;
  `service` at (5, -11.25) facing `-Z`; every floor at 0.02 m;
- **passages:** the four of Construction, Lanes.

Rebuild:

```bash
cd buildings/commercial/huoltamo_tasakatto_pesuhalli
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN on the committed files.
- `check_layout()`, `check_regions()` and `check_lanes()` pass.
- Every solid of every exported tier: closed, consistently wound, positive
  signed volume, 0.02 m or more from its neighbours. Every exported tier
  clipped against the four lanes: nothing inside them, the soffit at 4.000 m.
- The six views, aerials off two corners, street-level views from three
  sides, a driver's view under the soffit, views of the shop, by day and
  night, 1.8 m figures at the doors.
- The LOD pairs above and the mip stress set.
- After the first views the shop front lost its brick sill for a low dark
  base, its framing ran up to the roof slab, the cafe's counter and the
  banners were added, the canopy's roof went from sheet to felt, and `LOD3`
  got its sunk roofs and the ladder's rails back.

Pending, outside this repository:

- Consumer import, LOD switching and emission control; the passages under
  the canopy with its vehicles.
- Consumer mip generation, compression and anisotropic filtering; the
  soffit's ribs are the finest pattern.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
