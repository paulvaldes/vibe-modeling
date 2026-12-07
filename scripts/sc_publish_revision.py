#!/usr/bin/env python3
"""Publish an audited output/<design>/ set as an immutable numbered revision.

    python scripts/sc_publish_revision.py --design delta_table_saw_dust_shroud

The installed output must pass `sc_build.py --audit-only` (including the
source/config staleness checks). Its revision (from the manifest) must not
already exist under revisions/<design>/. The set is copied to a staging folder
next to it, audited there, then renamed into place: revisions/<design>/rev_000N/.
"""

import argparse
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sc_build  # noqa: E402


def publish(repo, design):
    src = repo / "output" / design
    problems = sc_build.audit_dir(src, repo)
    if problems:
        raise sc_build.BuildError("output does not audit; rebuild first:\n  " + "\n  ".join(problems))
    m = sc_build.load_json(src / sc_build.MANIFEST)
    if m.get("build_scope") != "complete":
        raise sc_build.BuildError("only a complete build can be published (scope {})".format(m.get("build_scope")))
    rev = m["revision"]
    dest = repo / "revisions" / design / rev
    if dest.exists():
        raise sc_build.BuildError("{} already exists; revisions are immutable, make a new config revision".format(dest))
    dest.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".publish-", dir=str(dest.parent)))
    try:
        shutil.copy2(str(src / sc_build.MANIFEST), str(stage / sc_build.MANIFEST))
        for a in m["artifacts"]:
            (stage / a["path"]).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(src / a["path"]), str(stage / a["path"]))
        problems = sc_build.audit_dir(stage, repo, check_inputs=False)
        if problems:
            raise sc_build.BuildError("copied revision fails audit:\n  " + "\n  ".join(problems))
        stage.rename(dest)
    finally:
        shutil.rmtree(str(stage), ignore_errors=True)
    print("[publish] {} -> {}".format(src, dest), flush=True)
    return dest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--design", required=True)
    ap.add_argument("--repo-root", default=".")
    a = ap.parse_args(argv)
    try:
        publish(Path(a.repo_root).resolve(), a.design)
        return 0
    except sc_build.BuildError as exc:
        print("[publish] ERROR: {}".format(exc), flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
