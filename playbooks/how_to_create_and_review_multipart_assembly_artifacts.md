# Playbook: Create and Review Multipart Assembly Artifacts

*Status: Stable*

## Objective

Make the assembled product, rather than isolated printable parts, a mandatory and
provenance-bound CAD verification artifact throughout iteration.

## Applicability

This playbook is mandatory for every new or geometry-modified design with more
than one printable part or logical subassembly. Untouched legacy designs follow
the adoption policy in the canonical-product-decomposition playbook.

## Assembly Contract

Create `designs/<design>/assembly.json` (schema `solidcraft-assembly/1`, starting
from `templates/assembly_contract.json`). It declares:

- `product`, the primary product assembly name;
- `assemblies`, each with `parts` (printable leaves and reference bodies) and
  `subassemblies`. Every `parts.json` part must appear in an assembly;
- `exclude_from_product`, the parts left out of the product 3MF (coupons and
  reference bodies);
- `interfaces`: name, `parts`, `split_policy` (`continuous_across_seam`,
  `left_owned`, `right_owned`, `separate_bridge`, `intentionally_terminated`) and a
  `note` saying what the interface is;
- `views`: name, `view` (iso, front, back, left, right, top, bottom), `show` (the parts
  drawn), and optionally:
  - `explode`, with per-part translation vectors in mm;
  - `styles`, with a per-part `opacity=..,color=#rrggbb`;
  - `section`, a world plane such as `x=30` (see the sections playbook).

Parts are modeled in assembled coordinates in the one command script, so the
installed pose needs no separate transform. Print orientation comes from each
body's print face. Coupons are parked beside the product.

`parts.json` remains authoritative for printable exports. `assembly.json` is
authoritative for product identity, hierarchy, interfaces, and assembled review.

## Mandatory Artifact-First Order

`scripts/sc_build.py` renders the assembly review views in the same run that
exports the STLs, and records them in the same `build_manifest.json`. The review
is therefore always bound to the exact STL hashes. At every blockout,
detailed-geometry, and release milestone:

1. Run the complete build with `sc_build.py`, which installs atomically.
2. Pass `sc_build.py --audit-only`.
3. Review the installed part STLs and PNGs, then the `assembly/` views and the
   product 3MF.
4. Then request milestone approval.

An MCP session screenshot, a `--skip-renders` build, or any preview made outside
the complete build is diagnostic only. It cannot pass a blockout, assembly,
approval, or completion gate.

## Required Review Sets

The compact iteration set contains:

- printable-only front, rear, left, right, and isometric views;
- skeleton/chassis-only and removable-module-only views when applicable;
- isolation views for every affected logical subassembly;
- affected seam, receiver, and interface crops or sections.

The full milestone set additionally contains:

- top, bottom, exploded, and all remaining isolation views;
- both sides of every mounting interface;
- sections through seam starts, midpoints, ends, fasteners, openings, and
  structural-support endpoints;
- a separate translucent-proxy set when proxies clarify component fit.

Opaque proxies must never conceal printable geometry in the printable-only set.

## Iteration Procedure

1. Validate `parts.json` and `assembly.json` coverage and hierarchy.
2. Complete and audit the normal manifest build, then review its installed
   artifact set.
3. Render the artifact-bound compact assembly set before detailed work and after
   every affected change.
4. Review with proxies disabled first; review translucent proxies separately.
5. Record findings for component count, transforms, gaps, collisions, truncated
   features, unexplained holes, one-sided features, unsupported or dangling
   members, seam discontinuities, interface reach, symmetry, and assembly order.
6. Measure machine-verifiable claims from the installed STL artifacts independently of
   source declarations.
7. Render and review the full set at blockout, detailed-geometry, and mutable or
   immutable release milestones.
8. Confirm `build_manifest.json` records the review views beside the part
   artifacts, with config, parts-manifest, assembly-contract, source-tree, Git
   and artifact hashes.
9. Run `--audit-only`, which rejects missing, unexpected, duplicate, stale or
   hash-mismatched evidence.

## Invalidation

Assembly approval becomes stale after any change to geometry, transforms,
interfaces, split ownership, source, config, `parts.json`, or `assembly.json`.
Regenerate and re-review the affected compact set before continuing. Milestone
approval requires the complete set.

## Independent Evidence

Do not accept Boolean fields such as `spans_seam: true` as evidence. When
machine-verifiable, derive actual bounds, mounting locations, contact or
engagement, clearances, collision state, and shell connectivity from exported
geometry and assembled transforms. Require `parts.json` checks and exported evidence to agree. Use zero-volume
`interference` checks against reference bodies for keep-outs and collisions.

## Review Result

Record one of `PASS`, `FAIL`, or `BLOCKED_UNKNOWN` for:

- canonical product decomposition;
- printable-leaf coverage;
- transforms and assembly sequence;
- every declared interface;
- gaps and collisions;
- cross-seam continuity;
- structural supports;
- unexplained openings or geometry;
- source and artifact provenance.

Any `FAIL` blocks acceptance. Any required `BLOCKED_UNKNOWN` blocks fabrication
readiness and immutable publication.

## Verification

- The build manifest matches the exact reviewed inputs and files.
- Printable-only views expose all product geometry without proxy obstruction.
- Every logical subassembly is visible and coherent in isolation.
- No finding is dismissed because a render, STL, or build audit passed.
- The agent records findings before declaring the milestone complete.

## Plan Binding

The active plan must name the compact and full view sets, review invalidation
events, interface sections, independent geometry checks, approval gates, and
artifact destination: the `assembly/` subfolder of the same `output/<design>/`
directory as the printable artifacts.

## Lifecycle Compliance

Prompt -> Plan -> Blockout -> Complete build/audit -> Review real artifacts ->
Artifact-bound assembly review -> Request approval -> Iterate with compact
reviews -> Full milestone review -> Verify -> Document -> Commit.
