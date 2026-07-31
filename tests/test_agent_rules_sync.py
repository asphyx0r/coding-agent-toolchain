import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path


SCRIPT_PATH = (
    Path(__file__).resolve().parents[1] / "tools" / "agent-rules-sync.py"
)
SPEC = importlib.util.spec_from_file_location("agent_rules_sync", SCRIPT_PATH)
SYNC = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(SYNC)


class AgentRulesSyncTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        self.target = self.root / "target"
        self.backups = self.root / "backups"
        self.init_repository(self.source)
        self.init_repository(self.target)
        for index, relative_path in enumerate(SYNC.RULE_PATHS):
            (self.source / relative_path).write_text(
                f"# Rule {index}\n\nCanonical content.\n",
                encoding="utf-8",
            )
        self.commit_all(self.source, "add source rules")
        self.run_git(self.source, "tag", "v1.2.3")

    def tearDown(self):
        self.temporary.cleanup()

    def run_git(self, root, *arguments):
        return subprocess.run(
            ("git", "-C", str(root), *arguments),
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def init_repository(self, root):
        root.mkdir()
        self.run_git(root, "init")
        self.run_git(root, "config", "user.name", "Test User")
        self.run_git(root, "config", "user.email", "test@example.invalid")
        self.run_git(
            root,
            "remote",
            "add",
            "origin",
            "git@github.com:test/rules.git",
        )
        (root / ".gitkeep").write_text("", encoding="utf-8")
        self.commit_all(root, "initialize repository")

    def commit_all(self, root, message):
        self.run_git(root, "add", ".")
        self.run_git(root, "commit", "-m", message)

    def apply(self):
        plan = SYNC.build_plan(self.source, self.target)
        return SYNC.apply_plan(self.target, self.backups, plan)

    def test_apply_updates_only_rules_and_provenance(self):
        unrelated = self.target / "README.md"
        unrelated.write_text("keep\n", encoding="utf-8")
        self.commit_all(self.target, "add readme")

        backup = self.apply()

        self.assertIsNotNone(backup)
        self.assertEqual(unrelated.read_text(encoding="utf-8"), "keep\n")
        for relative_path in SYNC.RULE_PATHS:
            self.assertEqual(
                SYNC.canonical_digest(
                    (self.target / relative_path).read_bytes(),
                    relative_path,
                ),
                SYNC.canonical_digest(
                    (self.source / relative_path).read_bytes(),
                    relative_path,
                ),
            )
        provenance = json.loads(
            (self.target / SYNC.PROVENANCE_PATH).read_text(encoding="utf-8")
        )
        self.assertEqual(provenance["agentRules"]["ref"], "v1.2.3")
        with zipfile.ZipFile(backup) as archive:
            self.assertIn("_backup.json", archive.namelist())

    def test_plan_ignores_line_ending_and_final_newline_differences(self):
        for relative_path in SYNC.RULE_PATHS:
            source_text = (self.source / relative_path).read_text(encoding="utf-8")
            target_text = source_text.rstrip("\n").replace("\n", "\r\n")
            (self.target / relative_path).write_bytes(target_text.encode("utf-8"))
        source_metadata, _ = SYNC.inspect_source(self.source)
        provenance = SYNC.build_provenance({}, source_metadata)
        (self.target / SYNC.PROVENANCE_PATH).write_text(
            json.dumps(provenance),
            encoding="utf-8",
        )
        self.commit_all(self.target, "add normalized rules")

        plan = SYNC.build_plan(self.source, self.target)

        self.assertEqual(plan["summary"]["changed"], 0)

    def test_apply_preserves_starter_provenance(self):
        provenance = {
            "schemaVersion": 2,
            "starterKit": {"ref": "v2.1.4", "commit": "a" * 40},
            "agentRules": {"ref": "v1.0.0"},
        }
        (self.target / SYNC.PROVENANCE_PATH).write_text(
            json.dumps(provenance),
            encoding="utf-8",
        )
        self.commit_all(self.target, "add provenance")

        self.apply()

        updated = json.loads(
            (self.target / SYNC.PROVENANCE_PATH).read_text(encoding="utf-8")
        )
        self.assertEqual(updated["starterKit"], provenance["starterKit"])
        self.assertEqual(updated["agentRules"]["ref"], "v1.2.3")

    def test_dirty_target_blocks_apply(self):
        (self.target / "local.txt").write_text("dirty\n", encoding="utf-8")
        plan = SYNC.build_plan(self.source, self.target)

        with self.assertRaisesRegex(SYNC.SyncError, "not applicable"):
            SYNC.apply_plan(self.target, self.backups, plan)

        self.assertFalse((self.target / SYNC.PROVENANCE_PATH).exists())

    def test_source_rule_modification_is_rejected(self):
        (self.source / SYNC.RULE_PATHS[0]).write_text(
            "modified\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(SYNC.SyncError, "must match"):
            SYNC.build_plan(self.source, self.target)

    def test_source_without_exact_semver_tag_is_rejected(self):
        self.run_git(self.source, "tag", "-d", "v1.2.3")

        with self.assertRaises(SYNC.SyncError):
            SYNC.build_plan(self.source, self.target)

    def test_dry_run_does_not_write_or_create_backup(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            exit_code = SYNC.main(
                [
                    "--dry-run",
                    "apply",
                    "--source",
                    str(self.source),
                    "--target",
                    str(self.target),
                    "--backup-directory",
                    str(self.backups),
                ]
            )

        self.assertEqual(exit_code, 0, stderr.getvalue())
        self.assertFalse((self.target / SYNC.PROVENANCE_PATH).exists())
        self.assertFalse(self.backups.exists())
        self.assertGreater(json.loads(stdout.getvalue())["summary"]["changed"], 0)

    def test_check_returns_one_for_drift_and_zero_after_apply(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(
                SYNC.main(
                    [
                        "check",
                        "--source",
                        str(self.source),
                        "--target",
                        str(self.target),
                    ]
                ),
                1,
            )
        self.apply()
        self.commit_all(self.target, "synchronize rules")

        with redirect_stdout(io.StringIO()):
            self.assertEqual(
                SYNC.main(
                    [
                        "check",
                        "--source",
                        str(self.source),
                        "--target",
                        str(self.target),
                    ]
                ),
                0,
            )


if __name__ == "__main__":
    unittest.main()
