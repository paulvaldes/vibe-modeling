# Playbook: Create and Use CAD Sections, Probes, and Crops

*Status: Stable*

## Objective

Make reproducible section views, measurements and partial exports that expose hidden joins, clearances, shell
connectivity and high-risk print regions, without creating ungoverned artifacts.

## Tools

- **Governed section views.** These are `assembly.json` views with `"section"`, rendered by every complete build
  into `assembly/`.
  - The value is a world plane, such as `"x=30"`, `"y=0"`, `"z=80"`, or `XY` / `XZ` / `YZ` with an optional
    `,flip`.
  - The cut keeps the lower side by default, so look at the cut face from the kept side's outward direction: `x=30`
    with `"view": "right"`, `y=0` with `"view": "back"`.
  - `styles` makes reference bodies see-through, for example `"connector_keepout": "opacity=0.45,color=#d04040"`.
- **Diagnostic snapshots.** Use these for questions outside the review set:

  ```bash
  solidcraft-cli snapshot <script.json> --in design.sc --out <path>.png --view right --section x=30
  ```

  Make `design.sc` with `solidcraft-cli run designs/<d>/src/<d>.json --params-file p.json --save design.sc`.
  Diagnostic files live in the session scratchpad, or are deleted before the next build. They never go under
  `output/` outside a build.
- **Measurements.** `solidcraft-cli eval` prints per-body volume, bounding box and shells. The `inspect.*` commands
  (`inspect.section`, `inspect.thickness`, `inspect.clearance`, `inspect.interference`, `inspect.overhang.report`,
  `inspect.measure` with `items`) can be appended to a scratch copy of the script and read with `--results`.
- **Coupons and crops.** A crop that is printed is a part: a coupon body made in the source by intersecting a copy
  of the production body, declared in `parts.json` with role `coupon`.

## Procedure

1. State the question, the exact source and config, the coordinate frame, and the target feature.
2. Derive every probe from the production body and parameters. Never duplicate geometry or guess dimensions.
3. For a seam, section it at the start, midpoint and end, at corners, and at nearby subtractions.
4. For fit, keep both mating bodies in assembled coordinates. Check clearance with `inspect.clearance` or a
   zero-volume `parts.json` interference check.
5. Shells are checked per part on every build (SolidCraft kernel and STL). Add a probe only for something narrower.
6. Label the view direction, section plane, crop bounds and measured result in the plan or design README.
7. Treat a probe's result as evidence only for the region and configuration tested.

## Verification

- Governed views come from the complete build; diagnostic files left nothing in `output/` or `revisions/`.
- The production source and config are the source of truth for every probe.
- The required section locations are covered and documented.

## Plan Binding

A geometry-change plan lists the required sections and probes, with their acceptance criteria, before the final
complete build.

## Lifecycle Compliance

Prompt -> Select/Create Plan -> Request approval -> Execute approved plan items -> Plan update -> Docs/journal update -> Verification.
