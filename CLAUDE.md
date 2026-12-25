# Metrum Models — CLAUDE.md

## Project Overview

Standalone AI-assisted 3D asset-authoring repository. An AI agent drives a
local Blender through an MCP (Model Context Protocol) server: it interprets
reference imagery, issues `bpy` operations, checks viewport renders, and
iterates toward game-ready meshes.

Output: exterior building shells (massing, roofline, facade texture), props
(street furniture, lighting, boundary pieces, plinth storey pieces), road
vehicles, garden plants and ground tiles, with colour/material variants that
share geometry where appropriate. No interiors, rigging or animation: a vehicle's
wheels and lamps are moved and lit by the consumer from ids in its mesh
(Vehicles), and a plant is swayed from weights in its mesh (Vegetation).

The repository has its own git history, licence and workflow, and depends on no
other project's source, tooling, files or directory layout. Its primary
consumer is Metrum Rise; the coordinate conventions and budgets below match
that pipeline without depending on it.

## Style Direction

### How to apply this guidance

- **Hard requirements:** exterior-only assets, coordinates and pivots, required
  LODs, material and texture formats, licensing, export validation.
- **Art-direction defaults:** scale, palette, detail allocation. An exception
  needs documented views at the intended distances and must stay within the
  applicable ceilings.
- **Performance budgets are provisional.** Ceilings are authoring limits, not
  runtime acceptance. Changing them requires representative consumer-workload
  evidence.
- **Asset-specific lessons belong in that asset's `notes.md` or code**, not
  here. Construction techniques described here are examples unless stated as
  requirements.

### Visual target

Semi-realistic and grounded: legible silhouettes and believable proportions, so
building type, density and wealth read at normal play-camera distance.
Weathered, physically plausible materials with convincing light response.
Quality comes from texture and material craft within the Output Contract
budgets; style ambition never raises a ceiling.

- **Proportions over polycount.** Texture repeated shallow detail (window trim,
  brick coursing, panel seams). Model massing, opening depth, and features that
  visibly change the silhouette or lighting at intended distances. Thresholds
  are in Geometry and Construction; map roles in Texture Requirements.
- **Story height: ~3.0–3.3 m per floor**, the same across styles, so 4- and
  6-storey buildings read correctly side by side. Deviate only for an authored
  reason (e.g. a taller retail ground floor) and record it in `notes.md`.
- **Doors anchor human scale and do not stretch with storeys.** Door leaf
  **2.0–2.4 m**, up to ~2.6 m for a ceremonial civic entrance. A taller opening
  needs a **fanlight or transom above the leaf**, with a drawn or modelled
  transom line so the leaf height stays readable. Consumers may scale a building
  by matching its doors to characters, so an oversized door silently rescales
  the whole asset against the rest of the catalog.
  - Size windows against the door: a sill above ~1.4 m reads as chest-high.
  - **Fewer, larger windows.** On short walls (gable ends, porches, dormer
    fronts) prefer one large window per storey to two smaller ones side by
    side; a gable carries one window downstairs and one upstairs, besides any
    door. An entrance gable, with the front door centred on its ground
    storey, may instead carry one window on each side of the door, mirrored
    about it: the door splits the storey, so the three read as a door between
    flanking windows, not as a pair. Long walls are the exception and may
    carry several.
  - Props, vehicles and plants have no doors to scale by; check them
    against a 1.8 m standing figure instead.
- **Material palette:** muted, realistic brick, stucco, concrete, weathered
  wood, glass, metal trim, with believable baked wear and grime
  (`scripts/weathering.py`, Texture Requirements). No flat, clean,
  saturated "toy" colours, and no photoreal decay that suggests abandonment.
  Applies to every class; a vehicle's painted panels are neutral grey, and
  the consumer paints them (Vehicles).
- **ORM (occlusion/roughness/metallic) is required for every asset.** Roughness
  separation between glass, concrete and metal trim carries much of the realism
  at this budget.
- **Glass is an opaque, closed-shell approximation:** neutral to slightly cool,
  low-saturation, nonmetallic.
  - **Base colour sRGB 45–70 per channel** (linear ~0.02–0.06), **never
    brighter than the trim or casing around the opening.** Glass that measures
    brighter than its casing is the usual symptom of getting this wrong.
  - **Roughness 0.05–0.12**, metallic 0.
  - From outside, a window is mostly the unlit room behind it; the renderer
    adds the sky reflection from roughness and the dielectric F0, so a pale base
    colour counts the sky twice and the pane reads as glossy white paint. The
    reasoning is in `scripts/glazing.py` and the
    [glTF material model](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#appendix-b-brdf-implementation).
  - **Paint panes with `scripts/glazing.py`, not a flat fill:** call `rooms()`
    on the finished albedo, after the id/shade/AO pass. It finds panes from the
    glass mask and gives each its own level, a falloff toward the floor and a
    lit patch of far wall, so windows match across the catalog. By night,
    `night_rooms()` does the same for the emission mask (Output Contract).
  - Variation that is the *room* (per-pane level, curtains, a lit interior
    wall) is allowed in albedo. Reflections, sun highlights and fixed sky
    gradients are not (Texture Requirements).
  - Calibrate under daylight, shade and oblique views; verify in the consumer
    when available.
  - These are defaults. A brief may call for something else (shopfronts,
    mirror-glazed towers, boarded windows); record the values and the reason in
    `notes.md`.
- **Colour/material variants stay within this palette:** per-building
  diversity, not stylistic range. See Color & Material Variants — Buildings,
  Props, Vehicles and Vegetation.
- **Sign lettering is Finnish:** the generic word for the business
  (`APTEEKKI`, `PARTURI`, `KAMPAAMO`, `KIOSKI`) or a fictional name, never a
  real brand or a chain's colours. Period matters: a sign form the era did
  not have (a barber pole on a 1980s shop) dates the building wrongly.

## Target Consumer

- The eventual output is game content packs. Packaging, pack manifests and
  pack tooling belong to the consumer.
- Handoff is by files: the `.glb` tiers, the textures and the facts sidecar
  `export/<asset_name>.model.json` (Output Contract), which the consumer's
  importer reads. The sidecar states geometry and files only and names no
  consumer concept; nothing here depends on the importer.
- This document owns per-class coordinates and budgets, so authoring and checks
  do not depend on consumer tooling.

## Scope

- **Classes: buildings (exterior shells only), props, vehicles,
  vegetation and ground tiles.** No interiors, opening door/window meshes, rigging,
  animation or characters. One exception is reserved: a vehicle's optional,
  separate interior mesh (Vehicles).
- **Props v1: street furniture and lighting** (benches, bins, bollards,
  mailboxes, planters, lamp posts) and **boundary pieces** (wall runs,
  piers, gates) that the consumer assembles round a lot, and **plinth
  storey pieces** (flat base-storey panels, posts and street doors) that
  the consumer hangs under a building raised above a climbing street, and
  **yard pieces** (a grill shelter, a playhouse) that stand behind a
  house or in a housing company's yard, and **shop yard pieces** (trolleys
  and their shelter, roll cages, a pallet stack, a baler) for a shop's or a
  works' yard, and **shore pieces** (docks) that run out over the water from a
  lakeside lot, and **cemetery pieces** (rows of graves, gravestones, a
  grave candle, a water point) for a churchyard. Add signage, kiosks, shelters etc. only when work on them starts.
- **Vehicles:** cars, vans, trucks and buses in `vehicles/`, with their own
  section. The animation scope is settled: no rig; the consumer spins and
  steers the wheels and lights the lamps from ids in the mesh. The towed
  trains are the timber combination (a truck, a dolly and a trailer body)
  and the peat train, which shares its dolly; the off-road machines are a
  tractor with a peat harvester wagon, a wheel loader, a forklift, and a
  forest harvester and a forwarder (Vehicles). Other trailers, emergency and service vehicles get their rules when work on
  them starts.
- **Vegetation:** garden and yard plants (a red currant bush, an apple
  tree) in `vegetation/`, with their own section. No animation: the
  consumer sways them from weights in the mesh. Forest trees, their
  impostors and wind are the consumer's.
- **Ground tiles:** seamless textures of open ground (a freshly cut forest
  patch) in `ground/`, with their own section. Textures only, no mesh.
- **Characters stay excluded.** They need real animation, typically baked to
  vertex animation textures; decide first whether that belongs here at all.

## Tech Stack

- **Blender 5.3 or newer.** This is a floor, not a pin; newer releases are
  expected to work. The newest of the catalog's `source.blend` files are saved
  by 5.3, and Blender cannot open files saved by a newer version, so 5.3 is
  the lowest version that can work on all of them (the MCP extension itself
  installs on 5.1).
  `asset_build.check_toolchain()`, which every `build.py` calls, asserts the
  floor as `BLENDER_MIN`. Record the actual version in `notes.md`.
- **Blender MCP server addon**, bound to `localhost` only. The MCP client
  (Claude Code) issues `bpy` calls, scene queries and viewport screenshots. In
  practice: the Blender Lab "MCP" extension's local socket server, driven by a
  separate MCP server process.
- **Git LFS** for all binary assets (`.blend`, `.glb`, texture images).
- **Python libraries:** numpy, scipy and Pillow for texture generation;
  shapely is available for 2D plan work. Official Blender builds bundle their
  own Python with numpy only, so anything `build.py` imports (an asset's
  `facade_atlas.py`, `scripts/atlas.py`) imports scipy and Pillow inside the
  functions that need them, never at module level. Only numpy is imported at
  the top.
- No engine toolchain: Blender, the MCP addon, the shared `scripts/` and
  optional per-asset scripts. Code is licensed separately from art (Licensing).

## Repository Structure

```text
metrum_models/
  buildings/
    residential/
      <asset_name>/
        source.blend        # authoring file, all LOD tiers as separate objects/collections
        build.py             # required; cleaned-up bpy build, not a session transcript
        <other>.py           # optional; further scripts for this asset alone, e.g. facade_atlas.py (texture generator)
        export/
          <asset_name>_lod0.glb
          <asset_name>_lod1.glb
          <asset_name>_lod2.glb
          <asset_name>_lod3.glb
          <asset_name>_albedo_<variant>.png   # one per colour/material variant, always named, e.g. _albedo_red_brick.png
          <asset_name>_orm.png                # required; shared by all variants (_orm_<variant>.png only if a variant changes the pattern)
          <asset_name>_normal.png             # required; shared likewise (_normal_<variant>.png only if the pattern changes)
          <asset_name>_emission.png           # night-lit buildings (the default for glazed buildings); see Output Contract
          <asset_name>.model.json             # required; geometry facts sidecar written by the build, see Output Contract
        notes.md             # see Notes.md & Catalog Template below — no reference material, images or prose
        preview.png          # required; LOD0, default variant, standard daytime catalog setup
        variants.png         # night-lit: day/night rows; other multi-variant assets: day row
    commercial/
      <asset_name>/           # same per-asset layout as residential/
    industrial/
      <asset_name>/           # same per-asset layout as residential/
    service/
      <asset_name>/           # same per-asset layout as residential/
    agricultural/
      <asset_name>/           # same per-asset layout as residential/
  props/
    street_furniture/
      <asset_name>/
        source.blend        # authoring file
        build.py             # required; cleaned-up bpy build, not a session transcript
        <other>.py           # optional; e.g. bench_atlas.py (texture generator)
        export/
          <asset_name>_lod0.glb
          <asset_name>_lod1.glb
          <asset_name>_lod2.glb               # optional for props, see Props
          <asset_name>_albedo_<variant>.png   # always named for its finish, even with one texture set, e.g. _albedo_green_steel.png
          <asset_name>_orm.png                # required; shared by all variants unless the pattern changes
          <asset_name>_normal.png             # optional; bound on every tier when present
        notes.md
        preview.png          # required; same standard preview setup as buildings
        variants.png         # night-lit: day/night rows; other multi-variant assets: day row
    lighting/
      <asset_name>/           # same per-asset layout as street_furniture/
    boundary/
      <asset_name>/           # as street_furniture/, plus _lod2.glb, _lod3.glb and the facts sidecar; a chain-link bay, run or gate adds _cutout_albedo_<variant>.png and _cutout_orm.png
    plinth/
      <asset_name>/           # as street_furniture/ but _lod0.glb only, plus _normal.png, _emission.png on glazed pieces and the facts sidecar
    yard/
      <asset_name>/           # as street_furniture/, plus the recommended _lod2.glb, a required _normal.png and the facts sidecar; a trampoline's or a football goal's net adds _cutout_albedo_<variant>.png and _cutout_orm.png
    shop_yard/
      <asset_name>/           # as yard/; no cutout
    shore/
      <asset_name>/           # as street_furniture/, plus _lod2.glb, _lod3.glb, a required _normal.png and the facts sidecar
    cemetery/
      <asset_name>/           # as shore/; a grave candle adds _emission.png
  vehicles/
    car/
      <asset_name>/
        source.blend        # authoring file; each tier's pieces in <asset_name>_parts, wheels with the origin at the wheel centre
        build.py             # required; the parts, their ids and facts() for vehicle_build.VehicleAsset
        <other>.py           # required texture generator, e.g. car_atlas.py; also writes glass_texels.png
        export/
          <asset_name>_lod0.glb               # ... _lod3.glb, all four; ids in COLOR_0, see Vehicles
          <asset_name>_albedo_<variant>.png   # plain, and any livery
          <asset_name>_orm.png                # required
          <asset_name>_emission.png           # required: lit lenses and the lit cabin
          <asset_name>_normal.png             # optional
          <asset_name>_interior.glb           # reserved, optional; not built yet
          <asset_name>.model.json             # required; version 3, kind vehicle
        glass_texels.png     # required; the atlas's glass texels for the validator, not shipped
        notes.md
        preview.png          # required
        variants.png         # day/night rows
    van/
      <asset_name>/           # same per-asset layout as car/
    truck/
      <asset_name>/           # same per-asset layout as car/
    bus/
      <asset_name>/           # same per-asset layout as car/
    timber_truck/
      <asset_name>/           # same per-asset layout as car/
    timber_dolly/
      <asset_name>/           # same per-asset layout as car/
    timber_trailer/
      <asset_name>/           # same per-asset layout as car/
    peat_truck/, peat_trailer/, tractor/, harvester_wagon/, wheel_loader/, forklift/, harvester/, forwarder/
      <asset_name>/           # same per-asset layout as car/; a wheel loader's, a harvester's and a forwarder's sidecar is version 5, a forklift's 6
  vegetation/
    shrubs/
      <asset_name>/
        source.blend        # authoring file
        build.py             # required; wood, card pairs, fruit and the wind data, see Vegetation
        <other>.py           # the texture generator, here or the family's in scripts/: its two atlases, written for each member
        export/
          <asset_name>_lod0.glb                     # ... _lod2.glb; wind data in COLOR_0 and TEXCOORD_1
          <asset_name>_albedo_<variant>.png         # opaque material: wood, an apple's fruit; RGB
          <asset_name>_orm.png                      # required
          <asset_name>_normal.png                   # required
          <asset_name>_cutout_albedo_<variant>.png  # cutout material: leaf, fruit and far-view cells; RGBA
          <asset_name>_cutout_orm.png               # required
          <asset_name>_cutout_normal.png            # required
          <asset_name>.model.json                   # required; version 4 with the vegetation block
        notes.md
        preview.png          # required
        variants.png         # only with more than one variant
    trees/
      <asset_name>/           # same per-asset layout as shrubs/, plus _lod3.glb
  ground/
    <asset_name>/             # no category folder, no .blend, no .glb
      ground_tile.py          # required; the texture generator
      export/
        <asset_name>_albedo_<variant>.png   # required
        <asset_name>_orm.png                # required
        <asset_name>_normal.png             # required
      notes.md
      preview.png             # required; see Ground Tiles
  scripts/                  # helper scripts that are genuinely reusable across assets — see below
  CATALOG.md                 # running list of finished assets, one line each, linking each asset's preview.png as a browsable visual index
  .gitattributes             # LFS patterns
  .gitignore                 # Blender autosave/backup files, untracked local working material, etc.
  LICENSE.md                 # CC BY 4.0 for repository content; see Licensing
  README.md                  # public overview; CLAUDE.md is the contract
  AGENTS.md                  # symlink to CLAUDE.md
  CLAUDE.md
```

**Categories:** `residential/`, `commercial/`, `industrial/`, `service/`,
`agricultural/` under `buildings/`; `street_furniture/`, `lighting/`,
`boundary/`, `plinth/`, `yard/`, `shop_yard/`, `shore/` and `cemetery/` under `props/`; the body classes `car/`, `van/`,
`truck/`, `bus/`, `timber_truck/`, `timber_dolly/`, `timber_trailer/`,
`peat_truck/`, `peat_trailer/`, `tractor/`, `harvester_wagon/`,
`wheel_loader/`, `forklift/`, `harvester/` and `forwarder/` under `vehicles/`, fixed by the class boxes (Vehicles);
`shrubs/` and `trees/` under `vegetation/`; `ground/` has none. Add categories when needed. A mixed-use building
goes under its primary category, with the secondary use recorded in
`notes.md`.

**Names:** descriptive `snake_case`, e.g. `lowrise_brick_corner`; no numeric
IDs, no repeated category. The folder path is the asset's only identity, so the
name must stand alone.

**Asset-specific scripts stay with their asset; `scripts/` is for code a second
asset can call unmodified.** `build.py` and texture generators describe one
asset (region constants, palette, artwork). The atlas pixel layout and the UV
constants in `build.py` are the same numbers; keep them adjacent (e.g.
`build.py` imports `facade_atlas.py`) so a change to one prompts a check of the
other. When the same function appears in two assets' scripts, move it to
`scripts/`. Everything a `build.py` does that does not describe its building
(the toolchain check, the material, the export, the previews, the tier
bookkeeping, the facts sidecar's writing and the headless entry point) is
`scripts/asset_build.py`'s: `build.py` keeps the massing, UVs, layout checks
and its `facts()` and hands the rest to one `asset_build.Asset` (a vehicle's
to `vehicle_build.VehicleAsset`, its subclass).

### Shared scripts

| Script | Role |
| --- | --- |
| `atlas.py` | Rasterises every atlas: a supersampled `Canvas` with id, shade, AO and height channels, rect, bevel and shape primitives (stroke, disc, rounded rect), and `pad()`; periodic `noise()`; `cavity()`; and resolvers for albedo, ORM, normal map and emission (Texture Requirements), the albedo's optional per-sample linear `gain=` (a grade over some ids in some rects, `grade_gain()`), with `cutout()` for an approved cutout's RGBA albedo; and the layout bookkeeping every generator shares: `region_problems()` for a `check_regions()`, `paint_patches()` for flat cells, `pad_periodic()` for a band that wraps in V. |
| `lettering.py` | The catalog's one sign alphabet: stroked-centreline capitals and figures (`GLYPHS`) on a unit em, `text()`, `text_width()`, `centred_text()` (ink-gap tracking at any weight, opt-in `join=` ligatures) and `arc()`. A new sign adds its missing letters here; no asset keeps its own glyphs. numpy only. |
| `weathering.py` | Weathering as per-sample fields (dirt, algae, rust, faded paint, rain runs, coal dust) that the canvas carries through `pad()` and `atlas.albedo()`/`orm()` resolve per variant, with helpers for a plinth, splash-back, a sheltered eave, runs under a drip, a roof band, a window and a door. Each atlas's `weather()` places them. |
| `brickwork.py` | The catalog's facing brick on an `atlas.Canvas`: the module (0.25 m stretcher on a 0.078125 m course, 16 x 5 px at 64 texels/m), `bond()` (course, brick index and joint masks over sample grids, for a painter that tones its own bricks) and `paint()` (toned stretcher bond over a rect; `y_ref=` counts courses from another row such as a chimney's cap, the darker and mortar ids are each optional (joints then stay on the brick id), `tone=`, `joint_shade=`, and `arris=` for a rounded brick edge in the height channel). Called by texture generators and `boundary_wall.py`; a painter on another module stays with its asset. |
| `asset_build.py` | The shared half of every `build.py`: `check_toolchain()`, the catalog preview constants, `open_stack()` (a chimney or stack open at the top round a sooted flue), `union()` (the exact boolean, which triangulates any keyhole face it returns round a hole before the build's weld can fold it; opt-in `snap=SNAP` first puts the operands on a 0.1 mm grid) and `difference()`, its subtracting twin, and an `Asset` (`night_lit=False` for one without lit regions; `pivot=` and `levels=` for a prop; `cutout=` (`True`, or its own cutoff) for an approved cutout's second material slot, alpha-tested at `CUTOFF` or that cutoff; `id_attribute`, set by `VehicleAsset`, exports a corner colour attribute as `COLOR_0`, compression off, rewritten as exact bytes; `colour0=` exports one as it is, a plant's wind colour; `plan_growth=` lets a tier's plan bounds lie within `LOD0`'s grown by that fraction, its foot on `LOD0`'s; a `<name>_cutout_normal.png` beside the cutout's textures is bound on the cutout) with `material()`, `build_all()`, `export_all()`, `render_preview()`, `render_variants()`, `write_facts()` (each door's floor measured on `LOD0`) and `main()`; and the door probes the facts and the validator share: `reveal_depth()`, `door_floor_state()` (the slab rule) and `threshold_floor()` (a door's `floor_y_m`). Runs inside Blender only. |
| `shell_build.py` | The mesh kit a building's `build.py` builds its closed solids with: `Builder` (a bmesh with a position-keyed vertex cache, faces with UVs in atlas pixels and a double-precision area test; `digits`, `snap`, `uv_point`), `Frame`/`InwardFrame` (a wall plane), `fill_planar()`/`fill_region()` (regions with holes, slivers repaired), `recess()`, `prism()`/`box()`/`circle()`, `rim_loops()`/`cap()`/`close_solid()`, `uv_patch()`/`uv_region()`, `rect_poly()`, `dedupe()`, `overlap()`, `item_rects()`, and `render_views()` (the six working views plus `orbit()`/`look()` views and a 1.8 m `figure()`). Face and vertex order match the copies it replaced, so a migrated asset exports byte-identically. Runs inside Blender only. |
| `model_facts.py` | The facts sidecar `export/<asset_name>.model.json`: its schema, the build-frame to glTF conversion, `wall_door()` (`floor=` and `storey=` override a door's measured floor and derived storey), `lane_passage()` and `roof_clear_width()` for a `build.py`'s `facts()`, `compose()` (its `floor_of` measures each door's floor, `storey_of()` derives its storey)/`write()`, and `check()`, which `validate_asset.py` runs on the file: version 4 for buildings, boundary props and plinth pieces (with a cutout's texture set and its measured `cutout` block, `cutout_facts()`, and a fence piece's `line`, `LINE_KEYS`, a gate's with its `gate`, `GATE_KEYS`); version 3 (`kind: vehicle`) with `compose_vehicle()`, `wheel_part()`, `lamp_lens()`, `glass_group()`, `cargo_box()`, `side_doors()`, `rear_door()` and `interior_file()` for vehicles, and version 5, the same with `joints` (`joint()`), for a wheel loader, and version 6, whose joints also slide (`slide()`), for a forklift; a plant's `vegetation` block (`VEGETATION_KEYS`), measured from the exported tiers and PNGs by `vegetation_facts()` and again by `check_vegetation()`, with `plant_tier()`, `card_faces()`, `card_pairs()` and `stem_footprint()` (the stems' hull at the ground), and its `cutout` block's `cell_px`/`cell_m` null. Pure Python (numpy for vehicles, cutouts and plants). |
| `boundary_wall.py` | The brick perimeter wall pieces of `props/boundary/`: their shared 512 atlas (`export`, written into each piece's `export/`), the joint rule, `Run`/`Pier`/`Gate` and their four tiers, layout checks and facts; each piece's `build.py` names its piece and calls `piece_asset()`. |
| `verkkoaita.py` | The chain-link fence kit of `props/boundary/`: the frame's 512 atlas (rows from 200 the sliding gates') and the mesh's 256 cutout tile (`export`; `coverage` prints the tile's alpha-tested coverage per mip), the bays, the post, the 10 m run and the sliding gates and their four tiers, the joint rule, layout checks and facts with the `line` block (the run's without); each piece's `build.py` names its role and calls `piece_asset()`. |
| `lauta_aita.py` | The board fence kit of `props/boundary/`: its atlas (`export`), the two bays and the square post with their four tiers, the joint rule, layout checks and facts with the `line` block; each piece's `build.py` names its role and calls `piece_asset()`. |
| `kiviaita.py` | The dry-stone churchyard wall kit of `props/boundary/`: its shared 512 atlas (`export`, written into each piece's `export/`), the runs, the gate filler, the corner pier and the two gate sides with their four tiers, the joint rule, layout checks and facts; each piece's `build.py` names its piece and calls `piece_asset()`. |
| `plinth_kit.py` | The plinth storey kits of `props/plinth/`: each kit's shared atlas (written into each piece's `export/`), the panel, post, door and garage solids, the tiling and bounds checks and the facts; each piece's `build.py` names its kit and role. |
| `rintamamiestalo.py` | The four `buildings/residential/rintamamiestalo_*` houses' shared half: their atlas (`Layout`, each house's optional regions and band rows; `paint()`/`export()`, run by each house's `facade_atlas.py`) and, inside Blender, `Kit` (walls and openings from `Wall` tables, gable slabs, the open chimney, canopy, steps, `tier()` with the union and cleanup, the common layout checks, `door()` for `facts()`); the tier policy (`ITEM_MODES`, `CANOPY_LAST`, `RAMP_FROM`, `DISSOLVE_FROM`), the ORM table (`SURFACE`) and the night `TINT` live here once. Each house's `build.py` names its layout and keeps its own massing. |
| `element_facade.py` | The large-panel concrete facade of a Finnish element block of about 1965–1985: `Grid` (the module and storey on a band that tiles in U on the module joints and in V on the floor joints), the painters for an `atlas.Canvas` (`paint_elements()` washed or painted panels with their joints, `paint_boards()`, `paint_window()`, `paint_front()` and `paint_back()` for a balcony, `paint_sheet()`, `paint_felt()`, `paint_far()` for the far tiers' one-quad storeys), its material ids with `SURFACE` and `FIXED`, and for `build.py` `panel()`/`fill()`, `item()`, `Balcony` and `stack()` (a full-height stack of balconies as trays, wells or boxes), `conform()` (panels that meet with different corners) and `assemble()` (union, weld, coplanar cleanup, loose solids). An asset keeps its massing, atlas layout and palette. numpy only at import; the building half runs inside Blender. |
| `log_cabin.py` | The log walls of the lakeside cottages and saunas: painters for hewn, round and smooth logs, crossed corners, field stones, boards, felt and cased or glass openings; `Sheet` (a building's atlas layout from its sizes); the palettes each cottage shares with its sauna; and, inside Blender, `Kit` (log walls with their openings, crossed ends, gable roofs, porches, posts and rails, and `tier()`, the union and its cleanup). numpy only at import. |
| `mill_kit.py` | The painting half of the sawmill and pulp mill sets, used by the paper mill, the water works and the wastewater plant too: the colours a set shares (`SAWMILL`, `PULP`, `WATER`), `shelves()` for the layout, painters for ribbed sheet, upright boards (`boards()`), concrete, felt, windows, doors, signs and equipment pictures, and `export()`. Material ids from 40; an asset's own stay below. numpy only at import. |
| `mill_build.py` | The Blender half of `mill_kit.py`: `Kit` (closed solids with their UVs, walls with openings) and `assemble()`, which joins a tier from disjoint closed solids and refuses one that is open, faces inward or meets another. |
| `basin_kit.py` | The open basins and tanks of the water works and the wastewater plant, on `mill_kit.py` and `mill_build.py`: painters for still water, froth, coping, wet walls, grating and treads, with `export()`; and, inside Blender, the steel on them: railings, walkways, stairs, lamp posts, pipe runs, valves and lifebuoys. A basin keeps its plan and its atlas layout. numpy only at import. |
| `turve_silta.py` | The conveyor galleries of the peat-fired power plant: `Section` (the closed 3 x 3 m box, its sheet, collars and flat ends on the docking planes, also the fuel store's ridge housing), the truss, the trestles, the atlas and the docking numbers; the two galleries' `build.py` files name their piece. numpy only at import. |
| `roundwood.py` | Logs and stacks of logs: `pack()` (one list of logs for the picture and the mesh), `Wood` (painters for sawn ends and four kinds of bark) and, for `build.py`, `log()` and `skyline()`. |
| `log_stack.py` | A mill's log pile between steel posts, on `roundwood.py`: `Stack` (the logs and the atlas) and `Kit` (the four tiers, layout checks and facts). An asset names its logs. |
| `sawn_timber.py` | Sawn timber in packages for an `atlas.Canvas`: `ends()`, `edges()`, `top()`, and the white wrapping, `film()` and `hood()`. Material ids from 60. numpy only. |
| `yard_timber.py` | The kit of the small timber yard props of `props/yard/` (`varasto_lauta`, `terassi_kaide`, `hiekkalaatikko`, `pihapoyta`, `tuuletusteline`, `varasto_musta`, `palju`, `pergola_lounge`, `kasvihuone_lasi`, `ulkokeittio`). For an asset's `<name>_atlas.py`: `Sheet` (the atlas layout from sizes in metres: board strips that wrap in U with V round the section, shelf-packed rects, flat patches, their UV functions), the painters `boards()` (decking, grooved or lapped cladding), `strip()`/`strips()`, `board()` (a raised casing), `wear()` and `weather_strips()`, and `run()` (`export`: an albedo per variant, ORM, normal map). For its `build.py`, inside Blender: `Kit` (closed solids with their UVs: `board()`, `box()`, `tube()`, `loft()`, `turned()`, `extrude()`) and `Prop` (an unlit `asset_build.Asset` built from `parts(level)`, `Fuse` groups unioned and the rest joined, no two solids sharing a vertex, with the facts, the working views and `main()`). numpy only at import. `Prop`'s `pivot=` replaces the bounds' centre and `ground=` sets the height of the preview's floor, for a shore piece. |
| `laituri.py` | The dock kit of `props/shore/`, on `yard_timber.py`: `Dock` (a dock's atlas sheet; its deck, framing, piles and ladder) and `prop()` (four tiers, the pivot on the shore line, the preview's floor at the piles' feet). A dock keeps its plan, frame and colours. |
| `hautakivet.py` | The graves of `props/cemetery/`: the family's shared 512 atlas at 96 texels/m (`export`, written into each piece's `export/`; name the `hautarivi_*`, `hautakivi_*` and `hautaristi_*` folders, it refuses others), the stones, crosses and planted beds as closed solids, the rows' graves (`ROWS`) and pitch, the four tiers, layout checks and facts, on `yard_timber.py`'s `Sheet` and `Prop`; each piece's `build.py` names its piece and calls `piece_asset()`. numpy only at import. |
| `kierratyspiste.py` | The recycling containers of `props/street_furniture/` (`keraysastia_*`, `kierratyspiste_nelja`), on `yard_timber.py`: their shared atlas (`export`, written into each piece's `export/`), the four containers' solids, the tiers and layout checks; each piece's `build.py` names its piece and calls `piece_asset()`. numpy only at import. |
| `pysakointivalaisin.py` | The car park light poles of `props/lighting/` (`pysakointivalaisin_*`), on `yard_timber.py`: their shared atlas (`export`; `check` prints the layout's problems), the pole, arms and LED heads with their tiers; each piece's `build.py` names its piece and calls `piece_asset()`. The yard mast `pihavalomasto_kolme_valoa` reads its values too. numpy only at import. |
| `syvakerays.py` | The deep waste containers of `props/street_furniture/` (`syvakeraysastia`, `syvakerays_kolme`), on `yard_timber.py`: their shared atlas (`export`, written into both pieces) and one `container()` for the single and the row, with its tiers; each piece's `build.py` names its piece and calls `piece_asset()`. numpy only at import. |
| `ostoskarryt.py` | The shopping trolleys of `props/shop_yard/` (`ostoskarryt_rivi`, `ostoskarrykatos_kaksi_rivia`), on `yard_timber.py`: their shared atlas with the painted wire lattice (`export`), the nested trolleys, the shelter, the tiers, layout checks and facts; each piece's `build.py` calls `piece_prop()`. `lastauspiha.py` uses its `wires()`, `sliver()` and `castor_wheel()`. numpy only at import. |
| `lastauspiha.py` | The loading yard pieces of `props/shop_yard/` (`rullakkorivi_nelja`, `kuormalavapino`, `pahvipaalain`), on `yard_timber.py` and `ostoskarryt.py`: their shared atlas (`export`), the loaded roll cages, the pallet stack and the baler, the tiers, layout checks and facts; each piece's `build.py` calls `piece_prop()`. numpy only at import. |
| `pihakatos.py` | What makes the housing company shelters of `props/yard/` (`jatekatos_lauta`, `pyorakatos_lauta`) a set, on `yard_timber.py`: the colours and ids 1 to 9, painters for the gapped board walls (`span()`, `wall_band()`), trim, fascia, sheet roof, soffit and weathering, and the closed solids `prism()` and `roof_slab()`. A shelter keeps its plan, atlas layout and furniture. numpy only at import. |
| `merikontti.py` | The freight containers of `buildings/industrial/` (`merikontti_yksi`, `merikontti_pino_kaksi`): their shared 1024 atlas (`export`, written into both pieces) and one `container()` with its four tiers; each piece's `build.py` names its piece and calls `piece_asset()`. Its worn steel painters (`Pic`, `rust()`, `scratches()`, `touch_ups()`) serve `vaihtolava.py` too. numpy only at import. |
| `vaihtolava.py` | The hook-lift skips of `buildings/industrial/` (`vaihtolava_metalliromu`, `vaihtolava_sekajate`), painted with `merikontti.py`'s steel: their shared atlas (`export`, written into both pieces), the tub, the load as a jagged height field with loose pieces in it, and the four tiers; each piece's `build.py` names its piece and calls `piece_asset()`. numpy only at import. |
| `vegetation.py` | The plant build kit (Vegetation): `Layout` (a family's two atlases as plain data: cells by id, role, material and `rect_px`, bark bands, bark density; `WOOD` cells, such as cut ends, unlisted), `Plant` per tier (`tube()`: a closed tapered stem or limb cut by the ground, U once round on a bark band; `sphere()`: a tree's fruit solid; `card()`: a back-to-back pair 0.5 mm apart; `crossed()`; `finish()`: the crown's sky-ray occlusion and bent normals, the wind colour and UV map, the custom normals, every solid checked closed and outward), `Crown`, `resample()`, `switch_distance()`, and `PlantAsset`, the `asset_build.Asset` for a shrub's three tiers or a tree's four (ceilings, `SWITCH_PX`, the two materials, `COLOR_0` and `TEXCOORD_1` export, the pivot at the stem base, the plan growth, the preview with `COLOR_0` multiplied in, and `facts()` stating the `vegetation` block's kind, cells and tiers). Runs inside Blender only. |
| `punaherukka.py` | The red currant family's two atlases (`export`; `coverage` prints each cell's per mip) and its `LAYOUT`, which the members' `build.py` files read. |
| `omenapuu.py` | The apple tree family's two atlases, the tree's shape grammar and its tiers; each member's `build.py` states its shape as numbers (`SHAPE`) and calls `member_asset()`. |
| `vehicle_ids.py` | The vehicle contract's numbers and the ids as they ship: class boxes, ceilings, atlas sizes, the part, lamp and glass tables, `encode()`/`decode()`, a GLB accessor reader (`tier()`), `convert_color0_to_ubyte()`, `steer()`, the lens axes, and `save_glass_texels()`/`load_glass_texels()`. numpy only; runs in Blender and in system Python. Also the towed classes' own tables: the boxes along `z`, `COUPLING`, `TRAINS` with their lengths and turns, and `PART_LOAD`; and a wheel loader's and a forklift's moving parts, `MOVING`, posed by `pose()`, and each class's steer limit. |
| `vehicle_build.py` | The vehicle half of `asset_build`: `Builder` (faces with surface and paint ids), `patch_face()`, `wheel_solid()`, `conform()` (inserts T-junction vertices and removes the edges it leaves without faces), `to_object()`, `Piece`, the id attribute's writing and checks, the paint and lamp-gate preview nodes, and `VehicleAsset` (`build_all()`, `write_facts()`, `material(paint=, lamps=)`, `steer()`, and `pose()` for a wheel loader's or a forklift's jointed pieces). Runs inside Blender only. |
| `car_kit.py` | The body kit of the cars and vans: `Car` (a closed shell lofted through stations from a car's data, its tiers, ids and UVs) and, inside Blender, `Build`. Its opt-in data for one car's trouble spots, off by default: `FLAT_KINDS`, `SQUEEZED` and `SMOOTH_NORMALS` (authored corner normals over a region of the painted skin). numpy only at import. |
| `car_atlas.py` | The car kit's texture half: paints a car's 1024 atlas from the same `Car`'s faces, so atlas and mesh cannot drift apart, with the emission and `glass_texels.png`; a car supplies its artwork (`ART`). |
| `timber_unit.py` | The timber combination's shared half: one atlas sheet (`export` writes the dolly's and the trailer's; the truck paints its cab in the block left free), and the solids of frame, bogie, bunks, lamps and the `load` (`Bundle`, `far_load()`), with `check_solids()`. |
| `truck_cab.py` | The high-roof truck cab the timber truck and the peat truck share, on `timber_unit.py`'s sheet: for a truck's texture generator its regions and material ids, `paint_cab()`, `road_film()`, `vehicle_glass()` and `lit_cabin()`; for `build.py`, inside Blender, the cab's closed solids per tier (`cab_shell()`, `cab_foot()`, `cab_far()`), its lamps, mirrors, steered front axle and underside, with `check_cab()`. numpy only at import. |
| `peat_unit.py` | The peat train's shared half, on `timber_unit.py`: the side-tipping body's pictures and weathering (`use()` puts a unit's regions on the sheet; `export` writes the trailer's textures, the truck's generator calls `export()`), and, inside Blender, the solids of the body, hinge, door bars, rams, pivots and side guards, with `cargo()` and `rear_door()` for `facts()`. numpy only at import. |
| `parked_copy.py` | Parked copies (Off-road machines): `Copy` and its `Unit`s make a static `<name>_pysakoity` building from a vehicle's exported tiers and textures, coupled, painted and packed on one 1024 sheet. After any change to the vehicle run the copy's `build.py export`, then its Blender build, which refuses textures made from other files. numpy only at import. |
| `glazing.py` | Paints glass as the room behind it: `rooms()` on the finished albedo by day, `night_rooms()` on the emission mask by night. Called by texture generators. |
| `downpipes.py` | Downpipes as swept, mitred closed solids for `build.py` to union: a `Pipe` placed on a wall, swan-neck and shoe, UVs on the atlas's painted gutter (`PIPE_STRIP`), per-tier `MODES`, and `problems()` for `check_layout()`. Runs inside Blender only. |
| `roof_safety.py` | Roof safety equipment as closed solids for `build.py` to union: the wall ladder and its safety cage, the roof ladder and the walkway, UVs on the painted gutter (`PIPE_STRIP`) or a fixed patch, per-tier `MODES`, and `problems()` for `check_layout()`; an opt-in lean wall ladder and cage (`lean=True`), separate solids that cut nothing, added after the weld by `append(check=True)` at a fraction of the triangles. Runs inside Blender only. `snow_guards()` gives snow guards along an eave as lean solids for `append()`. |
| `handrails.py` | Handrails on entrance flights as closed solids for `build.py` to union: one rail on posts, on the right going up (`side="left"` where that is blocked), level along the landing and down the nosing line, UVs on `PIPE_STRIP` through `roof_safety.Paint`, per-tier `MODES`, and `problems()` for `check_layout()`; an opt-in lean rail (`lean=True`), appended like the lean ladder. Runs inside Blender only. |
| `door_floor.py` | The concrete floor slab of every opening recessed at grade (Geometry and Construction, Openings): `T` (0.02 m) once; a `Floor` (its atlas region at the reveal's width and depth, the worn path and the occlusion at its edges); for the texture generator `COLOUR`, `SURFACE`, `paint()`, `grain()` and `weather()`; for `build.py` `notch()` (the wall foot's detour), `recess()` (the nosing on the wall plane, then `shell_build.recess()` from the slab's top, which is the reveal's foot) and `problems()` for `check_layout()`. numpy only at import; `recess()` runs inside Blender. |
| `window_emission.py` | Wires the emission mask into the material (`attach`, `set_state`), rewrites an exported GLB's emission factor (`rewrite_glb_emission`, which `asset_build` uses to ship it default-off), holds the reference `LIT_FACTOR`. |
| `glb_images.py` | `strip_embedded_images()`: removes the `bufferView` the exporter leaves beside each image `uri`; `asset_build`'s export runs it on every tier (Texture Requirements). |
| `variant_previews.py` | `render_sheet()`: the day/night (or, for unlit assets, day-only) `variants.png`, called by `asset_build`. |
| `validate_asset.py` | Mechanical export checks (Validation Checklist), a building's door floors probed on every tier and each door's `floor_y_m` against `LOD0` among them; alpha only on an approved cutout (`CUTOUT_APPROVED`), its coverage printed per mip; the vehicle classes, the timber, peat and off-road ones included, add `vehicle_checks.py`; the vegetation classes check card pairs, the wind data and every tier's grown plan bounds, and print each cell's coverage per mip. |
| `vehicle_checks.py` | The vehicle checks on the exported files, for `validate_asset.py`: accessors, sidecar, PNGs and `glass_texels.png`, with exact point-to-triangle distances for steer clearance and a wheel loader's or a forklift's joints. numpy and Pillow. Checks a timber unit's `load` and a towed unit's coupling points; run on its own, `--train` with the folders of a train's units (timber, peat, or tractor and wagon) checks the coupled train's length and its clearance turned as far as each class turns (60° either way, the wagon 45°), in 5° steps. |
| `review_asset.py` | Renders exported tiers in a disposable scene: day cycle, LOD distance pairs, views, light states, optional mip textures, another colour by `--variant`, another vertical FOV by `--vfov` (the consumer's 75°), single-sided materials culled from behind by `--cull`; transparent bounces raised to 128, so a plant's stacked cutout cards do not render black. Run in a separate background Blender. |
| `review_atlas_mips.py` | Writes temporary atlas mips for filtering stress renders (`review_asset.py --texture-dir`); a cutout's alpha is box-filtered with it. |
| `review_fence_line.py` | Lays the chain-link fence's exported pieces as a test line (full and half bays scaled 0.8–1.2, an odd-angle corner, a sheared run up a 15 % slope, free end), or with `--layout gate` a level line with both sliding gates parked at their openings (`--hands mirror` for the other two hands, `sw1`–`sw3` and `ss1`–`ss3` views at the 6 m and 4.5 m gates' switch distances), and renders it at the consumer's 75° FOV, faces culled from behind, each piece's tier by screen size, with `--tier`, `--gate-tier` (the gates alone), `--variant` and `--texture-dir`. Run in a separate background Blender. `--family lauta_aita` lays the board fence. |
| `review_plinth_wall.py` | Lays a plinth kit's exported pieces as the consumer would, as walls on sloping ground with a corner, doors and stretched panels, and renders them (Props only, the plinth test wall). Run in a separate background Blender. |
| `review_gallery.py` | Contact sheets and an HTML gallery from `review_asset.py` output. |
| `review_compare.py` | Before/after sheets and an HTML page from two `review_asset.py` runs with identical settings; `--ignore-distance` pairs by view where the fitted distance changed, `--pad` centres differing sizes. |
| `review_vehicle.py` | The vehicle review sheet (Vehicles) from the exported accessors, frames and a contact sheet. Run in a separate background Blender. `--with` and the other units' folders adds the coupled train; a wheel loader is also shown bent and with its arms and bucket at their limits, a forklift with its forks raised. |

Each script's docstring gives its command line.

## Notes.md & Catalog Template

`notes.md` records what later work would otherwise have to reconstruct. Its
sections are the `##` headings below, spelled and ordered exactly as given, so
any asset's notes can be diffed against any other's.
`scripts/validate_asset.py` checks presence, spelling and order, not content.
An unlisted `##` heading is a schema error, including a reference-policy
section (Reference Image Policy keeps references out of notes).

**Buildings — required, in order:**

1. **Style brief:** the design intent / generation prompt.
2. **Category and secondary use:** category folder, plus secondary use for
   mixed-use buildings.
3. **Hero/landmark status:** whether a budget exception is used, and why.
4. **Footprint:** actual width x depth in metres, including projecting windows
   and porticos.
5. **Story height:** actual per-floor height; explain departures from
   ~3.0–3.3 m.
6. **Door leaf height:** always recorded, with any fanlight/transom height
   separately.
7. **Window sills:** sill and head heights, checked against the door leaf and
   the occupied floor.
8. **Eave overhang:** projection in metres or "none"; explain departures from
   0.3–0.6 m.
9. **Construction:** massing method, resolved roof joins, and the authored
   parameters the tiers derive from.
10. **Per-tier triangle counts:** every tier, `LOD0` through `LOD3`, against its
    ceiling; where the triangles go, and why the count differs from comparable
    catalog assets if it does by much.
11. **LOD review:** intended switch distances, camera projection, vertical FOV
    or orthographic size, resolution, views; distance overrides, geometry
    exceptions, visible transition limitations. Keep authoring review separate
    from consumer performance measurements.
12. **Interior geometry:** hidden-surface findings, what was removed, and which
    closure faces are deliberately kept.
13. **Known simplifications:** what the shell does not model, and which
    features the textures carry instead.
14. **Texture set:** texel density and deviations, atlas layout and padding,
    supersampling factor, the relief heights the normal map is derived from,
    filtering/mip review, and the number and size of unique textures across
    variants.
15. **Glazing treatment:** measured glass base colour and roughness, and the
    treatment (`scripts/glazing.py` by default). Record any brief-driven
    departure from the Style Direction band, with the reason.
16. **Variant list:** names and meanings.
17. **Night lighting:** emission map and bindings, default state, reference lit
    factor, control granularity, preview lighting/exposure, pending consumer
    checks, and whether light spill was simulated in the preview.
18. **Export:** material bindings traced per tier, export options, and how to
    rebuild the asset from its scripts.
19. **Review status:** checks completed here, listed separately from those
    pending in the consumer.
20. **Tooling versions:** Blender and MCP addon versions used.

**Props — required, in order:** `Style brief`, `Category and secondary use`,
`Footprint`, `Construction`, `Per-tier triangle counts`, `LOD review`,
`Texture set`, `Variant list`, `Export`, `Review status`, `Tooling versions`;
add `Glazing treatment` when the prop has glass, `Night lighting` when it
emits, and `Interior geometry` (kept contact or closure faces) and `Known
simplifications` when there is something to record, each in its building
position. Other building-only sections are left out, not filled with "n/a".
`Footprint` gives width x depth x height against the 1.8 m standing figure;
`Construction` gives the pivot's attachment point and whether the asset has
an authored front. Inside a required section, an inapplicable field is
marked "n/a" rather than dropped. A plinth piece uses this list, with
`Glazing treatment` and `Night lighting` on its glazed pieces; it names its
kit, and a glazed piece's openings as built (count, centre, size, sill and
head), under `Construction`, and the kit's shared atlas under `Texture set`.

**Vehicles — required, in order:** `Style brief`, `Body class` (the class
and its box), `Dimensions` (target and built length, width with and without
mirrors, height, wheelbase, track, overhangs and ground clearance, against
the 1.8 m figure, and the doors under `### Doors`), `Construction` (pieces, how lamp and glass faces are cut,
the front and the pivot), `Wheels` (parts, radius, width, sides per tier,
twin, arch clearance), `Ids` (each tier's ids and the encoding measured),
`Lamps` (lenses per group, colours, what each tier keeps), `Glass` (groups,
areas, measured colour and roughness, cabin level, the `LOD2` merge), `Paint`
(panels, grey level, plates), `Per-tier triangle counts`, `LOD review`,
`Interior geometry`, `Known simplifications`, `Texture set`, `Variant list`,
`Export`, `Review status`, `Tooling versions`. Vehicles have their own list:
a building or prop heading is a schema error in a vehicle's notes, and the
other way round.

**Vegetation — required, in order:** `Style brief`, `Species and form`,
`Dimensions` (height, crown widths, stem radius at the ground, against the
1.8 m figure and a 1.1 m child), `Construction` (wood, card pairs, fruit,
the pivot), `Wind data`, `Per-tier triangle counts`, `LOD review` (switch
sizes in px and their distances, the last tier down to 2 px), `Known
simplifications`, `Texture set` (cells, densities, the cutoff, coverage per
cell and mip), `Variant list`, `Export`, `Review status`, `Tooling
versions`. Like the vehicles' list, it and the other classes' headings are
schema errors in each other's notes.

**Ground tiles — required, in order:** `Style brief`, `Tile` (size in
metres, resolution, texels/metre), `Construction` (the painted layers and
their relief heights), `Texture set`, `Variant list`, `Export`, `Review
status`, `Tooling versions`.

**Notes describe the asset as it stands now.** A revision edits the section
that owns the change; it never appends a second, dated section that says
something different. Where the history is worth keeping, add one optional
`## Revision log` as the final section: dated entries, newest first, each
naming what changed.

**Asset-specific material is a `###` subsection under the section that owns
it**, never a new `##` (e.g. a distinctive roof form under `Construction`, a
curve anti-aliasing method under `Texture set`).

**`CATALOG.md`:** one line per asset with category/name, short description,
variant count, per-tier triangle counts, and an embedded `preview.png`
thumbnail, so the index is browsable without opening asset folders. It
also carries the plinth pairing table: for each catalog building, the
plinth kit to put under it, a second choice, and the era and material
behind the choice (Props).

## Output Contract — Buildings

- **Format:** `.glb` plus external PNGs. Albedo, ORM and normal map required
  (Texture Requirements).
- **Night lighting: every building with glazing is night-lit by default** and
  ships `_emission.png`. A building without it needs a brief-driven reason in
  `notes.md` (e.g. a windowless shed, a derelict brief).
  - The mask marks candidate glazing, glazed doors included; frames, walls and
    roofs stay black. One mask serves every tier and colour unless the glazing
    itself changes.
  - **Each pane is the lit room behind it,** painted neutral grey by
    `scripts/glazing.py`'s `night_rooms()`: its own level, a soft lamp glow and
    a falloff toward the floor, every pane lit at no less than about a fifth.
    A flat full-white pane reads as a light panel, too bright and too pale.
    No curtains or blinds (they read as dark bars, not fabric) and no colour,
    which is the consumer's.
  - Other luminous regions (signs, lamps) only when the brief calls for them,
    with their mask regions and control scope in `notes.md`. They are
    written in their own colours (a sign's face, an obstruction lamp's red),
    which is how the validator tells them from glazing, and share the mask's
    one control. A building without glazing may be night-lit by them alone.
  - Export an intact `emissiveTexture` binding with the emission factor zero by
    default; keep the texture even at zero (`scripts/window_emission.py`).
  - The consumer controls per-building intensity, colour and occupancy
    schedule. Never bake schedules or random on/off occupancy into albedo or the
    mask. Shared window UVs generally prevent per-window control; document it.
  - Glow is an emissive surface only. Light spill onto nearby ground and walls
    depends on consumer lighting.
- **Coordinates:** Blender `Z`-up, front toward `-Y`; export right-handed
  `+Y`-up / `+X`-right. Verify orientation on reimport.
- **Pivot:** ground level, at the centre of `LOD0`'s plan bounds (eaves,
  steps and ladders included; not the sidecar's wall footprint), one
  origin shared by all tiers. Never recentre a simplified tier on its own
  bounds.
- **Assets that meet** (a gallery and the hall it enters) meet on a
  shared plan-bounds plane and never overlap: the whole plan bounds may
  be taken as solid, so an overhanging part enlarges the obstacle too.
- **Tiers:** all four, `LOD0` through `LOD3`.
- **Materials:** one render slot; at most two, only for a real UV/shading
  constraint (roof and walls counted together). Every tier uses its variant's
  one material/texture set; no per-tier textures.
- **Textures:** 1024 square; 2048 only for a documented hero/landmark exception.
  Target 64 texels/metre and record intentional local deviations.
- **Facts sidecar:** every building ships `export/<asset_name>.model.json`,
  version 4, written by `asset_build`'s `write_facts()` from the `build.py`'s
  `facts()` (`scripts/model_facts.py` holds the schema; boundary, plinth,
  yard, shore and cemetery pieces write it too, Props, and plants, Vegetation; vehicles
  write version 3, Vehicles).
  - It is in the frame of the exported `.glb` files: metres, `+Y` up, `+Z`
    front, origin at the pivot.
  - It states the `LOD0` bounds, the outer wall outline at ground level
    (without eaves, steps, fences and ladders), the occupied storeys with
    their floor areas (under a roof, only where the underside is 1.6 m or
    more over the floor), the dwellings, every door in an outer wall (its
    kind: entrance, service, vehicle, balcony or store; threshold centre on
    the outer wall plane, outward facing, the leaf's clear size, the
    walking surface's height at the threshold, `floor_y_m`, and the index
    of the storey it opens to, `storey`, or `null` for none; and, where
    there are doors, the one `main` door, an entrance the `build.py` tags),
    the hero status, and the name, triangle count and SHA-256 of every
    exported file, with the commit and Blender version it was written from.
    A structure without doors or occupied floors (a chimney) states none.
  - A door's `floor_y_m` is `LOD0`'s, measured by the build just behind
    the wall plane where the leaf stands: 0.02 on a floor slab, 0.0 at
    bare grade, the top of the step, landing, deck, sill or dock a raised
    door stands on, and a sill's own height where nothing is under it. Its
    `storey` is the listed storey whose floor is nearest, within 0.5 m;
    `wall_door(..., floor=, storey=)` states either where the measure
    cannot decide.
  - Optionally, every drivable lane through or under the building: one
    mouth's centre on the wall plane (under an overhanging part, on the edge
    of the plan bounds), the horizontal direction into the building, width,
    length, clear height, and whether it is open at the far end.
  - With an approved cutout, its `cutout` block (Texture Requirements,
    Cutouts), measured from the shipped files.
  - Geometry and files only: no zones, lots, capacities, anchors or other
    consumer terms.
  - A full rebuild rewrites it. `blender --background --python build.py --
    facts` rewrites it alone, after checking the build against the files in
    `export/`; run it from a committed tree, so `source.dirty` is false.
- No pack manifests or approval state. The Validation Checklist is the
  review gate.

### LOD Budgets and Review Assumptions

| Tier | Suggested camera distance | Ceiling | Hero/landmark ceiling |
| --- | --- | --- | --- |
| `LOD0` | under ~35 m | 12,000 | 20,000 |
| `LOD1` | ~35–70 m | 4,000 | 6,000 |
| `LOD2` | ~70–120 m | 1,500 | 2,500 |
| `LOD3` | beyond ~120 m | 500 | 700 |

- **Ceilings are binding; there is no floor.** A building's count follows from
  its massing, and geometry is never padded. For scale, `CATALOG.md` lists
  every asset's counts: sheds, shops and small industrial blocks sit at
  300–1,000 triangles at `LOD0`, detached houses about 2,600, two-storey
  terraces 5,600–6,600, the civic hall about 5,200. Mid-rise and larger
  buildings are expected to approach the ceilings. There is no fixed
  reduction ratio between tiers.
- **Review camera:** perspective, 1920x1080, **50° vertical FOV**, distance
  measured along the view direction to the assessed feature, plus oblique and
  elevated views. These are review assumptions, not game-camera claims; record
  any change and render scale in `notes.md`.
- **Projected size:** a small transverse extent `s` at view depth `d` spans
  about `p = H * s / (2 * d * tan(vfov / 2))` pixels (`H` = render height).
  With the review camera: 1 m ≈ 58 px at 20 m; 0.28 m ≈ 4.6 px at 70 m.
  Reveal depth is not transverse extent; the viewing angle matters.
- **Distances are starting points.** An asset's size or a visible transition
  may justify a recorded override. Test both sides of each switch; if a feature
  visibly flattens or vanishes, keep it within budget or move the switch.
  A consumer may switch by screen size instead, so a small asset's last
  tier is seen near: review it at its switch's screen size too.
- **The consumer switches by screen size, so a small asset changes tier
  much nearer than the table.** Measured in the consumer at 1080p and a
  75° vertical FOV (two assets, November 2026; a measurement, not a
  guarantee): the 6.75 m kiosk showed `LOD1` from about 12 m, `LOD2` from
  25 m and `LOD3` from 52 m; the 10.4 m salon from about 20, 45 and 85 m.
  As a rule of thumb the switches fall at about 1.8, 4 and 8 times the
  asset's largest bounds dimension.
  - Review every adjacent pair at those distances too, rendered at 75°
    and 1920x1080, face-on, oblique and from eye level, whenever they are
    nearer than the table's.
  - What a tier drops must not pop there. Counters, bins, benches, racks,
    canopies' fittings and other parts seen against the wall stay,
    simplified, until the tier whose switch hides their loss; record the
    distances used in `notes.md`.
- **20–150 m is a near-view review range**, not a consumer camera limit. Review
  `LOD3` into its intended distant range; the consumer owns culling and farther
  representations.
- **Runtime acceptance needs representative consumer scenes.** Record the
  workload, visible counts per tier, hardware, resolution, FOV, shadows,
  timings and resource use. Triangle counts and file sizes prove neither frame
  time nor VRAM; label unmeasured assumptions as such.

### Geometry and Construction

**Spend geometry on visible shape and depth.** The default facade-relief
threshold is about **0.25 m**, or a material effect on the roofline or
silhouette. Geometry below the threshold is allowed when intended-distance
comparisons show a contribution textures cannot give; record the reason, the
triangle cost and the tiers that keep it.

- **Openings:** recessed windows and doors at `LOD0`/`LOD1`, with jambs, head,
  sill and a closing glass/door plane; reveals may be shallower than the relief
  threshold. Glazing bars and ornament are textured. Detached buildings are
  seen from every side, so a flat secondary-elevation opening needs an
  intended-view justification.
  - **An opening recessed at grade gets a floor.** A recess at grade has
    no sill, and the shell has no upward face under it, so the consumer's
    terrain shows inside: grass between the paving and the door. Every
    opening recessed at grade, whatever its depth, gets a concrete slab
    filling its plan, built with `scripts/door_floor.py`: a door of any
    kind (entrance, service, vehicle, store), a lobby or set-back doorway,
    glazing or a portal set back at grade. Top 0.02 m above grade (a face
    at grade fights the terrain), a nosing on the wall plane, nothing past
    it, on its own atlas region, on every tier that keeps the recess.
    Bounds, footprint and the door's threshold stay as they are. None is
    needed where the opening is painted flat on the tier, stands on a
    step, landing, sill or plinth (that is its floor), opens off a lobby
    or porch already floored, or is a balcony door; nor in an open bay or
    a drivable lane (the sidecar's passages), whose floor is the
    consumer's ground by design. A plinth garage piece keeps its slab,
    on its own sill, not at grade: top 0.02 m above it (sill 0.300, slab
    top 0.320; Props). A set-back that is not a door (a corner
    recess, set-back glazing) may go without by the owner's decision,
    where the consumer's paving is meant to run into it; `notes.md`
    records the exception under Known simplifications.
- **Count full opening topology:** four reveal sides alone are eight
  triangles, before the closure and surrounding wall. Measure triangulated
  exports, walls included. Polygons with holes avoid needless wall grids.
- **Flat openings by default at `LOD2`/`LOD3`,** keeping positions, proportions,
  colour and material response. Review the transition under several light
  directions.
- **Repeated shallow detail** (string courses, sills, lintels, pilasters,
  mullions, shutters, siding, flashing, gutters) is textured, since repeated
  geometry adds up.
- **Downpipes are modelled**, though under the relief threshold: a tiling band
  cannot place a pipe, and a painted one lacks the shadow and the corner edge
  it is seen by. Build them with `scripts/downpipes.py`, which owns the shape,
  the UVs, the placing rules and the default tiers.
  - Hang each from a painted gutter and sample that gutter's middle rows,
    which the atlas names `PIPE_STRIP`.
  - Stand the pipe off the wall on its clips, never buried in it: a pipe cut
    into the wall splits the wall's triangles along its whole length.
  - Keep pipes clear of corners and openings, and check that in
    `check_layout()` with `downpipes.problems()`.
  - A tier that cannot afford its pipes drops them and records the vanishing
    in `notes.md`.
  - A building without a gutter has no downpipes.
- **Roof safety equipment is modelled** wherever a roof steeper than 1:8
  carries something serviced from it: a chimney, a ventilation housing,
  roof plant. Finnish building rules require a fixed route there from the
  ground, and the kit is part of how a Finnish roof reads. Like a downpipe it
  is under the relief threshold and placement-specific, seen by its outline
  over the eave and its rungs' shadows on the sheet. Build it with
  `scripts/roof_safety.py`, which owns the shapes, the UVs, the placing
  rules and the default tiers.
  - **At the back of the building**, away from the entrance and the street,
    as such kits usually are. Where the gables take the entrances, the eave
    wall away from the catalog view, on its rear half.
  - A **wall ladder** from the ground up an eave wall, on brackets, clear of
    corners, openings and downpipes, passing outside the eave and rising
    about 1 m above the roof edge. Where no eave wall has such a run (a
    terrace's bays), a blank gable next to its rear corner, passing outside
    the rake.
    - A wall ladder taller than 8 m carries a safety cage from about
      2.5 m up, thinned by tier before it goes.
  - A **roof ladder** from the eave up the slope above the wall ladder, on
    brackets clear of the sheet, to the height of what it serves.
  - A **walkway**: a level plank along the slope, on posts, from the roof
    ladder's top to each serviced item it does not reach directly. One
    walkway may serve several.
  - Plain vent pipes are not serviced items. A flat deck, or a slope of 1:8
    or less, needs only the wall ladder up to it. Access from inside through
    a roof hatch replaces the kit only where the brief says so, recorded in
    `notes.md`.
  - The kit takes the gutter's colour, as a matched rainwater and roof
    safety system does: it samples the atlas's `PIPE_STRIP` like the
    downpipes. An atlas without a gutter names another strip in the roof's
    or the trim's metal.
  - Check its place in `check_layout()` with `roof_safety.problems()`. Tiers
    thin the rungs before the kit goes; a tier that drops it records the
    vanishing in `notes.md`. A wall ladder that sets the building's extents
    keeps its bare rails on every tier, so the bounds and pivot hold.
- **Handrails are modelled** on every entrance flight of three risers or
  more, whose landing is a fall of half a metre or so: one rail, on the
  right-hand side going up, level along the landing and following the
  nosings down the flight, its top 0.9 m above them, on posts. Where the
  right side is blocked it goes on the left, with the reason in
  `notes.md`. Like the roof kit it is under the relief threshold and
  placement-specific, seen by its outline against the wall and its shadow
  on the treads. Build it with `scripts/handrails.py`, which owns the
  shape, the default tiers and `problems()` for `check_layout()`.
  - It takes the gutter's colour (`PIPE_STRIP`), like the roof kit.
  - Where a flight comes down from a railed deck, the rail meets the
    railing's end at its height, so the two read as one.
  - Balusters are left out: a see-through infill would need alpha.
  - Tiers keep the rails through `LOD1` by default; the tier that drops them
    records it in `notes.md`. Lower flights (one or two risers) have none.
- **Quoins and corner boards:** dedicated atlas regions or economical corner
  geometry, only at actual corners. Their depth may collapse below `LOD1`, but
  the contrasting paint must survive every later tier through suitable UVs.
- **Massing features** (balconies, projecting windows, porticos, porches,
  dormers, cupolas, roof lanterns) are modelled economically and kept through
  `LOD2`. At `LOD3`, small projections may simplify or go only after appearance
  review. Distinctive tower crowns and prominent dormer rows keep their shape.
- **Overhangs:** eaves and rakes 0.3–0.6 m with soffit and fascia by default;
  note deviations. Roof-edge cornices follow the same review; mid-facade
  cornices use the relief test.
- **Parapets** that conceal a roof or define the profile stay on every tier,
  `LOD3` included. Coping and panelling are textured. Pierced screens are
  opaque; skylights are flush opaque regions unless raised massing. No opening
  may expose an unmodelled interior.
- **Rooftop clutter:** small HVAC and vents may be `LOD0`/`LOD1` geometry and
  drop when insignificant at the switch. Installations that define the profile
  are massing.
- **Chimneys are hollow.** Every chimney is open at the top: a rim round a flue
  sunk about 1 m, lined and floored with a dark soot patch, so the shell stays
  closed and no interior shows. Keep the floor clear of the roof below it. A
  solid capped block reads as a post from any raised view. Unlike openings,
  the flue stays recessed on every tier that keeps the chimney: painted flush,
  sunlit soot reads as dark grey, barely apart from the cap.
- **Trim allocation:** roughly a quarter of the tier's ceiling, counting every
  repetition. Beyond that, simplify or document the visible value.

**An exported closed shell is required; the construction method is open.**
Union plan outlines, exact booleans on closed solids (`asset_build`'s
`union()`/`difference()`), direct exterior meshing, and disjoint closed
solids in one mesh that touch nothing (kits of thin bars built
`lean=True`, a bench's slats) are all valid. A new build passes
`snap=asset_build.SNAP` to its booleans, so walls that meet at a non-round
coordinate merge instead of leaving a double wall inside.

- Remove buried partitions and duplicate internal surfaces; close the exterior
  and check topology.
- Derive facade rhythm from the final visible wall runs; no subdivisions or
  openings on buried walls.
- Resolve roof intersections into intended valleys and ridges; overlapping
  primitives are not enough.
- Align intended flush surfaces. Judge intentional setbacks by proportion and
  shading. Recheck roof joins and corners after massing changes.
- Before removing a visible feature to save triangles, consider coplanar
  cleanup that keeps UV and material seams; recheck topology, bounds, UV
  sampling and appearance afterwards.

### Appearance Across LODs

At intended distances every tier keeps the asset's identity: silhouette,
characteristic roofline, major recesses, window rhythm, high-contrast paint and
trim, overall materials. Minor silhouette changes are fine if inconspicuous at
the switch. A low triangle count never excuses a profile change or the sudden
loss of white corner boards, dark windows or another dominant colour.

- Compare adjacent tiers, and each tier against `LOD0`, around each switch with
  identical camera, framing, lighting and variant, including elevated/oblique
  views and contrasting light directions. Inspect up close to find defects;
  accept at the intended screen size.
- Keep necessary artwork in lower-tier UVs: flatten geometry into suitable
  shared-atlas regions. Recheck normal-map shading after topology or UV
  changes.
- Derive tiers from shared architectural parameters, from `LOD0`, or from the
  preceding tier, as suits; neither decimation nor independent generation
  guarantees continuity, so compare actual results. One origin for all.
- Blender comparisons are authoring evidence, not proof of runtime switching,
  filtering or performance; record what is pending in the consumer.

## Texture Requirements

- **Format:** lossless PNG, 8 bits per channel, square, power of two, no
  alpha but an approved cutout's albedo (Cutouts, below).
  Buildings 1024 (hero/landmark 2048); props 256–512 (Props), except plinth
  pieces: the smallest square sheet that holds a kit at 64 texels/metre,
  512 where it fits, else 1024; vehicles 1024 (Vehicles); plants 512 or
  1024 opaque and 1024 cutout (Vegetation). The consumer owns
  GPU compression and shipping mipmaps;
  authoring owns padding and filtering review.
- **Painting:** rasterise atlases with `scripts/atlas.py`, supersampled
  `atlas.SS` = 4 samples per pixel per axis and box-filtered down in linear
  light, so edges at fractional positions, curves and lettering are
  anti-aliased. Paint in final-pixel coordinates; the canvas handles the
  samples. Record the factor in `notes.md` if an asset uses another.
- **Normal maps are derived from a painted height channel** (metres, relative
  to the face the region maps onto) by `atlas.normal_map()`. Height carries
  only relief the mesh does not model: siding laps, board and casing arrises,
  standing seams, gutters, brick faces, panel mouldings. Keep physical
  heights (a lap is ~15 mm, a casing ~20 mm) rather than exaggerating; glass
  stays flat. Bind at strength/scale 1 through a tangent-space Normal Map
  node. Tangents are not exported; the consumer generates MikkTSpace tangents
  as glTF specifies.
- **Colour space:** albedo and emission sRGB; ORM and normal non-colour/linear.
  Set it in Blender before export; a mistake corrupts lighting silently.
- **Map roles:** albedo is surface colour and wear, with no directional light,
  reflections, or fixed sky gradients across glass; a lit top edge or a sunny
  board face is relief and belongs in the height channel. Occlusion that holds
  whatever the sun does (under a lap, in a joint) may darken albedo lightly;
  `atlas.cavity()` derives it from height. Normal is shallow relief; ORM is R
  occlusion, G roughness, B metallic. AO darkens indirect light; it is not a
  sun shadow.
- **Weathering** goes through `scripts/weathering.py` at its moderate level:
  each atlas's `weather()` says where, the module says what it looks like, so
  a plinth or a sill weathers alike across the catalog. A stronger level read
  as neglect. Weather that follows height (ground splash, a sheltered eave,
  dirt toward a gutter) goes only on a band whose V is height from the ground.
  On a band sampled from each storey's foot, or one that wraps in V, it would
  repeat up the wall, so there it stays noise on the band's period
  (`tile_y`). A roof band whose V direction differs between slopes gets
  weather that reads the same either way up. Streaks under one window or one
  corner cannot live in a shared band. Glass and lit signs stay clean.
- **Bindings, on every exported tier and every variant substitution:**
  `pbrMetallicRoughness.baseColorTexture` → albedo,
  `pbrMetallicRoughness.metallicRoughnessTexture` → ORM,
  `occlusionTexture` → ORM. Check the actual image URIs, UV sets and
  multiplying factors; an ORM file that exists but is not bound does not count.
  When used, verify `normalTexture` and tangents, and `emissiveTexture` with
  its factor.
- **Normals:** OpenGL tangent space (`+Y`/green up), as glTF and Blender use;
  `atlas.normal_map()` writes it. Flip green from DirectX-convention bake
  tools.
- **Fully opaque:** no alpha or masked transparency, glass included, except
  an approved cutout.
- **Cutouts** (an alpha-tested see-through surface) need the owner's
  approval per asset, recorded in `notes.md` and in `validate_asset.py`'s
  `CUTOUT_APPROVED`: so far the chain-link fence's mesh
  (`props/boundary/verkkoaita_*`), a trampoline's net (2026-12-09),
  a football goal's net (`props/yard/jalkapallomaali_verkko`, 2026-12-23) and,
  as a class, `vegetation/` (2026-12-10; Vegetation). Everything else on such an asset
  stays opaque.
  - glTF `alphaMode` `MASK`, never `BLEND`: no sorting, and depth and
    shadows as an opaque surface. Its `alphaCutoff` is chosen from the
    mip coverage below (`Asset(cutout=<cutoff>)`; glTF's 0.5,
    `asset_build.CUTOFF`, by default; the fence's 0.33) and recorded in
    `notes.md`.
  - A second material slot, `<asset_name>_cutout`, with its own texture
    set: an RGBA albedo per variant, `<asset_name>_cutout_albedo_<variant>.png`
    (alpha is coverage and the same in every variant; colour under the
    holes padded from what stays, `atlas.cutout()`), and
    `<asset_name>_cutout_orm.png`; no normal map but a plant's,
    `<asset_name>_cutout_normal.png` (Vegetation).
  - A tiling tile at the density its pattern needs (the fence's 460.8
    texels/m), recorded in `notes.md` as a density deviation; a plant's
    is an atlas of cells instead (Vegetation).
  - Seen from both sides through geometry (a thin closed slab, or a
    plant's back-to-back card pair, each face culled from behind), never
    `doubleSided`.
  - Mip coverage reviewed: a plain alpha test on a box-filtered mip chain
    thins a fine pattern and then loses it. Choose the pattern's weight
    and its phase on the mip grid to hold it as far down the chain as
    possible; `validate_asset.py` prints the kept fraction per mip, and
    `review_atlas_mips.py` filters the alpha for stress renders. Beyond
    that the look is the consumer's (alpha to coverage, coverage-preserving
    mips), recorded as pending.
  - The facts sidecar states it in `cutout` (`model_facts.CUTOUT_KEYS`),
    which `model_facts.cutout_facts()` measures from the shipped files and
    `check()` measures again: `file` (the default variant's cutout
    albedo), `alpha_cutoff` (`LOD0`'s), `coverage` (the share of its
    texels at or over the cutoff, mip 0), `texels_per_m` (the cutout
    mapping's density along U and V on `LOD0`, as built), `cell_px` (the
    alpha's repeating cell along U and V, the smallest shift that maps it
    onto itself) and `cell_m` (that cell in metres). The fence: 0.33,
    0.1797, 460.8 texels/m, a 32 px (0.0694 m) diamond. A plant's has no
    repeating cell, so `cell_px` and `cell_m` do not apply; its cells are
    in the `vegetation` block (Vegetation).
- **Consistent texel density** across the catalog, 64 texels/metre for
  buildings and props (vehicles: their 1024 atlas, Vehicles; a cutout's
  tile: its pattern's, Cutouts; plants: Vegetation): an asset
  visibly sharper or blurrier than its neighbours is wrong even if it looks
  fine alone.
- **Seamless tiling:** repeating regions (brick, siding) tile at their edges;
  non-tiling regions avoid visible UV-boundary seams.
- **Atlas padding and filtering:**
  - Call `atlas.pad()` last: it fills every texel no region claims from the
    nearest region's own edge, in every channel, so albedo, ORM, normal and
    emission are padded consistently and the gutters need no hand-tuning. The
    padding keeps a flat normal. Bleed each region's height at its own edge
    height, or the normal map and cavity read the region border as a step.
    Assert region and material ownership in generators and inspect on the mesh.
  - A half-texel inset protects only base-level bilinear sampling. One texel at
    mip `L` covers about `2^L` source texels per axis, so size gutters for the
    intended footprint.
  - Repeating regions need periodic padding along the repeat direction;
    insetting both ends of a full-width band breaks the tiling. A band that
    also repeats vertically carries its opposite end into its gutter before
    `pad()` runs, and its noise uses `atlas.noise(tile_y=...)`.
  - Coarse mips can merge regions despite gutters: repack or enlarge critical
    regions. Never assume the consumer repairs it.
  - Review mipmapped appearance at the switches and beyond, face-on and oblique
    (`scripts/review_atlas_mips.py`): roof/trim colour leaks, dark seams,
    roughness shifts. Full-resolution screenshots alone cannot pass this.
- **External textures only.** Every glTF `image` has a `uri` to a PNG beside it
  in `export/` and no `bufferView`. All tiers share one set of PNGs.
  - Blender's exporter with **Keep Original Textures** writes both a `uri` and
    a placeholder `bufferView`. glTF allows one source per image; Godot drops
    such images. `asset_build`'s `export_all()` runs `scripts/glb_images.py`'s
    `strip_embedded_images()` on every tier; never repair a file by hand.

## Color & Material Variants — Buildings

Buildings only; Props, Vehicles and Vegetation have their own rules. Variation follows
scale and material uniformity, not category folder.

- **Low-rise / small-scale** (houses, most service buildings, small industrial
  sheds): 3–6 albedo variants (paint, brick/siding, roof, metal-panel colours)
  on shared geometry, UVs and LOD chain.
- **Large-scale / monolithic** (towers, large commercial or industrial
  complexes): a restrained, coherent treatment per instance. Alternative
  uniform brick/concrete/glass/cladding on the shared mesh is fine; a
  multicoloured building is not. Architectural variety needs distinct geometry.
  A singular landmark may have one variant.
- Ambiguous cases: decide from the actual massing and record it in `notes.md`.
- Assets meant to stand together (a plant's buildings, the walls round
  them, a farmstead) share variant names and palettes, so one name
  dresses the set.
- Variants change textures only (albedo, and ORM/emission if the pattern
  changes); geometry and UVs stay identical. Every tier uses its own variant's
  textures.
- Name files `<asset_name>_albedo_<variant>.png`, even for a single variant
  (e.g. `brick_clocktower_hall_albedo_red_brick.png`). ORM and normal stay
  unsuffixed and shared; add `_orm_<variant>`/`_normal_<variant>` only when a
  variant changes the surface pattern, never for colour alone. Record each
  variant's meaning (e.g. "red brick", "cream stucco") in `notes.md`.
- Size limits apply per texture. Record the number and size of all unique
  textures; co-resident variants cost memory, so share unchanged maps.

## Props

Props share format, colour spaces, licensing, reference policy, Texture
Requirements, `Z`-up authoring with `+Y`-up export, and the
`build.py`/`preview.png`/`notes.md` workflow with buildings. Pivot,
orientation, budgets and variants differ:

- **Categories:** `street_furniture/` (benches, bins, bollards, mailboxes,
  planters), `lighting/` (lamp posts), `boundary/` (wall runs, piers,
  gates), `plinth/` (base-storey panels, posts, street doors), `yard/`
  (back-yard pieces: a grill shelter, a playhouse, a trampoline; a housing
  company's shelters), `shop_yard/` (trolleys, roll cages, a pallet stack),
  `shore/` (docks) and `cemetery/` (graves and what stands among them). Add more only when work starts.
- **Pivot:** on the ground at the centre of the ground-contact footprint
  (a bench's feet, a lamp's base plate), or a mounted prop's attachment
  point; not the plan bounds' centre (yard, shop yard, shore and cemetery pieces excepted, below).
  Record it in `notes.md`. Every tier
  keeps `LOD0`'s pivot and plan bounds, the consumer's obstacle.
- **Orientation:** front toward Blender `-Y` only for a genuinely asymmetric
  front (e.g. a backed bench). No invented front for bollards, bins or planters.
- **Budgets** (provisional):
  - Small (bench, bin, bollard, mailbox, planter): `LOD0` 50–300 triangles,
    `LOD1` 12–80, texture 256.
  - Medium (lamp post): `LOD0` 200–800, `LOD1` 40–200, texture 256–512.
  - `LOD0`/`LOD1` required (plinth pieces: `LOD0` only, below), `LOD2`
    optional with no numeric band yet: record its cost and show a useful
    reduction that keeps identity.
  - Explain below-floor tiers; never pad.
  - Material slots: one, at most two (an approved cutout's is the second).
  - Record intended switch/cull distances from projected size in
    representative views. Props usually need shorter ranges than buildings; the
    consumer implements culling.
- **A family shares one atlas:** related props paint it once and write it
  into each asset's `export/` under that asset's name (the boundary and
  plinth pieces), so every asset ships self-contained; the sidecar hashes
  let a consumer merge identical files.
- **Variants:** 1–2 named finishes by default (a single albedo is still a
  named variant); boundary pieces up to three; plinth pieces one per kit,
  further colours optional. Municipal furniture is usually city-uniform.
  Record the reasoning in `notes.md`.
- **Glass on a prop** (e.g. a lamp cover) follows the building glass rules.
- **Boundary pieces** fence a lot as a building's neighbours, seen as far:
  - All four tiers, `LOD0`–`LOD3`. Provisional ceilings, no floors: `LOD0`
    200, `LOD1` 120, `LOD2` 80, `LOD3` 48. Texture 512. Every tier keeps
    the piers: a consumer switching by screen size shows `LOD3` near.
  - Long axis along `X`, the outer (street) face toward the front, the
    pivot on the ground on the wall's centre line, midway between the
    piece's two joint planes (a gate piece: on the opening's edge plane).
    Every tier keeps `LOD0`'s plan bounds: the consumer's obstacle.
  - Joint rule: a run brings the pier centred on its `-X` joint plane and
    none at `+X`, where its wall stops inside whatever closes it (the next
    run's pier, a pier piece, a gate pier); so a closed lot gets one pier
    per joint and corner. The run beyond a gate is pierless.
  - Up to three variants, in the brick or paint of the buildings they
    enclose.
  - They ship the buildings' facts sidecar, version 4, with no doors,
    storeys or dwellings; the
    footprint is the plan outline at ground level.
  - **The chain-link fence** (`verkkoaita_*`, `scripts/verkkoaita.py`) is
    a kit of postless bays and a post instead of runs with piers, for
    edges of any length at any angle. A bay (`panel` 2.50 m, `panel_half`
    1.25 m) runs between joint axes at `x = ±pitch/2` on its centre line,
    its mesh and rail stopping on them; the round `post` (0.066 m) stands
    centred on every joint axis, corner and free end, at any angle. The
    consumer may scale a bay 0.8–1.2 in `x` and shear it (`y += k x`,
    `|k| <= 0.15`) about its pivot to follow a slope; posts stay plumb
    and unscaled. Neither piece has a front. The sidecar states it in
    `line` (`model_facts.LINE_KEYS`): `role` (`bay` or `post`), `pitch_m`,
    `joints_x`, `joint_rule` (`post`), `post_diameter_m`, `scale_x` and
    `shear_max`. A bay's mesh is an approved cutout (Texture Requirements).
    - **Its run** (`run_10m`) is four full bays with their posts in one
      mesh, for a long straight and level stretch: joint axes at
      `x = ±5.00`, posts at -5.00, -2.50, 0 and 2.50 and none at +5.00,
      which the next run or a `post` closes; no `post` goes on its `-X`
      joint. It is neither scaled nor sheared, has no front, and its
      sidecar states no `line`. Its own ceilings: `LOD0` 550, `LOD1` 300,
      `LOD2` 160, `LOD3` 80.
    - **Its gates** are cantilever sliders, one piece per opening and
      hand (`gate_4_5m_left`, `gate_4_5m_right`, `gate_6m_left`,
      `gate_6m_right`), parked open: the consumer keeps openings clear.
      The pivot is on the fence line on the opening's edge plane; a
      `right` gate stands on the opening's `+X` edge with its leaf toward
      `+X` (the opening at `x < 0`), `left` mirrors it, and a 180° turn
      is no substitute, since everything stands on the yard side (`-Z`,
      beyond a post's radius of the line). A plain `post` stands a
      radius outside each edge (gate side and catch side; no distinct
      catch post), and the fence runs on from the gate-side post, behind
      the parked leaf, straight and level for `park_x`. Nothing enters
      the opening. A gate is neither scaled nor sheared; its leaf's mesh
      is the bays' cutout at their density. The sidecar's `line` adds
      `gate` (`model_facts.GATE_KEYS`): `kind`, `opening_m`, `edges_x`,
      `leaf_side`, `inner_side`, `state`, `leaf_m`, `leaf_top_m`,
      `park_x`; `joints_x` are the two opening posts.
  - **The board fence** (`lauta_aita_*`, `scripts/lauta_aita.py`) is a
    house yard's fence of closed vertical boards, 1.20 m high, laid as the
    chain-link fence is: postless bays (`panel` 2.00 m, `panel_half`
    1.00 m) and a `post` on every joint axis, corner and free end, with the
    same scale, shear and `line` block. Its differences:
    - A bay has a front: the boards face the street, the rails the yard.
    - The post is square, 0.095 m (`post_diameter_m` is its side), so it
      turns with the line it stands in; at a corner, with either bay.
    - Opaque throughout, no cutout; no gates.
  - **The dry-stone wall** (`kiviaita_*`, `scripts/kiviaita.py`) is a low
    churchyard wall of granite, 0.90 m high and 0.60 m thick: runs without
    piers (`run_10m`, `run_5m`), a filler (`run_0_7m`), a block pier
    (`corner`) and an open 3.50 m gate (`gate_left`, `gate_right`). Its
    differences:
    - A run fills `x = ±L/2` exactly and brings no pier. Section and stones
      are the same at every joint plane, so runs join in any order, also
      turned 180°; turn some and mix lengths on a long line.
    - `corner` (0.80 m square, no front) stands centred on every corner, T
      and free end and swallows the wall ends.
    - A gate piece's pivot is on the opening's edge plane, its post wholly
      outside the opening. The line's joint plane is 0.40 m from the pivot,
      inside the post, so the gate takes 4.30 m of the line; no `corner`
      there.
    - One filler between either gate piece and the next run makes that
      5.00 m, its pivot 0.75 m from the gate piece's. Only its `-X` end
      continues a run; `+X` goes into the post: unturned beside
      `gate_left`, turned 180° beside `gate_right`.
    - The leaf lies open along the yard face to 1.76 m from the pivot:
      straight wall must reach that far. The other hand is the mirror
      piece, never a 180° turn.
- **Plinth storey pieces** are the flat panels of a base storey that the
  consumer lays edge to edge under a building raised above a sloping
  street: bands 3.000 m tall in 1 m modules, the ground hiding the lower
  part. A kit is the pieces of one style sharing one texture set; it goes
  under any building, so it reads as a retaining base storey, not as one
  building's wall. Each piece is its own asset, `<kit>_<role>`, the kit
  named in Finnish for its style and material (`kivijalka_betoni_wall_4`).
  - Frame, as exported: `+Y` up, `+Z` out of the wall, `+X` to the right of
    a viewer facing it. The mounting plane is `z = 0` and nothing lies
    behind it (in Blender, front toward `-Y`: the plane `y = 0`, nothing at
    `y > 0`). A panel's pivot is on that plane at the bottom centre of its
    width; the post's is at the bottom on the corner where two mounting
    planes meet, with nothing behind either.
  - Seven pieces a kit, the garage optional; sizes exact to 1 mm:

  | Role | Width x height (m) | Depth `z` (m) | Content | Triangles at most |
  | --- | --- | --- | --- | ---: |
  | `wall_4` | 4.000 x 3.000 | 0 to 0.100 | blank wall | 12 |
  | `wall_1` | 1.000 x 3.000 | 0 to 0.100 | blank wall | 12 |
  | `window_4` | 4.000 x 3.000 | 0 to 0.100 | two windows about 1.2 x 1.4 centred at `x = -1` and `+1`, sill 0.90, head 2.30 | 48 |
  | `window_2` | 2.000 x 3.000 | 0 to 0.100 | one such window, centred | 32 |
  | `cellar_4` | 4.000 x 3.000 | 0 to 0.100 | two low windows about 0.8 x 0.5 centred at `x = -1` and `+1`, head 2.70 | 48 |
  | `door` | 1.600 x (sill + 2.400); sill at least 0.55, 0.600 by default, so 3.000 | 0 to 0.200, treads to 0.460 | a street door: a leaf about 1.0 x 2.1, nothing visible behind `z = 0.110`; a plain base from `y = 0` to the sill carrying two 0.15 m risers at its top | 100 |
  | `post` | 0.120 x 0.120 in plan, 3.000 high | `x` and `z` from 0 to 0.120 | a plain corner post over the joint of two runs at an outside corner, symmetric about its diagonal | 12 |
  | `garage` (optional) | 3.000 x 2.700 | 0 to 0.200 | a door about 2.5 x 2.1, not behind `z = 0.110`, over a 0.300 base, its floor slab on the sill (Openings) | 72 |

  - One tier, `LOD0` only: a panel is already its simplest form. The
    table's ceilings, no floors.
  - Closed shells, back and bottom faces included. Window reveals are
    modelled, their floor no nearer the mounting plane than `z = 0.02`.
  - Openings keep to zones. The consumer lays a role by how much of the
    band shows above the ground, never by reading its openings: a plain
    wall under 1.2 m, `cellar_4` from 1.2 m to under 2.7 m, the full
    windows from 2.7 m. A `cellar_4` opening lies wholly at `y >= 1.80`,
    the panel's top 1.2 m; a `window_4` or `window_2` sill is at
    `y >= 0.90`; nothing that must be seen lies in any panel's bottom
    0.30 m. A kit may change how its openings look (louvres, glass block,
    steel lights, other proportions), not where they may be; one that
    cannot keep a role inside its zone paints that role as a plain wall
    rather than moving the opening. `scripts/plinth_kit.py`'s layout check
    holds the zones. No window facts go in the sidecar; a glazed piece's
    `notes.md` states its openings as built (Notes.md & Catalog Template).
  - The door and the garage are laid over the wall panels at the
    pavement's height, anywhere in a band, and never scaled: their
    surrounds carry nothing that must line up with coursing behind them.
  - Tiling: the left and right edges of a kit's 4 m, 2 m and 1 m panels
    match in any order, and a panel's bottom edge meets the top edge of
    any panel. A top course where the coursing needs it (brick: 37 courses
    and a 0.109 m top course fill 3.000 m); no base course at the bottom.
  - The consumer stretches all of a wall's panels by one factor, 0.92 to
    1.08 in `x`: no perfect circles, no lettering.
  - Weathering: the ground cuts a panel at any height, so nothing follows
    height from the ground. Noise on the panel's period, and runs under
    sills and the top course, are fine.
  - Glass and night lighting follow the building rules (`scripts/glazing.py`;
    the emission mask, default off; Output Contract).
  - One texture set per kit, sized per Texture Requirements, written into
    each piece's `export/` under the piece's name as a family's atlas is.
    Kits that differ only in colour paint the same ORM and normal map.
  - One named finish per kit (e.g. `grey_concrete`); further colours
    optional.
  - They ship the buildings' facts sidecar, version 4, one per piece, with
    no storeys or dwellings. The door states one `doors` entry
    (`entrance`, `main`) with `floor_y_m` at its sill, the garage one
    (`vehicle`, no `main` door on its piece) with `floor_y_m` at its floor
    slab's top, 0.320.
  - Kits pair with buildings in `CATALOG.md`'s pairing table, never in a
    sidecar.
- **Yard pieces** stand in a house's back yard, or in the yard of a housing
  company (a waste shelter, a bicycle shelter), seen past the house from
  the street and so at a house's distances:
  - Provisional ceilings, no floors: `LOD0` 800, `LOD1` 200. `LOD2`
    recommended, with no band yet: record its cost and what it drops,
    reviewed at the screen-size switches. Texture 512; the normal map is
    required, as the sidecar names it.
  - Pivot on the ground at the centre of `LOD0`'s plan bounds, roof and
    overhangs included, as a building's: a yard piece rests on the lawn
    along its whole outline rather than on feet, and its plan bounds are
    the consumer's obstacle. Every tier keeps that pivot and those bounds.
  - Front toward Blender `-Y` where the piece has one (a shelter's open
    side, a playhouse's door); none is invented for a trampoline.
  - 1–2 named variants, in the paints of the houses they stand behind; a
    housing company's shelters three (red ochre, dark grey, brown), for its
    timber and brick blocks.
  - What a roofed piece has follows the building rules for it: a hollow
    chimney, glazing, roof overhangs. No interior is modelled beyond what
    an open side shows.
  - A playhouse's door is child-scale, about 1.2–1.6 m, outside the
    2.0–2.4 m band: the sidecar states no door, so no consumer scales by
    it. Check it against the 1.8 m figure and a 1.1 m child.
  - They ship the buildings' facts sidecar, version 4, with no storeys or
    dwellings and no doors; the footprint is the ground-contact plan
    outline, so the consumer can place them.
- **Shop yard pieces** (`props/shop_yard/`: trolleys and their shelter, roll
  cages, a pallet stack, a baler) stand on the paving of a shop, a works, a
  restaurant or a clinic:
  - The yard pieces' ceilings, `LOD2`, texture, pivot, plan bounds and facts
    sidecar; no doors in the sidecar.
  - Front toward Blender `-Y` where the piece has one: a shelter's open end,
    the trolleys' handles, a baler's door. None for a pallet stack.
  - Opaque: a trolley's or a roll cage's wire is a painted lattice on closed
    solids, with its handles, posts and rails real, and a cage is loaded. The
    lattice takes a denser atlas cell, recorded in `notes.md`. A shelter's
    clear panels are left out, not imitated.
  - 1–2 named variants. No chain's colours; Finnish generic words only.
- **Shore pieces** (docks) run out over the water from a lakeside lot's
  shore edge, each its own asset, separate from the cottage and sauna:
  - All four tiers, `LOD0`–`LOD3`: a dock is seen across open water.
    Provisional ceilings, no floors: `LOD0` 600, `LOD1` 250, `LOD2` 120,
    `LOD3` 48. Texture 512; the normal map is required, as the sidecar
    names it.
  - Frame, as exported: the shore line is `z = 0` and the water lies at
    `z < 0`; `y = 0` is the ground at the shore edge. The pivot is on the
    shore line at the middle of the dock's root, and nothing lies landward
    of it. In Blender the dock runs toward `+Y`.
  - It reaches 6–10 m out. One level deck, at most one step down near the
    shore, its top over the ground as `notes.md` states under
    `Construction`: the consumer sets the dock's height, the deck about
    0.3–0.5 m over its own water level.
  - Piles reach about 2 m below the deck, their feet at `y` −2.5 to −1.0;
    the consumer lets the lake bed cut them. The one class with geometry
    under the ground.
  - Every tier keeps `LOD0`'s pivot, plan bounds and pile feet.
  - The preview's floor lies at the pile feet, so the piles show.
  - 1–2 named variants, in the timber of the cottage they belong to.
  - They ship the buildings' facts sidecar, version 4, with no storeys,
    dwellings or doors; the footprint is the deck's plan outline.
- **Cemetery pieces** furnish a churchyard, whose lot, paths and lawn are the
  consumer's. Several hundred graves show at once, so a row is one light mesh:
  - All four tiers, `LOD0`–`LOD3`. Provisional ceilings, no floors: `LOD0`
    400, `LOD1` 150, `LOD2` 90, `LOD3` 60 (five plain closed boxes: the
    stones of a row stay apart on every tier). A single stone or a grave
    candle carries about a quarter of that at most. Texture 512; the normal
    map is required, as the sidecar names it.
  - **A row** is five graves side by side along `X`, the stones' faces toward
    the front (Blender `-Y`), each with its low planting before it, on the
    lawn: no ground plate. Its placement pitch, five grave widths, is stated
    in `notes.md` under `Construction`, and nothing reaches past half of it
    either side, so rows continue each other. Several rows of one family
    differ in their stones, so that a field of them does not repeat visibly.
  - **Single stones** are the family's own types, one asset each, on the
    family's shared atlas.
  - Pivot on the ground at the centre of `LOD0`'s plan bounds; every tier
    keeps that pivot and those bounds.
  - Plain Finnish types, checked against the 1.8 m figure: a low wide stone
    about 0.6–0.9 m high, an upright one to about 1.5 m, an urn stone to
    about 0.7 m, an older cross. No readable name, date or text and no
    portrait: an inscription is faint strokes in the texture.
  - Weathered and cared for: some lichen, no decay, no toppled stone.
  - A grave candle is lit at night: its flame and cover in their own colour
    in the emission mask, default off (Output Contract).
  - 1–2 named variants.
  - They ship the buildings' facts sidecar, version 4, with no storeys,
    dwellings or doors; the footprint is the ground-contact outline.

## Vehicles

Vehicles share format, colour spaces, licensing, reference policy, Texture
Requirements, `Z`-up authoring with `+Y`-up export, and the
`build.py`/`preview.png`/`notes.md` workflow with buildings and props. The
consumer turns the wheels, lights the lamps and paints the body itself, per
vehicle, from ids stored in the mesh, so everything else differs. Lamp and
glass groups the consumer does not use yet are still required, so no model is
reworked later.

### Scope, direction and layout

- **Road vehicles as closed exterior shells.** No rig and no animation: the
  wheels are parts of the one mesh, and the consumer spins and steers them.
  One mesh and one material per tier; no separate wheel files.
  - No interior and no seats in the body mesh, on any tier; glass stays
    opaque.
  - Reserved, not built yet: an optional `export/<asset_name>_interior.glb`
    in the body's frame and origin, one mesh and one material, about 400
    triangles (seat shapes, dashboard, steering wheel, optionally a driver's
    silhouette). The sidecar's `interior` is `null` until it exists; adding
    it later changes no body mesh.
  - Not yet: trailers other than the timber combination's, the peat
    train's and the harvester wagon, emergency and service vehicles; each
    gets its rules when work starts.
- **Direction (the owner's):** cars follow European and Japanese models,
  trucks European only, of 2005–2020: modern everyday vehicles. Generic
  composites with no recognisable make: no badge, signature grille, lamp
  graphic or real livery. Gather references before design in
  `reference/vehicles/` (Reference Image Policy).
- **Layout:** `vehicles/<class>/<asset_name>/`, class `car`, `van`, `truck`,
  `bus` or a timber, peat or machine class (Repository Structure): the props' files with all four tiers,
  `_emission.png` required, `_normal.png` optional, the facts sidecar, and
  `glass_texels.png` beside `notes.md` (Glass).
- **A builder writes** each tier's parts as `vehicle_build.Piece`s (`body`,
  `mirror`, and `wheel` with its part, centre and steer flag), a texture
  generator that also writes `glass_texels.png`, `check_layout()` and
  `facts()`; everything else is `vehicle_build.VehicleAsset`'s.
- **Frame:** Blender `Z` up, front toward `-Y`; exported `+Y` up, nose toward
  `+Z`. `+X` is the driver's left in both frames, so a left lamp has `x > 0`
  and sits on the viewer's right in a front view. "Left" and "right" always
  mean the driver's.
  - Origin on the ground at the centre of the body's plan box (length x
    width, mirrors excluded), one origin for every tier.
  - Tyres touch the ground exactly and nothing is below it, on every tier.
  - Symmetric about `x = 0`: wheel and lens pairs mirror within 1 mm. Only
    a rear fog lamp, a single reverse lamp, a plate lamp, a beacon or a
    sign may stand alone off the centre line.

### Class boxes

Hard limits: the consumer parks and queues every vehicle of a class as its
box.

| Class | Length x width x height (m) | Mirrors, a side | Atlas |
| --- | --- | --- | --- |
| `car` | 4.50 x 1.80 x 1.95 | 0.12 | 1024 |
| `van` | 6.00 x 2.10 x 2.70 | 0.25 | 1024 |
| `truck` | 8.00 x 2.55 x 3.80 | 0.25 | 1024 |
| `bus` | 12.00 x 2.55 x 3.20 | 0.25 | 1024 |
| `timber_truck` | 10.00 x 2.55 x 4.20 | 0.25 | 1024 |
| `timber_dolly` | 4.80 x 2.55 x 1.50 | none | 1024 |
| `timber_trailer` | 12.90 x 2.55 x 4.20 | none | 1024 |
| `peat_truck` | 10.00 x 2.55 x 4.20 | 0.25 | 1024 |
| `peat_trailer` | 12.90 x 2.55 x 4.20 | none | 1024 |
| `tractor` | 5.85 x 3.65 x 3.35 | 0.25 | 1024 |
| `harvester_wagon` | 9.15 x 4.05 x 4.50 | none | 1024 |
| `wheel_loader` | 9.05 x 3.45 x 3.45 | 0.25 | 1024 |
| `forklift` | 3.65 x 1.25 x 2.25 | none | 1024 |
| `harvester` | 7.55 x 2.95 x 3.95 | 0.25 | 1024 |
| `forwarder` | 10.05 x 2.95 x 3.95 | 0.25 | 1024 |

- Width is without mirrors, and nothing but the mirrors reaches past it: the
  validator takes vertices outside it, above the lowest wheel centre and in
  the front half, for mirrors.
- The box holds for every tier as exported, wheels straight ahead; a steered
  wheel may leave it.
- Sizes are targets within ±0.05 m. A target that equals a class limit has
  −0.05 to 0, so it is built slightly under. Record targets and built sizes
  in `notes.md`.

### Wheels

- In `source.blend` each wheel is its own object with its origin at the
  wheel centre (the `<asset_name>_parts` collection); the tier that exports
  is the join of the tier's pieces.
- A closed solid (tyre, rim face, inner face) with a corner at the very
  bottom, so it rests on the ground exactly and a turned wheel shows no hole
  (`vehicle_build.wheel_solid()`). A twin rear pair is one part a side. At
  most 8 parts, numbered in sidecar order: front axle first, left before
  right (1 front left, 2 front right, 3 rear left, 4 rear right).
- `LOD0` 16–20 sides, `LOD1` 8–10; from `LOD2` the wheels are body (part 0).
- The arch is a dark recess. Each wheel straight ahead, and each front wheel
  turned 35° either way about the vertical through its centre, keeps 10 mm
  from every body triangle. A forklift's rear wheels steer instead, 70°
  either way (Off-road machines).
- Signs, in the exported frame: a positive steer angle turns the wheel's
  nose toward `+X`, the driver's left (a rotation about `+Y` through the
  wheel centre); a positive spin rolls it forward (about `+X`, the top of
  the tyre moving toward `+Z`).
- No brake discs, suspension or tread geometry.

### The timber combination

A Finnish timber truck with its trailer, as three rigid models that the
consumer couples and lets follow each other: the truck (`timber_truck`),
the trailer's front bogie with its drawbar (`timber_dolly`) and the trailer
body with its rear bogie (`timber_trailer`). They follow every vehicle rule
but these. Their shared atlas and solids are `scripts/timber_unit.py`'s.

- **Origins,** on the ground. The truck: the centre of its plan box, as
  every vehicle. The dolly: the turntable's axis; its box runs from
  `z` +3.60 (the drawbar's eye) to −1.20. The trailer body: the centre of
  its rear axle group, midway between the first and last axle; its box runs from `z` +9.90 to −3.00.
- **Coupling points,** exact, in the exported frame and stated in the
  sidecar's `coupling`: a follower's `eye` is pinned to its leader's `tow`.

| Unit | `eye` | `tow` |
| --- | --- | --- |
| `timber_truck` | — | (0, 0.90, −4.60) |
| `timber_dolly` | (0, 0.90, 3.60) | (0, 1.25, 0) |
| `timber_trailer` | (0, 1.25, 8.70) | — |

- Coupled and straight the train is 24.90 m long. Nothing touches while a
  unit turns up to 60° either way about its `eye`: truck and drawbar, dolly
  and trailer body keep 10 mm.
- **The logs are a part,** `load`, on the truck and the trailer body, so the
  consumer can hide them on the empty leg: R 9, on every tier, `LOD2` and
  `LOD3` included; besides them only a forwarder uses it. Unpainted, no lamp or glass
  face, its top at most at 4.20 m. The vehicle is whole without it: bunks,
  stanchions and frame stay, closed under the logs, with nothing of the
  load left behind.
- **Lamps and glass:** the truck as class `truck`. The trailer body: 3 (or
  1 and 2), 4, 5 and 15, at the rear and the sides only; 6 optional. The
  dolly: 15 at the sides. Neither has glass (its `glass_texels.png` is
  there and empty), mirrors or a steering wheel part; dolly and trailer
  wheels do not steer.
- **Sidecar:** the truck's and the trailer's `cargo` is the space between
  the stanchions, with `door` `null`; the dolly's is `null`. The truck's
  `doors` are its two front doors; the other two units list none.

### The peat train

A Finnish peat truck with its full trailer (*turverekka*): `peat_truck`, the
timber combination's own `timber_dolly`, and `peat_trailer`. Origins, boxes
along `z`, coupling points, the train's length and its 60° turn are the
timber truck's and timber trailer's. They differ in this:

- **Bodies as the real ones:** tall, smooth, closed side-tipping boxes,
  white or a muted colour, no outside ribs, a tarpaulin edge on top, rear
  double doors, the opening side on the driver's left. Modelled closed. The
  frame's top is lowered to about 1.25 m; no crane, bunks or stanchions.
- **No `load` part:** the bodies are closed, so full and empty look alike.
- **Lamps and glass:** as the timber truck's and trailer's.
- **Sidecar:** `cargo` is the body's inside, its `door` `rear`. The truck's
  `doors` are its two front doors and the rear cargo door, the trailer's the
  rear cargo door alone.

### Off-road machines

A tractor (`tractor`) with a collector-type peat harvester wagon
(`harvester_wagon`), a wheel loader (`wheel_loader`), a forklift
(`forklift`), and the forest machines, a harvester (`harvester`) and a
forwarder (`forwarder`). They follow every vehicle rule but these. Field and yard only;
all but the forklift are wider than a road lane.

- **Tractor and wagon** couple as the towed trains do, `eye` on `tow`:

| Unit | Origin, on the ground | Box along `z` | `eye` | `tow` |
| --- | --- | --- | --- | --- |
| `tractor` | the centre of its plan box | −2.925 to +2.925 | — | (0, 0.50, −2.60) |
| `harvester_wagon` | midway between its tandem axles | −1.70 to +7.45 | (0, 0.50, 7.45) | — |

  Coupled and straight they are about 14.6 m long. Nothing touches, 10 mm
  kept, while the wagon turns up to 45° either way about its `eye`;
  `notes.md` states that limit, the sidecar does not.
- **Wheels:** twin tyres are one part a side. The tractor's front wheels
  steer; the wagon's and the loader's never do. The wagon's small gauge
  wheels at the pickup are body, not parts, and clear the ground.
- **The loader steers by bending** at a joint midway between its axles, up
  to 40° either way. Its moving pieces are parts (Ids, R 10–12): the front
  frame, which carries the front wheels and the arms, the lifting arms and
  the bucket. Each is a closed solid, the body is whole behind it, and in
  every pose within the limits the front frame keeps 10 mm from the body and
  no hole shows at a joint. `LOD0` and `LOD1` carry the parts; from `LOD2`
  they are body, as wheels are. Exported straight, the bucket low.
- **Its sidecar is version 5,** which is version 3 with one more list,
  `joints`, one entry per moving part in part order: `part`, `parent` (0 the
  body), `point` [x, y, z], `axis` (a unit vector), `min_deg`, `max_deg` and
  `carries` (the wheel parts that move with it: [1, 2] on the front frame,
  empty on the others). Angle 0 is the exported pose, positive by the
  right-hand rule. Every other vehicle but the forklift and the forest
  machines stays at version 3.
- **The forklift** is a four-wheeled electric counterbalance truck of about
  2.5 t with an open cab, its box measured over the forks:
  - **The rear wheels steer,** parts 3 and 4 and their axle alone, up to 70°
    either way, the sign as every wheel's: a left turn takes a negative
    angle. The front wheels do not.
  - **The lift is two parts that slide** straight up (Ids, R 13–14): the
    inner mast, on the body, and the fork carriage with the forks, on the
    inner mast; the fixed outer mast is body. About 1.5 m each. Each part is
    a closed solid, the body whole behind them, and at every height both
    keep 10 mm from the body and the wheels. `LOD0` and `LOD1` carry the
    parts; from `LOD2` they are body. Exported forks down, just clear of the
    ground.
  - **Its sidecar is version 6:** version 5 with `kind` (`turn` or `slide`)
    after `parent` in each joint and `min_m` and `max_m` after `max_deg`. A
    slide has `axis` [0, 1, 0], `min_m` 0 and its degrees `null`; `point` is
    a point of the part on the centre line. The loader stays at version 5.
  - **The cab is open:** the overhead guard on four real posts, the gaps in
    the mast and the guard real, not painted or cut out. The seat, the
    steering wheel and the dash show through it, so they are plain solids of
    the body, the one exception to no seats. No driver, no glass, no
    mirrors; `doors` is empty and `cargo` `null`.
  - **Lamps:** 3 (or 1 and 2), 4, 5, 6, 7 and 13, an amber beacon on the
    guard; 8, 9 and 12 optional.
- **The forest machines** each stand on eight wheels in two bogies and bend
  at a joint midway between them, up to 40° either way:
  - **The front half is the body:** cab, glass, doors and front lamps. The
    rear half is a part (Ids, R 15) that carries wheels 5–8, the engine on
    the harvester, the load space on the forwarder. No wheel steers, and
    every wheel stands on the ground in the exported pose, which is
    straight, every joint at 0.
  - **The crane** is four parts, each on the one before (R 16–19): the
    pillar, which turns about the vertical, the main boom, the outer boom
    and the head (a harvester head, a grapple). The pillar stands on the
    body of the harvester and on the forwarder's rear half. It is exported
    folded for standing, the head at rest. Its limits are stated for later
    use; only the exported pose is checked for clearance.
  - Each part is a closed solid, the body whole behind it. The rear half,
    with all it carries, keeps 10 mm from the body through the whole bend,
    and no hole shows at the joint. `LOD0` and `LOD1` carry the parts; from
    `LOD2` they are body.
  - **The logs are a part** on the forwarder, `load` (R 9), under the timber
    combination's rules: on every tier, hidden on the empty leg, the bunks
    whole without it. They stay under the class box's height.
  - **Lamps may sit on the rear half** (R 15 with the lamp's id in G): the
    one exception to lamps on the body. Glass stays R 0.
  - **Their sidecar is version 5,** `joints` in part order. The rear half's
    `carries` is [5, 6, 7, 8], on the forwarder [5, 6, 7, 8, 9]; the crane's
    are empty.
- **Lamps:** the tractor, the loader and the forest machines as every vehicle, plus 13, an amber
  beacon on the roof, and 16, work lamps at the front and the rear of the cab
  roof; no 15. The wagon: 3 (or 1 and 2), 4 and 5, at the rear and the sides.
- **Glass:** the tractor, the loader and the forest machines 32, 33 and 37;
  the wagon none.
- **Doors and cargo:** `cargo` is `null`, but the forwarder's, which is the
  space between its stanchions with `door` `null`. A forest machine lists
  the left cab door. The tractor lists both cab doors as
  its front row, the loader the left one; each stands on the cab's side,
  which lies well inside the plan box, over the wheels. The wagon has none.
- **Parked copies:** a machine that stands on a works lot as scenery is also
  exported as a plain static asset, `<name>_pysakoity` in
  `buildings/industrial/`, derived from the vehicle's own mesh and atlas so
  the shape is built once. It follows the buildings' contract: no `COLOR_0`,
  its own colour baked in the albedo, the wheels merged, the version 4
  sidecar with the footprint and no doors or storeys, unlit. Tractor and
  wagon are one coupled copy.

### Ids

Every tier has one colour attribute, `COLOR_0`, normalised `UNSIGNED_BYTE`
`VEC4`, id n stored as the byte n:

| Channel | Meaning | Values |
| --- | --- | --- |
| R | part | 0 body; 1..8 the wheel parts; 9 a timber unit's or a forwarder's `load`; 10 a wheel loader's front frame, 11 its lifting arms, 12 its bucket; 13 a forklift's inner mast, 14 its fork carriage; 15 a forest machine's rear half, 16 its crane's pillar, 17 main boom, 18 outer boom, 19 head |
| G | surface | 0 plain; 1..16 a lamp; 32..47 glass |
| B | paint | 255 on painted body panels, 0 elsewhere |
| A | unused | 255 |

- One R, one G and one B per triangle: ids never blend, and paint never
  fades across a panel edge. A lamp or glass face is unpainted body
  (R 0, B 0); a forest machine's lamp may be on its rear half (R 15).
- Set each face's surface and paint as it is made
  (`vehicle_build.Builder.face(..., surface=, paint=)`) and each wheel's part
  on its piece. `VehicleAsset` writes them as the `FLOAT_COLOR` corner
  attribute `metrum_ids`, never `BYTE_COLOR` (sRGB bends it), on every piece
  before the join (a piece without it joins in as A = 0), and refuses a tier
  with A != 1 or two ids in one polygon.
- The export writes `metrum_ids` as `COLOR_0` and no other colour, Draco and
  meshopt off, then rewrites it as exact bytes
  (`vehicle_ids.convert_color0_to_ubyte()`, which refuses a value more than
  1e-3 off a byte). The consumer truncates any other form, so the byte form
  is required. No other custom attribute ships.
- Standard glTF viewers multiply `COLOR_0` into base colour and show these
  files dark, and Blender's importer reads it as sRGB bytes. Nothing here
  reads it that way: previews use the plain material, `review_asset.py`
  cuts `COLOR_0` out of the imported materials (so its mip renders work on
  vehicles), and the review sheet and the validator read the accessors
  (`scripts/vehicle_ids.py`).

### Lamps

Ordinary faces of the mesh with a lamp id in G, unlit in the albedo and lit
in their own colour in the emission. No glow, halo or beam geometry.

| Id | Group | Colour | Where |
| --- | --- | --- | --- |
| 1 | `tail` | red | rear, both sides |
| 2 | `brake` | red | rear, both sides; a car's high-mounted lamp |
| 3 | `tail_brake` | red | a rear lens that is both |
| 4 | `indicator_left` | amber | front, rear and side repeater, left |
| 5 | `indicator_right` | amber | the same, right |
| 6 | `reverse` | white | rear |
| 7 | `low_beam` | white | front, both sides |
| 8 | `high_beam` | white | front, both sides |
| 9 | `daytime` | white | front, both sides |
| 10 | `fog_front` | white | optional |
| 11 | `fog_rear` | red | optional |
| 12 | `plate` | white | rear plate lamp, optional |
| 13 | `beacon` | amber on the off-road machines; elsewhere not defined yet, white, amber or red accepted | roof |
| 14 | `sign` | not defined yet; white, amber or red accepted | taxi sign, bus destination board; reserved |
| 15 | `marker` | amber, white, red | truck and bus outline lamps |
| 16 | `work` | white | a tractor's, a wheel loader's and a forest machine's cab roof, front and rear |

- Every vehicle but a forklift has 3 (or 1 and 2), 4, 5, 6, 7, 8 and 9; a car also a
  high-mounted 2 on the centre line, a truck 15.
- Low beam, high beam and daytime are separate faces even inside one
  headlamp.
- A lens is a connected group of same-id faces; the sidecar lists each one,
  measured from `LOD0`.
- `LOD0` and `LOD1` carry every lamp face; `LOD2` keeps the ids on flat faces
  inside the same lens rectangles; `LOD3` has none.

### Glass

Opaque, dark and glossy, in the Style Direction glass band. It is painted
neutral dark, each pane a little darker at its foot and lighter at its head,
not with `glazing.rooms()`: a room's lit wall reads as a stain on a
windscreen. The seals round it are black rubber, so vehicle glass need not
be darker than its casing. Every pane is its own tagged faces, so tint, lit
cabins and see-through glass can come later without touching a model.

| Id | Group | Covers |
| --- | --- | --- |
| 32 | `glass_windscreen` | the windscreen |
| 33 | `glass_front_side` | front door windows; a cab's side windows |
| 34 | `glass_rear_side` | rear door and quarter windows |
| 35 | `glass_rear` | rear window or tailgate glass; a van's glazed rear doors |
| 36 | `glass_roof` | a glass roof or sunroof (optional) |
| 37 | `glass_cab_rear` | a truck or pickup cab's rear window |
| 38 | `glass_saloon` | a bus's passenger windows; a van's load-area windows |
| 39 | `glass_door` | a bus's glazed doors |
| 40–47 | reserved | |

- Separate faces, paint 0. Mirror glass, lenses and plates are not glass. A
  car has at least 32–35, a van and a truck 32 and 33, a bus 32.
- `LOD0` and `LOD1` carry every glass id. On `LOD2` a wholly glass face keeps
  its id, and the side glass may merge into one band a side, tagged 33.
  `LOD3` has none; its glass is in the texture.
- In the emission, glass texels hold a dim, neutral lit cabin:
  `glazing.night_rooms()` at about a quarter, no colour. The consumer keeps
  it dark until lit cabins are built.
- The texture generator writes `glass_texels.png` beside `notes.md` with
  `vehicle_ids.save_glass_texels()`: atlas size, 8-bit grey, 255 where glass
  covers half a texel or more, rows as the atlas PNGs. It is the validator's
  record of which texels are glass, and does not ship.

### Paint, textures and variants

- **Paint:** painted panels (B = 1) are neutral light grey in the albedo,
  about 0.75 linear, with panel gaps and light wear only; the consumer
  multiplies them by the vehicle's paint colour, so no body colour is baked.
  Plates are blank white rectangles, unpainted.
  - The level is the panel field of `LOD0` and `LOD1`: the area-weighted
    median of the painted texels, 0.70–0.80 linear, so every vehicle takes
    a paint alike. Seams and trim lines do not move it; never brighten the
    base or unpaint trim to reach it.
  - Every tier's area-weighted painted mean is within 10 % of `LOD0`'s, so
    a vehicle keeps its brightness at a tier switch. Far tiers give their
    painted faces flat light texels and their glass, wheels and underbody
    unpainted dark faces, each in its own block of the atlas.
- **Textures:** albedo per variant, ORM and emission required, a normal map
  optional; external PNGs, one set for every tier, one material slot. A
  1024 atlas for every class, exactly: about 64 texels/metre on a truck,
  about 128 on a car, with lamps and wheel faces denser still. Mirrored
  left/right UVs are fine
  except under lettering. The emission holds the lit lenses, the lit cabin on
  glass and black everywhere else, bound with factor zero.
- **Variants:** `plain` (paint true) on every vehicle. A livery is another
  albedo on the same geometry; one that paints its panels in full colour is
  marked paint false, and the consumer then paints it white. A livery names
  no real company and copies no real mark.

### Tiers

Ceilings, no floors; every tier shares the origin, plan box and textures.
The distances assume a 4.5 m car on a 1080p screen at a 75° vertical FOV:
about 105 px long at 30 m, 32 at 100 m, 8 at 400 m.

| Tier | Seen at | Car | Van | Truck, bus | Must keep |
| --- | --- | --- | --- | --- | --- |
| `LOD0` | under 30 m | 3,000 | 3,500 | 4,500 | wheel parts (16–20 sides), every lamp and glass face, mirrors, arches |
| `LOD1` | 30–100 m | 900 | 1,000 | 1,400 | wheel parts (8–10 sides), every lamp and glass face |
| `LOD2` | 100–400 m | 220 | 260 | 350 | silhouette; wheels as body; lamp ids on flat faces; glass ids on wholly glass faces; paint |
| `LOD3` | beyond 400 m | 40 | 40 | 60 | a box with the roofline; paint only (R 0, G 0) |

The timber combination's ceilings, provisional, `load` included; `LOD3`
keeps the outline with and without its `load`:

| Tier | `timber_truck` | `timber_dolly` | `timber_trailer` |
| --- | --- | --- | --- |
| `LOD0` | 6,500 | 1,800 | 5,000 |
| `LOD1` | 2,000 | 550 | 1,500 |
| `LOD2` | 500 | 120 | 350 |
| `LOD3` | 80 | 24 | 60 |

The peat train's and the off-road machines' ceilings, provisional:

| Tier | `peat_truck` | `peat_trailer` | `tractor` | `harvester_wagon` | `wheel_loader` | `forklift` |
| --- | --- | --- | --- | --- | --- | --- |
| `LOD0` | 5,000 | 3,000 | 4,500 | 4,000 | 5,000 | 4,000 |
| `LOD1` | 1,600 | 900 | 1,400 | 1,200 | 1,500 | 1,200 |
| `LOD2` | 420 | 250 | 350 | 320 | 380 | 320 |
| `LOD3` | 60 | 40 | 60 | 60 | 70 | 60 |

The forest machines' ceilings, provisional, the forwarder's with its `load`:

| Tier | `harvester` | `forwarder` |
| --- | --- | --- |
| `LOD0` | 6,000 | 6,500 |
| `LOD1` | 1,800 | 2,000 |
| `LOD2` | 450 | 500 |
| `LOD3` | 70 | 80 |

### Facts sidecar

`export/<asset_name>.model.json`, version 3 with `"kind": "vehicle"`
(`scripts/model_facts.py`); a wheel loader and a forest machine write version
5 and a forklift version 6 (Off-road machines); buildings, boundary props and plinth pieces
write version 4 in the same sequence. The
exported frame, geometry and files only. Version 3 is version 2 with the
`doors` list added.

- The `build.py`'s `facts()` states `cargo` (`model_facts.cargo_box()`;
  `None` for a car) and `doors` (`model_facts.side_doors()` and
  `rear_door()`, from the shut lines its atlas draws), and may override `lamps`, `glass`, `coupling` or
  `interior`. `VehicleAsset.write_facts()` measures the rest from `LOD0` and
  reads counts, bounds, id flags and hashes from the exported files.
- In order: `schema`, `version`, `kind`, `name`, `path`, `source`,
  `license`; `bounds` (`LOD0`, mirrors included); `body` (class, length,
  width without and with mirrors, height, wheelbase from the first to the
  last axle, front and rear overhang, ground clearance: the lowest body
  point); `axles`, front first (z, track, steer, twin); `wheels`, one per
  part in part order (id such as `front_left`, part, axle, side, centre,
  radius, width, steer; centre.y equals the radius); `attributes`
  (`{"set": "COLOR_0", "r": "part", "g": "surface", "b": "paint",
  "version": 1}`); `lamps`, one per lens (group, lamp id, side
  left/right/centre, position front/rear/side/roof from the facing's
  dominant axis, colour white/amber/red when lit (the group's own; a
  marker's is read from its emission texels or stated with
  `lamp_lens(colour=)`), centre, unit outward facing, width along up x facing,
  height across it); `glass`, one per group present (group, id, area in
  m²); `cargo` (a van's or truck's load box: min, max, door), `null` for a
  car; `doors`, one per door, front row first, left before right, the
  rear's last (side left/right/rear, row front/rear/cargo, centre, width
  of the opening along the body); `coupling`, `null` but on a timber or peat unit,
  a tractor or its wagon (`eye` and `tow`, each a point or absent); `interior`, `null` or the
  file, its triangles and hash; `lods`, all four (file, triangles, hash, and
  whether the tier has wheel parts, lamp ids, glass ids); `textures` (orm,
  emission, normal or `null`); `variants` (name, albedo file and hash,
  paint); `default_variant`; `preview` (`preview.png` in the asset folder).
- The lists and `LOD0` agree both ways, every lens has a face, and its
  colour matches the emission texels its faces sample. No seats,
  weights, palettes or other consumer terms.
- **Doors** are where a person reaches the vehicle, as painted shut lines,
  not geometry. "Left" and "right" are the driver's; the drive side is the
  consumer's setting and is not stated.
  - `centre` is the middle of the opening on the body's skin, at ground
    level (y = 0), with no standing offset: a side door on the plan box's
    side or up to 0.15 m inside it (a cab narrower than its load box),
    never outside; a rear door on the centre line, on the plan box's rear.
    An off-road machine's cab doors are the exception (Off-road machines).
  - `row` is `front` or `rear` for side doors and `cargo` for a load door
    or tailgate, on the rear or a side. A rear door is always `cargo`.
  - A car, van, truck or tractor has both front doors, a wheel loader and a
    forest machine the left one, a bus at least one door, a forklift none. The
    front row mirrors within 1 mm; the other rows mirror where both sides
    have a door (a van may have one sliding door).
  - A van or truck (class `truck`) has a cargo door where `cargo.door` says, no wider than
    the load box.
- A full rebuild rewrites it; `build.py -- facts` rewrites it alone, from a
  committed tree.

### Previews and the review sheet

- `preview.png` is the catalog setup with the painted panels multiplied by
  the asset's `preview_paint`, or white (the albedo as shipped); a
  paint-false livery is always shown white, as the consumer paints it.
  `variants.png` has every variant by day and at night with the driving
  lamps lit (tail, tail and brake, low beam, daytime, markers).
- The review sheet is one command, `scripts/review_vehicle.py`, into
  `review/` and never committed: side, front, rear, top and three-quarter
  views; the front wheels turned ±35° (a forklift's rear ones ±70°); each lamp group lit in turn, and tail,
  low beam and brake together at night; the cabin lit; a false-colour view of
  the ids; white, dark grey and red paint through B; the four tiers side by
  side at 30, 100 and 400 m; a 1.8 m figure and the class's bay outline (car
  2.5 x 5.0 m, van and truck 3.0 x 8.0 m, bus 3.0 x 13.0 m; a
  timber, peat or machine class its class box). A timber unit is also shown
  with and without its `load`, a wheel loader bent both ways and with its
  arms and bucket at their limits, a forklift with its forks raised, and a coupled train straight and turned. It stands in for
  the six pre-export views; the far side is the mirror check's.

## Vegetation

Plants share format, colour spaces, licensing, reference policy, Texture
Requirements, `Z`-up authoring with `+Y`-up export, and the
`build.py`/`preview.png`/`notes.md` workflow with the other classes. Their
leaves are alpha-tested cards and the consumer sways them from data in the
mesh, so materials, frame, tiers and sidecar differ.

### Scope and layout

- **Garden and yard plants:** shrubs (a red currant bush) in
  `vegetation/shrubs/`, trees (an apple tree) in `vegetation/trees/`
  (Repository Structure). Forest trees, their impostors and wind are the
  consumer's.
- Each plant is designed from researched real Finnish and Nordic examples,
  the owner asked first (AI Behaviour Guidelines). Its shapes are separate
  assets of one family sharing one texture set, written into each member's
  `export/` under that member's name as a family's atlas is (Props).
- Names are descriptive Finnish `snake_case`: `punaherukka`,
  `punaherukka_nuori`; `omenapuu_vanha`, `omenapuu_kalteva`,
  `omenapuu_nuori`.
- **Tooling:** the build kit `scripts/vegetation.py` (Shared scripts),
  the `vegetation` block's schema in `model_facts.py`, and the validator
  classes `vegetation_shrub` and `vegetation_tree` with the class's
  `CUTOUT_APPROVED` entry. A family's two atlases are painted by one
  generator, its layout plain data that the members' `build.py` files read
  through `vegetation.Layout`.

### Materials and textures

- **Two material slots,** the same on every tier with the same textures:
  - `<asset_name>`, opaque, back faces culled: wood, and an apple's fruit
    on `LOD0`.
  - `<asset_name>_cutout`, `MASK` (Texture Requirements, Cutouts): the leaf
    cards, fruit cells and the far-view cell.
  - Fruit stays in these two, never a third. Currant berries are cutout
    cells on crossed card pairs on every tier; apples are geometry on the
    opaque material on `LOD0` and cutout cells below it.
- **Both carry albedo, ORM and a normal map** (Repository Structure): the
  cutout's normal map is the class's exception to Cutouts. ORM's B
  (metallic) is 0; G (roughness) about 0.55–0.75 on leaves, 0.30–0.40 on
  fruit, 0.85–0.95 on bark.
- **The cutout is approved for the whole class.** `MASK`, never `BLEND`;
  the `alphaCutoff` comes from the mip review, 0.5 by default, recorded in
  `notes.md`. The consumer draws at the file's cutoff.
- **Cards** are back-to-back single-sided pairs 0.5 mm apart, each face
  culled from behind, never `doubleSided`. Both faces carry the same
  normal, bent outward from the crown's centre (about 0.6 outward + 0.4
  face + 0.25 up, normalised), which the normal map perturbs. Ceilings
  count both faces.
- **Cutout atlas:** 1024, of cells, not a tiling tile: leaf cells (shoots;
  a tree's branch clusters too), fruit cells and one far-view cell, laid
  out freely and listed in the sidecar. Cards at about 512–1,000 texels/m.
- **Opaque atlas:** 512 for a shrub, 1024 for a tree: a full-height bark
  band that tiles in V, U running once round each stem, padded
  periodically (Atlas padding and filtering), and fruit, cut-branch and
  wound cells. Bark at about 256 texels/m.
- Both densities are the class's deviations from 64 texels/m; `notes.md`
  records each asset's.
- Painted with `atlas.Canvas`, supersampled (Texture Requirements); palette
  per Style Direction. Weathering moderate: some leaf spot and late-summer
  yellowing, no neglect.
- **Mips:** coverage-preserving mips per cell are the consumer's; it ships
  the cutout albedo uncompressed with them, and the opaque albedo, ORM and
  normals through its own compression. Authoring reviews coverage per cell
  and per mip, as for any cutout.
- **One look:** late summer, fruit ripe; one named variant per family
  (e.g. `ripe`). A further season (blossom, unripe) needs the owner and the
  consumer: the consumer has no season state, and each cutout albedo
  variant costs about 5.6 MB.

### Vertex data (wind version 1)

| Attribute | Channel | Meaning |
| --- | --- | --- |
| `COLOR_0` | RGB | on cards, crown occlusion, grey, about 0.8–1.0; on wood, tint, 1 for none; the consumer multiplies it onto the albedo |
| `COLOR_0` | A | sway weight on the consumer's absolute scale, multiplying the sway its trees get: 0 at the trunk or stem base, about 0.25 at a currant's shoot tips, 0.6–0.8 at an apple's |
| `TEXCOORD_1` | U | branch phase, 0..1, shared by everything on one branch |
| `TEXCOORD_1` | V | leaf flutter weight; 0 on wood and fruit |

- `COLOR_0` is authored as a corner colour attribute.
- Blender writes `TEXCOORD_1`'s V as 1 − v: author for that and check the
  exported accessor.
- Branch anchor and hierarchy level (`TEXCOORD_2`/`TEXCOORD_3`) are
  reserved for wind version 2 and not exported. No other custom attribute.

### Frame, pivot and tiers

- Metres; Blender `Z` up, exported `+Y` up. The pivot is on the ground at
  the stem base (a shrub: the centre of its stem cluster; a tree: the
  trunk's base centre), one for every tier.
- No front: the consumer turns each plant by a seeded yaw and may scale it
  a little, so author at nominal size.
- A tier's plan bounds need not equal `LOD0`'s; each lies within `LOD0`'s
  grown by about 10 % (card overhang).

| Tier | Shrub | Tree | Keeps |
| --- | --- | --- | --- |
| `LOD0` | 1,500 | 4,000 | every stem or limb and every card pair; a tree's fruit as geometry |
| `LOD1` | 400 | 1,200 | a shrub's main stems, a tree's wood of 3 cm radius and more; fewer, larger cards over the same area; fruit in cells |
| `LOD2` | 60 | 250 | a shrub's last tier: 3–4 crossed pairs on the far-view cell; a tree's trunk and limbs with about 40 large cards on branch-cluster cells |
| `LOD3` | — | 24 | a tree's last tier, required: crossed pairs on the far-view cell |

- Ceilings, both card faces counted; no floors.
- **Switches by screen height** at 1080p and a 75° vertical FOV
  (`px ≈ 703.7 h / d`): `LOD1` at about 150 px, `LOD2` at 50 px, a tree's
  `LOD3` at 12 px. The last tier is drawn down to about 2 px, since yards
  are seen from 100–400 m: a 1.3 m shrub to about 460 m, a 5 m tree to
  about 1,760 m. So the far-view cell's mean colour and coverage match the
  near tiers at a distance. Review renders at each switch and down to 2 px.
- The consumer merges a plant's tiers into one mesh with a tier id per
  vertex, so no tier relies on material state of its own. Shadows are the
  consumer's.

### Facts sidecar

Version 4, as a yard piece's (Props): bounds, the footprint (the
ground-contact outline: the hull of the stems at the ground), no storeys,
dwellings or doors, every tier's file, triangle count and hash, textures,
variants, preview, and the `cutout` block (Cutouts). Plus `vegetation`,
geometry and files only:

- `kind`: `shrub` or `tree`.
- `height_m`.
- `crown`: `width_x_m`, `width_z_m`, `base_y_m`, `centre`.
- `stem`: `count`, `radius_m`, `spread_radius_m`, measured on `LOD0`
  below `y` 0.02 m; the consumer's clearance disc comes from it.
- `cells`, one per cell: `id`, `role` (`leaf`, `fruit`, `blossom` or
  `far`), `material` (`cutout` or `opaque`), `rect_px`, `coverage`,
  `mean_rgb` (linear).
- `fruit`: representation and count per tier, and its cells.
- `cards`, per tier: `pairs`, `area_m2`.
- `alpha_cutoff`.
- `wind`: `version` 1 and the channels (`COLOR_0.a` `sway_weight`,
  `TEXCOORD_1.x` `branch_phase`, `TEXCOORD_1.y` `flutter`).
- `tiers`, per tier: `keeps`, `switch_px`.

A full rebuild rewrites it; `build.py -- facts` rewrites it alone, from a
committed tree.

## Ground Tiles

A ground tile is a set of textures the consumer lays over its own terrain. It
shares colour spaces, map roles, licensing and reference policy with the
other classes; it has no mesh, tiers, pivot or facts sidecar.

- **Layout:** `ground/<asset_name>/` (Repository Structure), the name
  descriptive Finnish `snake_case`. Albedo, ORM and normal map required;
  opaque RGB, no alpha.
- **Size:** a square tile of 8 x 8 m at 2048, 256 texels/metre: the class's
  deviation from 64, since the camera may stand on it. `notes.md` states the
  size in metres, the one number the consumer needs. The tile's `+U` and
  `+V` have no set compass direction.
- **Seamless** in U and V: everything painted wraps, noise is periodic on the
  tile, and the normal map and filtering wrap too.
- **Lies flat:** nothing in it stands up. What has height in life (a stump)
  is painted cut low and flat, seen from straight above; relief is a few
  centimetres at most, in the height channel.
- **No light baked in:** no shadow, no lit side, and only light contact
  occlusion (Texture Requirements, Map roles).
- **Repeats quietly:** no single object the eye finds again at the next
  repeat, no strong direction, no large light or dark patch. Nothing the
  consumer draws itself (wheel tracks, paths, water).
- **Painted by a generator,** as every texture here, no photographs.
- **Variants:** one by default.
- **Review:** the tile alone; three by three repeats from straight above; a
  field of it at a 75° vertical FOV from eye level and from 50 and 150 m,
  mips on; a 1.8 m figure for scale. The mean colour holds down the mip
  chain.
- **`preview.png`:** a flat field of the tile, three by three, with the
  1.8 m figure, in the catalog's lighting.
- `scripts/validate_asset.py` does not take this class: its files, sizes,
  modes, seams and notes order are checked by `scripts/validate_ground.py`.

## Determinism & Reproducibility

Bit-identical rebuilds are unnecessary; the goal is being able to reproduce and
iterate later.

- `notes.md` is the primary record.
- Every asset keeps a cleaned-up `build.py` beside `source.blend`: it
  writes the tiers, previews and facts sidecar. It cannot capture every
  screenshot-driven decision, so it replaces neither.
- **A rebuild is two steps.** The texture generator bakes the PNGs
  (the asset's generator, e.g. `python3 facade_atlas.py export`, or a
  family's script in `scripts/`; system Python with scipy and Pillow);
  the Blender build only reads them. A texture or palette change that skips
  the first step rebuilds the old textures without complaint.
- **Record Blender and addon versions as known-good diagnostics, not pins.**
  The glTF exporter keywords are the likeliest thing to break on upgrade;
  `asset_build.check_toolchain()` asserts the version floor and that each
  exporter flag `export_all()` passes still exists. Changed defaults fail
  silently, so record export settings in `notes.md`, not only in the call.
- **Saving a `source.blend` in a newer Blender raises the floor for that file.**
  `.glb` and PNG exports stay portable; `.blend` files do not. When it happens,
  raise the floor in Tech Stack and `asset_build.BLENDER_MIN` together, so
  the stated floor stays true.

## Reference Image Policy

Photos, screenshots and concept art are private guidance for proportions,
rooflines and window rhythm, never redistributed.

- **Never commit reference images, in any commit.** Keep them in the
  git-ignored `reference/` folder, and nothing else there.
- No reference-derived textures or tracing; textures are original or generated.
- Build generic or composite assets inspired by a style or region, never a
  recognisable real building, landmark or distinctively designed object.
- Prefer your own photos, clearly licensed stock, or AI-generated concepts, and
  settle sourcing before building.
- Keep references out of `notes.md`, prose included. Describe the asset on its
  own terms.

## Licensing

Two licences; the file format decides, not the location:

- **Content** (`.blend`, `.glb`, textures, rendered images, `notes.md`):
  **CC-BY-4.0**, with the full notice in `LICENSE.md`. No licence headers in
  art files.
- **Code:** every `.py` file, in `scripts/` or an asset folder, is
  **GPL-3.0-or-later** and begins with
  `# SPDX-License-Identifier: GPL-3.0-or-later`, then a blank line, then any
  docstring. No author names or boilerplate.

## Blender MCP Workflow

- Bind the MCP addon to `localhost` only.
- Keep `source.blend` textures external/linked, never packed.
- Gather references before designing, in `reference/` (Reference Image
  Policy); proportions and details come from them, and each review pass
  critiques the build against them and the brief. Never export a first
  pass.
- **Design from real examples, not from the catalog.** Research real Nordic
  buildings (or plants) of the type and era, Finnish first, and take the form from
  them. Shared scripts and the set's material conventions are reused; an
  existing asset's massing and look are not, so a new asset is never a
  shrunken or restyled sibling of another.
- **Six pre-export views:** orthographic front, rear, both sides and top-down,
  plus a raised three-quarter aerial (~45° above the horizon, off the front
  corner, aimed at the building centre). The top view shows the whole roof;
  the aerial shows the roof and two elevations together, which exposes bad
  joins.
- **Working renders go in the git-ignored `review/` folder** at the repository
  root, one dated subfolder per pass, and per builder when several work at
  once (e.g. `review/review_YYYY_MM_DD/`). This covers the six views, LOD and
  distance comparisons, mip stress renders and galleries. Keep them out of
  asset folders and out of `reference/`. The only render deliverables are
  `preview.png` and `variants.png`.
- **Exterior views cannot rule out internal geometry.** Run the validator and
  inspect suspect surfaces by isolation, sections or topology.
- After `LOD0` passes, author the remaining tiers (Appearance Across LODs) and
  compare them at intended screen sizes.
- **Before changing a finished asset,** copy its folder into `review/` and
  render a before set with `review_asset.py`; render the same set afterwards
  and compare with `review_compare.py`.
- Finish every tier under the first variant before making further variant
  textures. Never regenerate geometry per variant.
- Before a destructive `bpy` operation (deleting objects outside the current
  asset, overwriting another asset's `.blend`, bulk scene changes), state the
  action and the reason plainly; treat it as irreversible.
- **`preview.png`:** fixed catalog camera orientation and lens, lighting and
  colour management, distance fitted to the bounds. Use a neutral world/sun
  (or an authoring-only studio HDRI), the same for every asset, and record it.
  A small prop's fitted preview is nearer than any use distance; judge its
  texture sharpness in review renders, not the preview.
- **`variants.png`** (night-lit buildings, single-variant ones included): every
  colour at `LOD0`, a labelled day row (emission off) above a matching night
  row (reference emission on), with camera, framing, exposure and colour
  management fixed between rows (`scripts/variant_previews.py`). Record the
  lighting and emission settings. Also check off/on behaviour on reimported
  tiers, including oblique/distant filtering and LOD switches; a `LOD0` sheet
  cannot show those. An unlit asset with more than one variant ships a
  day-only `variants.png` instead: one labelled row of every colour.
  `build.py -- variants` renders the sheet alone, after checking the build
  against `export/`.

## Validation Checklist Before Marking an Asset Done

### Mechanical Checks and Their Limits

Run `scripts/validate_asset.py` with the correct class and hero status, from the
repository root:

```bash
blender --background --python scripts/validate_asset.py -- buildings/residential/rintamamiestalo_porch
blender --background --python scripts/validate_asset.py -- buildings/service/brick_clocktower_hall building hero
blender --background --python scripts/validate_asset.py -- props/street_furniture/your_asset prop_small
blender --background --python scripts/validate_asset.py -- props/lighting/your_asset prop_medium
blender --background --python scripts/validate_asset.py -- props/boundary/tiilimuuri_run_10m prop_boundary
blender --background --python scripts/validate_asset.py -- props/plinth/kivijalka_betoni_wall_4 prop_plinth
blender --background --python scripts/validate_asset.py -- props/yard/grillikatos prop_yard
blender --background --python scripts/validate_asset.py -- props/shop_yard/your_asset prop_shop_yard
blender --background --python scripts/validate_asset.py -- props/shore/your_asset prop_shore
blender --background --python scripts/validate_asset.py -- props/cemetery/your_asset prop_cemetery
blender --background --python scripts/validate_asset.py -- vehicles/car/your_asset vehicle_car
blender --background --python scripts/validate_asset.py -- vehicles/timber_truck/puutavara_auto vehicle_timber_truck
blender --background --python scripts/validate_asset.py -- vegetation/shrubs/punaherukka vegetation_shrub
blender --background --python scripts/validate_asset.py -- vegetation/trees/omenapuu_vanha vegetation_tree
```

It checks required exports, GLB structure, image references, material count and
transparency, triangle counts against the budgets, welded topology, pivot and
bounds, PNG size and format, `notes.md` section order, the facts sidecar
(schema, hashes, tier counts and bounds, door kinds, one `main` entrance
where there are doors (none on a plinth garage), doors on the footprint,
each door's `floor_y_m` and `storey` well formed, passages within the
bounds),
every prop tier's plan bounds against `LOD0`'s, and a sampled
hidden-surface test. On a building it probes every sidecar door on every
tier: the reveal's depth from rays across the leaf, and, where it is
recessed at grade, rays down across its plan between the jambs, which must
meet the slab's top at 0.02 m (a step, landing or sill higher passes; an
upward face at grade or the open rim fails). A flat door, one onto a
passage and one with no closing face within 3 m need none. Openings that
are not doors (set-back glazing, a portal) are not in the sidecar and stay
`MANUAL`. On `LOD0` the build's own threshold probe must find each door's
`floor_y_m` within 1 mm where a face lies under the threshold (a value
over no face is a `WARN`, an override to confirm); a door more than
0.25 m from its storey's floor is a `WARN`, and one opening to no listed
storey is printed. Where a normal or emission PNG exists, on any class,
it checks the binding on every tier (emission: its UV attribute and
default-off factor) and measures the albedo under the mask's neutral
pixels against the glazing band; coloured pixels are reported as luminous
fixtures. On an approved cutout it allows `MASK` only on the cutout
material, with its ORM bound; checks the RGBA albedos (one alpha across
variants, colour padded under the holes) and prints the area the exported
cutoff keeps at each mip, sampled bilinearly, the mip review staying
`MANUAL`; a fence
piece's `line` against its bounds. It does not check `variants.png` or
variant naming. A `PASS` covers only its printed check.

The plinth class (`prop_plinth`) takes one tier, the role's ceiling, the
role's bounds within 1 mm, nothing behind the mounting plane, and the
version 4 sidecar (Props).

The yard class (`prop_yard`) takes the yard ceilings with an optional
`LOD2`, the pivot on the centre of `LOD0`'s plan bounds, every tier's plan
bounds `LOD0`'s, and the version 4 sidecar with no storeys or dwellings
(Props).

The shop yard class (`prop_shop_yard`) takes the yard class's checks, with
no doors in the sidecar (Props).

The shore class (`prop_shore`) takes four tiers and their ceilings, the
root on the shore line with nothing landward of it, the pivot at the
middle of the root, the 6–10 m reach, the pile feet, every tier's plan
bounds and feet `LOD0`'s, and the version 4 sidecar with no storeys,
dwellings or doors (Props).

The cemetery class (`prop_cemetery`) takes four tiers and their ceilings,
the pivot on the centre of `LOD0`'s plan bounds, every tier's plan bounds
`LOD0`'s, and the version 4 sidecar with no storeys, dwellings or doors
(Props).

The vehicle classes (`vehicle_car`, `vehicle_van`, `vehicle_truck`,
`vehicle_bus`, `vehicle_timber_truck`, `vehicle_timber_dolly`,
`vehicle_timber_trailer`, `vehicle_peat_truck`, `vehicle_peat_trailer`,
`vehicle_tractor`, `vehicle_harvester_wagon`, `vehicle_wheel_loader`,
`vehicle_forklift`, `vehicle_harvester`, `vehicle_forwarder`) take the class's ceilings and atlas size, one material, the
vehicle notes list and the version 3 (a loader's and a forest machine's 5, a forklift's 6) sidecar (its doors included: order,
mirrored pairs, the plan box's side and rear, the cargo door), skip the
glazing measure
(their emission holds lamps), and add `scripts/vehicle_checks.py`, which
reads the accessors directly: the class box, mirror reach, ground contact,
origin and `LOD0`'s plan box on every tier; wheel and lens pairs mirrored;
`COLOR_0` as normalised `UNSIGNED_BYTE` `VEC4` with A 255, whole ids from the
allowed sets, one R and G per triangle, unpainted body under lamps and
glass; each tier's wheel parts, wheel sides and required and listed ids;
wheel vertices inside their sidecar cylinders and no body vertex inside one;
10 mm steer clearance; a loader's joints and its bend's clearance, a forklift's lift; lamp faces inside their lens rectangles, no lens
without a face, lit lens texels; glass ids against `glass_texels.png` both
ways, lit cabin texels and the glass band; emission black under plain faces;
painted faces neutral grey.

The vegetation classes (`vegetation_shrub`, `vegetation_tree`; Vegetation)
take the class's ceilings and texture sizes;
both materials and their bindings on every tier, `MASK` only on the cutout
and no `doubleSided`; card pairs as coincident opposite faces, wood and
fruit as closed solids, the hidden-surface test skipping the cutout;
coverage printed per cell and mip; `COLOR_0` and `TEXCOORD_1` present and
in range, the V flip checked; the pivot's ground contact, every tier
within `LOD0`'s grown plan bounds; and the version 4 sidecar, its
`vegetation` block measured again.

- Geometry checks inspect only the first mesh in each tier. Multi-mesh exports
  need manual aggregate counts, bounds and material slots.
- A loose closed solid whose faces all point inward passes every check, yet
  the consumer culls it. `mill_build.assemble()`,
  `timber_unit.check_solids()` and `log_stack.py` refuse one; elsewhere
  check the sign of each solid's volume.
- The ORM check finds the file; it does not verify bindings, factors, UVs, mip
  safety or cross-tier materials. Trace those in the GLB (Texture
  Requirements).
- `MANUAL` lines are reminders, not the full list. Unresolved authoring checks
  block completion; consumer checks that cannot run here are recorded as
  pending.

**Hidden-surface results are inspection candidates, not proof.** The test casts
40 fixed directions from each face centre and can miss narrow escapes,
misjudge partly exposed faces, or miss interactions between objects. Inspect
candidates by sections, isolation or topology; weigh count, area, connected
extent and percentage together. Remove buried partitions, duplicate surfaces
and unused geometry; document the small closure faces you keep. Recessed glass
is exterior surface.

### Universal (every class)

- Required files open; the whole export has no loose geometry, unintended holes
  or non-manifold joins (checked on a welded copy; exported normal/UV splits
  are kept; a plant's card pairs are open by design).
- Material slots within budget; every tier uses the intended variant's
  materials with correct bindings and factors.
- PNGs lossless, 8-bit, square, power of two, within size limits; colour
  spaces correct; normals OpenGL `+Y`; no alpha but an approved cutout's,
  its mip coverage reviewed.
- ORM present and bound on every tier; the normal map too for buildings and
  plants (for props and vehicles when used), at scale 1;
  emission binding checked when used; image URIs resolve to external files
  with no `bufferView`. Laps and seams read raised, not dented, in a lit
  render.
- Atlas ownership, padding, periodic boundaries and mipmapped appearance pass
  Texture Requirements, oblique and distant views included. Consumer filtering
  recorded as pending.
- Palette per Style Direction; no baked lighting or reflections in albedo;
  glass/material separation reviewed in representative lighting.
- Glazing inside the Style Direction band and darker than its surrounding trim,
  painted with `scripts/glazing.py`, or a brief-driven exception recorded
  (vehicle glass: Vehicles).
- No unexplained buried partitions or duplicate interior surfaces.
- All six views inspected (a vehicle: its review sheet); LODs compared at
  intended switches with fixed camera and lighting; dominant colours and
  materials consistent across tiers.
- Variants keep tier geometry and UVs; per-texture size limits met; unique
  texture inventory recorded.
- Reference Image Policy met; no recognisable real building or object.
- `preview.png` is `LOD0`, default variant, catalog setup. `notes.md` has the
  class's sections in order, describes the current state, marks inapplicable
  fields `n/a`, and keeps completed checks separate from pending ones.

### Buildings only

- Four tiers, `LOD0`–`LOD3`, within their ceilings (ordinary, or hero where
  documented), without padding.
- Switch distances and cameras recorded; Appearance Across LODs passes for
  adjacent pairs and against `LOD0`: roofs, recesses, window rhythm, corner
  contrast.
- Every tier faces `-Y` and shares the authored ground-level origin.
- The facts sidecar passes the validator with `source.dirty` false, and its
  doors (their floors and storeys too), footprint, storeys and dwellings
  describe the building as built.
- Geometry and Construction defaults followed, or exceptions carry comparison
  evidence and cost. Opaque glass and door closures; no exposed interior;
  roof-hiding parapets on every tier.
- Footprint includes projections; story height ~3.0–3.3 m or explained.
- Door leaves 2.0–2.4 m (~2.6 m ceremonial) with a transom/fanlight above
  taller openings; sills checked against the door and the floor.
- Every opening recessed at grade stands on its 0.02 m slab on every tier
  that keeps the recess: the validator's door floors for the doors, a look
  for set-back glazing and portals (or the owner's exception recorded in
  `notes.md`).
- Glazed buildings have correctly bound emission on every tier, default off and
  controllable on reimport, or a recorded reason for none. `variants.png`
  covers every colour; lit window patterns stay consistent across tiers except
  for documented, reviewed removals.
- Large-building variants coherent per instance, with the choice explained.

### Props only

- `LOD0`/`LOD1` present; optional `LOD2` cost and benefit recorded
  (boundary pieces: all four tiers, plan bounds equal, facts sidecar;
  plinth pieces: `LOD0` only; yard and shop yard pieces: `LOD2` recommended,
  facts sidecar; shore and cemetery pieces: all four tiers, facts sidecar).
- Small/medium/boundary triangle bands met; below-floor counts explained.
- Pivot and plan bounds unchanged across tiers (a yard, shop yard or cemetery piece's
  pivot on the plan bounds' centre, a shore piece's on the shore line); `-Y` front only for genuinely asymmetric
  props, verified on reimport.
- Switch/cull distances and appearance reviewed at prop scale.
- Variants 1–2 (boundary up to 3, plinth one per kit plus optional
  colours), or a documented exception.
- Plinth pieces: one tier within the role's ceiling, bounds exact to the
  table, openings inside their zones, a closed shell, and the facts
  sidecar passing.
- Plinth edges tile across and down, checked on a test wall render: bands
  of mixed panels on sloping ground lines, a door over a wall panel and
  over a window panel, a corner with posts, panels stretched 0.92 and 1.08.

### Vehicles only

- Four tiers within the class's ceilings and what each must keep; the class
  box, mirrors and ground contact on every tier; `-Y` front, the origin at
  the body's plan centre.
- `COLOR_0` normalised `UNSIGNED_BYTE` `VEC4` on every tier, A 255, ids whole
  and per triangle; no other custom attribute.
- Wheels: parts, sides, cylinders and 35° clearance pass; the review sheet's
  turned wheels look right.
- Every required lamp and glass id present; lens rectangles and glass texels
  pass; each lamp group, the night set and the cabin checked lit on the
  review sheet.
- Painted panels neutral grey, their field 0.70–0.80 and every tier's
  painted mean within 10 % of `LOD0`'s; plates blank, no body colour baked;
  white, dark grey and red paint read right on the review sheet, with no
  brightness jump between tiers.
- Every lens states its lit colour, matching the emission.
- The facts sidecar passes with `source.dirty` false and describes the
  vehicle as built, its doors on the shut lines the atlas draws;
  `glass_texels.png` matches the atlas.
- A generic composite after the owner's direction, with no recognisable make
  or real livery; the review sheet looked at, and kept out of the commit.
- A timber unit: coupling points exact, `load` hidden leaves a whole
  vehicle on every tier, the train clear when turned
  (`vehicle_checks.py --train`). A peat unit and a tractor with its wagon:
  coupling points exact, the train clear when turned. A wheel loader: its
  joints stated, clear and without a hole through their whole range; a
  forklift: the same through its whole lift, its rear wheels clear at 70°. A
  forest machine: the same through its whole bend, a forwarder also whole
  with its `load` hidden.

### Vegetation only

- A shrub's three tiers or a tree's four within the class's ceilings, each
  keeping what its row lists; every tier on the stem-base pivot and within
  `LOD0`'s grown plan bounds.
- Both materials on every tier with albedo, ORM and normal map bound;
  `MASK` only on the cutout, its cutoff from the mip review; card pairs
  culled from behind, never `doubleSided`.
- Coverage reviewed per cell and per mip; the far-view cell's mean colour
  and coverage match the near tiers at each switch and down to 2 px.
- `COLOR_0` and `TEXCOORD_1` per wind version 1 on every tier, the V flip
  checked on the exported accessor; no other custom attribute.
- The facts sidecar passes with `source.dirty` false, its `vegetation`
  block describing the plant as built.
- One named variant per family unless the owner and the consumer agreed a
  season.

## What Not To Do

Standing repo policy; finished-asset gates live in Validation Checklist,
with rationale in owning sections.

- Never commit reference images, in any commit.
- No pre-compressed source textures: clean/lossless PNG; consumer importer
  owns compression/mipmaps.
- No pack manifests or consumer terms: raw `.glb` + textures, plus facts
  sidecar holding geometry and file facts only (Output Contract).
- No large binary commits outside Git LFS.
- No tracked scratch/test `.blend` files.
- No `.py` commits without `# SPDX-License-Identifier:
  GPL-3.0-or-later` first line (Licensing).
- No new top-level docs beyond `README.md`, `LICENSE.md`, `CATALOG.md`,
  and per-asset `notes.md` without a durable distinct role.

## AI Behaviour Guidelines

- Act as a rigorous technical 3D generalist: flag budget violations, ambiguous
  references and reference-policy conflicts directly; no quiet workarounds.
- **Ask the owner before building a new asset.** Bring the researched
  examples and two or three design directions (type and era, form, size,
  one model or several, sign text) with a recommendation, and build only
  what the owner picks. A request relayed by another session or agent is a
  brief, not the owner's approval of a design.
- Check `CATALOG.md` before generating; no unjustified duplicate of an existing
  style or variant.
- Confirm Reference Image Policy compliance before importing any external
  reference image into Blender, not after.
