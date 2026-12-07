# vibe-modeling

A reusable, agentic pipeline for iterating on 3D-printable CAD models in SolidCraft, with parameterized configs, automatic checks, numbered revisions, and generated artifacts. (The pipeline was OpenSCAD-based until 2026-12-07; that version remains in Git history.)

This repo is an extraction of the modeling workflow originally developed across many of my projects, especially [DIY-Weather-Satellite-Uplink](https://github.com/cjtrowbridge/DIY-Weather-Satellite-Uplink), and generalized so it can be used for any modeling domain.

## Agent framework integration

The reusable [`cjtrowbridge/agentic-pipelines`](https://github.com/cjtrowbridge/agentic-pipelines)
framework is pinned as a Git submodule at `agentic-pipelines/`. The root `AGENTS.md` is a
hybrid host policy: it adopts selected upstream plan-governance conventions while
preserving this repository's CAD-specific structural and artifact rules. Host
policy and host-managed workflow files take precedence over upstream defaults.

This repository intentionally does not use the upstream kanban subsystem.

After cloning this repository, initialize the reference framework with:

```bash
git submodule update --init --recursive agentic-pipelines
```

Submodule updates require a three-way synthesis of the old upstream version, new
upstream version, and current host-managed files. Do not replace root policy or
host playbooks wholesale. See
`playbooks/how_to_update_submodule_and_synthesize_host_overrides.md`.

## How To Use This Pipeline

1. Fork or clone this repository.
2. Open it in your preferred agentic framework (Aider, OpenClaw, QwenCode, etc.).
3. Tell the agent what you want to build.
   - Include dimensions, constraints, interfaces, materials, printer/process assumptions, and which artifacts you want (STL, multi-view PNG previews, etc.).
   - Depending on the model you use, you may also be able to include photos with caliper measurements, reference designs, or hand sketches.
4. Ask the agent to create or modify a design under `designs/`, update a config in `configs/rev_000N.json`, and use `scripts/sc_build.py` to iterate.
5. Review artifacts in `output/`, request changes, and repeat until the model is right.

If the agent follows the included playbooks, it should also document what it changed and preserve checkpoints in `revisions/`.

## What this gives you

- A standard SolidCraft project layout (`designs/<design>/...`): a JSON command script as the CAD source
- JSON-driven parameter sets (`configs/rev_000N.json`) applied to named SolidCraft parameters
- One headless build that models, checks (shells, overhangs, wall thickness, interference, parameter rules), renders and audits every part
- Numbered revision snapshots (`revisions/<design>/rev_000N/`)
- Agent playbooks for iterating, debugging, adding designs, and committing changes

---
## The rest of this is stuff that your agent should be able to read and understand, so it can use the pipeline effectively. You don't necessarily need to read or understand it yourself to use the pipeline, but it may help you guide the agent or debug issues.

## Repository layout

- `agentic-pipelines/`
  - Pinned upstream Agentic Pipelines baseline and fallback source. This host
    intentionally uses `./agentic-pipelines`, not upstream's `./pipelines` path.
- `plans/future/`, `plans/current/`, `plans/past/`
  - Host-owned task plans and generated lifecycle indexes
- `journal/`
  - Daily repository checkpoint records
- `downtime/reports/`
  - Optional report-only maintenance findings awaiting or completing review
- `templates/`
  - Host plan, journal, synthesis, and report templates
- `references/`
  - Host operational guidance plus domain packages under `references/engineering/`
- `scripts/`
  - `sc_build.py`: build, check, render, install and audit a design with `solidcraft-cli` (`--audit-only`, `--validate-only`)
  - `rebuild_stale_designs.py`: rebuild and audit every design whose installed output is missing or stale
  - `sc_publish_revision.py`: copy an audited output to an immutable `revisions/<design>/rev_000N/`
  - `regenerate_plan_indexes.py`: validate plans and deterministically refresh lifecycle indexes
  - `validate_ten_inch_rack_reference.py`: verify the preserved rack bundle, requirement inventory, and companion synchronization
- `tests/`
  - `test_sc_build.py`: pipeline regression tests (`python3 -m unittest discover -s tests`)
- `designs/<design>/`
  - `src/<design>.json`: SolidCraft command script, the only geometry source
  - `parts.json`: authoritative part list (body names), roles, printer, per-part checks, interference and parameter checks
  - `assembly.json`: product/subassembly hierarchy, interfaces, and assembly review views
  - `configs/rev_000N.json`: committed parameter sets (`{"revision", "parameters"}`)
  - Designs in this repository: [`delta_table_saw_dust_shroud`](designs/delta_table_saw_dust_shroud/README.md) and `p40_blower_shroud` (kept out of Git on purpose). The original repository's designs were removed on 2026-12-05 and remain in Git history before that change.
- `output/`
  - the single mutable destination for every design's printable parts, coupons,
    reference parts, renders, assembly review and manifest, plus managed
    in-progress staging (`output/<design>/`; generated artifacts are committed and
    pushed). Each design's output is organized:

    ```
    output/<design>/
      build_manifest.json             inputs, checks, every artifact's hash
      stl/                            every part, laid on its print face
      renders/<part>/                 7 views per part (iso, front, back, left, right, top, bottom)
      assembly/                       assembly review views and the product 3MF
    ```
- `revisions/`
  - revision snapshots and artifact checkpoints (generated; committed and pushed)
- `docs/`
  - supplemental documentation
- `playbooks/`
  - repeatable workflows for agents and humans

## Large objects and gravity-seated joints

Use the [flat-bed slicing playbook](playbooks/how_to_slice_large_objects_for_flat_bed_printing.md)
to choose real cut faces on the bed before optimizing fit, preserve useful section
depth and reserve major attachment owners. The
[gravity-seated dovetail protocol](references/engineering/joints/gravity_seated_dovetails.md)
defines downward insertion to closed lower stops, retention and verified entry
paths. Major subassemblies should connect through one continuous interface on one
printed owner per side wherever feasible.

## Plan-governed agent workflow

Substantial changes use an approved plan under `plans/current/`. Plans begin in
`plans/future/`, move to `plans/current/` immediately before execution, and move
to `plans/past/` when no follow-up remains. Refresh or validate the indexes from
the repository root with:

```bash
python scripts/regenerate_plan_indexes.py --repo-root .
python scripts/regenerate_plan_indexes.py --check --repo-root .
```

Repository-changing checkpoints are recorded in `journal/YYYY-MM-DD.md` before
commit. The complete policy, including approval boundaries and CAD verification
requirements, is in `AGENTS.md`.

## Engineering reference packages

Engineering material uses the unified `references/engineering/` hierarchy. The
current ten-inch-rack package is the immutable `v2.0.0` source bundle documented
in `references/engineering/ten_inch_rack/README.md`. Validate it with:

```bash
python scripts/validate_ten_inch_rack_reference.py
```

When applying it to a design, follow
`playbooks/working_with_ten_inch_racks.md`; host CAD, structural, provenance, and
artifact rules take precedence over conflicting standalone bundle guidance.

For oversized-print seams, the M3 captive-nut registration seam-station
reference defines a reusable keyed tongue-and-receiver option with recessed
hardware: `references/engineering/fasteners/m3_captive_nut_registration_seam_stations.md`.
Choose and verify split seams through
`playbooks/how_to_design_split_print_parts_and_verify_reassembly.md`.

## Prerequisites

- Python 3.7+ (standard library only)
- SolidCraft, with `solidcraft-cli` on `PATH` or at `/usr/local/bin/solidcraft-cli`
  (otherwise pass `--solidcraft /path/to/solidcraft-cli` or set `SOLIDCRAFT_CLI`)

## Quick start

### 1. Validate a design's manifests

```bash
python scripts/sc_build.py --design delta_table_saw_dust_shroud --validate-only
```

### 2. Build, check, and install the complete artifact set

```bash
python scripts/sc_build.py \
  --design delta_table_saw_dust_shroud \
  --config designs/delta_table_saw_dust_shroud/configs/rev_0002.json
```

The build replays `src/dust_shroud.json` headless with the config's parameters
and runs every check: shells, build volume, STL overhangs, sampled wall thickness,
interference, and the `parts.json` parameter checks. It renders each part's 7
views and the assembly review views, records everything in `build_manifest.json`,
and swaps the set into `output/delta_table_saw_dust_shroud/` atomically. Any
failure leaves the previous output untouched. Omit `--config` to reuse the
installed manifest's config.

### 3. Audit an installed build

```bash
python scripts/sc_build.py --design delta_table_saw_dust_shroud --audit-only
```

The audit fails on missing, extra or altered files, and when the source, config,
`parts.json` or `assembly.json` changed since the build.

### VS Code stale-build hook

The `Rebuild stale CAD designs` launch configuration (and task) runs
`python scripts/rebuild_stale_designs.py --all`. It audits every design and
rebuilds and re-audits each one that is stale. Add `--dry-run` to only report.

### 4. Publish a verified numbered revision

When the candidate in `output/<design>/` has passed every gate:

```bash
python scripts/sc_publish_revision.py --design delta_table_saw_dust_shroud
```

This copies the audited set to `revisions/<design>/<revision>/` and audits the
copy. It refuses a revision that already exists, because revisions are immutable.

### Editing a design

Edit `designs/<design>/src/<design>.json` directly, or have the agent drive
SolidCraft through its MCP tools and copy the commands back into the script.
`solidcraft-cli eval <script> --params-file <p.json>` prints volumes and bounds for
a quick check, but only `sc_build.py` output is a deliverable. The command
reference ships with the CLI: `solidcraft-cli skill solidcraft-modeling reference.md`.

## Design conventions

- The command script is the only geometry source; every size is a named
  parameter and every part is a body named exactly as in `parts.json`.
- Model the product in assembled coordinates; mark print faces with
  `body.print_face`; make halves and coupons from copies of one owner body.
- Treat `configs/rev_000N.json` as part of the committed design history.
- Define each design's `minimum_wall_thickness` and `minimum_structural_overlap`.
- Require `minimum_structural_overlap >= minimum_wall_thickness` for every intended structural join.
- Build joins with deliberate positive-volume intersection. Shared faces, shared edges, tangent contact, visual proximity, and epsilon-sized intersections are not structural connections.
- Require every internal edge, rim, rail, flange, web, bridge, and material strip around or between voids to remain at least `minimum_wall_thickness` wide at its narrowest point.
- When multiple holes, recesses, or voids cut the same structural member, check the shortest post-subtraction ligament for every pair that can approach; outer-edge checks alone are not sufficient.
- Guard structural dimensions with named parameters and `parts.json` checks, then inspect section views. The build checks shells, wall thickness, overhangs and interference, but a successful build or manifold STL alone does not prove a join.
- Treat designs as structurally unverified until these checks are recorded for the exact revision/config. Build success does not by itself make a model fabrication-ready.
- Every post-change summary must report the structural-join review and minimum-edge review as `passed`, `failed`, `unverified`, or `not applicable`.
- Multi-part designs must declare their authoritative export set in `parts.json`.
- Every design declares its product assembly and logical subassemblies in `assembly.json`.
- Multipart iteration requires a provenance-matched primary assembly artifact
  reviewed with proxies hidden. Geometry, transform, interface, config, source,
  or manifest changes invalidate the prior review.
- Every milestone starts with the complete build into `output/<design>/`; the
  assembly review views are rendered in that build and recorded in the same
  manifest, so they are bound to the exact STL hashes.
- Product assemblies, logical subassemblies, and printable leaf artifacts are
  distinct. Printer constraints may split a subassembly into more leaves but may
  not silently absorb it into another component.
- Use only `output/<design>/` for mutable generated artifacts and
  `revisions/<design>/rev_000N/` for immutable generated artifacts.
- Do not create revision-named directories under `output/`.
- Completed outputs use the organized `stl/`, `renders/<part>/`, `assembly/` layout, with the manifest at the top level, and contain no staging directory.
- A complete/current build requires a passing `build_manifest.json` audit.
- Revision directories are immutable. Create a new revision after geometry or config changes.
- Generated outputs in `output/` and `revisions/` are committed and pushed; the
  remote artifact set is the project deliverable (user directive, 2026-09-14).

See `playbooks/how_to_design_and_verify_structural_cad_joins.md` for the mandatory structural geometry contract and verification procedure.

## Suggested workflow

1. Select a committed baseline config and the next unused revision number.
2. Create the candidate config at `designs/<design>/configs/rev_000N.json`.
3. Edit source and staged parameters while building mutable current output.
4. Review targeted sections/coupons and run structural, fit, print-volume, and complete-manifest gates.
5. Publish the verified revision with `sc_publish_revision.py`.
6. Commit source, config, docs, and the generated outputs (the remote artifact set is the deliverable).

See `playbooks/how_to_iterate_solidcraft_designs.md` for the full workflow.

## CAD playbook coverage

The playbook set now separates the major CAD responsibilities that were formerly
embedded in one-off design notes:

- revision publication, complete builds, manifest editing, and OpenSCAD-to-SolidCraft migration;
- structural review, sections/probes, provenance records, and build-automation changes;
- reference measurement, tolerance stacks, coupons, and physical-print feedback;
- split printing, fasteners, moving assemblies, orientation, supports, and build volume;
- SolidCraft CLI troubleshooting, artifact recovery, reference geometry, and design-plan migration.

`AGENTS.md` contains the authoritative per-file playbook index.

## Designs

- [`designs/delta_table_saw_dust_shroud/`](designs/delta_table_saw_dust_shroud/README.md)
  - Two-half glued dust shroud for a Delta table saw's 15.25 x 4.5 in side opening: a screw-on saw flange lofting to a 4 in port with a 12-pocket magnetic flange, a matching magnetic hose-cuff flange, and three fit-test coupons; sized for a Bambu Lab P1S; mutable `rev_0002` candidate pending coupon prints
- `designs/p40_blower_shroud/`
  - Tesla P40 blower duct (`rev_0005`). User design kept out of Git through `.git/info/exclude`; its design, output and revision files are never committed.
- Generated artifacts are committed and pushed under `output/` and `revisions/`; source and configs remain the canonical committed record
