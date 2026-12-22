# puutavara_peravaunu

## Style brief

The body of a Finnish full timber trailer of about 2005–2020, as the rear unit
of the timber combination: a slim painted ladder frame on a three-axle bogie of
twin wheels, five bunks with tall stanchion pairs, aluminium side under-run
rails, a rear bar with lamp clusters, a blank plate and a full-width mud flap,
and two bundles of saw logs end to end as the `load` part. Its front rides on
the turntable of `vehicles/timber_dolly/puutavara_etuteli`. A generic
composite: no make, no lettering, no company colours.

## Body class

`timber_trailer`: box 12.90 x 2.55 x 4.20 m, from `z` +9.90 to −3.00 about the
origin, which is on the ground at the centre of the rear axle group. No
mirrors.

## Dimensions

| | Target | Built |
| --- | --- | --- |
| Length | 12.5 m | 12.460 m (`z` +9.860 to −2.600) |
| Width | 2.52 m | 2.520 m (mudguards; no mirrors) |
| Height | 4.18 m | 4.180 m (stanchion tops); the load's top 4.137 m |
| Wheelbase, first to last axle | 2.68 m | 2.680 m (three axles 1.340 m apart) |
| Track | 1.90 m | 1.900 m (twin pair centres) |
| Front / rear overhang | — | 8.520 m / 1.260 m |
| Ground clearance | — | 0.140 m (the mud flap's foot) |

Frame top 1.520 m, bunk top 1.662 m, the load space 2.20 m wide between the
stanchions. The frame over the dolly is clear below 1.256 m. A 1.8 m figure
stands a hand over the bunks; the load's top is 2.3 times its height.

The eye is at (0, 1.25, 8.70) in the exported frame, the centre of the upper
turntable ring.

### Doors

None; the sidecar lists none.

## Construction

Disjoint closed solids, each turned outward by its signed volume and checked
closed, consistently wound and sharing no vertex (`timber_unit.check_solids()`).
The shared half is `scripts/timber_unit.py`; `build.py` keeps the stations.

- Frame: two rails 0.12 x 0.22 m from `y` −9.78 to +2.30 (Blender frame) with
  eight cross-members, a second painted rail under each over the bogie, dark
  hangers, the upper turntable ring (16 sides) round the eye, a painted end box
  and lamp carrier.
- Bogie: axles at `y` −1.34, 0, +1.34; an axle beam, two twin wheel parts and
  two round mudguards each.
- Bunks at `y` −8.95, −5.05, −2.35, −0.15, +2.00: an extruded U, the beam's
  lower corners cut off, the stanchions leaning out and tapering to 4.18 m.
- Side under-run: two aluminium rails a side from `y` −6.60 to −2.10 on three
  posts, clear of the dolly's sweep.
- Rear: a lamp housing a side whose rear face is cut into the lens row, the
  under-run bar with the plate cut into its rear face, a full-width flap.
- Load: two bundles, `y` −9.86 to −3.80 and −3.50 to +2.60 (the second
  mirrored and turned end for end), each a core prism under a skyline carrying
  the end, side and top pictures, plus log prisms: the top logs and the logs
  against the stanchions whole, 14 more standing proud at each end. On `LOD0`
  the core stands 0.17 m behind the stanchions' plane, so the whole logs there
  lie in front of the side picture; the top logs are sunk a third into the
  core.

Front toward Blender `-Y`. Pivot on the ground at the centre of the axle group.

## Wheels

Six parts, front axle first, left before right (1–6), all twin, none steers.
Radius 0.500 m, width 0.600 m, centres at `x` ±0.950. `LOD0` 16 sides with the
twin groove and a dished rim, `LOD1` 8 sides; from `LOD2` each axle is one
hexagonal prism of the body. Straight ahead the wheels keep 20.0 mm (`LOD0`)
and 15.2 mm (`LOD1`) from the body; `LOD1`'s three-chord mudguards stand 20 mm
further out at their inner corners to hold that.

## Ids

| Tier | R | G | B |
| --- | --- | --- | --- |
| `LOD0`, `LOD1` | 0, 1–6, 9 | 0, 3, 4, 5, 6, 15 | 255 on the frame |
| `LOD2` | 0, 9 | 0, 3, 4, 5, 6, 15 | 255 on the frame |
| `LOD3` | 0, 9 | 0 | 255 on the deck's sides |

`COLOR_0` measured on every tier: normalised `UNSIGNED_BYTE` `VEC4`, A 255,
whole ids, one R, G and B per triangle. The load is R 9, G 0, B 0 throughout.

## Lamps

18 lenses. At the rear, a row a side, from the outside in: marker (15, red,
0.08 x 0.10 m), indicator (4 left, 5 right, amber, 0.16 x 0.10), tail and brake
(3, red, 0.18 x 0.10), reverse (6, white, 0.14 x 0.10). At the sides five amber
markers (15) each: on the first and fourth bunk ends, two on the upper
under-run rail and one on the lamp housing's end. No front lamps.
`LOD0` and `LOD1` carry every lens (`LOD1`'s side markers as wedges); `LOD2`
keeps the rear rows as flat faces of a bare lens bar and drops the side
markers; `LOD3` has none.

## Glass

None; `glass_texels.png` is empty.

## Paint

Painted (B 255): the frame rails, cross-members, the rails over the bogie, the
end box and the lamp carrier. Panel field 0.745 linear on `LOD0` and `LOD1`;
painted mean 0.721, 0.718, 0.745, 0.759 (`LOD3` +5.2 %). Bunks, stanchions,
under-run rails, running gear and the load are unpainted. The plate is a blank
white rectangle, unpainted. `preview_paint` is a dark blue.

## Per-tier triangle counts

| Tier | Triangles | Ceiling | Of which load |
| --- | ---: | ---: | ---: |
| `LOD0` | 4,796 | 5,000 | 2,184 |
| `LOD1` | 1,500 | 1,500 | 320 |
| `LOD2` | 344 | 350 | 40 |
| `LOD3` | 60 | 60 | 12 |

`LOD0`: wheels 1,320, load 2,184 (log prisms), bunks, frame and rear the rest.

## LOD review

Review sheet tiers at 30, 100 and 400 m (75° vertical FOV), with and without
the load; adjacent pairs also at the screen-size switches 22 m (`LOD0`/`LOD1`)
and 50 m (`LOD1`/`LOD2`), and `LOD3` at 100 m, oblique, noon.

- `LOD1`: 8-sided wheels, three proud logs an end, every second top log, four
  cross-members less, wedge markers.
- `LOD2`: the frame one slab with a block over the bogie, bunks plain beams
  with pointed posts, one slab for each side's under-run rails, the load two
  prisms with the pictures. The proud log ends and the round top logs go: at
  50 m the top reads flatter.
- `LOD3`: a dark bogie box with the wheels pictured, a deck painted on its
  sides, three pairs of pointed posts and the load as one box with both
  bundles, the gap and the stanchions pictured. It keeps the outline with and
  without the load.

Consumer switching and filtering are pending.

## Interior geometry

The validator's `LOD0` candidates, 813 of 4,796 triangles: the log prisms'
faces against each other and the core (each log is its own closed solid, and
the prisms of logs that touch overlap a little), the core's sides behind the
logs at the stanchions and its ends behind the proud logs, and the closure
faces between frame members stacked 2 mm apart (rail on rail, bunk on rail).
None is a buried partition that could be removed without opening a solid.
`LOD1`–`LOD3` pass.

## Known simplifications

- No suspension, brake chambers, air lines, load binders or winches.
- The logs inside a bundle are pictures on its core; only the outer ones are
  solids.
- Frame holes, wheel faces, bark and log ends are texture and normal map.
- The turntable's upper ring is a plain disc; the 12 mm between it and the
  dolly's turntable is the coupling clearance.

## Texture set

One 1024 atlas shared with `puutavara_etuteli`, painted by
`scripts/timber_unit.py` (`export`) and written into each unit's `export/`
under its own name; `atlas.SS` 4. Regions: the stack's end picture at
100 texels/m, its side and top at 64, four bark strips, the far tiers'
pictures at 28, the wheel face at 104 and tread at 67, the frame side at 64,
mudguard, flap, stanchion and bunk strips, flat patches alone in 64-texel
cells, lens patches 24 px for lenses 0.08–0.18 m long. Rows from 640 down are
free for the truck. Relief in the height channel: bark and log ends
(`scripts/roundwood.py`), gaps between logs −40 to −50 mm, tread grooves
−6 to −8 mm, frame flanges +3 mm and holes −8 mm, lens grids −1 mm. Mips 3 and
5 rendered at 100 m and 400 m without colour leaks. Four textures, 1024 each:
albedo `plain`, ORM, normal, emission.

## Variant list

`plain` (paint true): neutral grey frame for the consumer's paint.

## Export

`python3 scripts/timber_unit.py export`, then `blender --background --python
build.py` here. `vehicle_build.VehicleAsset` exports the four tiers with
external PNGs (albedo, ORM on metallic-roughness and occlusion, normal at
scale 1, emission with factor 0), `COLOR_0` from `metrum_ids` rewritten as
bytes, no compression, and writes the version 3 sidecar with `cargo` (the
space between the stanchions, `door` null), no doors and `coupling.eye`.

## Review status

Done here: the review sheet with and without the load and coupled to the dolly
and a stand-in truck; train clearance (12.0 mm at the turntable, turned ±60°);
the validator (`vehicle_timber_trailer`); solids closed and outward on every
tier; paint in white, dark grey and red; lamps lit in turn; mips 3 and 5.

Pending in the consumer: tier switching and filtering, lamp control, paint
multiplication, hiding the load, coupling to the real truck.

## Tooling versions

Blender 5.3.1, headless builds; the MCP addon was not used.
