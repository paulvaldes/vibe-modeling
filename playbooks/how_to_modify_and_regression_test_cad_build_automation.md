# Playbook: Modify and Regression-Test CAD Build Automation

*Status: Stable*

## Objective

Change CAD build/revision scripts without weakening path safety, artifact
completeness, immutability, provenance, or cross-platform behavior.

## Procedure

1. Record current CLI help, supported destinations, expected views, manifest
   schema, and representative dry-run/audit results.
2. Map the change across `sc_build.py`, `rebuild_stale_designs.py`,
   `sc_publish_revision.py`, `tests/test_sc_build.py`, README examples, and calling playbooks.
3. Preserve explicit executable/input/output logging and non-zero failure exits.
4. Keep mutable generated staging inside `output/<design>/`; install only
   the validated, organized artifact set (`stl/`, `renders/<part>/`, `assembly/`,
   manifests at the top level) into `output/<design>/`. Immutable outputs
   use `revisions/<design>/rev_000N/`. Ignore only the command's active managed
   stage during promotion; remove it on success or failure. Ordinary audits
   require exactly the recorded files and their parent directories, with no leftover
   stage, unrecorded directory, or source files. Recorded paths are relative POSIX
   paths under the fixed roots; manifests of an older schema fail the audit
   and require a rebuild.
5. Preserve staging-before-promotion, rollback, exact-set rejection, immutable
   revision refusal, provenance hashing, and cleanup of all staging directories.
6. Test paths containing spaces, and both an explicit `--solidcraft` path and PATH lookup.
7. Run `python3 -m unittest discover -s tests`: path rules, STL analysis, checks,
   design validation, passing audits, deliberately failing
   missing/unexpected/hash-mismatch/stale cases, and the real-CLI integration build.
8. Verify `--help` text and the README command examples remain synchronized.
9. Update documentation and any artifact-schema compatibility notes.

## Verification

- Python scripts parse and each `--help` command succeeds.
- Representative safe paths pass and boundary violations fail closed.
- Complete builds cannot install partial or stale sets.
- Existing manifests remain readable or have an explicit migration path.

## Plan Binding

The plan must enumerate affected CLI contracts, fixtures/designs, failure cases,
and rollback behavior before implementation.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
