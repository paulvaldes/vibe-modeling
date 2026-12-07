# Playbook: Create, Verify, and Publish Immutable CAD Revisions

*Status: Stable*

## Objective

Develop a revision as a mutable candidate in `output/<design>/`, verify it, and publish it exactly once to
`revisions/<design>/rev_000N/`, never modifying an existing numbered revision.

## Procedure

1. Inventory `designs/<design>/configs/` and `revisions/<design>/`, and pick the next unused `rev_000N` across both.
2. Write `designs/<design>/configs/rev_000N.json` with `"revision": "rev_000N"`. Do not create the revision folder.
3. Change the source and config, and build `output/<design>/` with `scripts/sc_build.py` while the revision is
   mutable. Rebuild as often as needed.
4. Apply the structural, fit, print-orientation and build playbooks, plus physical coupons where risk calls for
   them. Record the results in the active plan and the design README.
5. When every gate passes, run `python scripts/sc_build.py --design <design> --audit-only`, then:

   ```bash
   python scripts/sc_publish_revision.py --design <design>
   ```

   It refuses an output that does not audit, a partial (`--skip-renders`) build, or a revision that already exists.
   It copies the manifest and every recorded artifact into staging beside the destination, audits the copy, and
   renames it into place.
6. Commit the config, source, design README, plan, journal, and the artifacts in `output/<design>/` and
   `revisions/<design>/rev_000N/`. The remote is the deliverable, except for designs excluded from Git.

Never edit, rebuild into, or overwrite an existing numbered revision. If a published revision is wrong, keep it as
evidence and create the next one.

## Verification

- The revision folder did not exist before publication.
- `sc_publish_revision.py` reported success, so its audit of the copy passed.
- Its `build_manifest.json` is byte-identical to the current output's at publication.
- Structural and minimum-edge results are recorded for the exact config.

## Plan Binding

The active plan names the baseline, the revision number, the publication gate, the expected artifacts, and the
rollback response before source changes begin.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
