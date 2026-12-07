# Playbook: Build, Install, and Audit SolidCraft Designs

*Status: Stable*

## Objective

Produce the authoritative, complete artifact set for a design. It replays the SolidCraft command script headless,
checks every part, renders every view, installs the set atomically, and proves it with an audit.

## What `scripts/sc_build.py` does

1. Validates `parts.json` and `assembly.json` (`--validate-only` stops here):
   - schemas;
   - snake_case unique part names and ids;
   - roles `printable`, `coupon` or `reference`;
   - every part in an assembly;
   - known parts in views and interference checks.
2. Writes the config's `parameters` to a params file inside managed staging (`output/<design>/.stage-*`).
3. Runs one `solidcraft-cli run` of the script plus appended steps:
   - `parameters.list`;
   - `inspect.measure` of every part body;
   - `inspect.thickness`;
   - each `parts.json` interference check;
   - one `file.export` per part (STL, `lay_on_print_faces`, fine quality);
   - the product 3MF, which leaves out the `exclude_from_product` parts.
4. Checks every part. Any failure stops the build:
   - one closed shell in SolidCraft and in the STL;
   - printable and coupon parts fit the printer's `build_volume_mm`;
   - STL overhang area flatter than `overhang_limit_deg` (default 45, 0.5° tolerance) is at most
     `overhang_allow_mm2`;
   - sampled thinnest wall is at least `thickness_min`;
   - optional `expect_volume_mm3`;
   - zero interference volume;
   - every `parts.json` parameter check is true.
5. Renders 7 views per part (iso, front, back, left, right, top, bottom), each part alone. It also renders every
   `assembly.json` view: the shown parts, optional `explode` moves, `styles`, and an optional `section`.
6. Writes `build_manifest.json` (schema `solidcraft-build/1`) with:
   - inputs and hashes: config, `parts.json`, `assembly.json`, source tree, build script;
   - SolidCraft version and Git state;
   - resolved parameters and feature warnings;
   - per-part measurements and checks;
   - the parameter and interference check results;
   - counts, and every artifact's path, sha256 and size.
7. Audits the staged set, then swaps it into `output/<design>/` as one operation. The old set is restored if the
   swap fails, and staging is always removed.

## Procedure

1. Confirm the config names exactly one `rev_000N`, and that the source is the state you intend to build.
2. Build: `python scripts/sc_build.py --design <design> --config designs/<design>/configs/rev_000N.json`.
   Omitting `--config` uses the installed manifest's config, otherwise the newest `configs/rev_*.json`.
3. Audit: `python scripts/sc_build.py --design <design> --audit-only`. The audit fails on any of these:
   - a missing, unexpected, duplicate or hash-mismatched artifact;
   - an extra directory;
   - an old manifest schema;
   - a changed config, `parts.json`, `assembly.json` or source tree.
4. Read `build_manifest.json`: counts, check results, thinnest walls, overhang areas and any `feature_warnings`.
   Explain each warning in the design README; for example, a pin hole sealed until the seam split opens it.
5. Review the exact installed STL and PNG files. A blank, clipped, stale or misleading view fails the review. Fix
   the view in `assembly.json` and rebuild; a render made elsewhere never cures it.
6. To rebuild everything stale at once, run `python scripts/rebuild_stale_designs.py --all`, or the VS Code task
   "Rebuild stale CAD designs".

`--skip-renders` is a diagnostic build (`build_scope: complete_without_renders`). It never satisfies a gate.

## Failure Response

Nothing is installed when the build fails. Read the error, which names the failing script step, check or
artifact. Fix the source, parts.json or config, and rebuild the whole set. Use
`playbooks/troubleshooting_solidcraft_cli_build_and_export_failures.md` for tool failures.

## Verification

- `--audit-only` passes. The final report states the scope, destination, expected and actual STL/PNG/other counts,
  the audit result, and the provenance hashes.
- The manifest's check sections show no failures, and every allowance (`overhang_allow_mm2`, a `thickness_min`
  below `minimum_wall_thickness`) carries its note.

## Plan Binding

The active plan names the config, expected counts, structural gates, and whether the output is a mutable candidate
or a revision to publish.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
