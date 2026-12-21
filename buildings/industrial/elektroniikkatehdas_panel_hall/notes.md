# elektroniikkatehdas_panel_hall

## Style brief

A Finnish electronics plant (*elektroniikkatehdas*) of about 2015-2025: a
clean assembly hall with its offices at the street. A generic composite of
the type, not a portrait of any one plant.

- **The hall, 30 x 18 m, five bays by three:** smooth level steel sandwich
  panels in 1.2 m rows on a low concrete plinth, hairline joints between the
  rows, upright joints only on the 6 m column lines under a narrow cover
  strip. High strip windows in two bays of the front and two of the left
  side, otherwise blank; a flat roof behind a low parapet with a dark
  coping.
- **The office, 12 x 9 m, at the front left,** 3 m out of the hall's front:
  two storeys in dark upright profiled sheet with ribbon windows, its right
  front corner glazed at the ground round the entrance under an
  accent-coloured box canopy that comes down on a blade.
- **The roof is dense and technical:** a plant storey in the office's sheet
  with louvred openings, six pale condensers, five square cowled exhausts,
  four round fans, a duct.
- **One truck dock** in a house of its own on the right-hand side, nearer
  the rear, with a shelter, a small roof and a steel stair to a side door;
  a goods door at grade beside it.
- **The sign** ELEKTRONIIKKA in separate letters on the hall's front.

From 50-150 m it should read as new, clean and technical: not a warehouse
(a real office front, dense roof plant, a single dock) and not the precast
machine works of the 1970s-80s.

## Category and secondary use

`industrial/`. Secondary use: the plant's own offices, two floors at the
front left.

## Hero/landmark status

No. Ordinary ceilings, a 1024 atlas, no budget exception.

## Footprint

**33.55 x 22.93 m** over everything (x -15.05 to 18.50, y -11.60 to 11.33 in
the build frame), 9.9 m high. Limit set for the asset: 34 x 23 m.

- **Walls:** the hall 30 x 18 m (y -7.5 to 10.5), the office 12 x 9 m of
  which 3 m stand in front of the hall, the dock house 2.5 x 4.2 m on the
  right-hand wall (y 5.4 to 9.6).
- **Outside the walls:** the entrance canopy and its blade (1.1 m to the
  front), the dock house's roof (1.0 m past the dock's face) and its shelter
  (0.45 m), the stair to its side door (2.62 m along the hall's wall), the
  caged ladder (0.83 m to the rear), the copings (0.05 m).

`check_layout()` holds the 34 x 23 m limit.

## Story height

- **Office:** floors at 0.0 and 3.3125 m, roof deck 6.5625 m, coping
  6.906 m: 3.31 m a storey.
- **Hall:** one storey, deck 7.0 m, coping 7.5 m (a 0.3125 m plinth and six
  panel rows of 1.198 m). A production hall with services under its roof,
  hence the height.
- **Dock house:** floor 1.2 m, walls to 4.375 m, roof slab to 4.625 m.
- **Plant storey:** deck 7.0 to 9.9 m. Machinery, not an occupied floor.

## Door leaf height

- **Entrance:** a glazed pair, leaves 0.8125 x **2.109 m**, a drawn transom
  rail and a transom light over them to the 2.75 m head.
- **Steel doors** (the rear exit, the dock's side door): leaf 0.9375 x
  **2.125 m** in a 0.0625 m frame.
- **Goods door:** sectional, 3.0 x 3.5 m, at grade.
- **Dock door:** sectional, 2.625 x 3.0 m, sill 1.2 m.

## Window sills

- **Office ribbons:** sill 0.906 m, head 2.297 m over each floor; lights
  1.1875 m wide. The heads stand a little over the leaves.
- **Hall strip windows:** 4.75 x 0.906 m, sill 4.06 m: daylight over the
  production floor, not for looking out of.
- **Sectional doors:** lights in the fourth section of five.

## Eave overhang

None. Flat roofs behind parapets, copings 0.05 m proud: the type's detail.
Inside drains, so no gutters and no downpipes; the coping's folded steel
stands in for `PIPE_STRIP`.

## Construction

Closed solids, unioned with the exact boolean (`asset_build.union()`,
`snap=SNAP`), welded, coplanar faces dissolved with UV seams kept.

- **Hall:** an L-shaped body with its deck at 7.0 m, its walls split on the
  column lines so each bay samples the atlas's 6 m bay; the parapet and the
  coping are rings set on it.
- **Office:** a box with a U of parapet and coping. The parapet's right-hand
  leg runs 0.3 m past the hall's corner along its side: ending at the corner
  it would meet the hall in one edge only.
- **Glazed corner:** an L-shaped solid cut out by `difference()`, 0.1875 m
  deep on both faces, from the slab's top at 0.02 m to 2.75 m. Its inner
  faces carry the door module and the glazing modules. A building corner
  taken away, so it stays cut on every tier.
- **Dock house, plant storey, canopy, stair:** solids set against or on the
  body. The stair has seven risers of 0.171 m, goings of 0.27 m and a 1.0 m
  landing, 1.3 m wide so the rail stands clear of the door.
- **Shared numbers** come from `facade_atlas.py`; `check_layout()` checks
  clearances of openings, roof plant, outlets, the stair and the goods door,
  the kits' own `problems()` and the plan limit.

### Openings at grade

The goods door, the exit and the glazed corner stand on 0.02 m concrete
slabs (`scripts/door_floor.py`) on every tier that keeps their recess. The
dock's two doors stand on its 1.2 m platform.

### Roof kit and handrail

- **Wall ladder:** on the rear wall at x = -6, 8.5 m, caged from 2.5 m
  (`roof_safety.py`, lean kit). A flat deck needs only the ladder.
- **Handrail** (`handrails.py`, lean kit): on the right going up the dock
  stair, the yard side, level along the landing.

### LOD3's plant

The plant storey, exhausts and condensers are separate closed boxes standing
2 mm clear of the deck, so they cut nothing. Parapet and coping are one
solid, the coping leaning out from the wall face.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 2,350 | 12,000 |
| `LOD1` | 2,054 | 4,000 |
| `LOD2` | 1,386 | 1,500 |
| `LOD3` | 498 | 500 |

Where they go, by position (approximate):

| Part | `LOD0` | `LOD1` | `LOD2` | `LOD3` |
| --- | ---: | ---: | ---: | ---: |
| Roof plant | 803 | 751 | 517 | 108 |
| Ladder and cage | 482 | 306 | 156 | 24 |
| Dock house, stair, rail | 324 | 324 | 176 | 66 |
| Hall walls | 283 | 227 | 134 | 80 |
| Decks (cut by the plant) and ground | 227 | 220 | 179 | 50 |
| Office and canopy | 169 | 170 | 168 | 117 |
| Copings and parapets | 62 | 56 | 56 | 53 |

A plain box of a building with a busy roof: in line with the machine works
in the catalog. `LOD0` and `LOD1` are far under their ceilings because the
walls are flat by design.

## LOD review

Review camera: perspective, 1920x1080, 50 degrees vertical FOV, at the
table's switches, 35, 70 and 120 m; and 75 degrees at 61, 136 and 272 m,
1.8, 4 and 8 times the 33.55 m length, where a consumer switching by screen
size would change tier. Views front, oblique, rear and right, with back,
left and grazing at 61 and 136 m; noon, reversed sun and night.

| Switch | What changes |
| --- | --- |
| `LOD0` to `LOD1` | The ladder's rungs and the cage thin, fans go from 10 to 8 sides. |
| `LOD1` to `LOD2` | The hall's strip windows go flat (0.10 m), the dock's bumpers, lip and stair posts and the handrail go, condensers stand on the deck, fans have 6 sides. |
| `LOD2` to `LOD3` | Openings go flat but the glazed corner; the fans, the duct, the ladder's rungs and cage hoops go; condensers become two rows with painted gaps; exhausts become plain boxes; the stair becomes a sloping plate; the dock's shelter becomes a box with the door on its face; the dock's side door is left out. |

Pixels changed by more than 12/255 between the pair, of 2.07 million, noon:

| Switch | Table's distance, 50 degrees | Screen-size distance, 75 degrees |
| --- | ---: | ---: |
| `LOD0`/`LOD1` | 0-597 | 0-25 |
| `LOD1`/`LOD2` | 419-1,475 | 4-106 |
| `LOD2`/`LOD3` | 615-2,756 | 19-149 |

- **At 120 m `LOD3`'s simpler roof plant can be seen** if the pair is
  compared side by side: the fans flatten to the pale discs painted on the
  deck under them, the duct goes, the louvres run together. A consumer with
  triangles to spare should hold `LOD2` to about 200 m; at 272 m and 75
  degrees the pair is close to identical.
- Night windows match on every tier: `LOD3`'s sectional doors use a small
  whole-door region with its lights, so they do not go dark there.

## Interior geometry

No buried partitions; the union leaves one closed shell on the walls. The
validator's hidden-surface test marks 247 triangles on `LOD0` (0.7 m2 of
them vertical), 199 on `LOD1`, 66 on `LOD2`, 18 on `LOD3`. Sorted
by position with a ray test of the same kind, they are closure faces,
deliberately kept: the undersides of the condensers, the duct, the exhausts'
cowls and the fans' caps, small faces of the ladder kit turned to the wall,
and on `LOD3` the undersides of the boxes 2 mm over the deck.

## Known simplifications

- The profiled sheet, panel joints, cover strips, window frames, sectional
  doors, louvres, condenser coils and fans are in the textures.
- The condensers' pipework and the roof's lightning protection are left out.
- The sign's letters are painted, with relief in the normal map.
- `LOD3` has no side door on the dock house: a dark leaf on dark sheet.
- The hall's strip windows show their recess's shade in the texture too, so
  the flat tiers need no other art.

## Texture set

One 1024 atlas: 64 texels/m on the walls. Six PNGs, all 1024 x 1024: three
albedos and one shared ORM, normal map and emission mask.

| Region | Density (texels/m) |
| --- | ---: |
| Two 6 m bays, sheet, coping and plinth bands, windows, doors, sign | 64 |
| Louvres | 48 |
| Condensers, exhausts, fans' sides | 40 |
| Dock house's concrete base | 32 |
| Fan caps | 30 |
| `LOD3`'s whole sectional door | 16 |
| `LOD3`'s condenser rows | 12 |
| Roof plan | 8 |

- **Deviations** are all on the roof, on the dock's base or for the far tier
  only. The roof plan is one region for the whole roof, so its laps, outlets
  and shade at the plant's feet stand where the mesh does.
- **Layout:** two bays and the plan at the foot, three bands that tile in U,
  unique regions and patches at the head; the map is in `facade_atlas.py`'s
  docstring. `check_regions()` and `check_bands()` fail the bake on an
  overlap or a wrong size. `atlas.pad()` fills the gutters last.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** sheet ribs 25 mm at a 0.2 m pitch, panel
  joints -6 mm, cover strips 12 mm, letters 30 mm, frames 20 mm, sashes
  30 mm, sills 20 mm, laps 3 mm.
- **Weathering:** `scripts/weathering.py`, kept light for a new building:
  splash at the plinth, thin grime, spots round the outlets.
- **Mip review:** `review_atlas_mips.py` levels 2 at 70 m, 3 at 120 m (day,
  night) and 4 at 272 m: no colour leaks at the roof, copings or accent. The
  whole-atlas test blurs the far tier's condenser rows and door far more
  than a sampler would, as their own density is low.

## Glazing treatment

`glazing.rooms()` on the finished albedo: the validator measures
**sRGB 51 (linear 0.029)** in all three variants, 0.25-0.27x the trim round
it. Roughness 0.086 (median), metallic 0. Inside the Style Direction band,
no departure.

## Variant list

Three, colour only, on the same geometry, ORM, normal map and mask:

| Variant | Hall | Office, dock house, plant storey | Accent |
| --- | --- | --- | --- |
| `white_graphite` (default) | off-white | graphite | teal |
| `silver_blue` | silver grey | dark blue | burnt orange |
| `sand_graphite` | warm light sand | graphite | dark red |

One coherent scheme to a building. The accent is only on the canopy, the
dock's roof edge and its shelter's cheeks.

## Night lighting

- **Mask:** `elektroniikkatehdas_panel_hall_emission.png`, shared by every
  tier and colour: the office ribbons, the glazed corner and its doors, the
  hall's strip windows, the lights in the sectional doors and the steel
  doors' vision panels, in neutral grey by `glazing.night_rooms()`.
- **The sign** is lit too, its letters in cool white (188, 220, 255): the
  mask's only coloured pixels, 14,525 of them, which the validator reports
  as luminous fixtures. It shares the mask's one control.
- **Reference lit factor:** linear (1.0, 0.94, 0.84), neutral white office
  and assembly lighting.
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor per placed building. Windows share regions, so no
  window, and not the sign alone, can be lit by itself.
- **`variants.png`:** three colours at `LOD0`, day above night at the
  reference factor. Light on the ground in the night row is the preview's
  bounce, simulated; spill is the consumer's.
- **Pending in the consumer:** off/on on reimported tiers, distant filtering
  under emission, switches when lit.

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

The facts sidecar `export/elektroniikkatehdas_panel_hall.model.json`:

- **footprint:** the outer wall faces of hall, office and dock house;
- **storeys:** the ground, 586.5 m2 with the dock house, and the office's
  upper floor at 3.3125 m, 108 m2; **dwellings** 0;
- **doors:** `entrance` (main, front), `goods` (vehicle, right, at grade),
  `dock` (vehicle, right, floor 1.2 m), `dock_side` (service, facing the
  front, floor 1.2 m) and `exit` (service, rear). The dock's two state no
  storey: the 1.2 m platform is not one.

Rebuild:

```bash
cd buildings/industrial/elektroniikkatehdas_panel_hall
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL. One WARN: `source.dirty`, the sidecar
  being written from an uncommitted tree.
- `check_layout()`, `check_regions()` and `check_bands()` pass.
- The six views with faces culled from behind, aerials off both corners,
  eye views at the entrance and the dock, a street view, 1.8 m figures at
  the doors.
- The LOD pairs above, day and night; all three colours at `LOD0` and
  `LOD3`; the mip stress set.
- After the first views the window frames, louvres and roof were lightened,
  the roof's dirt reduced and the exhausts painted pale: they sank into the
  dark sheet and the roof.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the
  louvres are the finest pattern, and show moire at 120 m here.
- Performance in a representative scene.
- A truck driven to the dock on a real lot.

## Tooling versions

- **Blender 5.3.1** (hash `6dba84d904e6`, built 2026-12-13), headless. A
  known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the bake.
