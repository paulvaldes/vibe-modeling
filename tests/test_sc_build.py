"""Regression tests for scripts/sc_build.py (python3 -m unittest discover -s tests).

The integration test builds a one-part fixture design with the real solidcraft-cli
and is skipped when it is not installed."""

import json
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import sc_build  # noqa: E402


def box_tris(x0, y0, z0, x1, y1, z1):
    """12 outward-facing triangles of an axis-aligned box."""
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    quads = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    tris = []
    for a, b, c, d in quads:
        tris += [(v[a], v[b], v[c]), (v[a], v[c], v[d])]
    return tris


def write_stl(path, tris):
    with open(str(path), "wb") as f:
        f.write(b"\0" * 80 + struct.pack("<I", len(tris)))
        for t in tris:
            f.write(struct.pack("<12fH", 0, 0, 0, *t[0], *t[1], *t[2], 0))


class PathRules(unittest.TestCase):
    def test_accepts_organized_paths(self):
        for p in ("stl/a_rev_0001.stl", "renders/a/a_rev_0001_iso.png", "assembly/x_rev_0001_iso.png"):
            self.assertEqual(sc_build.validate_artifact_relpath(p), p)

    def test_rejects_bad_paths(self):
        for p in ("a.stl", "/stl/a.stl", "stl/../a.stl", "stl//a.stl", "other/a.stl", "stl\\a.stl", "", None):
            with self.assertRaises(sc_build.BuildError):
                sc_build.validate_artifact_relpath(p)

    def test_allowed_directories(self):
        self.assertEqual(sc_build.allowed_directories(["stl/a.stl", "renders/a/a_iso.png"]),
                         {"stl", "renders", "renders/a"})

    def test_names(self):
        self.assertEqual(sc_build.stl_relpath("hose", "rev_0002"), "stl/hose_rev_0002.stl")
        self.assertEqual(sc_build.render_relpath("hose", "rev_0002", "iso"), "renders/hose/hose_rev_0002_iso.png")


class StlAnalysis(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(str(self.tmp))

    def test_cube(self):
        write_stl(self.tmp / "c.stl", box_tris(0, 0, 0, 10, 20, 30))
        s = sc_build.analyze_stl(self.tmp / "c.stl")
        self.assertEqual(s["shells"], 1)
        self.assertAlmostEqual(s["volume_mm3"], 6000.0, places=1)
        self.assertEqual(s["size"], [10.0, 20.0, 30.0])
        self.assertEqual(s["overhang_area_mm2"], 0.0)

    def test_floating_block_is_second_shell_and_overhang(self):
        write_stl(self.tmp / "t.stl", box_tris(0, 0, 0, 10, 10, 10) + box_tris(20, 0, 5, 30, 10, 15))
        s = sc_build.analyze_stl(self.tmp / "t.stl")
        self.assertEqual(s["shells"], 2)
        self.assertAlmostEqual(s["overhang_area_mm2"], 100.0, places=1)
        self.assertEqual(s["overhang_flattest_deg_from_horizontal"], 0.0)


class Checks(unittest.TestCase):
    def test_eval(self):
        self.assertTrue(sc_build.eval_check("a + b == 3 and cosd(60) < 0.51", {"a": 1, "b": 2}))
        self.assertAlmostEqual(sc_build.eval_check("atand(1)", {}), 45.0)
        # 2 mm wall at both ends, faces 0 and ~5.7 degrees from vertical over 20 mm
        self.assertAlmostEqual(sc_build.eval_check("perp(0, 2, 2, 4, 20)", {}), 2 * 0.995037, places=5)

    def test_no_builtins(self):
        with self.assertRaises(Exception):
            sc_build.eval_check("__import__('os')", {})


class DesignValidation(unittest.TestCase):
    def parts(self, **kw):
        p = {"schema": "solidcraft-parts/1", "source": "src/x.json",
             "parts": [{"id": 1, "name": "part_a", "role": "printable"}, {"id": 2, "name": "ref_b", "role": "reference"}]}
        p.update(kw)
        return p

    def asm(self, **kw):
        a = {"schema": "solidcraft-assembly/1",
             "assemblies": [{"name": "product", "parts": ["part_a", "ref_b"]}],
             "views": [{"name": "iso", "view": "iso", "show": ["part_a"]}]}
        a.update(kw)
        return a

    def test_valid(self):
        sc_build.validate_design("d", self.parts(), self.asm())

    def test_errors(self):
        bad = [
            (self.parts(parts=[{"id": 1, "name": "Part A", "role": "printable"}]), None),
            (self.parts(parts=[{"id": 1, "name": "a", "role": "toy"}]), None),
            (self.parts(source=""), None),
            (self.parts(), self.asm(assemblies=[{"name": "product", "parts": ["part_a"]}])),
            (self.parts(), self.asm(views=[{"name": "v", "view": "diagonal", "show": ["part_a"]}])),
            (self.parts(), self.asm(views=[{"name": "v", "view": "iso", "show": ["ghost"]}])),
            (self.parts(interference=[{"name": "i", "bodies": ["part_a"], "against": ["ghost"]}]), None),
        ]
        for parts, asm in bad:
            with self.assertRaises(sc_build.BuildError):
                sc_build.validate_design("d", parts, asm)


class Audit(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        self.out = self.repo / "output" / "d"
        (self.out / "stl").mkdir(parents=True)
        (self.out / "renders" / "p").mkdir(parents=True)
        arts = []
        for rel, data in (("stl/p_rev_0001.stl", b"solid"), ("renders/p/p_rev_0001_iso.png", b"png")):
            (self.out / rel).write_bytes(data)
            arts.append({"path": rel, "sha256": sc_build.sha256_file(self.out / rel), "bytes": len(data)})
        m = {"schema": sc_build.SCHEMA, "revision": "rev_0001", "parts": [{"name": "p"}], "artifacts": arts,
             "inputs": {}, "counts": {"stl": 1, "png": 1, "other": 0}}
        (self.out / "build_manifest.json").write_text(json.dumps(m))

    def tearDown(self):
        shutil.rmtree(str(self.repo))

    def test_clean(self):
        self.assertEqual(sc_build.audit_dir(self.out, self.repo), [])

    def test_extra_file_and_directory(self):
        (self.out / "stl" / "extra.stl").write_bytes(b"x")
        (self.out / "scratch").mkdir()
        problems = sc_build.audit_dir(self.out, self.repo)
        self.assertTrue(any("unexpected file: stl/extra.stl" in p for p in problems))
        self.assertTrue(any("unexpected directory: scratch" in p for p in problems))

    def test_tampered_and_missing(self):
        (self.out / "stl" / "p_rev_0001.stl").write_bytes(b"changed")
        (self.out / "renders" / "p" / "p_rev_0001_iso.png").unlink()
        problems = sc_build.audit_dir(self.out, self.repo)
        self.assertIn("hash mismatch: stl/p_rev_0001.stl", problems)
        self.assertIn("missing artifact: renders/p/p_rev_0001_iso.png", problems)

    def test_stale_input(self):
        cfg = self.repo / "c.json"
        cfg.write_text("{}")
        m = json.loads((self.out / "build_manifest.json").read_text())
        m["inputs"] = {"config": {"path": "c.json", "sha256": sc_build.sha256_file(cfg)}}
        (self.out / "build_manifest.json").write_text(json.dumps(m))
        self.assertEqual(sc_build.audit_dir(self.out, self.repo), [])
        cfg.write_text('{"x": 1}')
        self.assertTrue(any(p.startswith("stale: config") for p in sc_build.audit_dir(self.out, self.repo)))

    def test_old_schema_rejected(self):
        (self.out / "build_manifest.json").write_text(json.dumps({"schema_version": 1}))
        self.assertTrue(sc_build.audit_dir(self.out, self.repo)[0].startswith("manifest schema"))


def cli_available():
    try:
        sc_build.find_cli()
        return True
    except sc_build.BuildError:
        return False


@unittest.skipUnless(cli_available(), "solidcraft-cli not installed")
class Integration(unittest.TestCase):
    """Builds a one-part plate design end to end with the real CLI."""

    def test_build_and_audit(self):
        repo = Path(tempfile.mkdtemp())
        try:
            d = repo / "designs" / "plate"
            (d / "src").mkdir(parents=True)
            (d / "configs").mkdir()
            (d / "src" / "plate.json").write_text(json.dumps({"commands": [
                {"command": "parameters.add", "params": {"name": "w", "expression": "20 mm"}},
                {"command": "solid.box", "params": {"length": "w", "width": 10, "height": 4,
                                                     "center": [0, 0, 2], "body_name": "plate"}}]}))
            (d / "parts.json").write_text(json.dumps({
                "schema": "solidcraft-parts/1", "source": "src/plate.json",
                "parts": [{"id": 1, "name": "plate", "role": "printable", "expect_volume_mm3": 1200}],
                "checks": [{"name": "w_positive", "expr": "w > 0"}]}))
            (d / "configs" / "rev_0001.json").write_text(json.dumps({"revision": "rev_0001",
                                                                       "parameters": {"w": "30 mm"}}))
            # w = 30 from the config: 30 x 10 x 4 = 1200
            m = sc_build.build(repo, "plate", d / "configs" / "rev_0001.json", sc_build.find_cli())
            self.assertEqual(m["counts"], {"stl": 1, "png": 7, "other": 0})
            self.assertEqual(m["parts"][0]["stl"]["size"], [30.0, 10.0, 4.0])
            self.assertEqual(sc_build.audit_dir(repo / "output" / "plate", repo), [])
            (d / "src" / "plate.json").write_text("{}")
            self.assertTrue(any("source tree" in p for p in sc_build.audit_dir(repo / "output" / "plate", repo)))
        finally:
            shutil.rmtree(str(repo))


if __name__ == "__main__":
    unittest.main()
