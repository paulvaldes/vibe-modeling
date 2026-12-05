---
plan_id: 2026-12-05-17-08-35_prune-upstream-designs-and-organize-output
title: Prune Upstream Designs and Organize Build Output into Subfolders
summary: Remove the original repository's designs, keeping only delta_table_saw_dust_shroud and p40_blower_shroud, and change the build pipeline and rules so each output directory is organized into stl/, renders/<part>/, and assembly/ subfolders.
status: current
created_at: 2026-12-05-17-08-35
---

# Prune Upstream Designs and Organize Build Output into Subfolders

Key: `[ ]` pending task, `[x]` completed task, `[?]` needs validation, `[-]` closed task

## Context (user directive 2026-12-05)

- "You can remove all the other models outside of the dust shroud and the p40 shroud, the rest are from the og repo,
  they are not mine. and fix the pipeline rules to allow the output to be organized."
- Git authorship confirms that every other design was committed by the original repository author.
- `p40_blower_shroud` is intentionally kept out of Git through `.git/info/exclude` (design and output). That exclusion
  stays, and its files are never committed by this plan.
- Everything removed stays recoverable from Git history (last commit containing it: 401c31d).

## Target output layout

```
output/<design>/                  (same under revisions/<design>/rev_000N/)
  build_manifest.json
  assembly_review_manifest.json   (multipart designs with assembly review)
  stl/<part>_rev_000N.stl
  renders/<part>/<part>_rev_000N[_<view>].png
  assembly/<assembly review PNG/STL files>
```

Manifests record each artifact by its path relative to the design output directory. The audit still rejects
missing, unexpected, duplicate, stale, or hash-mismatched artifacts, along with any file or directory the manifests do not account for.
Staging stays inside `output/<design>/` and is removed on success or failure.

## Checklist

- [x] 1. Remove upstream designs (keep `delta_table_saw_dust_shroud`, `p40_blower_shroud`).
  - [x] 1.1 Delete the other 30 `designs/<design>/` directories and their `output/<design>/` directories, plus `revisions/cyberdeck/`.
  - [x] 1.2 Delete design-specific docs and tools: `docs/solarpunk_series.md`, `docs/raspberry-pi-mounting.md`, `docs/camera.svg`,
        `references/RP-008347-DS-1-raspberry-pi-5-mechanical-drawing.pdf`, `scripts/verify_raspberrypi5_case.py`.
  - [x] 1.3 Delete the upstream designs' active plans (10 in `plans/current`, 1 in `plans/future`). Keep the framework plan
        `2026-08-04-19-34-43_migrate-agents-to-agentic-pipelines.md`. Keep `plans/past/` and `journal/` untouched as history.
  - [x] 1.4 Keep the generic engineering material (playbooks, `references/engineering/**`, including the ten-inch-rack package and its validator), and strip design-specific examples from it where they name removed designs.
- [x] 2. Organized output layout in the build pipeline.
  - [x] 2.1 `scad_build.py`: write STL to `stl/` and PNGs to `renders/<part>/` under the out dir, and print every path.
  - [x] 2.2 `scad_build_all.py`: stage and install the nested layout. Record relative paths, validate them (no `..`, no
        absolute paths, only `stl/`, `renders/<part>/`, `assembly/` roots), allow only directories implied by recorded artifacts, and
        prune empty directories. Keep reading older flat manifests so they can be audited and replaced.
  - [x] 2.3 `scad_render_assembly_review.py`: install review artifacts under `assembly/` and record relative paths.
  - [x] 2.4 `scad_new_revision.py`, `rebuild_stale_designs.py`: follow the same layout and paths.
  - [x] 2.5 Tests: update `tests/test_scad_unified_output.py`, `test_scad_build_views.py`, and `test_cad_assembly_contract.py` for the nested
        layout, add cases (rejects unrecorded directory, rejects path escape, legacy flat manifest still audits), and run them all.
- [x] 3. Rebuild with the new layout.
  - [x] 3.1 `delta_table_saw_dust_shroud`: complete manifest build, `--audit-only`, review installed artifacts, assembly review and its audit.
  - [x] 3.2 `p40_blower_shroud`: single-part `scad_build.py` with its current config into the new layout, after moving the existing
        flat files aside to a scratchpad backup (untracked user work; the backup is kept until the user confirms).
- [x] 4. Rules and documentation.
  - [x] 4.1 `AGENTS.md`: replace the flat-output rules (sections 8 and 11) with the organized layout, and remove the
        solarpunk series canonical rule and the 6u_cyberdeck design navigation.
  - [x] 4.2 `README.md`: project structure, design list (two designs), commands, output layout. `GEMINI.md` if it mirrors these rules.
  - [x] 4.3 Playbooks and templates that state "flat output" or name removed designs.
  - [x] 4.4 Regenerate and check plan indexes; record the dust-shroud plan's README note on the new artifact paths.
  - [x] 4.5 Today's journal checkpoint.
- [x] 5. Git: review the full diff and commit. Push is pre-approved by the user's standing "commit and push" for this
      checkpoint only if the user approves this plan with push included; otherwise ask.

## Execution notes (2026-12-05)

- Approval: the user asked "why does my output folder still have ALL of the models? I thought I told you to remove them?"
  This was taken as approval of this plan with its defaults (past plans and journals kept; generic engineering references kept;
  p40 output reorganized). The push decision is asked at commit time.
- 1: `git rm` removed 72 paths (30 designs, 25 output directories, `revisions/cyberdeck`, 3 docs, the RPi 5 drawing, the RPi
  case verifier, and 11 upstream active plans), 5,470 files in total. All were tracked with no untracked or ignored content, so all are recoverable from 401c31d.
- 1.4: removed the Cicero example sections from the flat-bed slicing playbook and the cyberdeck-2 naming in the M3 seam-station reference.
- 2: `scad_build.py` adds `STL_DIR`/`RENDERS_DIR`/`ASSEMBLY_DIR`, `stl_relpath()` and `render_relpath()`. `scad_build_all.py` adds
  `validate_artifact_relpath()`, `allowed_directories()` and `prune_empty_directories()`. The exact-set audit now allows only the
  ancestor directories of recorded paths. `scad_render_assembly_review.py` installs under `assembly/` with nested-safe move,
  restore and prune, and resolves STL records in both organized and legacy paths. `scad_new_revision.py` and `rebuild_stale_designs.py`
  delegate to these and needed no change.
- 2.5: 20 tests pass (python3 3.7), including 5 new layout tests. The render-failure test now expects `assembly/` and compares resolved paths.
- 3.2 (executed differently): instead of re-rendering six p40 builds, the existing 108 files were moved into
  `stl/` and `renders/<part>/` (identical bytes). A full copy was kept at the scratchpad `p40_output_backup`. p40 stays excluded from Git.

- 3.1: dust shroud rebuilt into the organized layout. 7 STL / 119 PNG, build audit PASS, assembly review rendered under `assembly/`,
  review audit PASS, unified output 7 STL / 123 PNG / 2 manifests / 132 files. Top level holds only `stl/`, `renders/`, `assembly/` and 2 manifests.

## Open decisions to confirm at approval

- Keep `plans/past/` and `journal/` as history (default), or delete upstream entries there too.
- Keep the generic engineering references and playbooks (default), or prune the ten-inch-rack and servo packages too.
- Rebuild `p40_blower_shroud` into the new layout now (default) or leave its current output untouched.
