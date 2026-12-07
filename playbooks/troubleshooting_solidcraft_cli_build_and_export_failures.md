# Playbook: Troubleshoot SolidCraft CLI, Build, and Export Failures

*Status: Stable*

## Objective

Diagnose `solidcraft-cli` discovery, script replay, feature, check, snapshot and export failures from reproducible
evidence before changing geometry or scripts.

## Procedure

1. Capture the evidence:
   - the exact `sc_build.py` command;
   - the resolved CLI path and `solidcraft-cli --version`;
   - the config and source script;
   - the full `[sc_build]` log, which prints every `exec:` line;
   - the error text.
2. Reproduce with the smallest command:
   - `solidcraft-cli eval <script> --params-file <p.json>` for geometry;
   - `run ... --results --json-out r.json` for per-step results and warnings;
   - one `snapshot` for rendering.
3. Classify and respond:

| Symptom | Likely cause | Response |
|---|---|---|
| `solidcraft-cli not found` | Not installed, or not on `PATH` | Install SolidCraft; pass `--solidcraft` or set `SOLIDCRAFT_CLI`. |
| `step N (<command>): invalid parameters` | Wrong field for this CLI version | `solidcraft-cli commands --id <command>` gives the schema. Fix the script. |
| `unknown sketch entity` | Ids counted wrong | Read `created` ids from `--results`; a circle's centre is `c1.center`. |
| A cut succeeds but the volume is unchanged | The tool missed the body | Check the tool placement with `eval` bounds. Extend the tool through the face. |
| Warning: the cut leaves a closed cavity | The hole opens on no face | Expected only when a later split opens it (dust-shroud pin holes); otherwise extend the tool. |
| `boolean ... planar faces only` | A primitive cut touching curved faces | Use a sketch profile and an extruded cut (reference guide, "Primitive booleans"). |
| A loft twists, or the volume differs from the prismatoid | Vertex counts differ | Pad the shorter section with collinear edge points so the counts match; the loft pairs them in order. |
| Thickness check reads 0.0x mm | Sliver from a near-coincident edge or tiny chamfer | Remove the sliver at its source; never lower `thickness_min` to pass it. |
| Small overhang areas at exactly 45° | Tessellation rounding | Already tolerated (0.5°). Larger areas are real: find them with the STL scan, by height and angle. |
| `the source made no body named X` | A rename is missing or wrong | Body names must equal the `parts.json` names; check `body.rename` and `body_name`. |
| Snapshot shows the wrong side of a section | The kept side is the lower one | Change `view`, or add `,flip` (sections playbook). |
| Audit: `stale: source tree changed` | Source edited after the build | Rebuild. Never edit a manifest. |

4. Make one change at a time and rebuild the complete set. Record the root cause in the plan or journal.

## Verification

- The failure reproduces before the fix and is gone after it, with the same command.
- The complete build and `--audit-only` pass, and the manifest shows no unexplained `feature_warnings`.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
