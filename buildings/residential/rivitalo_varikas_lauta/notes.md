# rivitalo_varikas_lauta

## Style brief

A composite Finnish *rivitalo* of the early 2020s: six two-storey timber
dwellings in one long prism, told apart by colour. Each dwelling's upright
boards have a factory paint of their own, changing at a dark downpipe on the
party line. One asymmetric gable runs the whole length: a steep 1:1 slope up
from the street to a ridge near the front, then a long 1:6 fall to the yard.
The roof sheet, gutters, pipes and window frames are all one dark grey, the
eaves are almost flush and nothing is white.

On the street each dwelling has a flat-roofed store box in natural slats and,
beside it, a dark slab over the front door that carries a small balcony with
a slatted rail. On the yard each has a decked terrace under a light timber
frame that runs the length of the row, with a slatted screen between
neighbours. Windows are few, tall and clear, without glazing bars.

Choices the brief left open: stores, rails, screens, decks and frame are all
one natural slatted timber, so the colour stays on the walls; the store's
door is in its side, under the slab beside the front door; the front door is
a wood-toned leaf with one slit of glass; each gable has one tall window
upstairs and is otherwise blank; the snow guard runs the whole street eave.

## Category and secondary use

`buildings/residential/`. No secondary use.

## Hero/landmark status

**No.** Ordinary budgets and a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Main block, walls | 36.00 x 10.20 m |
| Six dwellings at | 6.00 m each |
| Over the stores in front (1.90 m) and the screens behind (2.72 m) | 36.00 x 14.82 m |
| Overall, with the 0.05 m rakes | 36.10 x 14.82 m |

Street wall top at the soffit 6.45 m, yard 6.50 m, ridge 8.20 m, stacks
9.05 m. The pivot is the centre of the plan bounds; the main block's centre
lies 0.41 m in front of it (exported z +0.41), x 0.

The row fits an older terrace's place: its plan stays within x ±18.39 and
z ±7.5625, and each front door within 0.30 m of x -14.61, -8.61, -2.61, 3.39,
9.39 and 15.39 on z 5.5125. As built the doors differ by 0.000 m in x and
0.0025 m in z. `check_layout()` and `facts()` hold both limits and print the
differences.

## Story height

**3.00 m** floor to floor: ground floor at 0.15 m, upper floor at 3.15 m,
where a dark flashing crosses the boards. The upper storey is 3.30 m to the
soffit at the street.

## Door leaf height

| Door | Leaf | Stands on |
| --- | --- | --- |
| Front | 1.00 x 2.10 m | landing, 0.15 m |
| Yard, glazed | 0.95 x 2.10 m | deck, 0.15 m |
| Balcony, glazed | 0.95 x 2.10 m | its own sill, 3.15 m, 0.12 m over the slab |
| Store | 0.90 x 2.00 m | landing, 0.15 m |

No transoms or fanlights. One riser up to every landing and deck, so no
handrails. No opening is recessed at grade, so there is no floor slab.

## Window sills

| Window | Size | Sill | Head |
| --- | --- | --- | --- |
| Street, ground floor | 1.20 x 1.40 m | 0.85 m (0.70 over the floor) | 2.25 m |
| Yard, ground floor | 1.80 x 1.60 m | 0.65 m (0.50 over the floor) | 2.25 m |
| Tall, upstairs, all sides | 0.90 x 1.90 m | 3.35 m (0.20 over the floor) | 5.25 m |

The heads line up with the door heads: 2.25 m downstairs and 5.25 m upstairs.

## Eave overhang

**0.15 m at both eaves, 0.05 m at the rakes**, below the 0.3-0.6 m default
by design: the type's near-flush eave is what makes the row read as one cut
prism. The gutter is painted on the 0.25 m fascia.

## Construction

`build.py` builds the walls with their openings, floor and lid as one closed
solid, unions the roof slab, stores, slabs, rails, landings, decks, screens,
stacks, pipes, roof ladder and walkway into it
(`union(..., snap=asset_build.SNAP)`), welds at 0.1 mm and dissolves coplanar
edges that carry no UV seam. What touches nothing is appended afterwards as
closed solids of its own, 1.5 mm clear (`roof_safety.append(check=True)`):
the entrance posts, the terrace frame, the wall ladder and the snow guards.

- **The walls are grids of cells**, since each cell samples a dwelling's
  atlas panel: columns at the party lines, rows at the plinth top, the upper
  floor and, on the gables, 6.47 m, just inside the roof slab at both eaves.
  At 6.45 m, the street soffit's own height, that row left a 0.4 mm sliver
  the weld folded. A gable is split in two columns on a board joint, so the
  joints run on across the split.
- **The far tiers' small parts stand clear.** From `LOD2` the stores,
  balconies, landings, decks, screens and pipes stop 1.5 mm short of the wall
  instead of being cut into it, which saves the wall's triangles round each.
  `LOD2`'s balcony is one tray, `LOD3`'s one block whose open top falls as a
  dark well to the balcony door; landings are wedges of eight triangles.
- **Six stacks**, one a dwelling, 0.90 x 0.60 m, sheet-clad, just behind the
  ridge. Each is open at the top with a 0.12 m rim and a flue 0.80 m deep
  (`asset_build.open_stack()`). `LOD3`'s flue is a shaft tapering from the
  outer edge to 0.40 m down, still open and dark.

### Downpipes

Ten, from `scripts/downpipes.py`: five on the street, on the party lines, and
five on the yard, 0.16 m beside them so that they clear the screens. They
sample the painted gutter (`PIPE_STRIP`) and cover the colour change.

### Roof safety kit

From `scripts/roof_safety.py`, on the yard: a lean wall ladder 0.60 m from
the rear corner at -X, a roof ladder above it, and a level walkway behind all
six stacks. The ladder is under 8 m, so it has no cage. A two-rail snow guard
runs the whole street eave, over every entrance, since that slope is 45°.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | ---: | ---: | --- |
| `LOD0` | 5300 | 12,000 | recessed openings, pipes with swan-neck and shoe, every rung, bracket and post, square guard rails, all 37 rafters |
| `LOD1` | 3314 | 4,000 | four-sided pipes, every third rung, no brackets or posts, three-sided guards |
| `LOD2` | 1444 | 1,500 | flush openings; small parts clear of the walls; three-sided straight pipes and posts; every other rafter as a sliver; the kit reduced to the walkway's plank and one guard rail |
| `LOD3` | 494 | 500 | one painted quad a dwelling on street and yard; balconies as blocks; no pipes, entrance posts, decks, rafters or guards |

About 2300 of `LOD0`'s triangles are over the eaves (kit, guards, stacks and
the squares they cut in the sheet), 970 are the terraces and 775 the
entrances. The count sits near the catalog's other two-storey terraces.

`LOD3` keeps the colour change at every party line, the asymmetric gable, the
dark roof, the stores, the balconies, the screens with the frame's beam and
posts, the walkway's plank and the six open stacks. Plan bounds and pivot are
`LOD0`'s on every tier.

## LOD review

Perspective, 1920x1080, Cycles, noon sun, `scripts/review_asset.py` on the
exported files, default colour:

- **Consumer switches by screen size**, 1.8, 4 and 8 times the 36.1 m length,
  at a 75° vertical FOV: 65 m (`LOD0`/`LOD1`), 144 m (`LOD1`/`LOD2`), 289 m
  (`LOD2`/`LOD3`), front, oblique, back and rear, and from a 1.7 m eye height
  off the street and the yard.
- **The table's distances** at 50°: 35, 70 and 120 m, the same four views.

What can be seen to change:

- `LOD1` to `LOD2`: the wall ladder's rails over the eave go, and half the
  rafters; the reveals' shade goes, so the glass reads slightly lighter,
  most on the gable's window. At 70 m and 50° the missing ladder can be
  found; at 144 m and 75° it is a faint two-pixel mark.
- `LOD2` to `LOD3`: at 120 m and 50° the pipes thin to a painted line, the
  decks go and the balconies read as solid. At 289 m and 75° the pairs
  differ by single pixels.

A first `LOD2` without the walkway and rafters, and a first `LOD3` with the
balcony as a closed box and no landings, popped at these distances; hence the
plank, the slivers, the open well and the wedges.

These are authoring comparisons, not runtime measurements.

## Interior geometry

The validator's hidden share is 5.8, 5.4, 10.6 and 12.6 % on the four tiers.
On `LOD0` and `LOD1` it is small faces between pipes, rafters and frame. On
`LOD2` and `LOD3` it is the closures kept on purpose: the backs of the stores,
balconies, landings and screens, 1.5 mm off the wall, and the wall behind them
(105 and 162 m² of vertical face). Cutting them out needs more triangles than
these tiers have to spare. No partitions between dwellings are modelled.

## Known simplifications

- Board joints, the storey flashing, slats, roof seams, gutters and frames
  are in the textures; so are the slats' gaps, which are opaque.
- The balcony rail and screens are closed boards, not see-through.
- The yard's downpipes sit 0.16 m beside the colour change, not on it.
- Front doors lose their slit of glass on `LOD3`, by day and night.
- Every dwelling has the same plan, unmirrored.

## Texture set

One 1024 atlas, painted by `facade_atlas.py` on `scripts/atlas.py` at 4 x 4
samples a pixel. Seven unique textures: four albedos and one ORM, normal map
and emission map, each 1024 square.

| Region | Density | Use |
| --- | --- | --- |
| Six panels, 384 x 216 px | 64 px/m | one dwelling's boards each, a bay by a storey; both storeys and the gables |
| Openings, 232 px wide column | 64 px/m | every door and window with its frame, the store's wall |
| `SLAT` | 64 px/m | 11 slats of 0.125 m: rails, screens, decks; tiles in U |
| `ROOF` | 64 px/m along, 34 px/m up the street slope, 9 up the yard one | standing seams every 0.5 m; tiles in U |
| `FASCIA`, `CONC` | 64 px/m | fascia with gutter, plinth and landings; tile in U |
| `STORE_FAR`, `BALC_FAR` | 32 px/m | the far tiers' store side and balcony |
| `BAYS`, twelve | 13 px/m | `LOD3`'s street and yard elevation of each dwelling |
| Patches | flat | frame, reveal, steel, timber, flue and closures |

- **The roof band is stretched up the slopes**, 80 px over 2.3 m and 9.0 m,
  so it holds only what runs with the slope: the seams, a ridge flashing and
  soft weather. Its roughness noise is a quarter of the other surfaces',
  since stretched it read as bands across the sheet.
- **A material id a dwelling**, so a variant gives any dwelling any colour on
  one geometry, ORM and normal map.
- **Relief** the normal map comes from: board joints 6 mm deep, slats 21 mm,
  roof seams 25 mm, frames 12 mm, gutter 60 mm.
- **Weathering** (`scripts/weathering.py`): noise only on the panels, which
  serve both storeys; splash and runs on the store's own wall; dirt on the
  plinth; patches of silvering on the timber.
- **Padding**: `atlas.pad()` last; regions stand 6 px or more apart, the
  bays 7.
- **Mips**: whole-atlas box mips 2, 3 and 4 on `LOD1` at 65 m, `LOD2` at
  144 m and `LOD3` at 289 m (75°), oblique and rear. No leak between roof,
  fascia and panels; dwellings stay apart in colour. At mip 4, coarser than
  that distance asks for, `LOD3`'s painted windows soften into the wall.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Measured on every
variant: median glass sRGB 53 (linear 0.031), 0.32-0.33 of the frame round
it; 5th to 95th percentile 35 to 70, the rooms' own falloff. Roughness 0.075,
metallic 0. The four kinds of tall pane have separate atlas regions, so
neighbouring windows show different rooms.

## Variant list

The dwellings are listed from -X to +X.

| Variant | Meaning |
| --- | --- |
| `petrol_tones` (default) | dark, light and mid petrol, a grey-green, dark and mid petrol; light oak doors |
| `green_tones` | dark, sage and mid green, a khaki, dark green and sage; brown doors |
| `mixed` | barn red, sage, ochre, red, ochre, sage; grey stores, blue-grey doors |
| `greys` | dark, light and mid grey, one ochre dwelling, dark and light grey; oak doors |

Roof, gutters and frames are dark in all four. Colour belongs to the
dwelling, not the row: that is the type, and each palette stays within one
muted family or three earth paints.

## Night lighting

`_emission.png` marks the glass of every window and glazed door and the front
door's slit, painted as lit rooms by `night_rooms()`: neutral grey, mean
0.40 linear over the glass. Everything else is black. All four tiers bind it as
`emissiveTexture` with the factor zero. The previews' reference factor is
(1.0, 0.88, 0.72).

Windows of a kind share one region, so the mask is one control for the whole
row, not one a dwelling or a window. `variants.png` shows every colour at
`LOD0`, emission off by day and on at night, camera and exposure fixed;
Cycles adds the spill on nearby surfaces, which in a game is the renderer's.
Checked lit on all four reimported tiers at 60 m, street and yard: the
pattern holds, but for the front door's slit on `LOD3`.

## Export

```
python3 facade_atlas.py export                       # textures, every variant
blender --background source.blend --python build.py  # tiers, previews, sidecar
blender --background --python build.py -- facts      # the sidecar alone
```

`scripts/asset_build.py` writes the material, tiers, previews and sidecar:
GLB, `+Y` up, modifiers applied, original textures kept, no cameras or
lights, back faces culled, placeholder image views stripped. Traced in all
four files: one mesh, one primitive, one material; base colour to
`_albedo_petrol_tones.png`, metallic-roughness and occlusion to `_orm.png`,
normal to `_normal.png` at scale 1, emission to `_emission.png` at factor
zero; every image a `uri`.

The sidecar states 24 doors: six front doors (`unit_4`, at x 3.39, is `main`),
six yard, six balcony and six store doors; two storeys of 367.2 m² each and
six dwellings.

`preview.png` is the catalog's camera, sun and neutral grey world, fitted to
the bounds.

## Review status

Done here:

- the six views and the raised aerial on `LOD0`, plus eye-level views with a
  1.8 m figure;
- tier pairs, eye-level pairs, mip stress and lit tiers, as above;
- a render beside `rivitalo_two_storey` at one scale from a raised street
  corner and from the yard: doors, storeys and lengths agree;
- `scripts/validate_asset.py`: no failures.

Pending in the consumer: tier switching, texture compression and mip
filtering, the emission's colour and level, light spill, and frame cost.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. System Python with
numpy, scipy and Pillow for the textures.
