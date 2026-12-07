#!/usr/bin/env python3
"""Governed SolidCraft build, check, render and audit for one design.

A design is:

    designs/<design>/parts.json       part manifest, printer, checks (authoritative)
    designs/<design>/assembly.json    product hierarchy, interfaces, review views
    designs/<design>/configs/*.json   {"revision": "rev_000N", "parameters": {NAME: EXPR}}
    designs/<design>/src/*.json       SolidCraft command script (the CAD source)

A complete build runs the command script headless with the config's parameters,
writes every part's STL (laid on its print face), every part's views, the
assembly review views, checks every part, and installs the whole set atomically
into output/<design>/:

    output/<design>/build_manifest.json
    output/<design>/stl/<part>_<rev>.stl
    output/<design>/renders/<part>/<part>_<rev>_<view>.png
    output/<design>/assembly/<design>_<rev>_<view>.png | <design>_<rev>_assembly.3mf

`--audit-only` re-checks an installed set against its manifest and the current
source without running SolidCraft. Runs on Python 3.7+ with the standard library.
"""

import argparse
import datetime
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

SCHEMA = "solidcraft-build/1"
STL_DIR, RENDERS_DIR, ASSEMBLY_DIR = "stl", "renders", "assembly"
ARTIFACT_ROOTS = (STL_DIR, RENDERS_DIR, ASSEMBLY_DIR)
MANIFEST = "build_manifest.json"
PART_VIEWS = ("iso", "front", "back", "left", "right", "top", "bottom")
ROLES = ("printable", "coupon", "reference")
DEFAULT_CLI_PATHS = ("/usr/local/bin/solidcraft-cli",
                     "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")


class BuildError(RuntimeError):
    pass


def log(msg):
    print("[sc_build] " + msg, flush=True)


# ---------------------------------------------------------------- hashing / paths
def sha256_file(path):
    h = hashlib.sha256()
    with open(str(path), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_hash(root):
    """Hash of every file under root (relative path + content), order independent."""
    root = Path(root)
    h = hashlib.sha256()
    for p in sorted(x for x in root.rglob("*") if x.is_file()):
        rel = p.relative_to(root).as_posix()
        h.update(rel.encode() + b"\0" + sha256_file(p).encode() + b"\n")
    return h.hexdigest()


def stl_relpath(part, rev):
    return "{}/{}_{}.stl".format(STL_DIR, part, rev)


def render_relpath(part, rev, view):
    return "{}/{}/{}_{}_{}.png".format(RENDERS_DIR, part, part, rev, view)


def assembly_relpath(design, rev, suffix):
    return "{}/{}_{}_{}".format(ASSEMBLY_DIR, design, rev, suffix)


def validate_artifact_relpath(name):
    """A recorded artifact path: relative POSIX, no '..', under an allowed root."""
    if not isinstance(name, str) or not name or "\\" in name:
        raise BuildError("invalid artifact path: {!r}".format(name))
    p = PurePosixPath(name)
    if p.is_absolute() or any(part in ("", ".", "..") for part in name.split("/")):
        raise BuildError("artifact path must be relative without '.' or '..': {!r}".format(name))
    if len(p.parts) < 2 or p.parts[0] not in ARTIFACT_ROOTS:
        raise BuildError("artifact path must start with one of {}: {!r}".format(ARTIFACT_ROOTS, name))
    return name


def allowed_directories(relpaths):
    dirs = set()
    for rel in relpaths:
        parent = PurePosixPath(rel).parent
        while str(parent) not in ("", "."):
            dirs.add(str(parent))
            parent = parent.parent
    return dirs


def inventory(out_dir, skip=()):
    """(files, dirs) under out_dir as relative POSIX paths, ignoring names in skip."""
    files, dirs = set(), set()
    for p in Path(out_dir).rglob("*"):
        rel = p.relative_to(out_dir).as_posix()
        if rel.split("/")[0] in skip:
            continue
        (dirs if p.is_dir() else files).add(rel)
    return files, dirs


# ---------------------------------------------------------------- STL analysis
def read_stl_triangles(path):
    data = Path(path).read_bytes()
    tris = []
    if len(data) >= 84:
        n = struct.unpack_from("<I", data, 80)[0]
        if 84 + 50 * n == len(data):
            for i in range(n):
                v = struct.unpack_from("<12f", data, 84 + 50 * i)
                tris.append((v[3:6], v[6:9], v[9:12]))
            return tris
    verts = []
    for line in data.decode("ascii", "replace").splitlines():
        s = line.strip().split()
        if s and s[0] == "vertex":
            verts.append(tuple(float(x) for x in s[1:4]))
            if len(verts) == 3:
                tris.append(tuple(verts))
                verts = []
    return tris


def analyze_stl(path, overhang_limit_deg=45.0, bed_tol=0.05, angle_tol_deg=0.5):
    """Triangle count, bounds, volume, connected shells and overhang area of an STL
    lying in print orientation (bed at its lowest z)."""
    tris = read_stl_triangles(path)
    if not tris:
        raise BuildError("empty or unreadable STL: {}".format(path))
    keyed = {}
    parent = []

    def vid(v):
        k = (round(v[0], 4), round(v[1], 4), round(v[2], 4))
        if k not in keyed:
            keyed[k] = len(parent)
            parent.append(len(parent))
        return keyed[k]

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    vol = 0.0
    idx = []
    for t in tris:
        ids = [vid(v) for v in t]
        idx.append(ids)
        for a in ids[1:]:
            ra, rb = find(ids[0]), find(a)
            if ra != rb:
                parent[rb] = ra
        for v in t:
            for k in range(3):
                lo[k] = min(lo[k], v[k])
                hi[k] = max(hi[k], v[k])
        a, b, c = t
        vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6.0
    shells = len({find(i) for i in range(len(parent))})
    # Overhang: a downward-facing triangle whose normal is within (90 - limit) of -z,
    # i.e. a surface flatter than `limit` degrees from vertical, not resting on the bed.
    # angle_tol_deg keeps exact 45-degree chamfers from failing on tessellation rounding.
    bed = lo[2]
    cos_lim = math.cos(math.radians(90.0 - overhang_limit_deg - angle_tol_deg))
    over_area, flattest = 0.0, 90.0
    for t in tris:
        a, b, c = t
        u = [b[k] - a[k] for k in range(3)]
        w = [c[k] - a[k] for k in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        ln = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
        if ln == 0:
            continue
        nz = n[2] / ln
        if nz >= -cos_lim or nz > -1e-9:
            continue
        if max(a[2], b[2], c[2]) <= bed + bed_tol:
            continue
        over_area += ln / 2.0
        flattest = min(flattest, math.degrees(math.acos(min(1.0, -nz))))
    return {
        "triangles": len(tris),
        "bbox_min": [round(x, 3) for x in lo],
        "bbox_max": [round(x, 3) for x in hi],
        "size": [round(hi[k] - lo[k], 3) for k in range(3)],
        "volume_mm3": round(abs(vol), 1),
        "shells": shells,
        "overhang_limit_deg": overhang_limit_deg,
        "overhang_area_mm2": round(over_area, 1),
        "overhang_flattest_deg_from_horizontal": round(flattest, 1) if over_area else None,
    }


# ---------------------------------------------------------------- checks
def eval_check(expr, values):
    """Evaluate a parts.json check expression over resolved parameter values (mm, deg).
    cosd/sind/tand/atand work in degrees."""
    env = {"__builtins__": {}}
    env.update({k: getattr(math, k) for k in ("sqrt", "sin", "cos", "tan", "atan", "atan2", "pi", "hypot")})
    env.update({"abs": abs, "min": min, "max": max,
                "cosd": lambda d: math.cos(math.radians(d)),
                "sind": lambda d: math.sin(math.radians(d)),
                "tand": lambda d: math.tan(math.radians(d)),
                "atand": lambda x: math.degrees(math.atan(x)),
                # slant-corrected wall: horizontal thickness a0-b0 at one end, a1-b1 at the
                # other, over length L; the perpendicular wall is at least the thinner end
                # times the cosine of the steeper face
                "perp": lambda a0, a1, b0, b1, L: min(abs(a0 - b0), abs(a1 - b1)) * math.cos(
                    max(math.atan(abs(a1 - a0) / L), math.atan(abs(b1 - b0) / L)))})
    env.update(values)
    return eval(expr, env)  # expressions come only from the committed parts.json


# ---------------------------------------------------------------- design loading
def load_json(path):
    with open(str(path)) as f:
        return json.load(f)


def load_design(repo, design):
    ddir = repo / "designs" / design
    parts_path = ddir / "parts.json"
    if not parts_path.is_file():
        raise BuildError("missing part manifest: {}".format(parts_path))
    parts = load_json(parts_path)
    asm_path = ddir / "assembly.json"
    asm = load_json(asm_path) if asm_path.is_file() else None
    validate_design(design, parts, asm)
    return ddir, parts_path, parts, asm_path, asm


def validate_design(design, parts, asm):
    errs = []
    if parts.get("schema") != "solidcraft-parts/1":
        errs.append("parts.json schema must be 'solidcraft-parts/1'")
    if not parts.get("source"):
        errs.append("parts.json needs 'source' (the command script under src/)")
    names, ids = set(), set()
    for p in parts.get("parts", []):
        n = p.get("name", "")
        if not n or not n.replace("_", "").isalnum() or n.lower() != n:
            errs.append("part name must be snake_case: {!r}".format(n))
        if n in names or p.get("id") in ids:
            errs.append("duplicate part {!r} / id {!r}".format(n, p.get("id")))
        names.add(n)
        ids.add(p.get("id"))
        if p.get("role") not in ROLES:
            errs.append("part {} role must be one of {}".format(n, ROLES))
    if not names:
        errs.append("parts.json declares no parts")
    for it in parts.get("interference", []):
        for m in list(it.get("bodies", [])) + list(it.get("against", [])):
            if m not in names:
                errs.append("interference {} names unknown part {}".format(it.get("name"), m))
    if asm is not None:
        if asm.get("schema") != "solidcraft-assembly/1":
            errs.append("assembly.json schema must be 'solidcraft-assembly/1'")
        members = set()
        asm_names = {a.get("name") for a in asm.get("assemblies", [])}
        for a in asm.get("assemblies", []):
            for m in a.get("parts", []):
                if m not in names:
                    errs.append("assembly {} names unknown part {}".format(a.get("name"), m))
                members.add(m)
            for s in a.get("subassemblies", []):
                if s not in asm_names:
                    errs.append("assembly {} names unknown subassembly {}".format(a.get("name"), s))
        missing = names - members
        if missing:
            errs.append("parts not placed in any assembly: {}".format(sorted(missing)))
        for i in asm.get("interfaces", []):
            for m in i.get("parts", []):
                if m not in names:
                    errs.append("interface {} names unknown part {}".format(i.get("name"), m))
        for v in asm.get("views", []):
            if v.get("view") not in PART_VIEWS:
                errs.append("view {} must use one of {}".format(v.get("name"), PART_VIEWS))
            for m in list(v.get("show", [])) + list(v.get("explode", {}).keys()):
                if m not in names:
                    errs.append("view {} names unknown part {}".format(v.get("name"), m))
    if errs:
        raise BuildError("design {} is invalid:\n  ".format(design) + "\n  ".join(errs))


# ---------------------------------------------------------------- SolidCraft
def find_cli(explicit=None):
    cands = [explicit, os.environ.get("SOLIDCRAFT_CLI"), shutil.which("solidcraft-cli")] + list(DEFAULT_CLI_PATHS)
    for c in cands:
        if c and Path(c).is_file() and os.access(c, os.X_OK):
            return str(c)
    raise BuildError("solidcraft-cli not found (pass --solidcraft or set SOLIDCRAFT_CLI)")


def cli_version(cli):
    try:
        return subprocess.run([cli, "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              universal_newlines=True, timeout=60).stdout.strip()
    except Exception as exc:  # version is provenance only
        return "unknown ({})".format(exc)


def run_cli(cli, args, cwd):
    cmd = [cli] + [str(a) for a in args]
    log("exec: " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=str(cwd), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)
    if proc.returncode != 0:
        raise BuildError("solidcraft-cli failed ({}):\n{}\n{}".format(proc.returncode, proc.stdout[-3000:],
                                                                    proc.stderr[-3000:]))
    return proc


def write_script(path, commands):
    with open(str(path), "w") as f:
        json.dump({"commands": commands}, f, indent=1)


def git_state(repo):
    def g(*a):
        try:
            return subprocess.run(["git"] + list(a), cwd=str(repo), stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, universal_newlines=True).stdout.strip()
        except OSError:
            return ""
    return {"head": g("rev-parse", "HEAD"), "dirty": bool(g("status", "--porcelain", "--", "designs", "scripts"))}


# ---------------------------------------------------------------- build
def provenance(repo, ddir, parts_path, asm_path, config_path):
    return {
        "config": {"path": config_path.relative_to(repo).as_posix(), "sha256": sha256_file(config_path)},
        "parts_manifest": {"path": parts_path.relative_to(repo).as_posix(), "sha256": sha256_file(parts_path)},
        "assembly_contract": ({"path": asm_path.relative_to(repo).as_posix(), "sha256": sha256_file(asm_path)}
                              if asm_path.is_file() else None),
        "source_tree": {"path": (ddir / "src").relative_to(repo).as_posix(), "sha256": tree_hash(ddir / "src")},
        "build_script": {"path": "scripts/sc_build.py", "sha256": sha256_file(Path(__file__).resolve())},
    }


def build(repo, design, config_path, cli, skip_renders=False):
    ddir, parts_path, parts, asm_path, asm = load_design(repo, design)
    config = load_json(config_path)
    rev = config.get("revision")
    if not rev or not rev.startswith("rev_"):
        raise BuildError("config needs \"revision\": \"rev_000N\": {}".format(config_path))
    params = {k: str(v) for k, v in config.get("parameters", {}).items()}
    source = ddir / parts["source"]
    base = load_json(source)["commands"]
    plist = parts["parts"]
    names = [p["name"] for p in plist]
    printer = parts.get("printer", {})
    bed = printer.get("build_volume_mm", [256, 256, 256])

    out_dir = repo / "output" / design
    out_dir.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".stage-", dir=str(out_dir)))
    log("design={} config={} revision={}".format(design, config_path, rev))
    log("source={} cli={}".format(source, cli))
    log("staging={}".format(stage))
    try:
        work = stage / "_work"
        work.mkdir()
        (work / "params.json").write_text(json.dumps(params, indent=1))
        for d in (STL_DIR, RENDERS_DIR, ASSEMBLY_DIR):
            (stage / d).mkdir()

        # 1. one headless run: model, measure, inspect, export every part
        cmds = list(base)
        n_base = len(cmds)
        cmds.append({"command": "parameters.list", "params": {"filter": "user"}})
        cmds.append({"command": "inspect.measure", "params": {"bodies": names}})
        thick_idx = {}
        for p in plist:
            if p.get("thickness_min") is not None:
                thick_idx[p["name"]] = len(cmds)
                cmds.append({"command": "inspect.thickness",
                             "params": {"min": "{} mm".format(p["thickness_min"])}})
                break  # one call measures every shown body
        inter_idx = []
        for it in parts.get("interference", []):
            inter_idx.append((it, len(cmds)))
            cmds.append({"command": "inspect.interference",
                         "params": {"bodies": it["bodies"], "against": it["against"]}})
        for p in plist:
            cmds.append({"command": "file.export", "params": {
                "path": str(stage / stl_relpath(p["name"], rev)), "bodies": [p["name"]],
                "format": "stl", "lay_on_print_faces": True, "quality": "fine"}})
        if asm:
            prod = [n for n in names if n not in asm.get("exclude_from_product", [])]
            cmds.append({"command": "file.export", "params": {
                "path": str(stage / assembly_relpath(design, rev, "assembly.3mf")), "bodies": prod, "format": "3mf"}})
        write_script(work / "build.json", cmds)
        run_cli(cli, ["run", work / "build.json", "--params-file", work / "params.json", "--save",
                      work / "design.sc", "--results", "--json-out", work / "results.json", "--quiet"], stage)
        results = load_json(work / "results.json")
        if isinstance(results, dict):
            raise BuildError("build script failed: {}".format(json.dumps(results.get("error"))))
        warnings = [{"step": i + 1, "feature": r.get("name"), "warning": r["warning"]}
                    for i, r in enumerate(results[:n_base]) if isinstance(r, dict) and r.get("warning")]
        values = {p["name"]: p["value"] for p in results[n_base]["parameters"] if p.get("value") is not None}
        measured = {b["name"]: b for b in results[n_base + 1].get("bodies", [])}
        thick = {}
        if thick_idx:
            for b in results[list(thick_idx.values())[0]].get("bodies", []):
                thick[b["body"]] = b

        # 2. checks
        failures, part_records = [], []
        for p in plist:
            name = p["name"]
            m = measured.get(name)
            if m is None:
                raise BuildError("source made no body named {!r}".format(name))
            s = analyze_stl(stage / stl_relpath(name, rev), p.get("overhang_limit_deg", 45.0))
            rec = {"id": p["id"], "name": name, "role": p["role"],
                   "solidcraft": {"volume_mm3": round(m["volume_mm3"], 1), "shells": m["kernel"]["shells"],
                                  "closed": m["closed"], "faces": m["faces"],
                                  "bbox_min": [round(v, 3) for v in m["bbox"]["min"]],
                                  "bbox_max": [round(v, 3) for v in m["bbox"]["max"]]},
                   "stl": s}
            if not m["closed"] or m["kernel"]["shells"] != 1 or s["shells"] != 1:
                failures.append("{}: expected one closed shell (kernel {}, STL {})".format(
                    name, m["kernel"]["shells"], s["shells"]))
            if p["role"] != "reference":
                if any(s["size"][k] > bed[k] for k in range(3)):
                    failures.append("{}: print size {} exceeds build volume {}".format(name, s["size"], bed))
                allow = p.get("overhang_allow_mm2", 0.0)
                if s["overhang_area_mm2"] > allow:
                    failures.append("{}: {} mm2 flatter than {} deg overhang (allowed {}: {})".format(
                        name, s["overhang_area_mm2"], s["overhang_limit_deg"], allow, p.get("overhang_note", "")))
                if p.get("thickness_min") is not None and name in thick:
                    t = thick[name]["thinnest"]["thickness"]
                    rec["thickness"] = {"min_required": p["thickness_min"], "thinnest_sampled": round(t, 3),
                                        "points_measured": thick[name].get("measured"),
                                        "note": p.get("thickness_note", "")}
                    if t < p["thickness_min"] - 1e-3:
                        failures.append("{}: sampled wall {:.3f} mm below {} ({})".format(
                            name, t, p["thickness_min"], p.get("thickness_note", "")))
            if p.get("expect_volume_mm3"):
                ev, tol = p["expect_volume_mm3"], p.get("expect_volume_tol", 0.01)
                if abs(m["volume_mm3"] - ev) > tol * ev:
                    failures.append("{}: volume {:.0f} not within {:.0%} of {}".format(name, m["volume_mm3"], tol, ev))
            part_records.append(rec)
        inter_records = []
        for it, i in inter_idx:
            r = results[i]
            vol = sum(x.get("volume_mm3", 0.0) for x in r.get("interferences", []))
            rec = {"name": it["name"], "bodies": it["bodies"], "against": it["against"],
                   "max_volume_mm3": it.get("max_volume_mm3", 0.0), "volume_mm3": round(vol, 3),
                   "pairs": [[x["a"], x["b"], round(x.get("volume_mm3", 0.0), 3)] for x in r.get("interferences", [])],
                   "unchecked": r.get("unchecked", [])}
            inter_records.append(rec)
            if vol > rec["max_volume_mm3"] or rec["unchecked"]:
                failures.append("interference {}: {} mm3 (allowed {}), unchecked {}".format(
                    it["name"], rec["volume_mm3"], rec["max_volume_mm3"], rec["unchecked"]))
        check_records = []
        for c in parts.get("checks", []):
            try:
                ok = bool(eval_check(c["expr"], values))
                err = None
            except Exception as exc:
                ok, err = False, str(exc)
            check_records.append({"name": c["name"], "expr": c["expr"], "passed": ok, "error": err})
            if not ok:
                failures.append("check {} failed: {}{}".format(c["name"], c["expr"], " ({})".format(err) if err else ""))
        if failures:
            raise BuildError("checks failed:\n  " + "\n  ".join(failures))
        log("checks passed: {} parts, {} parameter checks, {} interference checks".format(
            len(part_records), len(check_records), len(inter_records)))

        # 3. renders: each part alone, then the assembly review views
        def only(keep, moves=None):
            drop = [n for n in names if n not in keep]
            cs = [{"command": "solid.remove", "params": {"bodies": drop}}] if drop else []
            for body, vec in (moves or {}).items():
                cs.append({"command": "solid.move", "params": {"bodies": [body], "translate": vec}})
            return cs

        if not skip_renders:
            for p in plist:
                (stage / RENDERS_DIR / p["name"]).mkdir()
                write_script(work / "only.json", only([p["name"]]))
                for view in PART_VIEWS:
                    run_cli(cli, ["snapshot", work / "only.json", "--in", work / "design.sc", "--out",
                                  stage / render_relpath(p["name"], rev, view), "--view", view,
                                  "--width", 1200, "--height", 900], stage)
            for v in (asm or {}).get("views", []):
                write_script(work / "view.json", only(v["show"], v.get("explode")))
                args = ["snapshot", work / "view.json", "--in", work / "design.sc", "--out",
                        stage / assembly_relpath(design, rev, v["name"] + ".png"), "--view", v["view"],
                        "--width", 1600, "--height", 1200]
                for body, style in v.get("styles", {}).items():
                    args += ["--body", "{}:{}".format(body, style)]
                if v.get("section"):
                    args += ["--section", v["section"]]
                run_cli(cli, args, stage)

        # 4. manifest
        shutil.rmtree(str(work))
        for d in sorted((x for x in stage.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)):
            if not any(d.iterdir()):
                d.rmdir()  # e.g. assembly/ for a design without assembly.json
        files, _ = inventory(stage)
        artifacts = []
        for rel in sorted(files):
            validate_artifact_relpath(rel)
            artifacts.append({"path": rel, "sha256": sha256_file(stage / rel), "bytes": (stage / rel).stat().st_size})
        manifest = {
            "schema": SCHEMA,
            "design": design,
            "revision": rev,
            "build_scope": "complete" if not skip_renders else "complete_without_renders",
            "built_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "solidcraft": {"cli": cli, "version": cli_version(cli)},
            "git": git_state(repo),
            "inputs": provenance(repo, ddir, parts_path, asm_path, config_path),
            "parameters": {k: values[k] for k in sorted(values)},
            "feature_warnings": warnings,
            "parts": part_records,
            "checks": check_records,
            "interference": inter_records,
            "counts": {"stl": sum(1 for a in artifacts if a["path"].endswith(".stl")),
                       "png": sum(1 for a in artifacts if a["path"].endswith(".png")),
                       "other": sum(1 for a in artifacts if not a["path"].endswith((".stl", ".png")))},
            "artifacts": artifacts,
        }
        (stage / MANIFEST).write_text(json.dumps(manifest, indent=1) + "\n")
        problems = audit_dir(stage, repo, check_inputs=False)
        if problems:
            raise BuildError("staged output failed audit:\n  " + "\n  ".join(problems))

        # 5. atomic install: everything except the stage moves to a backup, stage contents move in
        backup = Path(tempfile.mkdtemp(prefix=".backup-", dir=str(out_dir)))
        for p in list(out_dir.iterdir()):
            if p not in (stage, backup):
                shutil.move(str(p), str(backup / p.name))
        try:
            for p in list(stage.iterdir()):
                shutil.move(str(p), str(out_dir / p.name))
        except Exception:
            for p in list(out_dir.iterdir()):
                if p not in (stage, backup):
                    shutil.rmtree(str(p)) if p.is_dir() else p.unlink()
            for p in list(backup.iterdir()):
                shutil.move(str(p), str(out_dir / p.name))
            raise
        finally:
            shutil.rmtree(str(backup), ignore_errors=True)
        log("installed {} ({} STL, {} PNG, {} other)".format(out_dir, manifest["counts"]["stl"],
                                                             manifest["counts"]["png"], manifest["counts"]["other"]))
        return manifest
    finally:
        shutil.rmtree(str(stage), ignore_errors=True)


# ---------------------------------------------------------------- audit
def audit_dir(out_dir, repo, check_inputs=True):
    out_dir = Path(out_dir)
    problems = []
    mpath = out_dir / MANIFEST
    if not mpath.is_file():
        return ["missing {}".format(mpath)]
    try:
        m = load_json(mpath)
    except ValueError as exc:
        return ["unreadable manifest: {}".format(exc)]
    if m.get("schema") != SCHEMA:
        return ["manifest schema {!r} is not {} (rebuild with scripts/sc_build.py)".format(m.get("schema"), SCHEMA)]
    recorded = []
    for a in m.get("artifacts", []):
        try:
            rel = validate_artifact_relpath(a.get("path"))
        except BuildError as exc:
            problems.append(str(exc))
            continue
        if rel in recorded:
            problems.append("duplicate artifact record: " + rel)
        recorded.append(rel)
        f = out_dir / rel
        if not f.is_file():
            problems.append("missing artifact: " + rel)
        elif sha256_file(f) != a.get("sha256"):
            problems.append("hash mismatch: " + rel)
    files, dirs = inventory(out_dir, skip=())
    files.discard(MANIFEST)
    for extra in sorted(files - set(recorded)):
        problems.append("unexpected file: " + extra)
    for extra in sorted(dirs - allowed_directories(recorded)):
        problems.append("unexpected directory: " + extra)
    rev = m.get("revision", "")
    for p in m.get("parts", []):
        if stl_relpath(p["name"], rev) not in recorded:
            problems.append("part {} has no recorded STL".format(p["name"]))
    if check_inputs:
        for key, rec in (m.get("inputs") or {}).items():
            if not rec or key in ("build_script", "source_tree"):
                continue
            path = repo / rec["path"]
            if not path.is_file():
                problems.append("input {} missing: {}".format(key, rec["path"]))
            elif sha256_file(path) != rec["sha256"]:
                problems.append("stale: {} changed since the build ({})".format(key, rec["path"]))
        src = (m.get("inputs") or {}).get("source_tree")
        if src and (repo / src["path"]).is_dir() and tree_hash(repo / src["path"]) != src["sha256"]:
            problems.append("stale: source tree changed since the build ({})".format(src["path"]))
    return problems


# ---------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--design", required=True)
    ap.add_argument("--config", help="config JSON (default: the installed manifest's, else the newest)")
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--solidcraft", help="path to solidcraft-cli")
    ap.add_argument("--audit-only", action="store_true", help="audit output/<design>/ without building")
    ap.add_argument("--validate-only", action="store_true", help="validate parts.json and assembly.json only")
    ap.add_argument("--skip-renders", action="store_true", help="diagnostic: no PNGs (not a complete build)")
    a = ap.parse_args(argv)
    repo = Path(a.repo_root).resolve()
    try:
        if a.validate_only:
            load_design(repo, a.design)
            log("design {} is valid".format(a.design))
            return 0
        out_dir = repo / "output" / a.design
        if a.audit_only:
            problems = audit_dir(out_dir, repo)
            if problems:
                log("AUDIT FAILED for {}:\n  {}".format(out_dir, "\n  ".join(problems)))
                return 1
            m = load_json(out_dir / MANIFEST)
            log("audit passed: {} {} ({} STL, {} PNG, {} other)".format(
                out_dir, m["revision"], m["counts"]["stl"], m["counts"]["png"], m["counts"]["other"]))
            return 0
        config = Path(a.config).resolve() if a.config else default_config(repo, a.design)
        build(repo, a.design, config, find_cli(a.solidcraft), skip_renders=a.skip_renders)
        return 0
    except BuildError as exc:
        log("ERROR: {}".format(exc))
        return 1


def default_config(repo, design):
    mpath = repo / "output" / design / MANIFEST
    if mpath.is_file():
        try:
            m = load_json(mpath)
            path = repo / m["inputs"]["config"]["path"]
            if path.is_file():
                return path
        except (KeyError, TypeError, ValueError):
            pass
    configs = sorted((repo / "designs" / design / "configs").glob("rev_*.json"))
    if not configs:
        raise BuildError("no config for {}; pass --config".format(design))
    return configs[-1]


if __name__ == "__main__":
    sys.exit(main())
