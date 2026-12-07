# Playbook: How to Iterate SolidCraft Designs

*Status: Stable*

## Objective

Change a SolidCraft design, rebuild it through the governed pipeline, review the
installed artifacts, and repeat until the candidate passes every gate.

## Prerequisites

- SolidCraft installed, with `solidcraft-cli` on `PATH`, at `/usr/local/bin/solidcraft-cli`, or given with
  `--solidcraft` / `SOLIDCRAFT_CLI`.
- `solidcraft-cli skill solidcraft-modeling reference.md` read once per session. It covers command shapes, sketch
  planes, ids, loft pairing, booleans, and known traps.
- `playbooks/how_to_design_and_verify_structural_cad_joins.md` for any structural geometry.
- `playbooks/how_to_build_install_and_audit_solidcraft_designs.md` for the build contract.
- For multipart work: the canonical-product-decomposition and multipart-assembly playbooks.
- Commands run from the repository root.

## Source model

| File | Role |
|---|---|
| `designs/<design>/src/<design>.json` | SolidCraft command script. It is the only geometry source. |
| `designs/<design>/configs/rev_000N.json` | `{"revision", "parameters": {NAME: EXPR}}`, applied with `--params-file` |
| `designs/<design>/parts.json` | Parts (body name = part name), roles, print checks, interference and parameter checks |
| `designs/<design>/assembly.json` | Product hierarchy, interfaces, review views |

Script rules:

- Add every size as a named parameter (`parameters.add`) and use expressions in feature fields. A literal number
  never follows a config.
- Name every feature, and give each part's body its `parts.json` name, with `body_name` or a final `body.rename`.
- Keep one owner body per printed product. Split it (`solid.split_body`) or intersect copies of it for halves and
  coupons. Never model mating halves twice.
- Mark each part's print face with `body.print_face` when it does not already lie on its bed face at z = 0.
- Picks (`point`, `edges`, `faces`) are plain numbers that snap to the nearest entity. They follow parameter
  changes, so choose them away from other edges.
- Two-section lofts pair vertices in order when both sections have the same count. Pad a rectangle with collinear
  edge points rather than tiny corner chamfers; chamfers leave slivers.

## Step-by-step

1. **Candidate config.** Pick the next unused revision number across `configs/` and `revisions/<design>/`. Write
   `configs/rev_000N.json`. Do not create `revisions/<design>/rev_000N/`.
2. **Structural contract.** Define `minimum_wall_thickness` and `minimum_structural_overlap`. Inventory each changed
   join and ligament, and add a `parts.json` check for each. Set `thickness_min` per part.
3. **Edit.** Change the command script directly, or work in an MCP SolidCraft session and copy the resulting
   commands back into the script. To check one step fast, run:

   ```bash
   solidcraft-cli eval designs/<design>/src/<design>.json --params-file <params.json>
   ```

   It prints each body's volume, bounding box and shell count. Compare them with numbers you worked out first.
4. **Build.** This is the only deliverable path:

   ```bash
   python scripts/sc_build.py --design <design> --config designs/<design>/configs/rev_000N.json
   ```

   A failing feature, a missing body, or any check failure stops the build, and the previous output stays installed.
5. **Audit and review.** Run `python scripts/sc_build.py --design <design> --audit-only`. Then review the installed
   PNGs under `renders/<part>/` and `assembly/`, and the STLs in a slicer, from `output/<design>/`.
6. **Sections.** For every changed seam, add or update an `assembly.json` view with `section` (see the sections
   playbook), rebuild, and inspect it.
7. **Repeat** until every gate passes. Apply gates in dependency order: intent and decomposition, complete build and
   audit, assembly review, interfaces, then structure, fit and printability. A later pass never overrides an
   earlier failure.
8. **Publish** only through `playbooks/how_to_create_verify_and_publish_immutable_cad_revisions.md`.

## Verification

- `sc_build.py` passes, and the manifest's `checks`, `interference`, `parts[].stl` and `parts[].thickness` sections
  agree with the design README.
- `--audit-only` passes on the installed output.
- Review findings and any `[?]` items are recorded in the active plan.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
