# kodintavaratalo_lasijulkisivu

## Style brief

A Finnish home goods store of the 1990s to 2010s that sells furniture and
electronics: a pale box of sheet cassettes, glazed almost to the ground along
the whole street front with large goods behind the glass, a second glazed row
over it for the gallery, a taller entrance tower in one strong colour, and a
dock wing set back at the right rear. A generic composite: no brand, mark,
chain colours, posters or prices. The one sign is the generic word
`KODINTAVARATALO`.

The model brings no paving, kerbs, flags or pylon.

## Category and secondary use

`buildings/commercial/`: a shop for furniture, lamps and white goods. Secondary
use: its own store and dock in the wing.

## Hero/landmark status

None. Ordinary ceilings and one 1024 atlas.

## Footprint

**36.00 x 27.68 m** (x -18.00 to 18.00, z -13.84 to 13.84 in the exported
frame, street toward `+Z`), canopy and wall ladder included; 8.80 m high at the
tower. Plan corners (x, z) in the exported frame:

| Part | x | z | Height |
| --- | --- | --- | --- |
| Sales hall | -18.00 .. 10.80 | -13.66 .. 12.34 | parapet 7.00, roof 6.50 |
| Entrance tower | -3.60 .. 1.20 | 8.04 .. 12.84 | parapet 8.80, roof 8.40 |
| Canopy | -8.40 .. 6.00 | 12.34 .. 13.84 | clear 3.40, top 3.65 |
| Dock wing | 10.80 .. 18.00 | -13.66 .. -1.66 | parapet 5.00, roof 4.60 |
| Dock shelter | 13.30 .. 16.70 | -1.66 .. -1.26 | 1.05 to 4.25 |
| Wall ladder | about -1.20 | -13.84 .. -13.66 | 8.00 |

Nothing stands before the dock wing's front between x 12.00 and 18.00, on any
tier, but the shelter and, on the near tiers, its bumpers: the build clips
every triangle against that strip.

## Story height

Two storeys at the street, one behind. The ground floor is 3.90 m from floor to
floor, taller than the 3.0-3.3 m of a dwelling, since it is a retail floor with
display glass to 3.35 m. The gallery's floor is at 3.90 m, 8.0 m deep along the
front; the roof is at 6.50 m. The hall behind the gallery is one room of full
height, so the sidecar gives the gallery its own area of 221.52 m2 over the
ground floor's 810.44 m2. The wing's ground floor is counted at grade; its
dock is 1.20 m up.

## Door leaf height

- **Entrance:** a sliding pair, 2.00 x **2.30 m** clear, between fixed side
  lights; a transom with the drive 2.30 to 2.50 m, glazed lights over it to
  3.00 m.
- **Staff door and two exits:** steel leaves 1.00 x **2.10 m**, no transom.
- **Dock door:** sectional, 2.60 x 2.80 m on the 1.20 m dock.

## Window sills

- **Display windows:** 4.00 x 3.00 m, sill **0.35 m**, head 3.35 m, three
  panes. Their floor inside is a low podium at the sill.
- **Gallery windows:** 4.00 x 1.50 m, sill 4.80 m, 0.90 m over the gallery's
  floor, head 6.30 m.
- **Side windows of the hall, left:** 2.40 x 0.90 m, sill 4.80 m: high lights
  to a room without a floor there.

## Eave overhang

None: flat roofs behind parapets. The canopy stands 1.50 m out over the
entrance and one bay to each side.

## Construction

- **Volumes.** Hall, tower and wing are closed solids, each its walls, coping
  (0.30 m), upstands and deck. They, the canopy, the sign's board, the dock's
  fittings and the roof plant are joined by the exact union on the 0.1 mm grid,
  welded and cleaned of coplanar splits (`scripts/element_facade.py`'s
  `conform()` and `assemble()`).
- **Front:** six bays of 4.80 m; the fourth is the tower, 0.50 m proud. The
  piers between the windows are 0.80 m.
- **Cassettes:** 1.60 m wide, three to a bay, their level joints on the
  windows' sills and heads. The joints run on round the hall's front right and
  front left corners.
- **Reveals:** 0.15 m, the entrance 0.32 m. Every opening at grade has its
  floor slab (`scripts/door_floor.py`).
- **Dock:** a shelter 3.40 x 3.20 m, 0.40 m deep, round the door; two bumpers
  and a leveller's lip.
- **Roof plant:** three air units 2.40 x 1.60 x 1.10 m on 0.35 m curbs, behind
  the tower and off the eye line from the street; four vents.
- **Wall ladder:** `scripts/roof_safety.py`'s lean ladder at the rear, 8.00 m to
  its top, so no cage; a flat deck, so nothing more. It and the canopy set the
  plan's depth.
- **No gutter, so no downpipes:** the roofs drain inward.
- **Mirrored pictures.** The tower's faces, the roof and the wing's concrete are
  painted once and mirrored. The mirrored half stops 4 px short of the fold;
  with equal UVs on both sides of a fold the coplanar cleanup merges the halves
  and smears the picture.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | ---: | ---: | --- |
| `LOD0` | 1,228 | 12,000 | everything; ladder with all rungs and brackets |
| `LOD1` | 1,022 | 4,000 | fewer rungs, six-sided vents |
| `LOD2` | 870 | 1,500 | square vents, few rungs |
| `LOD3` | 498 | 500 | all openings flush; vents, bumpers, lip and rungs go |

A quarter of `LOD0` is the ladder. The shell is under 500: a plain box whose
detail is in the textures. `LOD3` has two triangles to spare, so its air units
are boxes with a painted curb, standing 0.02 m clear of the roof.

## LOD review

Authoring review in Blender, 1920x1080, faces culled from behind. Not a
consumer measurement.

- **75° vertical FOV:** pairs at 65, 144 and 288 m (1.8, 4 and 8 times the
  36 m width), front, oblique, back, rear and both sides, day and night, and
  at eye level from the street and the yard.
- **50° vertical FOV:** pairs at 35, 70 and 120 m, the same views, and 70 and
  120 m under a reversed sun.
- **Kept to `LOD3`:** both window rows, the tower, the sign on its board, the
  canopy, the dock wing with the shelter as a ring, the air units, the ladder's
  rails, every parapet.
- **`LOD2` keeps the reveals,** 174 triangles: painted flush, the openings lose the
  shadow under each head and the doors theirs, seen at 70 m.
- **Visible transition:** at 120 m and 50° the four vents, a few dark pixels
  each, go at `LOD3`, and the heads' shadow with the reveals. Prefer `LOD3`
  from about 150 m where a table distance is used.

## Interior geometry

The hidden-surface test flags 1.6 to 5.5 % of a tier: the ladder's brackets
toward the wall, and the roof and curbs under the air units' overhang. All are
closure faces of small solids and are kept. No partitions and no duplicate
surfaces; the wing's wall inside the hall is removed by the union.

## Known simplifications

- The room behind the glass (sofas, lamps, shelves, refrigerators, washing
  machines, screens, cupboards) is painted on the pane.
- Texture carries cassettes, ribs, mullions, sliding leaves, soffit strips and
  lamps, louvres, fans, roof laps, drains and the sectional door.
- The wing has no fire separation, ramp or steps to the dock's floor; the staff
  door is at grade.
- The letters are painted on their board, not modelled.

## Texture set

One 1024 atlas. Six PNGs, all 1024 x 1024: three albedos and one shared ORM,
normal map and emission mask.

- **Density:** 64 texels/m. **Deviations:** the roofs 10, the air units' sides
  44 and tops 28 texels/m.
- **Layout:** one band that tiles in U over 16 m, plinth, cassettes and
  flashing, V the height from the ground; the wing samples it from 2 m up. Over
  it two display pictures, two gallery pictures, the entrance, side window, exit
  door, dock, tower (half its width), soffit, sign, roof (a quarter), concrete,
  roof plant and flat cells; the map is in `facade_atlas.py`.
  `check_regions()` and `check_bands()` fail the bake on an overlap or a stray
  id. `atlas.pad()` fills the gutters last.
- **No visible repeat:** the two display pictures alternate along the front and
  the later ones are mirrored; the gallery's two run against them.
- **Supersampling:** `atlas.SS` = 4 per axis.
- **Relief for the normal map:** cassettes 24 mm over their joints, flashings
  42 mm, tower ribs 34 mm, frames 20 mm, letters 50 mm, louvres 12 mm.
- **Lettering:** `scripts/lettering.py`, capitals 0.70 m, strokes 0.115 m.
- **Weathering:** `scripts/weathering.py` at the moderate level: splash on the
  plinth and the lowest cassettes, runs under the flashings, soil on the roofs.
  Glass, lamps and letters stay clean.
- **Mip review:** `review_atlas_mips.py` levels 2, 3 and 4 on `LOD1` to `LOD3`
  at 70, 120 and 240 m, beside the full atlas, in every colour. See Review
  status.

## Glazing treatment

`glazing.rooms()` on the finished albedo, then the goods over it at the glass's
own roughness, a little lighter than the room behind them, so the panes read as
a stocked shop. The validator measures **sRGB 66 (linear 0.051)** in all three
variants, 0.29 to 0.32x the trim round it: inside the Style Direction band. The
goods reach about sRGB 110, under the frames' 116. Roughness 0.05 to 0.12,
metallic 0.

## Variant list

Three, colour only, on the same geometry, ORM, normal map and mask. One wall
colour and one tower colour a building, a coherent treatment for a large box:

| Variant | Cassettes | Tower | Letters by day |
| --- | --- | --- | --- |
| `sand_terracotta` (default) | sand | terracotta | dark terracotta |
| `white_petrol` | white | petrol | dark petrol |
| `light_grey_ochre` | light grey | muted ochre | graphite |

Frames, flashings, canopy, plinth, dock and roofs stay the same.

## Night lighting

- **Mask:** `kodintavaratalo_lasijulkisivu_emission.png`, shared by every tier
  and colour. Glazing and the glazed doors in neutral grey by
  `glazing.night_rooms()`: a lit back wall with the goods as dark shapes before
  it, lampshades and ceiling lights bright.
- **Luminous fixtures, coloured:** the sign's letters (255, 226, 168) and the
  canopy's nine soffit lamps (255, 236, 194). The brief asks for both.
- **Reference lit factor:** linear (1.0, 0.93, 0.80).
- **Default off:** `emissiveFactor [0, 0, 0]` on all four tiers, the
  `emissiveTexture` binding intact.
- **Control:** one factor for windows, sign and lamps together; the windows
  share their pictures, so none can be lit alone.
- **`variants.png`:** three colours at `LOD0`, day above night at the reference
  factor, camera and exposure fixed. Light on the ground is the preview's
  bounce, simulated; light under the canopy is the consumer's.
- **Pending in the consumer:** real light under the canopy, distant filtering
  under emission.

## Export

`.glb` + external PNGs through `scripts/asset_build.py`: `export_yup=True`,
`export_apply=True`, `export_keep_originals=True`, no cameras or lights;
emission exported lit and its factor rewritten to zero;
`strip_embedded_images()` on every tier. One mesh and one material slot a tier;
albedo, ORM (metallic-roughness and occlusion), normal map at scale 1 and
emission bound on all four.

Pivot: ground level, centre of `LOD0`'s plan bounds, for every tier. Front
faces `-Y` in Blender, `+Z` in the glTF frame.

The facts sidecar `export/kodintavaratalo_lasijulkisivu.model.json` states the
footprint of hall, tower and wing, the two storeys, and five doors:

| Id | Kind | x, z | Facing | Floor |
| --- | --- | --- | --- | ---: |
| `main` | entrance | -1.20, 12.84 | `+Z` | 0.02 |
| `dock` | vehicle | 15.00, -1.66 | `+Z` | 1.20 |
| `staff` | service | 18.00, -4.66 | `+X` | 0.02 |
| `exit_left` | service | -18.00, -1.26 | `-X` | 0.02 |
| `exit_rear` | service | 6.00, -13.66 | `-Z` | 0.02 |

`dock` opens to no listed storey: its floor is 1.20 m over the ground floor's.

Rebuild:

```bash
cd buildings/commercial/kodintavaratalo_lasijulkisivu
python3 facade_atlas.py export                          # every PNG in export/
blender --background source.blend --python build.py     # tiers, GLBs, preview, variants, sidecar
```

The first `source.blend` comes from the same command without the file.

## Review status

Completed in this repository:

- `scripts/validate_asset.py`: 0 FAIL, 0 WARN.
- `check_layout()`, `check_regions()`, `check_bands()` and the clear strip
  before the dock, on all four tiers.
- Every solid of every tier: closed, wound outward, positive volume; the same
  bounds on all four.
- The six views, two aerials and eye-level views of the front, the entrance,
  the dock and the rear; the displays from 30 m by day and night; the sign from
  60 m by day in every colour; the building beside two other shops at 120 m.
- The LOD pairs above. Mip levels 2 to 4 in every colour: no colour leaks
  between regions; the tower's ribs and the cassettes' joints go flat at
  level 3 and the tower keeps its tone.

Pending, outside this repository:

- Consumer import, LOD switching and emission control.
- Consumer mip generation, compression and anisotropic filtering; the tower's
  ribs are the finest pattern.
- Performance in a representative scene.

## Tooling versions

- **Blender 5.3.1**, headless. A known-good diagnostic, not a pin.
- **Blender MCP addon: not used.**
- **CPython 3.14.10 with numpy 2.5.5, scipy 1.18.1 and Pillow 13.0.0** for the
  bake.
