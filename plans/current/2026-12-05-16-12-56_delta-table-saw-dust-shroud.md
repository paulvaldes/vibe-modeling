---
plan_id: 2026-12-05-16-12-56_delta-table-saw-dust-shroud
title: Delta Table Saw Dust Shroud with Magnetic 4-inch Hose Flange
summary: Add a new multipart design that screws over the saw's 15.25 x 4.5 in side dust opening, lofts to a 4 in flanged port, splits into two glued halves for a Bambu Lab P1S, and mates magnetically with a separate hose-cuff flange.
status: current
created_at: 2026-12-05-16-12-56
---

# Delta Table Saw Dust Shroud with Magnetic 4-inch Hose Flange

Key: `[ ]` pending task, `[x]` completed task, `[?]` needs validation, `[-]` closed task

## Context (user-confirmed 2026-12-05)

- Saw opening: **15.25 in x 4.5 in (387.35 x 114.30 mm)**, the size of the hole itself.
- At least **1 in (25.4 mm)** of flat sheet metal surrounds the hole; the shroud
  mounting flange screws to it with **self-tapping screws**.
- The opening is on the side of the saw; the port points **straight out**, perpendicular to the panel.
- Hose: **standard 4 in dust-collection hose**, pushed over a **plain cuff** and clamped.
- Magnets: **5 mm x 2 mm** discs.
- The two shroud halves are **glued with alignment pins**; no disassembly is required.
- Printer: **Bambu Lab P1S**, 256 x 256 x 256 mm build volume.

## Proposed geometry (defaults; all in `defaults.scad`, overridable from config)

- Design name: `delta_table_saw_dust_shroud`.
- Mouth: inner opening equals the hole (387.35 x 114.30 mm) so airflow is not restricted.
- Saw mounting flange: 20 mm beyond the hole edge on all sides (outer 427.35 x 154.30 mm), 5 mm thick;
  Ø4.5 mm screw clearance holes 12 mm from the hole edge (inside the 25.4 mm flat band); 14 holes total
  (3 per half on each long side, 1 per short end), with none on the seam. (Executed revision: an odd count per
  long side would have put a hole on the seam, so 5 per side became 6, and the inset moved from 10 to 12 mm for pan-head clearance from the loft.)
- Transition: hollow loft from the rectangular mouth to a Ø101.6 mm bore, 3 mm wall, 160 mm deep (150 mm put the corner line at 45.2 degrees)
  (asserted so the steepest wall stays within 45 degrees of vertical for supportless printing with the saw flange on the bed).
- Port: 20 mm straight collar plus a Ø150 mm x 6 mm magnet flange with a 45 degree underside chamfer
  (supportless), a 3 mm raised registration lip, and 12 Ø5.2 x 2.2 mm magnet pockets on a Ø130 mm circle,
  rotated so no pocket meets the seam.
- Split: centered vertical seam through the short axis. The halves are mirror images, each about 214 x 154 mm
  on the bed, 193 mm tall. Alignment: Ø2.0 x 8.5 mm-deep pin holes for 1.75 mm filament pins at three heights
  (saw-flange pad, mid-loft, port flange) on both the +y and -y walls = 6 pins, inside 24 mm-wide (±12 mm),
  6 mm-proud exterior glue lands plus a 9 mm saw-flange pad at the seam. The land was widened from the planned 6 mm so the 8.5 mm pin holes stay inside it.
- Hose flange (one piece): Ø150 x 6 mm disc with a mating 12-pocket magnet pattern and a recess that receives
  the registration lip; 60 mm cuff, outer diameter tapering from 100.0 to 101.6 mm, 3 mm wall. Printed mating face down.
- Fit coupons: a 60-degree arc of the shroud port flange starting at the seam plane (lip, 2 magnet pockets, open
  seam pin hole), the matching hose-flange arc (recess, 2 pockets), and a separate 25 mm full cuff ring. The screw-hole
  sample was dropped: it is a plain drilled clearance hole, and the user drills pilot holes through the real flange anyway.

## Checklist

- [x] 1. Author the design source.
  - [x] 1.1 Create `designs/delta_table_saw_dust_shroud/{README.md, parts.json, assembly.json, configs/rev_0001.json, src/main.scad, src/lib/defaults.scad, src/parts/*.scad}`.
  - [x] 1.2 `defaults.scad`: every dimension above as a named `is_undef` parameter, plus `minimum_wall_thickness = 3`, `minimum_structural_overlap = 3`.
  - [x] 1.3 Shroud body: saw flange + hollow loft + collar + port flange as one owner, unioned with positive-volume overlaps of at least `minimum_structural_overlap`.
  - [x] 1.4 Split into `shroud_half_a` and `shroud_half_b` (mirror) with pin holes and glue lands; each half laid flat (saw flange on the bed).
  - [x] 1.5 `hose_flange` part: disc, magnet pockets, lip recess, tapered cuff.
  - [x] 1.6 Coupon parts `fit_coupon_shroud_port`, `fit_coupon_hose`, and `fit_coupon_cuff_ring`, derived from the production modules (no duplicated geometry).
  - [x] 1.7 Non-printable `saw_panel_mockup` reference (hole and 25.4 mm flat band) for assembly views only.
  - [x] 1.8 `assert()` block: wall/overlap minima, flange screw-hole edge margins, pocket-to-edge and pocket-to-bore ligaments, pin-hole ligaments, seam clear of pockets and screw holes, loft overhang at most 45 degrees, each half within 256 x 256 x 256 mm.
- [?] 2. Verify structure, fit, and print orientation.
  - [x] 2.1 Structural-joins review (mandatory playbook): sections across the flange-to-loft, loft-to-collar, and collar-to-port-flange joins; single connected shell per printable part.
  - [x] 2.2 Minimum internal edge/material width for every cut pair (screw holes, pockets, pin holes, lip recess).
  - [?] 2.3 Fit stack: lip-to-recess clearance (0.3 mm radial), magnet pocket clearance (+0.2 mm diameter), cuff outer diameter against the 4 in hose; record as assumptions to confirm with the coupon.
  - [x] 2.4 Orientation and build volume: transformed bounds of every part on the P1S; supportless overhang check.
- [x] 3. Build, audit, and review artifacts.
  - [x] 3.1 `python scripts/scad_build_all.py` complete-manifest build into `output/delta_table_saw_dust_shroud/`, then `--audit-only` pass.
  - [x] 3.2 Review the installed STL and PNG artifacts.
  - [x] 3.3 `scripts/validate_cad_assembly_contract.py` pass and artifact-bound `assembly_review_manifest.json`.
- [x] 4. Document.
  - [x] 4.1 Design README: intent, dimensions, print orientation, magnet orientation (keep one polarity facing out on each flange), filament-pin and glue assembly, screw installation, verification record.
  - [x] 4.2 Root `README.md` design list and `AGENTS.md` design navigation, if needed.
  - [x] 4.3 Today's journal checkpoint.
- [x] 5. Git: review the diff, propose a commit message, and commit/push only on explicit approval.
- [?] 6. Physical validation (user): print coupons, confirm magnet, lip, cuff, and pin fit; feed results into a new revision before immutable publication.

## Execution notes (2026-12-05)

- User approved the plan with its default open decisions (#8 screws, 12 magnets per flange, 101.6 to 100.0 mm cuff taper, no gasket groove).
- 2.1: every printable part renders as a single CGAL volume, and the STL probe finds one connected shell per part. The first port coupon had a
  sealed pin cavity (2 shells), fixed by starting the coupon sector at the seam plane.
- 2.1/2.2: diagnostic sections at x = -1, x = -4, y = 0 and z = 80 (scratchpad, not artifacts) show continuous wall, land, flange,
  collar and lip load paths with every pin hole surrounded by solid material. The ligament asserts in `defaults.scad` all pass.
- 2.3 stays `[?]` until the coupons are printed: clearances are recorded assumptions, not measured fits.
- 2.4: P1S bounds are half 213.7 x 154.3 x 193.0, hose flange 150 x 150 x 67. Steepest loft line is 43.4 degrees from vertical; the port flange underside is chamfered at 45 degrees.
- The repo's Python is 3.7 (conda) / 3.9 (Xcode), so `regenerate_plan_indexes.py` ran through a scratchpad shim that adds the
  `newline` argument to `Path.write_text` (that argument needs Python 3.10). The script itself is unchanged.
- OpenSCAD applies `-D` overrides in place of an existing same-name assignment, so the dispatch variables (`part_id`,
  `assembly_view_id`, `show_proxies`) are declared in `defaults.scad` and read directly by `main.scad`.

- 3.1: the first complete build passed the audit, but its PNGs were mis-framed (2000 mm cutters inflated the preview `--viewall` bounds). Cutters
  were resized to the part and the set rebuilt. Final: expected/actual 7 STL / 119 PNG, `scad_build_all.py --audit-only` PASS.
- 3.2: reviewed the installed half, hose-flange, and coupon PNGs; STL probe on the installed STLs confirms one shell each and the P1S bounds.
- 3.3: `validate_cad_assembly_contract.py` PASS (4 assemblies, 7 parts, 3 interfaces, 4 views). Full review set rendered (4 PNG),
  `scad_render_assembly_review.py --audit-only` PASS, unified output 7 STL / 123 PNG / 2 manifests / 132 files.
  Assembly review findings: none blocking. The halves meet flush at x = 0 with continuous seam lands. The hose flange seats on the
  lip with its face flush against the port flange, and no pocket or pin falls on the seam. Open item: physical fit only.

- Post-commit correction (user report, Bambu Studio "floating cantilever" on hose_flange_rev_0001.stl): the face-down
  hose flange's flat recess ceiling (a 7.1 mm annulus at z = 3.3) was unsupported. The 2.4 orientation check had covered the
  shroud only. Fix: a 45 degree recess-ceiling cone down to the cuff bore, with `hose_flange_t` 7 -> 11 mm so the cone stays inside the disc.
  An STL scan for downward faces flatter than 45 degrees above the bed now finds only the Ø5.2 magnet-pocket and Ø2 pin-hole
  bridges on every printable part. `rev_0001` remains a mutable, unpublished candidate, so it was rebuilt in place.

- SolidCraft switch (2026-12-07, plan `plans/current/2026-12-07-14-40-00_switch-cad-pipeline-to-solidcraft.md`):
  - The design was remodelled in SolidCraft as `rev_0002`: `src/dust_shroud.json`, `configs/rev_0002.json`, and new-schema
    `parts.json` and `assembly.json`. The OpenSCAD sources and `configs/rev_0001.json` were removed; they stay in Git history.
  - Geometry differences: loft depth 160 -> 165 mm and a ruled rectangle-to-circle loft (corner overhang 43.97 degrees),
    port face at z = 195, and the hose coupon 11 -> 14 mm tall to drop a 0.6 mm knife edge.
  - The complete build and audit pass: 7 STL, 54 PNG, 1 3MF, 21 parameter checks, shells, overhang allowances and
    sampled walls. Items 1.x, 3.x and 4.x above carry over to `rev_0002` as executed. Items 2.3 and 6 remain `[?]`
    pending the coupon prints, which now come from the `rev_0002` STLs.

## Open decisions to confirm at approval

- Screw holes Ø4.5 mm suit #8 / 4.2 mm self-tapping screws with pan heads. Give a different screw size or ask for countersinks if needed.
- 12 magnets per flange (24 total). 5 x 2 mm magnets are small, so the hold will be light; more or larger pockets are possible.
- Cuff taper of 100.0 to 101.6 mm assumes the hose's inside diameter is about 4.0 in. Measure your hose if possible.
- Optional foam-gasket groove on the saw flange or the port flange: not included unless requested.
