#!/usr/bin/env python3
"""Rebuild every SolidCraft design whose installed output is missing, failing or stale.

A design (a folder under designs/ with parts.json) is stale when
`sc_build.py --audit-only` reports a problem: a changed source tree, config,
parts.json or assembly.json, a missing or altered artifact, or no manifest at
all. Stale designs are rebuilt with the config recorded in the installed
manifest (the newest configs/rev_*.json when there is none) and audited again.

    python scripts/rebuild_stale_designs.py --all
    python scripts/rebuild_stale_designs.py --design p40_blower_shroud
    python scripts/rebuild_stale_designs.py --all --dry-run
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sc_build  # noqa: E402


def designs(repo):
    return sorted(p.parent.name for p in (repo / "designs").glob("*/parts.json"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--all", action="store_true")
    g.add_argument("--design", action="append")
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--solidcraft")
    ap.add_argument("--dry-run", action="store_true", help="report stale designs, build nothing")
    a = ap.parse_args(argv)
    repo = Path(a.repo_root).resolve()
    names = designs(repo) if a.all else a.design
    print("[rebuild] repo={} designs={}".format(repo, names), flush=True)
    failed = []
    for d in names:
        problems = sc_build.audit_dir(repo / "output" / d, repo)
        if not problems:
            print("[rebuild] {}: current".format(d), flush=True)
            continue
        print("[rebuild] {}: stale ({})".format(d, "; ".join(problems[:3])), flush=True)
        if a.dry_run:
            continue
        cfg = sc_build.default_config(repo, d)
        print("[rebuild] {}: config {}".format(d, cfg.relative_to(repo)), flush=True)
        rc = sc_build.main(["--design", d, "--config", str(cfg), "--repo-root", str(repo)]
                           + (["--solidcraft", a.solidcraft] if a.solidcraft else []))
        if rc == 0:
            rc = sc_build.main(["--design", d, "--audit-only", "--repo-root", str(repo)])
        if rc != 0:
            failed.append(d)
    if failed:
        print("[rebuild] FAILED: {}".format(failed), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
