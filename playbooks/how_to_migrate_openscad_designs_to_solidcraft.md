# Playbook: Migrate OpenSCAD Designs to SolidCraft

*Status: Stable*

## Objective

Convert an OpenSCAD design, such as an imported design or one from Git history, into a governed SolidCraft design
without overstating equivalence. Both repository designs were migrated this way on 2026-12-07.

## Procedure

1. **Inventory the source.** List the `.scad` files, configs, part dispatch (`part_id` / `crop_mode`), asserts,
   derived functions, and the current print candidate. Read the design README for measured and provisional values.
2. **Choose the scope.** Convert the current candidate. Earlier revisions stay as history:
   - committed artifacts in Git;
   - untracked artifacts moved to `revisions/<design>/rev_000N/` as unaudited legacy;
   - untracked source moved to `designs/<design>/notes/openscad_legacy/`.
3. **Translate the parameters.** Each OpenSCAD default becomes a `parameters.add` with units. Each derived function
   becomes a derived parameter expression. Each config value becomes the new config's `parameters` map.
4. **Translate the geometry.**
   - `cube`/`cylinder`/`linear_extrude` → `solid.box`, `solid.cylinder` and `solid.cone` with expression fields, or a
     sketch plus `solid.extrude`.
   - `difference`/`union`/`intersection` → `operation: cut|join|intersect` with `targets`, or `solid.combine`.
   - `hull()` of two parallel slabs → `solid.loft` between the two outlines:
     - Give both the same vertex count, paired in order: a rectangle gets collinear edge points opposite the other
       outline's chamfer corners.
     - Write every vertex as an expression, so configs still drive it.
     - An inset outline uses the offset-vertex formula, `v + solve(n1·w = d1, n2·w = d2)`.
     - A hull section at height t is the vertex-wise interpolation of the paired outlines.
   - `offset(delta=-d)` → explicit inset vertex expressions, or `sketch.offset` with an expression distance.
   - Crops and coupons → copy the production body (`solid.move` with `copy: true`), then `solid.combine` intersect
     with a window body.
   - `print_orientation` transforms → `body.print_face` on the face that goes on the bed.
5. **Translate the checks.** Each `assert()` becomes a `parts.json` check expression. Use `perp(...)` for
   slant-corrected walls, and `cosd`/`sind`/`atand` for degrees. Keep-out diagnostics become zero-volume
   `interference` checks against reference bodies.
6. **Build and compare.** Run a complete `sc_build.py` build, then compare with the OpenSCAD record:
   - volume and bounding box;
   - shell count;
   - overhang and minimum-wall results;
   - keep-out results.

   Explain every difference.
7. **Revision number.** A remodel is new geometry: give it the next revision number, and never reuse an OpenSCAD
   revision's number or file names.
8. **Retire the source.** Delete the `.scad` files and OpenSCAD configs from the design tree (Git history keeps
   them), and update the design README, the plan and the journal.

## Verification

- The complete build and `--audit-only` pass for the new revision.
- The README states which values match the OpenSCAD record and which changed, and why.
- No `.scad` file remains under `designs/<design>/src/`.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
