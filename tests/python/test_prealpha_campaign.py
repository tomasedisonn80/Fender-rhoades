"""Read-only campaign validation with synthetic temporary fixtures only."""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "rhodes_prealpha_campaign", ROOT / "tools/validate_prealpha_campaign.py")
assert SPEC and SPEC.loader
campaign = importlib.util.module_from_spec(SPEC)
with patch("argparse.ArgumentParser.parse_args", side_effect=AssertionError("CLI ran on import")):
    SPEC.loader.exec_module(campaign)


class PrealphaCampaignTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.ledger = self.root / campaign.LEDGER
        self.ledger.parent.mkdir()
        (self.ledger.parent / "state.json").write_text("unrelated fixture\n", encoding="utf-8")
        self.data = self.fixture(2, completed=1)
        self.write(self.data)

    def fixture(self, count=0, *, completed=0):
        data = {"schema_version": 1, "campaign_id": "prealpha-20261201", "task_id": "HOST-005",
                "requested_agents": 100, "max_concurrent_workers": 3,
                "starting_commit": "a" * 40, "agents": []}
        for number in range(1, count + 1):
            report = f"docs/agents/prealpha-20261201/{number:03d}-synthetic-fixture.md"
            digest = None
            if number <= completed:
                content = f"# Synthetic fixture {number}\nNot an actual agent report.\n".encode()
                path = self.root / report
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
                digest = hashlib.sha256(content).hexdigest()
            data["agents"].append({
                "number": number, "agent_name": f"/root/a{number:03d}_synthetic_fixture",
                "scope": "Synthetic temporary fixture; no actual worker execution.",
                "status": "completed" if number <= completed else "running",
                "report": report, "report_sha256": digest})
        return data

    def write(self, data):
        self.ledger.write_text(json.dumps(data) + "\n", encoding="utf-8")

    def snapshot(self):
        contents = {}
        for path in self.root.rglob("*"):
            name = path.relative_to(self.root).as_posix()
            if path.is_symlink():
                contents[name] = ("symlink", str(path.readlink()))
            elif path.is_file():
                contents[name] = ("file", path.read_bytes(), path.stat().st_mtime_ns)
            elif path.is_dir():
                contents[name] = ("directory", path.stat().st_mtime_ns)
            else:
                contents[name] = ("special", path.lstat().st_mode)
        return contents

    def cli(self, *arguments, error=None):
        before = self.snapshot()
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = campaign.main(["--root", str(self.root), *arguments])
        self.assertEqual(self.snapshot(), before, "validator modified its input tree")
        if error is None:
            self.assertEqual((code, stderr.getvalue()), (0, ""), stdout.getvalue())
        else:
            self.assertEqual(code, 1, stdout.getvalue())
            self.assertEqual(stdout.getvalue(), "")
            self.assertIn(error, stderr.getvalue())
        return stdout.getvalue()

    def symlink(self, path, target, *, directory=False):
        try:
            path.symlink_to(target, target_is_directory=directory)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlink creation unavailable: {exc}")

    def test_partial_summary_and_running_report_not_created(self):
        summary = json.loads(self.cli("--json"))
        self.assertEqual((summary["recorded_agents"], summary["completed_agents"],
                          summary["running_agents"], summary["status"]), (2, 1, 1, "in_progress"))
        self.assertIn("cannot attest actual agent spawning", summary["limitation"])
        self.assertIn("coordinator must verify the agent tool record", summary["limitation"])
        self.assertFalse((self.root / self.data["agents"][1]["report"]).exists())
        self.assertIn("2/100 recorded agents; 1/100 completed reports; 1 running", self.cli())

    def test_zero_actual_workers_is_valid_partial_but_not_complete(self):
        self.write(self.fixture())
        self.assertEqual(json.loads(self.cli("--json"))["recorded_agents"], 0)
        self.cli("--require-complete", error="require exactly 100 completed")

    def test_complete_gate_requires_one_hundred_completed_rows(self):
        for count, completed in ((99, 99), (100, 99)):
            with self.subTest(count=count, completed=completed):
                self.write(self.fixture(count, completed=completed))
                self.cli("--require-complete", error="require exactly 100 completed")
        self.write(self.fixture(100, completed=100))
        summary = json.loads(self.cli("--require-complete", "--json"))
        self.assertEqual((summary["completed_agents"], summary["running_agents"], summary["status"]),
                         (100, 0, "complete"))

    def test_concurrent_worker_count_is_bounded_without_placeholder_statuses(self):
        self.write(self.fixture(3))
        self.assertEqual(json.loads(self.cli("--json"))["running_agents"], 3)
        self.write(self.fixture(4))
        self.cli(error="running worker count exceeds")
        for status in ("pending", "planned", "done", None, []):
            with self.subTest(status=status):
                data = copy.deepcopy(self.data)
                data["agents"][1]["status"] = status
                self.write(data)
                self.cli(error="status must be running or completed")

    def test_exact_top_level_schema_and_integer_types(self):
        for field in self.data:
            with self.subTest(missing=field):
                data = copy.deepcopy(self.data)
                del data[field]
                self.write(data)
                self.cli(error="campaign fields")
        for data in (None, [], True, {**self.data, "unexpected": 1}):
            self.write(data)
            self.cli(error="campaign fields")
        for field in ("schema_version", "requested_agents", "max_concurrent_workers"):
            for value in (True, False, float(self.data[field]), str(self.data[field]), None, 0, 101):
                with self.subTest(field=field, value=value):
                    data = copy.deepcopy(self.data)
                    data[field] = value
                    self.write(data)
                    self.cli(error=f"invalid {field}")
        for field, value in (("campaign_id", "other"), ("campaign_id", None),
                             ("task_id", "HOST-004"), ("task_id", [])):
            data = copy.deepcopy(self.data)
            data[field] = value
            self.write(data)
            self.cli(error="incorrect campaign_id or task_id")

    def test_starting_commit_requires_lowercase_full_hash(self):
        for value in (None, True, 123, "a" * 39, "a" * 41, "A" * 40, "g" * 40, "a" * 40 + "\n"):
            with self.subTest(value=value):
                data = copy.deepcopy(self.data)
                data["starting_commit"] = value
                self.write(data)
                self.cli(error="starting_commit")

    def test_agents_shape_and_count_limit(self):
        for records in (None, {}, "workers", [self.data["agents"][0]] * 101):
            data = copy.deepcopy(self.data)
            data["agents"] = records
            self.write(data)
            self.cli(error="at most 100 actual workers")

    def test_exact_agent_fields_and_scope(self):
        for field in self.data["agents"][0]:
            data = copy.deepcopy(self.data)
            del data["agents"][0][field]
            self.write(data)
            self.cli(error="agent fields")
        for record in (None, [], True, {**self.data["agents"][0], "unexpected": 1}):
            data = copy.deepcopy(self.data)
            data["agents"][0] = record
            self.write(data)
            self.cli(error="agent fields")
        for scope in (None, [], "", " \n\t"):
            data = copy.deepcopy(self.data)
            data["agents"][0]["scope"] = scope
            self.write(data)
            self.cli(error="scope must be a nonempty string")

    def test_numbers_cannot_repeat_skip_reorder_or_coerce(self):
        for number in (True, False, 1.0, "1", None, 0, 2, 101):
            data = copy.deepcopy(self.data)
            data["agents"][0]["number"] = number
            self.write(data)
            self.cli(error="ordered contiguously")
        for records in ([self.data["agents"][0], self.data["agents"][0]],
                        list(reversed(self.data["agents"])), [self.data["agents"][1]]):
            data = copy.deepcopy(self.data)
            data["agents"] = records
            self.write(data)
            self.cli(error="ordered contiguously")

    def test_agent_names_are_unique_and_number_scoped(self):
        for value in (None, True, [], "/root/a001_", "/root/a001_bad-name", "/root/a002_wrong",
                      "/root/a001_worker/child", "/root/a001_../other", "/root/a001_name\n"):
            data = copy.deepcopy(self.data)
            data["agents"][0]["agent_name"] = value
            self.write(data)
            self.cli(error="agent_name")
        data = copy.deepcopy(self.data)
        data["agents"][1]["agent_name"] = data["agents"][0]["agent_name"]
        self.write(data)
        self.cli(error="duplicate agent_name")

    def test_report_paths_reject_escape_wrong_number_normalization_and_duplicates(self):
        for value in (None, [], "../report.md", "/tmp/report.md", "C:/report.md", "C:\\report.md",
                      "docs/agents/prealpha-20261201/001-../report.md",
                      "docs//agents/prealpha-20261201/001-fixture.md",
                      "docs/agents/prealpha-20261201/./001-fixture.md",
                      "docs/agents/prealpha-20261201/002-fixture.md",
                      "docs/agents/prealpha-20261201/001-fixture.md\n",
                      "docs/agents/elsewhere/001-fixture.md"):
            data = copy.deepcopy(self.data)
            data["agents"][0]["report"] = value
            self.write(data)
            self.cli(error="report path")
        data = copy.deepcopy(self.data)
        data["agents"][1]["report"] = data["agents"][0]["report"]
        self.write(data)
        self.cli(error="duplicate report path")

    def test_running_digest_must_be_null_and_completed_digest_must_be_valid(self):
        for value in (False, "", "a" * 64):
            data = copy.deepcopy(self.data)
            data["agents"][1]["report_sha256"] = value
            self.write(data)
            self.cli(error="running report_sha256 must be null")
        for value in (None, True, 123, "a" * 63, "a" * 65, "A" * 64, "g" * 64):
            data = copy.deepcopy(self.data)
            data["agents"][0]["report_sha256"] = value
            self.write(data)
            self.cli(error="invalid completed report_sha256")

    def test_missing_and_tampered_completed_reports_fail_without_repair(self):
        report = self.root / self.data["agents"][0]["report"]
        original = report.read_bytes()
        report.write_bytes(original.replace(b"Synthetic", b"synthetic"))
        self.cli(error="report SHA256 mismatch")
        report.unlink()
        self.cli(error="missing regular file")
        report.mkdir()
        self.cli(error="report path is not a regular file")

    def test_missing_malformed_duplicate_nonfinite_and_non_utf8_ledgers_fail(self):
        self.ledger.unlink()
        self.cli(error="missing regular file")
        duplicate_nested = json.dumps(self.data).replace('"number": 1,', '"number": 1, "number": 1,')
        cases = [(b"{", "campaign error"), (b"\xff", "campaign error"),
                 (b'{"schema_version": 1, "schema_version": 1}', "duplicate JSON key"),
                 (duplicate_nested.encode(), "duplicate JSON key")]
        cases.extend((json.dumps(self.data).replace('"requested_agents": 100',
                                                  f'"requested_agents": {value}').encode(), "nonfinite")
                     for value in ("NaN", "Infinity", "-Infinity", "1e400", "-1e400"))
        for content, error in cases:
            with self.subTest(content=content):
                self.ledger.write_bytes(content)
                self.cli(error=error)

    def test_ledger_override_and_unsafe_override_paths(self):
        relative = "alternate/campaign.json"
        alternate = self.root / relative
        alternate.parent.mkdir()
        self.ledger.rename(alternate)
        self.assertEqual(json.loads(self.cli("--ledger", relative, "--json"))["recorded_agents"], 2)
        for value in (".", "../campaign.json", str(alternate), "alternate/./campaign.json",
                      "alternate//campaign.json", "alternate\\campaign.json", "C:campaign.json",
                      "alternate/campaign.json\n", "alternate/campaign.json\0"):
            with self.subTest(value=value):
                self.cli("--ledger", value, error="unsafe path")

    def test_symlinked_report_file_is_rejected(self):
        report = self.root / self.data["agents"][0]["report"]
        target = self.root / "target.md"
        report.rename(target)
        self.symlink(report, target)
        self.cli(error="symlink path component")

    def test_dangling_running_report_symlink_is_rejected(self):
        report = self.root / self.data["agents"][1]["report"]
        self.symlink(report, self.root / "missing.md")
        self.cli(error="symlink path component")

    def test_symlinked_report_directory_is_rejected(self):
        directory = self.root / campaign.REPORTS
        target = self.root / "outside-reports"
        directory.rename(target)
        self.symlink(directory, target, directory=True)
        self.cli(error="symlink path component")

    def test_symlinked_ledger_and_parent_directory_are_rejected(self):
        target = self.root / "ledger.json"
        self.ledger.rename(target)
        self.symlink(self.ledger, target)
        self.cli(error="symlink path component")
        self.ledger.unlink()
        target.rename(self.ledger)
        project = self.ledger.parent
        moved = self.root / "moved-project"
        project.rename(moved)
        self.symlink(project, moved, directory=True)
        self.cli(error="symlink path component")

    def test_running_report_cannot_use_non_directory_ancestor(self):
        self.write(self.fixture(1))
        directory = self.root / campaign.REPORTS
        for report in directory.iterdir():
            report.unlink()
        directory.rmdir()
        directory.write_text("not a directory", encoding="utf-8")
        self.cli(error="non-directory path component")

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO fixtures require POSIX")
    def test_special_files_are_rejected_before_reading(self):
        report = self.root / self.data["agents"][0]["report"]
        report.unlink()
        os.mkfifo(report)
        self.cli(error="report path is not a regular file")
        report.unlink()
        self.ledger.unlink()
        os.mkfifo(self.ledger)
        self.cli(error="missing regular file")

    def test_oversized_inputs_are_rejected(self):
        with patch.object(campaign, "MAX_LEDGER_BYTES", 1):
            self.cli(error="file exceeds 1-byte limit")
        with patch.object(campaign, "MAX_REPORT_BYTES", 1):
            self.cli(error="file exceeds 1-byte limit")

    def test_invalid_roots_and_directory_ledger_are_rejected(self):
        self.cli("--root", str(self.root / "missing"), error="campaign error")
        self.cli("--root", str(self.ledger), error="root is not a directory")
        self.ledger.unlink()
        self.ledger.mkdir()
        self.cli(error="missing regular file")

    def test_cli_entry_point_from_an_unrelated_working_directory(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools/validate_prealpha_campaign.py"),
                                 "--root", str(self.root), "--json"],
                                cwd=self.root, text=True, capture_output=True, check=False)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(json.loads(result.stdout)["recorded_agents"], 2)


if __name__ == "__main__":
    unittest.main()
