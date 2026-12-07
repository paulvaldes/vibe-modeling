# delta_table_saw_dust_shroud

A 3D-printed dust-collection port for an old Delta table saw. It screws over the saw's
**15.25 in × 4.5 in (387.35 × 114.30 mm)** side dust opening and narrows to a
**4 in (Ø101.6 mm) port**. The port has a flange that holds magnets, and a separate
hose flange with a plain cuff for standard 4 in dust-collection hose attaches to it
magnetically.

*Status: mutable `rev_0002` candidate under plan
`plans/current/2026-12-05-16-12-56_delta-table-saw-dust-shroud.md`. `rev_0002` is the
SolidCraft remodel of the OpenSCAD `rev_0001` candidate (2026-12-07). Physical fit coupons
(magnets, lip and recess, filament pins, hose cuff) are still unprinted, so this revision is
not yet print-verified and no immutable revision has been published.*

Source: `src/dust_shroud.json` (SolidCraft command script), `parts.json`, `assembly.json`,
`configs/rev_0002.json`. Build with
`python scripts/sc_build.py --design delta_table_saw_dust_shroud`.

## User inputs (2026-12-05)

| Input | Value |
|---|---|
| Opening (the hole itself) | 15.25 × 4.5 in = 387.35 × 114.30 mm |
| Flat sheet metal around the hole | at least 1 in (25.4 mm) |
| Fixing | self-tapping screws through the saw flange |
| Port direction | straight out of the side of the saw |
| Hose | standard 4 in dust-collection hose, plain push-on cuff |
| Magnets | 5 × 2 mm neodymium discs |
| Shroud split | two halves, glued with alignment pins (permanent) |
| Printer | Bambu Lab P1S (256 × 256 × 256 mm) |

## Parts (`parts.json`)

| id | Part | Printable | Print orientation | Size (mm) |
|---|---|---|---|---|
| 1 | `shroud_half_a` (x ≤ 0) | yes | saw flange on the bed | 213.7 × 154.3 × 198.0 |
| 2 | `shroud_half_b` (x ≥ 0) | yes | saw flange on the bed | 213.7 × 154.3 × 198.0 |
| 3 | `hose_flange` | yes | mating face on the bed, cuff up | 150 × 150 × 71 |
| 4 | `fit_coupon_shroud_port` | coupon | as exported | 64.9 × 49.6 × 13 |
| 5 | `fit_coupon_hose` | coupon | as exported (mating face down) | 64.9 × 51.5 × 14 |
| 6 | `fit_coupon_cuff_ring` | coupon | as exported | Ø101.5 × 25 |
| 7 | `saw_panel_mockup` | **reference only, do not print** | — | — |

Both shroud halves come from one unsplit `Shroud` body, split once at x = 0
(`solid.split_body`). The coupons are copies of the production bodies intersected with a
window, so their lip, pockets, recess, pin hole and cuff taper are the production geometry.
In the design they are parked beside the product (x + 350 mm).

## Geometry

Frame: z = 0 is the saw panel and +z points out toward the hose. x runs along the
15.25 in length, and the glued seam is the x = 0 plane.

- **Mouth:** the inside matches the opening exactly (387.35 × 114.30 mm), so airflow is not choked at the saw.
- **Saw flange:** 20 mm beyond the hole on every side (427.35 × 154.30 mm outer), 5 mm
  thick. 14 Ø4.5 mm holes for #8 / 4.2 mm pan-head self-tappers, 12 mm from the hole
  edge (inside the 25.4 mm flat band): 3 per half on each long side, plus 1 on each short end.
  No hole sits within 12 mm of the seam.
- **Transition:** ruled loft, 165 mm deep, from the rectangle to the Ø101.6 mm bore. The
  circle is drawn as four arcs that meet at 45°, so each rectangle corner runs straight to
  the circle at 45°. The steepest line (corner to circle) is 43.97° from vertical
  (`corner_overhang_45` check), so the halves print without supports. The wall is offset
  horizontally by `wall / cos(43.97°)` = 4.17 mm, which keeps 3 mm at right angles to the
  steepest face.
- **Port:** 30 mm collar (3 mm wall) above the loft, with the port face at z = 195. The Ø150 × 6 mm flange has a 45° underside chamfer (no supports needed) and a
  3 mm × 3 mm registration lip around the bore. 12 Ø5.2 × 2.2 mm magnet pockets sit on a Ø130 mm circle at 15° + 30°·k, so
  none lands on the seam (the nearest pocket edge is 14.2 mm from it).
- **Hose flange:** Ø150 × 11 mm disc with the matching 12-pocket pattern. Its lip
  recess is Ø108.2 × 3.3 mm (0.3 mm clearance radially and in depth). Above the recess, a 45° cone slopes in to the
  Ø94 mm cuff bore, so the face-down print has no flat overhang. The original 7 mm disc left a flat 7 mm-wide ring
  hanging over air, which Bambu Studio flagged as a floating cantilever; the disc was thickened so the cone fits inside it. The 60 mm cuff tapers
  from 101.6 mm outside diameter at the flange to 100.0 mm at the tip, with a Ø94 mm bore.
- **Seam:** exterior glue lands 24 mm wide (±12 mm), 6 mm proud of the loft, plus a
  9 mm-tall pad on the saw flange. Three Ø2.0 × 8.5 mm-deep pin holes per side of the
  seam take **1.75 mm filament pins cut to about 15 mm**. They sit at three heights, each
  on both the +y and −y walls (6 pins total):
  - z = 4.5 in the saw-flange pad (y = 63.8);
  - z = 80 mid-loft (y = 59.2);
  - z = 190 in the port flange (y = 58.1).

  Before the split each pin hole is a sealed cavity, and SolidCraft reports it as a feature
  warning. The split at x = 0 opens every one on the seam face.

## Assembly

1. Print coupons 4–6 first. Check that the magnets press into the pockets, that coupon 4's lip seats in coupon 5's recess, that a
   1.75 mm filament pin fits the coupon 4 hole, and that the hose slides over coupon 6 and clamps
   firmly. If any fit is off, change the matching config value and rebuild.
2. Print both halves saw-flange down. Dry-fit them with six 15 mm filament pins, then glue
   the seam faces (CA or epoxy for PLA/PETG) and clamp.
3. **Magnet polarity:** push all 12 magnets into the shroud flange with the **same pole
   facing out**. Push all 12 into the hose flange with the **opposite pole facing out**, so every pair
   attracts. Check each magnet against a reference magnet before gluing it in.
4. Hold the shroud on the saw and mark the 14 holes through the flange. Drive #8 self-tapping
   screws (a pilot hole may be needed for thick sheet metal).
5. Push the hose onto the cuff, clamp it, and let the hose flange snap onto the port.

## Governance values

- `minimum_wall_thickness = 3.0`, `minimum_structural_overlap = 3.0`.
- Structural joins (all positive-volume overlaps of at least 3 mm): loft into the saw flange (full 5 mm flange
  thickness), collar into the loft top (3 mm), chamfer, flange and lip into the collar (lip rooted 3 mm
  into the flange), seam land into the loft and flange, cuff into the hose disc (3 mm).
- 21 `parts.json` parameter checks cover the overhang limit and the narrowest material
  (the ligament) around every screw hole, pocket, pin hole and recess, which must be at
  least the 3 mm minimum. The build also checks each part's size against the P1S volume.
- Each build also checks:
  - every part is one closed shell (SolidCraft and STL);
  - STL overhangs flatter than 45° are limited to the named bridges (`overhang_allow_mm2`);
  - each part's sampled wall thickness meets its `thickness_min`.

  On the hose flange and on coupons 4–5, `thickness_min` is 2.2: the thinnest samples sit on
  magnet-pocket rims and read the 2.2 mm pocket depth.

## Verification record (rev_0002, SolidCraft 0.57.0, 2026-12-07)

Complete build with `configs/rev_0002.json`: 7 STL, 49 part PNGs, 5 assembly PNGs and the
product 3MF, installed in `output/delta_table_saw_dust_shroud/`. `--audit-only` passes.

| Part | Volume (cm³) | Size (mm) | Overhang flatter than 45° | Thinnest sampled wall |
|---|---|---|---|---|
| `shroud_half_a` / `_b` | 389.1 each | 213.7 × 154.3 × 198.0 | 83 mm² (six half pin holes) | 3.0 mm |
| `hose_flange` | 164.3 | 150 × 150 × 71 | 256 mm² (12 pocket ceilings) | 2.2 mm (pocket rims) |
| `fit_coupon_shroud_port` | 15.7 | 64.9 × 49.6 × 13 | 13 mm² (one half pin hole) | 2.2 mm (pocket rims) |
| `fit_coupon_hose` | 17.6 | 64.9 × 51.5 × 14 | 42 mm² (two pocket ceilings) | 2.2 mm (pocket rims) |
| `fit_coupon_cuff_ring` | 27.6 | Ø101.5 × 25 | 0 | 3.4 mm |

Changes from the OpenSCAD `rev_0001` record:

- The halves are 389.1 cm³, up from 374.9. The loft is 165 mm deep (was 160) and ruled
  rather than hulled, so the port and hose-flange heights rise by 5 mm.
- The hose coupon now keeps 3 mm of the cuff (14 mm tall, was 11). This removes a 0.6 mm
  knife edge at the bore that the 11 mm cut left.
- The hose flange, port coupon and cuff ring match the old volumes to within 0.1 cm³.

The `section_y0` assembly view shows a continuous wall, flange, collar, chamfer and lip
load path in both halves. The `exploded_iso` view shows the seam faces with the pin holes
open.

## Open physical assumptions

- The hose's inside diameter is assumed to be about 4.0 in. The cuff taper (`cuff_od_base` / `cuff_od_tip`) is the value to tune.
- Twelve 5 × 2 mm magnets per flange give a light hold. Add pockets or use larger magnets if the hose flange pulls off.
- Pocket clearance (+0.2 mm), lip clearance (0.3 mm) and the Ø2.0 mm pin holes are
  P1S-typical assumptions that the coupons will confirm.
