import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import scad_build  # noqa: E402
import scad_build_all  # noqa: E402
import scad_render_assembly_review as assembly_review  # noqa: E402


def record(path: Path, root: Path = None) -> dict:
    return {
        "path": path.relative_to(root).as_posix() if root is not None else path.name,
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


class UnifiedOutputTests(unittest.TestCase):
    def test_review_stage_stays_in_design_output_and_is_cleaned_after_render_failure(self):
        with tempfile.TemporaryDirectory(prefix="assembly review with spaces ") as temporary:
            root = Path(temporary)
            design = root / "designs" / "demo"
            (design / "src").mkdir(parents=True)
            (design / "src" / "main.scad").write_text("cube(3);", encoding="utf-8")
            final = root / "output" / "demo"
            final.mkdir(parents=True)
            printable = final / "part.stl"
            printable.write_bytes(b"preserved printable")
            stages = []
            contract = {
                "primary": "product",
                "view_sets": {"full": ["front"]},
                "views": [{"name": "front", "assembly_view": "product",
                           "assembly_view_id": 0, "show_proxies": False,
                           "projection": "o", "camera": [0,0,0,90,0,0,800]}],
                "geometry_exports": [],
            }

            def fail_render(command, dry_run):
                out_path = Path(command[command.index("-o") + 1])
                self.assertEqual(out_path.parent.name, "assembly")
                stage = out_path.parent.parent
                stages.append(stage)
                self.assertEqual(stage.parent.resolve(), final.resolve())
                self.assertTrue(stage.is_dir())
                self.assertEqual(command[0], "OpenSCAD path with spaces.exe")
                raise RuntimeError("injected render failure")

            with mock.patch.object(assembly_review, "REPO_ROOT", root), \
                 mock.patch.object(assembly_review.assembly_contract, "load_parts", return_value=({1:"part"}, {})), \
                 mock.patch.object(assembly_review.assembly_contract, "load_json", return_value={"review_dispatch_id":90}), \
                 mock.patch.object(assembly_review.assembly_contract, "validate_contract", return_value=contract), \
                 mock.patch.object(assembly_review, "printable_build_provenance", return_value={}), \
                 mock.patch.object(assembly_review, "input_provenance", return_value={}), \
                 mock.patch.object(assembly_review.scad_build, "resolve_openscad_exe", return_value="OpenSCAD path with spaces.exe"), \
                 mock.patch.object(assembly_review, "run_command", side_effect=fail_render), \
                 mock.patch.object(sys, "argv", ["review", "--design", "demo", "--config", "candidate.json"]):
                with self.assertRaisesRegex(RuntimeError, "injected render failure"):
                    assembly_review.main()
            self.assertEqual(len(stages), 1)
            self.assertFalse(stages[0].exists())
            self.assertFalse((root / ".tmp").exists())
            self.assertEqual(printable.read_bytes(), b"preserved printable")
            self.assertEqual(list(final.iterdir()), [printable])

    def test_mutable_staging_is_allowed_only_inside_design_output(self):
        accepted = scad_build.validate_output_directory(
            REPO_ROOT / "output" / "demo_design" / ".build-stage-test",
            "demo_design",
        )
        self.assertEqual(
            accepted,
            (REPO_ROOT / "output" / "demo_design" / ".build-stage-test").resolve(),
        )
        with self.assertRaises(SystemExit):
            scad_build.validate_output_directory(
                REPO_ROOT / ".tmp" / "scad" / "demo_design" / "stage",
                "demo_design",
            )
        self.assertEqual(
            assembly_review.validate_build_directory(
                REPO_ROOT / "output" / "demo_design", "demo_design"
            ),
            (REPO_ROOT / "output" / "demo_design").resolve(),
        )
        with self.assertRaises(SystemExit):
            assembly_review.validate_build_directory(
                REPO_ROOT / "output" / "somewhere_else", "demo_design"
            )

    def test_organized_layout_union_is_the_only_valid_set(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "design output with spaces"
            stl = root / "stl" / "left_rev_0001.stl"
            png = root / "renders" / "left_rev_0001" / "left_rev_0001_ortho_top.png"
            review = root / "assembly" / "product_front.png"
            for path, data in ((stl, b"stl"), (png, b"png"), (review, b"review")):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            build_manifest = {"artifacts": [record(stl, root), record(png, root)]}
            assembly_manifest = {"schema_version": 1, "artifacts": [record(review, root)]}
            (root / scad_build_all.BUILD_MANIFEST_NAME).write_text(
                json.dumps(build_manifest), encoding="utf-8"
            )
            (root / scad_build_all.ASSEMBLY_MANIFEST_NAME).write_text(
                json.dumps(assembly_manifest), encoding="utf-8"
            )
            expected = scad_build_all.unified_expected_names(root, build_manifest)
            scad_build_all.validate_exact_artifacts(root, expected)
            self.assertIn("renders/left_rev_0001/left_rev_0001_ortho_top.png", expected)

            # An empty unrecorded directory fails closed.
            (root / "renders" / "orphan").mkdir()
            with self.assertRaises(SystemExit):
                scad_build_all.validate_exact_artifacts(root, expected)
            (root / "renders" / "orphan").rmdir()

            # An unrecorded file inside an allowed directory fails closed.
            (root / "stl" / "stale.stl").write_bytes(b"stale")
            with self.assertRaises(SystemExit):
                scad_build_all.validate_exact_artifacts(root, expected)

    def test_recorded_paths_must_stay_inside_allowed_roots(self):
        for bad in ("../escape.stl", "/abs/part.stl", "stl/../part.stl", "misc/part.stl",
                    "stl//part.stl", "./stl/part.stl", "stl\\part.stl"):
            with self.subTest(path=bad), self.assertRaises(SystemExit):
                scad_build_all.validate_artifact_relpath(bad)
        for good in ("part.stl", "stl/part.stl", "renders/part/part_ortho_top.png",
                     "assembly/product_front.png"):
            with self.subTest(path=good):
                scad_build_all.validate_artifact_relpath(good)

    def test_build_artifact_paths_use_organized_layout(self):
        names = scad_build_all.expected_artifact_names([{"part_id": 1, "name": "left"}], "rev_0001")
        self.assertIn("stl/left_rev_0001.stl", names)
        self.assertIn("renders/left_rev_0001/left_rev_0001.png", names)
        self.assertIn("renders/left_rev_0001/left_rev_0001_ortho_top.png", names)
        self.assertEqual(len(names), 2 + len(scad_build.PNG_VIEW_PRESETS))
        self.assertTrue(all("/" in name for name in names))

    def test_nested_review_install_rolls_back_and_prunes(self):
        with tempfile.TemporaryDirectory() as temporary:
            final = Path(temporary)
            printable = final / "stl" / "left.stl"
            printable.parent.mkdir()
            printable.write_bytes(b"printable")
            old = final / "assembly" / "product_front.png"
            old.parent.mkdir()
            old.write_bytes(b"old")
            (final / assembly_review.MANIFEST_NAME).write_text(
                json.dumps({"schema_version": 1, "artifacts": [record(old, final)]}),
                encoding="utf-8",
            )
            stage = final / ".assembly-stage-test"
            (stage / "assembly").mkdir(parents=True)
            (stage / "assembly" / "product_front.png").write_bytes(b"new")
            (stage / "assembly" / "product_side.png").write_bytes(b"side")
            (stage / assembly_review.MANIFEST_NAME).write_text("{}", encoding="utf-8")
            names = {"assembly/product_front.png", "assembly/product_side.png",
                     assembly_review.MANIFEST_NAME}
            backup = assembly_review.install_review_set(stage, final, names)
            self.assertEqual(old.read_bytes(), b"new")
            self.assertTrue((final / "assembly" / "product_side.png").exists())
            assembly_review.rollback_review_set(final, backup, names)
            self.assertEqual(old.read_bytes(), b"old")
            self.assertFalse((final / "assembly" / "product_side.png").exists())
            self.assertEqual(printable.read_bytes(), b"printable")

    def test_legacy_flat_manifest_union_still_audits(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "design output with spaces"
            root.mkdir()
            printable = root / "left.stl"
            combined = root / "assembled.stl"
            printable.write_bytes(b"printable")
            combined.write_bytes(b"combined")
            build_manifest = {"artifacts": [record(printable)]}
            assembly_manifest = {
                "schema_version": 1,
                "artifacts": [record(combined)],
            }
            (root / scad_build_all.BUILD_MANIFEST_NAME).write_text(
                json.dumps(build_manifest), encoding="utf-8"
            )
            (root / scad_build_all.ASSEMBLY_MANIFEST_NAME).write_text(
                json.dumps(assembly_manifest), encoding="utf-8"
            )

            expected = scad_build_all.unified_expected_names(root, build_manifest)
            scad_build_all.validate_exact_artifacts(root, expected)
            self.assertEqual(
                expected,
                {
                    "left.stl",
                    "assembled.stl",
                    scad_build_all.BUILD_MANIFEST_NAME,
                    scad_build_all.ASSEMBLY_MANIFEST_NAME,
                },
            )

            (root / "stale.png").write_bytes(b"stale")
            with self.assertRaises(SystemExit):
                scad_build_all.validate_exact_artifacts(root, expected)

            (root / "stale.png").unlink()
            assembly_manifest["artifacts"] = [record(printable)]
            (root / scad_build_all.ASSEMBLY_MANIFEST_NAME).write_text(
                json.dumps(assembly_manifest), encoding="utf-8"
            )
            with self.assertRaises(SystemExit):
                scad_build_all.unified_expected_names(root, build_manifest)

    def test_hash_mismatch_and_leftover_directory_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            artifact = root / "part.stl"
            artifact.write_bytes(b"original")
            manifest = {"artifacts": [record(artifact)]}
            artifact.write_bytes(b"tampered")
            with self.assertRaises(SystemExit):
                scad_build_all.recorded_artifact_names_and_validate(
                    root, manifest, "test manifest"
                )

            artifact.write_bytes(b"original")
            (root / "leftover-stage").mkdir()
            with self.assertRaises(SystemExit):
                scad_build_all.validate_exact_artifacts(root, {"part.stl"})

    def test_review_install_can_roll_back_without_touching_printable_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            final = Path(temporary)
            printable = final / "left.stl"
            printable.write_bytes(b"printable")
            old = final / "assembled.stl"
            old.write_bytes(b"old")
            old_manifest = {
                "schema_version": 1,
                "artifacts": [record(old)],
            }
            (final / assembly_review.MANIFEST_NAME).write_text(
                json.dumps(old_manifest), encoding="utf-8"
            )

            stage = final / ".assembly-stage-test"
            stage.mkdir()
            new = stage / "assembled.stl"
            new.write_bytes(b"new")
            new_manifest = stage / assembly_review.MANIFEST_NAME
            new_manifest.write_text("{}", encoding="utf-8")
            names = {"assembled.stl", assembly_review.MANIFEST_NAME}

            backup = assembly_review.install_review_set(stage, final, names)
            self.assertEqual((final / "assembled.stl").read_bytes(), b"new")
            assembly_review.rollback_review_set(final, backup, names)
            self.assertEqual((final / "assembled.stl").read_bytes(), b"old")
            self.assertEqual(printable.read_bytes(), b"printable")

    def test_complete_build_promotion_moves_nested_directories(self):
        with tempfile.TemporaryDirectory() as temporary:
            final = Path(temporary)
            (final / "old_flat.stl").write_bytes(b"old")
            stage_root = final / ".build-stage-test"
            staged = stage_root / "artifacts"
            (staged / "stl").mkdir(parents=True)
            (staged / "stl" / "part.stl").write_bytes(b"new")
            backup = scad_build_all.install_artifacts(staged, final, stage_root)
            self.assertEqual((final / "stl" / "part.stl").read_bytes(), b"new")
            self.assertFalse((final / "old_flat.stl").exists())
            scad_build_all.rollback_install(final, stage_root, backup)
            self.assertTrue((final / "old_flat.stl").exists())
            self.assertFalse((final / "stl").exists())

    def test_complete_build_promotion_can_restore_previous_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            final = Path(temporary)
            previous = final / "previous.stl"
            previous.write_bytes(b"previous")
            stage_root = final / ".build-stage-test"
            staged = stage_root / "artifacts"
            staged.mkdir(parents=True)
            (staged / "replacement.stl").write_bytes(b"replacement")

            backup = scad_build_all.install_artifacts(staged, final, stage_root)
            self.assertFalse(previous.exists())
            self.assertEqual((final / "replacement.stl").read_bytes(), b"replacement")
            scad_build_all.rollback_install(final, stage_root, backup)
            self.assertEqual(previous.read_bytes(), b"previous")
            self.assertFalse((final / "replacement.stl").exists())


if __name__ == "__main__":
    unittest.main()
