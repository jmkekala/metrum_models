# rivitalo_pulpetti_rappaus

## Style brief

A composite Finnish *rivitalo* of about 2018: four two-storey dwellings in one
light rendered box under a single 1:8 roof slope that rises from the street to
the yard. On the street each dwelling has a low block of dark upright boards
with the front door and the store's door, under a thin dark canopy. On the
yard the box runs on two metres as a deep frame: a covered balcony over a
terrace for each dwelling, with dark rails and one tall slatted panel a bay.
Windows are single undivided lights in slim dark frames, the eaves are short
and nothing is trimmed in white.

Choices the brief left open: the balconies and terraces are lined in upright
natural boards, so the frame's inside differs from its render; the slatted
panel stands proud of the frame over both storeys; the canopy is the block's
own roof plate run out over the doors; the front door is a wood-toned leaf (a
grey one in two of the colours) with one slit of glass; each gable has one
window a storey; each dwelling has one low ventilation housing with a hood.

## Category and secondary use

`buildings/residential/`. No secondary use.

## Hero/landmark status

**No.** Ordinary budgets and a 1024 atlas.

## Footprint

| | Width (X) x depth (Y) |
| --- | --- |
| Box, street wall to yard wall | 30.00 x 9.20 m |
| Four dwellings at | 7.50 m each |
| Balcony frame behind the yard wall | 2.00 m deep |
| Each entrance block, in front of the street wall | 3.20 x 1.82 m |
| Overall, canopies, screens, rakes and wall ladder included | 30.48 x 15.24 m |

The roof sheet is at 6.15 m over the street edge and 7.60 m over the yard's;
the wall ladder's rails end at 7.95 m. The pivot is the centre of the plan
bounds. The box's centre, without the frame, lies at x +0.09, z +0.60 from it
in the exported frame: the ladder on the -X gable makes the 0.09 m, and the
canopies in front and the screens behind balance at 7.62 m.

The row fits an older terrace's place: its plan stays within x ±15.69 and
z ±7.72, and each front door within 0.30 m of x -11.16, -3.66, 3.84 and 11.34
on z 7.12. As built every door is +0.09 m off in x and -0.10 m in z.
`check_layout()` and `facts()` hold both limits and print the differences.

The sidecar's footprint is the box to its yard wall with the four blocks; the
frame, open to the yard, is left out.

## Story height

**3.00 m** floor to floor: ground floor at 0.15 m, upper floor at 3.15 m. The
upper storey is 2.78 m to the soffit at the street and more toward the yard,
under the slope.

## Door leaf height

| Door | Leaf | Stands on |
| --- | --- | --- |
| Front | 1.00 x 2.10 m | landing, 0.15 m |
| Store | 0.90 x 2.10 m | landing, 0.15 m |
| Yard, glazed | 0.95 x 2.10 m | terrace, 0.15 m |
| Balcony, glazed | 0.95 x 2.10 m | balcony floor, 3.15 m |

No transoms or fanlights. One riser up to every landing and terrace, so no
handrails. No opening is recessed at grade, so there is no floor slab.

## Window sills

| Window | Size with frame | Sill | Head |
| --- | --- | --- | --- |
| Street, ground floor | 1.80 x 1.50 m | 0.69 m | 2.19 m |
| Street, upper floor; gables, both floors | 1.60 x 1.50 m | 3.69 m; gable also 0.69 m | 5.19 m; 2.19 m |
| Slit over the block | 0.60 x 1.50 m | 3.69 m | 5.19 m |
| Yard and balcony | 1.40 x 1.40 m | 0.84 and 3.84 m | 2.24 and 5.24 m |
| Glazed set with its door | 3.00 x 2.20 m | floor | 2.35 and 5.35 m |

Sills are 0.54 to 0.69 m over their floors, heads within 0.1 m of the doors'.

## Eave overhang

**0.20 m at the street and the yard, 0.15 m at the rakes**, below the
0.3-0.6 m default by design: a short, thin roof edge is what the type and its
decade have. The gutter is painted on the street eave's 0.25 m fascia; the
high yard edge and the rakes have a plain folded one.

## Construction

`build.py` builds the box, its openings and the frame's eight niches as one
closed solid. The roof slab, blocks, canopies, landings and downpipes are
unioned into it (`union(..., snap=asset_build.SNAP)`), then the shell is
welded at 0.1 mm and coplanar edges without a UV seam are dissolved. What
touches nothing is appended after that as closed solids of its own, 1.5 mm
clear (`roof_safety.append(check=True)`): rails, slatted panels, screens,
ventilation housings, the wall ladder and the snow guards.

- **One wedge of a roof**: a single slab of six faces. The walls run 0.10 m up
  into it, so each gable is one clean slope and there is no valley or ridge.
- **The walls are three rows**: plinth, ground storey and upper storey. Over
  6.40 m the upper render band runs back down (`Z_FOLD`), so the high gable
  and yard wall need no taller band and show no step.
- **Far tiers' blocks stand clear.** From `LOD2` the blocks, canopies,
  landings and pipes stop 1.5 mm short of the wall instead of being cut into
  it, which saves the wall's triangles round each.

### Balcony frame

Fins of 0.30 m on the party lines, 0.25 m at the ends, clear heights 2.70 m
below and 3.00 m above. The rail is one opaque sheet from fin to fin, 1.05 m
over the balcony floor. On `LOD3` it is painted on the frame's face and the
balcony's floor falls away behind it.

### Downpipes

Three, from `scripts/downpipes.py`, on the party lines of the street wall,
clear of the canopies. They sample the painted gutter (`PIPE_STRIP`).

### Roof safety kit

The slope is 1:8, so the wall ladder alone gives the route. It stands on the
-X gable, 5.0 m from the frame's face, clear of the balcony frame and
the gable's windows. There the roof edge lets it be 7.94 m long, just under
the 8 m that would need a cage; a cage would reach 0.9 m out and shift the
pivot, and so every door, by about 0.4 m. A two-rail snow guard stands over
each entrance.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | What changes |
| --- | ---: | ---: | --- |
| `LOD0` | 2068 | 12,000 | recessed openings, pipes with swan-neck and shoe, every rung and bracket, square guard rails on posts |
| `LOD1` | 1756 | 4,000 | simpler pipes, no ladder brackets, three-sided guard rails without posts |
| `LOD2` | 1456 | 1,500 | openings still recessed; blocks, canopies, landings and pipes clear of the wall; every other rung; straight three-sided pipes |
| `LOD3` | 490 | 500 | painted elevations; the frame's niches kept; rails painted; ladder as bare rails; no guards or hoods |

`LOD0` spends about 500 triangles on the balcony frame, 400 on the entrance
blocks, 360 each on the street wall and the gables with the ladder, 340 on the
roof with its housings and guards, 100 on the screens. The count is under the
catalog's other two-storey terraces: four dwellings instead of six, a roof of
one plane with no chimneys, walkway or roof ladder, and small parts that cut
nothing.

`LOD3` keeps the wedge, the light box, the four dark blocks, the grid of
niches with its slatted panels, the screens, the pipes and the housings. Plan
bounds and pivot are `LOD0`'s on every tier.

## LOD review

Perspective, 1920x1080, Cycles, noon sun, `scripts/review_asset.py` on the
exported files, default colour:

- **Consumer switches by screen size**, 1.8, 4 and 8 times the 30.5 m length,
  at a 75° vertical FOV: 55 m (`LOD0`/`LOD1`), 122 m (`LOD1`/`LOD2`), 244 m
  (`LOD2`/`LOD3`), front, oblique, back and rear, and from eye height off the
  street and the yard.
- **The table's distances** at 50°: 35, 70 and 120 m, the same four views.

What can be seen to change:

- `LOD0` to `LOD1`: at 35 m and 50° the snow guards lose their posts.
- `LOD1` to `LOD2`: nothing found at either distance.
- `LOD2` to `LOD3`: at 120 m and 50° the guards and the housings' hoods go,
  the store's door merges into its wall, the reveals' shade goes, most on the
  gable windows, and the rail reads a little lighter. At 244 m and 75° the
  pairs differ by single pixels.

An `LOD2` with flush openings lightened every window at 70 m, and the gable's
upper one most, so it keeps its reveals although the default is flat; that
costs about 500 triangles.

These are authoring comparisons, not runtime measurements.

## Interior geometry

The validator's hidden share is 7.4, 6.0, 9.7 and 15.1 % on the four tiers. On
`LOD0` and `LOD1` it is the backs of the slatted panels and the strips of
frame behind them, and small faces between the kits and the walls. On `LOD2`
and `LOD3` the closures kept on purpose join them: the backs of the blocks and
canopies, 1.5 mm off the wall, and the wall behind them (142 and 160 m² of
vertical face in all). Cutting them out needs more triangles than these tiers
have to spare. No partitions between dwellings are modelled.

## Known simplifications

- Board joints, slats, roof seams, the gutter, sheet sills and frames are in
  the textures. The slats' gaps are opaque.
- The rails' dark glass is opaque and has no room behind it.
- Balcony slabs have no edge flashing or drainage.
- The ventilation housings are closed boxes with a hood, without louvres.
- Every dwelling has the same plan, unmirrored.

## Texture set

One 1024 atlas, painted by `facade_atlas.py` on `scripts/atlas.py` at 4 x 4
samples a pixel. Seven unique textures: four albedos and one ORM, normal map
and emission map, each 1024 square.

| Region | Density | Use |
| --- | --- | --- |
| `GROUND`, `UPPER` | 64 px/m | render, V at true height; tile in U |
| `LINING` | 64 px/m across the boards, 20-30 px/m along | the niches' walls and the terrace deck; tiles in U |
| `BLOCK`, doors, glazing, windows | 64 px/m | the entrance blocks and every opening with its frame |
| `SLAT` | 64 px/m | 11 slats of 0.125 m: panels and screens; tiles in U |
| `ROOF` | 64 px/m across, 3.4 px/m up the slope | standing seams every 0.5 m; tiles in U |
| `FASCIA`, `VERGE`, `CONC` | 64 px/m | fascia with gutter, plain fascia, plinth and landings; tile in U |
| `RAIL` | 47 px/m along, 64 up | one bay's rail |
| `FAR` | 13 px/m, the block's front 32 | `LOD3`'s elevations |
| Patches | flat | frame, soffit, reveal, tread, cap, ceiling, steel, closures |

- **The roof and lining bands are stretched along the slope and the boards**,
  so they hold only what runs that way. The roof's roughness noise is a
  quarter of the other surfaces'.
- **Aprons**: each street and gable window carries 0.5 m of render under its
  sill in its own region. The light runs from the sill live there, since a
  tiling band cannot place them.
- **The render** is a fine float finish: 0.9 mm of grain, a soft trowel cloud
  and weak rain streaks. The grain stays out of the far elevations' relief,
  where it read as lumps.
- **Relief** the normal map comes from: boards 18 mm, slats 25 mm, roof seams
  25 mm, frames 12 mm, sheet sills 25 mm, gutter 60 mm.
- **Padding**: `atlas.pad()` last. The roof samples its band 6 px inside its
  edges: the slats lie next to it and their red-brown reached the street edge
  at mip 3.
- **Mips**: whole-atlas box mip 2 on `LOD1` and `LOD2` at 70 m, mip 3 on
  `LOD2` and `LOD3` at 120 m (50°) and mip 4 on `LOD3` at 244 m (75°), oblique
  and rear. With the roof's inset no colour leaks at mip 3. Forced to mips 3
  and 4, `LOD3`'s painted windows blur and at mip 4 the flat patches take on
  their neighbours' tone; a patch's face spans almost no texels, so a sampler
  is not expected to go that far down on it.

## Glazing treatment

`scripts/glazing.py`'s `rooms()` on the finished albedo. Measured on every
variant: median glass sRGB 59 (linear 0.044), against 72 (0.065) for the
frame patch; 5th to 95th percentile 44 to 74, the rooms' own falloff.
Roughness 0.08, metallic 0. `match_far()` scales the glass of `LOD3`'s painted
openings to the near ones' mean, by day and night.

The balcony rails are not glazing: sRGB 70, 75, 77, roughness 0.44 and out of
the emission mask, so they neither shine like a pane nor light up.

## Variant list

| Variant | Meaning |
| --- | --- |
| `white_render` (default) | warm white render, dark brown blocks, red-brown slats, oak doors |
| `warm_grey_render` | warm grey render, blocks and slats in natural timber, grey doors |
| `sand_render` | sand render, near-black blocks, brown slats, brown doors |
| `green_grey_render` | pale green-grey render, red-brown blocks and slats, grey doors |

Roof, gutter, pipes, frames and rails are dark grey in all four.

## Night lighting

`_emission.png` marks the glass of every window, glazed door and front-door
slit, painted as lit rooms by `night_rooms()`: neutral grey, mean 0.24 linear
over the glass. Everything else, the rails included, is black. All four tiers
bind it as `emissiveTexture` with the factor zero. The previews' reference
factor is (1.0, 0.88, 0.72).

Windows of a kind share one region, so the mask is one control for the whole
row, not one a dwelling or a window. `variants.png` shows every colour at
`LOD0`, emission off by day and on at night, camera and exposure fixed;
Cycles adds the spill on nearby surfaces, which in a game is the renderer's.
Checked lit on all four reimported tiers at 70 m, street and yard: pattern and
levels hold.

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
`_albedo_white_render.png`, metallic-roughness and occlusion to `_orm.png`,
normal to `_normal.png` at scale 1, emission to `_emission.png` at factor
zero; every image a `uri`.

The sidecar states 16 doors: four front doors (`unit_3`, at x 3.93, is
`main`), four yard, four balcony and four store doors; two storeys of 299.3 m²
(blocks included) and 276.0 m², and four dwellings.

`preview.png` is the catalog's camera, sun and neutral grey world, fitted to
the bounds.

## Review status

Done here:

- the working views and the raised aerial on `LOD0` and `LOD3`, with a 1.8 m
  figure;
- tier pairs, eye-level pairs, mip stress and lit tiers, as above;
- every solid of every exported tier closed and facing outward, by signed
  volume;
- a render beside `rivitalo_brick_gable` at one scale from a raised street
  corner and from the yard, with 1.8 m figures: doors and storeys agree;
- `scripts/validate_asset.py`: no failures.

Pending in the consumer: tier switching, texture compression and mip
filtering, the emission's colour and level, light spill, and frame cost.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. System Python with
numpy, scipy and Pillow for the textures.
