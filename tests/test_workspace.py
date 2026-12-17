import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("gamebench", Path(__file__).resolve().parents[1] / "scripts/gamebench.py")
gb = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gb)


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "测试工位"
        gb.initialize(self.root, "测试游戏")

    def documents(self, payload=b"original\r\n"):
        (self.root / "docs/old.md").write_bytes(payload)
        (self.root / "docs/current.md").write_text("current", encoding="utf-8")

    def register(self, after="2000-01-01"):
        self.documents()
        data = gb.load(self.root)
        gb.retire(self.root, data, "docs/old.md", "docs/current.md", after)
        return data

    def cli(self, *args):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return gb.main([*args, "--root", str(self.root)])

    def test_initialization_is_self_contained(self):
        self.assertTrue(gb.check(self.root, gb.load(self.root))["ok"])
        self.assertTrue((self.root / "scripts/stable/gamebench.py").is_file())

    def test_layout_and_trash_command(self):
        self.assertTrue((self.root / "docs/work/templates/task.md").is_file())
        self.register()
        self.assertEqual(self.cli("trash", "--apply"), 0)
        entry = gb.load(self.root)["archives"][0]
        self.assertTrue(entry["archive"].startswith("trash/"))
        self.assertEqual(self.cli("restore", entry["id"]), 0)
        self.assertEqual((self.root / "docs/old.md").read_bytes(), b"original\r\n")

    def test_legacy_paths_restore(self):
        data = self.register()
        data.pop("layout_version")
        for name in ("project.md", "decisions.md"):
            (self.root / "docs/core" / name).rename(self.root / "docs" / name)
        (self.root / "scripts/stable/gamebench.py").rename(self.root / "scripts/gamebench.py")
        entry = gb.archive(self.root, data, True)["archived"][0]
        legacy_path = "docs/archive/example/old.md"
        (self.root / legacy_path).parent.mkdir(parents=True)
        (self.root / entry["archive"]).rename(self.root / legacy_path)
        entry["archive"] = legacy_path
        gb.atomic_write(self.root / entry["source"], gb.stub_text(entry))
        gb.save(self.root, data, "legacy")
        self.assertEqual(self.cli("check"), 0)
        self.assertEqual(self.cli("restore", entry["id"]), 0)
        self.assertEqual((self.root / "docs/old.md").read_bytes(), b"original\r\n")

    def test_initialization_preserves_existing_target(self):
        sentinel = self.root / "keep.txt"
        sentinel.write_text("keep")
        with self.assertRaises(ValueError):
            gb.initialize(self.root, "another")
        self.assertEqual(sentinel.read_text(), "keep")

    def test_status_revision_and_evidence(self):
        self.assertEqual(self.cli("status", "update", "--expected-revision", "1", "--goal", "切片", "--evidence", "实测"), 0)
        self.assertEqual(gb.load(self.root)["revision"], 2)
        self.assertEqual(self.cli("status", "update", "--expected-revision", "1", "--goal", "过期", "--evidence", "旧窗口"), 1)
        self.assertEqual(gb.load(self.root)["status"]["goal"], "切片")
        self.assertEqual(self.cli("status", "update", "--expected-revision", "2", "--goal", "缺依据"), 1)

    def test_stale_view_repair(self):
        (self.root / "docs/status.md").write_text("stale")
        self.assertFalse(gb.check(self.root, gb.load(self.root))["ok"])
        self.assertEqual(self.cli("status", "render"), 0)
        self.assertTrue(gb.check(self.root, gb.load(self.root))["ok"])

    def test_only_registered_due_documents_are_archived(self):
        data = self.register("2999-01-01")
        self.assertEqual(gb.archive(self.root, data, False)["candidates"], [])
        self.assertEqual((self.root / "docs/old.md").read_bytes(), b"original\r\n")

    def test_dry_run_archive_restore_and_repeat_preserve_bytes(self):
        data = self.register()
        self.assertEqual(len(gb.archive(self.root, data, False)["candidates"]), 1)
        self.assertEqual(data["archives"], [])
        entry = gb.archive(self.root, data, True)["archived"][0]
        self.assertEqual((self.root / entry["archive"]).read_bytes(), b"original\r\n")
        self.assertIn("current.md", (self.root / "docs/old.md").read_text(encoding="utf-8"))
        self.assertTrue(gb.check(self.root, data)["ok"])
        self.assertEqual(gb.archive(self.root, data, True)["archived"], [])
        gb.restore(self.root, data, entry["id"])
        self.assertEqual((self.root / "docs/old.md").read_bytes(), b"original\r\n")
        self.assertTrue(gb.restore(self.root, data, entry["id"])["already_restored"])
        self.assertEqual(gb.archive(self.root, data, True)["archived"], [])

    def test_modified_source_blocks_archive(self):
        data = self.register()
        (self.root / "docs/old.md").write_text("new edits")
        with self.assertRaises(ValueError):
            gb.archive(self.root, data, True)
        self.assertEqual(data["archives"], [])

    def test_missing_replacement_blocks_archive(self):
        data = self.register()
        (self.root / "docs/current.md").unlink()
        with self.assertRaises(ValueError):
            gb.archive(self.root, data, True)

    def test_restore_preserves_new_source_content(self):
        data = self.register()
        entry = gb.archive(self.root, data, True)["archived"][0]
        (self.root / "docs/old.md").write_text("new content")
        with self.assertRaises(ValueError):
            gb.restore(self.root, data, entry["id"])
        self.assertEqual((self.root / "docs/old.md").read_text(), "new content")

    def test_tampered_archive_blocks_restore(self):
        data = self.register()
        entry = gb.archive(self.root, data, True)["archived"][0]
        (self.root / entry["archive"]).write_text("corrupt")
        with self.assertRaises(ValueError):
            gb.restore(self.root, data, entry["id"])
        self.assertFalse(gb.check(self.root, data)["ok"])

    def test_pending_archive_is_recoverable(self):
        data = self.register()
        original_write = gb.atomic_write

        def fail_on_stub(path, text):
            if path == self.root / "docs/old.md":
                raise OSError("simulated interruption")
            original_write(path, text)

        with patch.object(gb, "atomic_write", side_effect=fail_on_stub):
            with self.assertRaises(OSError):
                gb.archive(self.root, data, True)
        data = gb.load(self.root)
        entry = data["archives"][0]
        self.assertEqual(entry["state"], "pending")
        self.assertFalse(gb.check(self.root, data)["ok"])
        gb.restore(self.root, data, entry["id"])
        self.assertTrue(gb.check(self.root, data)["ok"])

    def test_pending_after_stub_commit_is_recoverable(self):
        data = self.register()
        original_save = gb.save

        def fail_on_commit(root, data, action):
            if action == "archive":
                raise OSError("simulated interruption")
            original_save(root, data, action)

        with patch.object(gb, "save", side_effect=fail_on_commit):
            with self.assertRaises(OSError):
                gb.archive(self.root, data, True)
        data = gb.load(self.root)
        report = gb.check(self.root, data)
        self.assertFalse(report["ok"])
        self.assertIn(data["archives"][0]["id"], " ".join(report["problems"]))
        gb.restore(self.root, data, data["archives"][0]["id"])
        self.assertEqual((self.root / "docs/old.md").read_bytes(), b"original\r\n")

    def test_path_escape_is_rejected(self):
        for path in ("../outside.md", "/outside.md", "docs/../../outside.md"):
            with self.assertRaises(ValueError):
                gb.safe_path(self.root, path)

    def test_noncanonical_root_is_normalized_for_containment(self):
        alias = self.root / "docs" / ".."
        self.assertEqual(gb.safe_path(alias, "workspace.json").resolve(), (self.root / "workspace.json").resolve())

    def test_symlink_is_rejected(self):
        link = self.root / "docs/link"
        try:
            link.symlink_to(self.root / "logs", target_is_directory=True)
        except OSError:
            self.skipTest("Symlink creation requires platform permission")
        with self.assertRaises(ValueError):
            gb.safe_path(self.root, "docs/link/file.md")

    def test_lock_conflict(self):
        with gb.lock(self.root):
            self.assertEqual(self.cli("status", "show"), 1)
        self.assertFalse((self.root / ".gamebench.lock").exists())

    def test_common_entrypoints_and_replacement_chains_rejected(self):
        data = self.register()
        (self.root / "docs/newest.md").write_text("newest")
        with self.assertRaises(ValueError):
            gb.retire(self.root, data, "docs/status.md", "docs/current.md", "2000-01-01")
        with self.assertRaises(ValueError):
            gb.retire(self.root, data, "docs/current.md", "docs/newest.md", "2000-01-01")

    def test_status_event_has_snapshot(self):
        self.cli("status", "update", "--expected-revision", "1", "--phase", "原型", "--evidence", "已确认")
        events = [json.loads(line) for line in (self.root / "logs/events.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(events[-1]["status"]["phase"], "原型")
        self.assertEqual(events[-1]["revision"], 2)


if __name__ == "__main__":
    unittest.main()
