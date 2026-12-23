# yliopisto_tiilisiivet_lasihalli

## Style brief

A Finnish university building of about 2018 for some 520 students: two brick
wings of slightly unequal length with a full-height glass hall between them. The
wings' tops are single raking lines that fall toward the hall, at different
heights, so the building opens like a book. Tall narrow windows stand close
together in uneven stacks, some spanning two storeys with a dark panel at the
floor; wide lights open the ground storey toward the hall. A volume of muted
metal cassettes hangs in the hall's front over the way in and carries the sign
`YLIOPISTO`, lit at night.

What says university rather than offices is the hall, the raking tops and the
uneven stacks: no ribbon of equal windows runs along any storey. Nordic and
generic, a composite in no particular building's likeness.

## Category and secondary use

`buildings/service/`. No secondary use.

## Hero/landmark status

**No budget exception.** Every tier is within the ordinary ceilings and the
atlas is 1024².

## Footprint

| | Width (X) × depth (Y) × height |
| --- | --- |
| Overall | 54.10 × 24.88 × 18.21 m |
| Walls | 54.00 × 24.00 m |

The left wing is 21.5 m long, the hall 13.0 m, the right wing 19.5 m. The hall's
glass stands 2.4 m behind the wings' front walls and 0.5 m inside the rear ones.
The coping sets the plan's front and sides, 0.05 m past the walls; the safety
cage sets the rear, so the pivot, at ground level on the plan's centre, is
0.39 m behind the walls' own middle. The canopy and the metal volume stay behind
the wings' front plane.

Gross floor area, to the outer walls' faces: 1,250.5, 1,258.3, 1,268.1 and
1,268.1 m², 5,045 m² in all; the hall's set-backs take 2.7 % off the full
54 × 24 m on four floors.

## Story height

Ground storey 3.91 m, the three above 3.28 m each: 50 and 42 courses of brick.
The ground storey is taller than 3.0–3.3 m because it holds the lobby, the
canteen and the lecture rooms, with ducts over their ceilings. The top storey
stands under the raking roofs, 4.6 m from floor to felt beside the hall and
7.2 m at the left wing's outer end, and 3.5 m under the plant wells.

## Door leaf height

- **Main entrance:** two pairs of glazed leaves, each pair 1.8 × 2.2 m, side
  lights beside them, a transom at the leaf's head and lights above it to 3.0 m.
  The left pair is the `main` door.
- **Rear entrance:** the same, on the yard.
- **Service exits:** one 1.0 × 2.1 m steel door with a narrow light in each end
  wall.

All are at grade on concrete floor slabs 0.02 m high (`scripts/door_floor.py`).
The entrances stand 0.60 m back in the glass, with their slabs, to `LOD2`; the
exits 0.30 m, on `LOD0` only.

## Window sills

Heights over the storey's own floor. Every window is 0.875 m wide, 1.375 m from
the next.

| Window | Height | Sill | Head |
| --- | ---: | ---: | ---: |
| Narrow, upper storeys | 2.27 m | 0.55 m | 2.81 m |
| Narrow, two storeys | 5.55 m | 0.55 m | 2.81 m over the next floor |
| Narrow, tall, top storey | 3.36 m | 0.55 m | 3.91 m |
| Narrow, ground storey | 2.27 m | 1.02 m | 3.28 m |
| Wide light, 3.0 m | 2.81 m | 0.47 m | 3.28 m |

The tall ones stand only where the roof is high. The ground storey's sills lie
under the 1.4 m that reads as chest-high.

## Eave overhang

None: raking and flat tops with a coping 0.05 m past the brick. The hall's dark
roof edge stands 0.25 m past its glass.

## Construction

One closed shell, laid face by face (`scripts/mill_build.py`'s `Shell`), for the
wings, the hall and the metal volume, so no wall is buried where they meet.
Canopies, mullion fins, lantern, roof plant and ladder are closed solids of
their own, 2 mm apart. `assemble()` refuses a solid that is open, faces inward
or meets another; it passed on every tier. Nothing is unioned.

- **Brick in rows:** each storey samples the same band of brick from its own
  foot, shifted along it, over a concrete foot of 0.47 m.
- **Rakes:** 0.1235, just under 1:8. The left wing's coping falls from 18.2 to
  15.55 m, the right one's from 17.4 to 14.95 m; the hall's edge is at 14.55 m
  and the metal volume's top at 14.84 m, under both.
- **Windows:** two kinds of stack, "low" beside the hall (one storey, then two)
  and "high" at the outer ends (two storeys, then the tall one), five or six
  abreast, 0.30 m deep in the brick.
- **Hall:** eight modules of 1.625 m, one dark line a storey, fins 0.16 m deep
  on the mullions.
- **Metal volume:** 6.5 × 7.05 m in plan and 7.66 m high, four modules over the
  main entrance, 1.5 m in front of the glass; boards and lamps under it.
- **Canopies:** 2.0 m deep over the main entrance, 1.2 m over the rear one,
  underside 3.12 m.
- **Roof plant:** an air handling unit and cowls in a well sunk in each wing's
  roof, floor at 14.0 m, so nothing shows over the rakes from the ground. The
  checks hold the plant 0.2 m under the well's rim.
- **The way up:** a wall ladder with a safety cage on the right wing's rear wall
  (`scripts/roof_safety.py`, lean), 9.75 m from its outer corner. Its foot hangs
  0.9 m over the ground, which keeps strangers off it. The roofs are flatter
  than 1:8, so there is no roof ladder or walkway. The drains are inside: no
  gutters and no downpipes.

## Per-tier triangle counts

| Tier | Triangles | Ceiling |
| --- | ---: | ---: |
| `LOD0` | 5,532 | 12,000 |
| `LOD1` | 3,968 | 4,000 |
| `LOD2` | 1,282 | 1,500 |
| `LOD3` | 496 | 500 |

`LOD0`: shell 4,004, ladder and cage 1,044, plant 268, fins 168, canopies and
lantern 48. The 169 recessed windows are most of the shell, about 16 triangles
each and 24 where one passes a floor line. What each tier gives up:

- `LOD1`: the narrow ground windows on the end and rear walls and the two exits
  lie flush; fins three-sided; every fourth rung; cowls square.
- `LOD2`: every window flush, a group to a picture. The entrances keep their
  recess, the hall its fins, the wells their plant.
- `LOD3`: entrances flush, no rear canopy or fins, the ladder two bare rails;
  the felt level with the coping and the plant wells drawn on it; the cassettes
  one picture, twice their size; the brick one tone.

## LOD review

Exported tiers in Blender Cycles on the CPU, perspective, 1920×1080: front,
oblique and rear from 12–30° up, and the built tiers aslant from an eye height
of 1.7 m. The first distance is the table's at a 50° vertical FOV; the second is
1.8, 4 and 8 times the 54.1 m length at 75°, for a consumer that switches by
screen size. The figures are pixels more than 24 levels apart, the worst of the
day views from above, then eye level, then oblique by night.

| Pair | Distance, FOV | Day | Eye level | Night |
| --- | --- | ---: | ---: | ---: |
| `LOD0`/`LOD1` | 35 m, 50° | 1,340 | 1,306 | 2,564 |
| `LOD0`/`LOD1` | 97 m, 75° | 15 | 89 | 309 |
| `LOD1`/`LOD2` | 70 m, 50° | 15,349 | 14,418 | 34,887 |
| `LOD1`/`LOD2` | 216 m, 75° | 161 | 109 | 1,935 |
| `LOD2`/`LOD3` | 120 m, 50° | 8,530 | 316 | 918 |
| `LOD2`/`LOD3` | 432 m, 75° | 179 | 0 | 28 |

- **`LOD1`/`LOD2` at 70 m is the visible one.** The reveals go: seen aslant,
  brick cheeks give way to glass, and by night the end walls' windows, hidden
  in their reveals before, show lit. The painted shade at heads and sides
  carries part of it by day. Rhythm, brightness and roofline hold. **Prefer
  the switch at 216 m;** at a fixed 70 m it shows.
- **`LOD2`/`LOD3` at 120 m** shows from above only: the copings' shadows and the
  plant wells' depth go.
- `LOD1`/`LOD2` and `LOD2`/`LOD3` were also compared under a rear sun, and `LOD3`
  against `LOD0` at 120 m in every colour.

## Interior geometry

The validator's sampled test marks 2–7 % of the triangles. Horizontal ones are
kept closure faces of the disjoint solids: the wells' floors under the air
handling units and the hall's roof under the lantern. The 74.3 m² of vertical
ones on `LOD0` to `LOD2` is nearly all the hall's own glass, in plain view: the
test samples a triangle at its centre, and there a mullion fin stands 2 mm in
front of it. The rest is the backs of canopies and fins and the glass behind
them. There are no partitions inside the shell.

## Known simplifications

- Frames, transoms, cassette joints and perforation, louvres and the sign's
  letters are texture.
- Nothing is modelled behind the glass: no floors, stairs or furniture.
- `LOD3` fills the roofs level with the coping, an exception to keeping
  parapets: the raking profile is unchanged, and the tier has no triangles for
  the 0.45 m upstand and the wells.
- No railing at the ladder's head and no ducts on the plant.
- No bicycle racks, bins or steps in the yard; that furniture is the consumer's.

## Texture set

Six 1024² PNGs: three albedos, one ORM, one normal map, one emission mask.
Painted by `facade_atlas.py` with `scripts/mill_kit.py`, 4× supersampled.

- **Density:** 64 texels/m on the brick, the windows, the hall, the cassettes,
  the sign and the doors. Deviations: felt 32 along and 20 across, louvres 26,
  the far tiers' pictures 13–24, `LOD3`'s brick and wells 1–4.
- **Layout:** full-width bands that wrap in U every 16 m (concrete foot, 44
  courses of brick, felt), then the pictures and flat patches. Gutters of about
  6 px, filled by `atlas.pad()`. Four copies of the narrow window, two of the
  double one, differ in their rooms.
- **Far pictures:** a whole group of windows with the brick between them, each
  light darkened at its head and sides as its reveal shades it. `LOD3`'s plain
  brick is 1.5 % lighter than the band's linear mean in every colour.
- **Sign:** capitals from `scripts/lettering.py` on the top row of cassettes,
  0.74 m high in 0.105 m strokes, 5.3 m long.
- **Relief:** brick faces over their joints with a fine grain, cassette joints,
  boards, frames over glass; glass is flat.
- **Weathering:** moderate: noise on the brick band, which repeats by storey, and
  a stained foot. Glass and letters stay clean.
- **Mips:** levels 3 and 4 rendered at 120 m on `LOD0` and `LOD3`, level 3 also
  by night. Brick, metal and roof hold their tone through level 4. The sign
  reads at level 3 and smears at level 4, where faint light lines also show at
  the storey joints on `LOD0`. The far pictures' windows, at 13–24 texels/m,
  soften at level 3 and blur at level 4.

## Glazing treatment

Painted with `scripts/glazing.py`: `rooms()` by day, `night_rooms()` by night.
Mean base colour sRGB (51, 54, 56) in every variant, roughness 0.09, metallic 0;
the validator measures 0.033 linear, about a third of the trim's. The frames are
dark, so they are only a little lighter than the glass, as such frames are.

## Variant list

Brick, metal and letters change; foot, felt and boards stay.

- `red_brown_brick` (default): red-brown brick, muted bronze metal.
- `dark_brown_brick`: dark brown-grey brick, pale grey metal, dark letters.
- `buff_brick`: light yellow-buff brick, dark green-grey metal.

## Night lighting

- **Mask:** `_emission.png`, neutral grey rooms by `glazing.night_rooms()` on
  every window, the hall, the entrances, the lantern and the exits' lights;
  bound on every tier with the factor zero.
- **Luminous fixtures:** the sign's letters, a cool white (188, 210, 232) that
  the warm factor turns nearly neutral, and the small lamps in the boards under
  the metal volume and the canopies. They share the mask's one control.
- **Reference lit factor:** (1.0, 0.86, 0.62), used in `variants.png`'s night
  row only.
- **Control:** the whole mask at once; windows share a few pictures, so there is
  no control by window.
- **Spill:** not simulated beyond what the emissive faces give in the renders.
  Pending in the consumer: intensity and schedule.

## Export

- One material, `yliopisto_tiilisiivet_lasihalli`, on every tier. Traced in
  all four GLBs: base colour, ORM (metallic-roughness and occlusion), normal map
  at scale 1 and emission at factor zero, all on `TEXCOORD_0` and by external URI
  without a `bufferView`. Exported by `asset_build`'s `export_all()`.
- **Rebuild:** `python3 facade_atlas.py export`, then
  `blender --background source.blend --python build.py`.
- **Facts sidecar:** `build.py -- facts`. The footprint is the outer walls with
  the hall's set-backs; the floor areas are gross.

## Review status

Done here:

- The six views; street, entrance, rear and roof views with a 1.8 m figure, by
  day, and the street front by night.
- The tier comparisons above; mips; every variant by day and night at `LOD0`.
- `scripts/validate_asset.py`: no failure; its one warning is the sidecar's
  `source.dirty`, until it is rewritten from a committed tree.
- The bindings traced on all four tiers.

Pending in the consumer: tier switches, texture filtering and compression, night
intensity and light spill, frame time.

## Tooling versions

Blender 5.3.1, headless; the MCP addon was not used. Python 3.14.10 with numpy,
scipy and Pillow for the textures.
