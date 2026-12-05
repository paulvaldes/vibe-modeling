# delta_table_saw_dust_shroud

A 3D-printed dust-collection port for an old Delta table saw. It screws over the saw's
**15.25 in × 4.5 in (387.35 × 114.30 mm)** side dust opening and narrows to a
**4 in (Ø101.6 mm) port**. The port has a flange that holds magnets, and a separate
hose flange with a plain cuff for standard 4 in dust-collection hose attaches to it
magnetically.

*Status: mutable `rev_0001` candidate under plan
`plans/current/2026-12-05-16-12-56_delta-table-saw-dust-shroud.md`. Physical fit
coupons (magnets, lip and recess, filament pins, hose cuff) are still unprinted, so this
revision is not yet print-verified and no immutable revision has been published.*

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
| 1 | `shroud_half_a` (x ≤ 0) | yes | saw flange on the bed | 213.7 × 154.3 × 193.0 |
| 2 | `shroud_half_b` (x ≥ 0) | yes | saw flange on the bed | 213.7 × 154.3 × 193.0 |
| 3 | `hose_flange` | yes | mating face on the bed, cuff up | 150 × 150 × 71 |
| 4 | `fit_coupon_shroud_port` | coupon | as exported | 64.9 × 49.6 × 13 |
| 5 | `fit_coupon_hose` | coupon | as exported (mating face down) | 64.9 × 51.5 × 11 |
| 6 | `fit_coupon_cuff_ring` | coupon | as exported | Ø101.5 × 25 |
| 7 | `saw_panel_mockup` | **reference only, do not print** | — | — |

Both shroud halves come from one unsplit `shroud_body()` owner. The coupons are
intersections of the production modules, so their lip, pockets, recess, pin hole and cuff
taper are the production geometry.

## Geometry

Frame: z = 0 is the saw panel and +z points out toward the hose. x runs along the
15.25 in length, and the glued seam is the x = 0 plane.

- **Mouth:** the inside matches the opening exactly (387.35 × 114.30 mm), so airflow is not choked at the saw.
- **Saw flange:** 20 mm beyond the hole on every side (427.35 × 154.30 mm outer), 5 mm
  thick. 14 Ø4.5 mm holes for #8 / 4.2 mm pan-head self-tappers, 12 mm from the hole
  edge (inside the 25.4 mm flat band): 3 per half on each long side, plus 1 on each short end.
  No hole sits within 12 mm of the seam.
- **Transition:** hull loft from the rectangle to the Ø101.6 mm bore, 160 mm deep. The
  wall is offset horizontally by `loft_wall / cos(41.8°)` ≈ 4.0 mm, which keeps 3 mm of
  wall at right angles to the sloped faces. The steepest line (corner to circle) is
  43.4° from vertical, so the halves print without supports.
- **Port:** 30 mm collar (3 mm wall) above the loft. The Ø150 × 6 mm flange has a 45° underside chamfer (no supports needed) and a
  3 mm × 3 mm registration lip around the bore. 12 Ø5.2 × 2.2 mm magnet pockets sit on a Ø130 mm circle at 15° + 30°·k, so
  none lands on the seam (the nearest pocket edge is 14.2 mm from it).
- **Hose flange:** Ø150 × 11 mm disc with the matching 12-pocket pattern. Its lip
  recess is Ø108.2 × 3.3 mm (0.3 mm clearance radially and in depth). Above the recess, a 45° cone slopes in to the
  Ø94 mm cuff bore, so the face-down print has no flat overhang. The original 7 mm disc left a flat 7 mm-wide ring
  hanging over air, which Bambu Studio flagged as a floating cantilever; the disc was thickened so the cone fits inside it. The 60 mm cuff tapers
  from 101.6 mm outside diameter at the flange to 100.0 mm at the tip, with a Ø94 mm bore.
- **Seam:** exterior glue lands 24 mm wide (±12 mm), 6 mm proud of the loft, plus a
  9 mm-tall pad on the saw flange. Three Ø2.0 × 8.5 mm-deep pin holes per side of the
  seam take **1.75 mm filament pins cut to about 15 mm**, at three heights: the saw flange
  pad, mid-loft, and the port flange, each on both the +y and −y walls (6 pins total).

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
- `defaults.scad` checks with `assert()` that the build fits the P1S, that no slope exceeds the overhang limit, and that the narrowest material (the ligament) around every
  screw hole, pocket, pin hole and recess is at least the 3 mm minimum.

## Verification record (rev_0001)

See the active plan for the checklist. Diagnostic sections (x = −1 seam plane,
x = −4 pin depth, y = 0 long-axis plane, z = 80 horizontal) show a continuous wall,
land, flange and collar load path with every pin hole inside solid material.

Installed artifacts in `output/delta_table_saw_dust_shroud/`: print files in `stl/`, each part's 17 views in
`renders/<part>/`, assembled and exploded views in `assembly/`. Build and audit provenance is in `build_manifest.json`
and `assembly_review_manifest.json` there.

## Open physical assumptions

- The hose's inside diameter is assumed to be about 4.0 in. The cuff taper (`cuff_od_base` / `cuff_od_tip`) is the value to tune.
- Twelve 5 × 2 mm magnets per flange give a light hold. Add pockets or use larger magnets if the hose flange pulls off.
- Pocket clearance (+0.2 mm), lip clearance (0.3 mm) and the Ø2.0 mm pin holes are
  P1S-typical assumptions that the coupons will confirm.
