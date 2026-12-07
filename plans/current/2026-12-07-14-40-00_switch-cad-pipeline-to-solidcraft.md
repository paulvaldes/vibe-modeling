---
plan_id: 2026-12-07-14-40-00_switch-cad-pipeline-to-solidcraft
title: Switch the Governed CAD Pipeline from OpenSCAD to SolidCraft
summary: Replace the OpenSCAD build, render, audit and revision tooling with a SolidCraft command-script pipeline, remodel both designs in SolidCraft, and rewrite the rules, README and playbooks so OpenSCAD is retired.
status: current
created_at: 2026-12-07-14-40-00
---

# Switch the Governed CAD Pipeline from OpenSCAD to SolidCraft

Key: `[ ]` pending task, `[x]` completed task, `[?]` needs validation, `[-]` closed task

## Context (user directive 2026-12-07)

- "I installed solidcraft on this machine so you can use that for CAD work."
- "do the full switch now - we have 2 designs, one of which will certainly get changes. there is no point in dragging
  this out". This directive approves the whole plan; it was executed without a separate approval stop.
- SolidCraft 0.57.0 is installed with `solidcraft-cli` at `/usr/local/bin/solidcraft-cli`.
- `p40_blower_shroud` stays out of Git (`.git/info/exclude`); its design, output and revisions are never staged.

## Decisions

- **Source format:** each design's CAD source is a SolidCraft JSON command script, `designs/<design>/src/*.json`. It is
  replayed headless by `solidcraft-cli run`. Every size is a named parameter, and a config's `parameters` map is applied as
  `--params-file`, so configs still drive geometry. Body names equal `parts.json` part names.
- **One builder:** `scripts/sc_build.py` replaces `scad_build.py`, `scad_build_all.py`,
  `scad_render_assembly_review.py` and `validate_cad_assembly_contract.py`. One headless run does the following:
  - Models the design.
  - Measures every body.
  - Runs `inspect.thickness` and `inspect.interference`.
  - Exports every part's STL laid on its print face.

  Snapshots then render 7 views per part plus the `assembly.json` review views. Python checks then run:
  - One closed shell per body, in SolidCraft and in the STL.
  - The STL overhang scan.
  - Build volume.
  - Sampled minimum wall.
  - Zero-volume interference.
  - The `parts.json` parameter checks, which replace OpenSCAD `assert()`s.

  After all checks pass, the build manifest is written and the set is installed atomically.
- **Single manifest:** `build_manifest.json` (schema `solidcraft-build/1`) records the inputs, the checks and every
  artifact, the assembly review included. `assembly_review_manifest.json` is retired.
- **Same layout:** `output/<design>/{build_manifest.json, stl/, renders/<part>/, assembly/}`. The fixed-root and
  no-extra-files audit rules are unchanged.
- **New revision numbers:** both designs were remodelled rather than translated, so they get new revision numbers:
  - Dust shroud `rev_0002`: loft depth 165 mm, a ruled rectangle-to-circle loft.
  - p40 `rev_0005`: the same parameters as `rev_0004`, with the hull transitions rebuilt as vertex-paired lofts.
- **OpenSCAD retired:** `.scad` sources and OpenSCAD tooling are deleted from the tree; they stay in Git history before
  this change. The p40 OpenSCAD source and configs are untracked, so they are kept under
  `designs/p40_blower_shroud/notes/openscad_legacy/`. Its old OpenSCAD STLs and renders are kept under
  `revisions/p40_blower_shroud/rev_000{2,3,4}/` (unaudited legacy).

## Checklist

- [x] 1. Learn SolidCraft's headless interface: `run` with `--params-file`, `--results` and `--json-out`; `snapshot`
  views and sections; `file.export` with `lay_on_print_faces`; `inspect.thickness`, `inspect.interference`;
  two-section loft vertex pairing.
- [x] 2. Pipeline.
  - [x] 2.1 Write `scripts/sc_build.py` (build, checks, renders, manifest, atomic install, `--audit-only`,
    `--validate-only`).
  - [x] 2.2 Rewrite `scripts/rebuild_stale_designs.py` to rebuild via `sc_build.py` when the source, config or manifest
    hashes are stale.
  - [x] 2.3 Add `scripts/sc_publish_revision.py` (audit, then copy to `revisions/<design>/rev_000N/` and re-audit).
  - [x] 2.4 Delete the OpenSCAD scripts, wrappers, Finder duplicate files and OpenSCAD tests; add
    `tests/test_sc_build.py`.
- [x] 3. Dust shroud `rev_0002` in SolidCraft.
  - [x] 3.1 Command script, `parts.json` (7 parts, 21 checks), `assembly.json`, `configs/rev_0002.json`.
  - [x] 3.2 Complete build and audit (7 STL, 54 PNG, 1 3MF).
  - [x] 3.3 Review the artifacts: installed, exploded and y = 0 section views.
  - [x] 3.4 Update the design README.
- [x] 4. p40 `rev_0005` in SolidCraft.
  - [x] 4.1 Command script, `parts.json` (5 parts, 33 checks, 2 interference checks), `assembly.json`,
    `configs/rev_0005.json`.
  - [x] 4.2 Complete build and audit (5 STL, 40 PNG, 1 3MF), compared against `rev_0004`.
  - [x] 4.3 Update the design README.
- [x] 5. Rules and documentation.
  - [x] 5.1 Rewrite AGENTS.md sections 6–12 for SolidCraft.
  - [x] 5.2 Rewrite README.md.
  - [x] 5.3 Rename and rewrite the OpenSCAD-specific playbooks; update the playbooks that mention `.scad`, `-D` or the old
    scripts.
  - [x] 5.4 Update `templates/assembly_contract.json` and `templates/assembly_review_record.md`.
- [x] 6. Verification: unit tests, both `--audit-only` runs, plan index check, and no remaining OpenSCAD references
  outside history (journals, past plans, legacy notes).
- [x] 7. Journal checkpoint, then commit and push with user approval ("Commit and push").
