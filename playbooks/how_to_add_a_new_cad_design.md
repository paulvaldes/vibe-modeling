# Playbook: How to Add a New CAD Design

*Status: Stable*

## Objective

Add a new SolidCraft design under `designs/<design>/`, with its command-script source, part manifest, assembly
contract and configs, following the repository's shared conventions.

## Prerequisites

- SolidCraft installed (`solidcraft-cli` on `PATH` or at `/usr/local/bin/solidcraft-cli`).
- `solidcraft-cli skill solidcraft-modeling reference.md` read once per session.
- Commands run from the repository root.

## Step-by-Step Instructions

1. **Choose a design name.** Use a short snake_case folder name, such as `enclosure_clip` or `panel_bracket`.
2. **Decompose the product.** Follow the canonical-product-decomposition playbook. Name the product, its logical
   subassemblies, the printable leaves, the coupons, and the reference bodies.
3. **Create the layout.**

   ```
   designs/<design>/
     README.md
     parts.json           schema solidcraft-parts/1
     assembly.json        schema solidcraft-assembly/1 (start from templates/assembly_contract.json)
     configs/rev_0001.json   {"revision": "rev_0001", "parameters": {...}}
     src/<design>.json       SolidCraft command script
   ```

4. **Write `parts.json`.**
   - `source` names the script, and `printer.build_volume_mm` gives the printer (the P1S is `[256, 256, 256]`).
   - Each part has a unique `id` and `name` (equal to its body name) and a `role`: `printable`, `coupon` or
     `reference`.
   - Optional per-part fields: `thickness_min` with `thickness_note`, `overhang_limit_deg`,
     `overhang_allow_mm2` with `overhang_note`, and `expect_volume_mm3`.
   - Add `interference` checks for keep-outs and mating clearances, and `checks` for every structural dimension.
5. **Establish the structural constants.** Read `playbooks/how_to_design_and_verify_structural_cad_joins.md`. Add the
   `minimum_wall_thickness` and `minimum_structural_overlap` parameters and the check
   `minimum_structural_overlap >= minimum_wall_thickness`. Name a parameter for every structural overlap and
   ligament, and give each a check.
6. **Write the command script.**
   - Parameters first, then the blockout, then details.
   - Name every feature, and give every part's body its part name.
   - Set print faces where needed.
   - Check each stage with `solidcraft-cli eval` against volumes and bounding boxes you worked out first.
   - For low-detail blockouts, run the complete build and assembly review before adding detail.
7. **Add the first config.** `configs/rev_0001.json` lists the parameters a revision pins: measured values,
   clearances, and the structural minima.
8. **Document.** Write the design README: intent, user inputs, a parts table, geometry, assembly steps,
   governance values, the verification record and open assumptions. Add the design to `AGENTS.md` section 8 and
   to `README.md`.
9. **Verify.**
   - `python scripts/sc_build.py --design <design> --validate-only`
   - `python scripts/sc_build.py --design <design> --config designs/<design>/configs/rev_0001.json`
   - `python scripts/sc_build.py --design <design> --audit-only`
   - Then review the installed STL and PNG files, including the `assembly/` views.
10. **Finalize.** Follow the immutable-revision playbook for the first publication, and
    `playbooks/how_to_commit_and_push_changes.md` for the commit.

## Verification

- `--validate-only`, the complete build, and `--audit-only` all pass for `rev_0001`.
- Every part is one closed shell; parameter, thickness, overhang and interference checks pass, and each allowance
  has a note.
- Every intended join meets the minimum overlap, and every ligament meets the minimum wall. Sections show it.
- The repository docs are consistent with the new design.

## Lifecycle Compliance

Prompt -> Plan (based on a known playbook) -> Request approval -> Execute -> Plan/playbook update -> Docs update -> Verification

If inside a git repo:

- Review `git status` and diffs
- Suggest a commit message
- Commit after completion
