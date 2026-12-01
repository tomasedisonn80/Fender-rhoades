"""Pre-alpha orchestration checks; subprocesses are mocked, no native builds run."""
from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/build_prealpha.py"
SPEC = importlib.util.spec_from_file_location("build_prealpha", SCRIPT)
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


class PrealphaBuildTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="rhodes build helper ")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source with spaces"
        self.sdk = self.root / "SDK with spaces & symbols"
        self.build = self.root / "build with spaces & symbols"
        self.output = self.root / "packages with spaces & symbols"
        self.source.mkdir()
        self.sdk.mkdir()
        for relative in builder.SOURCE_FILES:
            self.write(relative, f"Synthetic input: {relative}\n".encode())
        for relative in builder.SOURCE_DIRECTORIES:
            self.write(f"{relative}/fixture.txt", f"Synthetic input in {relative}\n".encode())
        self.write("demos/prealpha-demo.mid", b"Synthetic MIDI demo input\n")
        self.write("demos/README.md", b"Synthetic demo instructions\n")
        self.addCleanup(patch.stopall)
        patch.object(builder, "ROOT", self.source).start()
        patch.object(builder.platform, "system", return_value="Linux").start()
        patch.object(builder.platform, "machine", return_value="x86_64").start()
        patch.dict(builder.os.environ, {"CMAKE_GENERATOR": ""}).start()

    def write(self, relative: str, contents: bytes) -> Path:
        path = self.source / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
        return path

    def arguments(self, *extra: str) -> list[str]:
        return ["--sdk-root", str(self.sdk), "--build-dir", str(self.build),
                "--output-dir", str(self.output), *extra]

    def invoke(self, *extra: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = builder.main(self.arguments(*extra))
        return result, stdout.getvalue(), stderr.getvalue()

    def dry_plan(self, *extra: str) -> dict:
        result, stdout, stderr = self.invoke("--dry-run", *extra)
        self.assertEqual(result, 0, stderr)
        return json.loads(stdout)

    def only_evidence(self) -> Path:
        runs = list((self.build / "prealpha-runs").iterdir())
        self.assertEqual(len(runs), 1)
        return runs[0]

    def summary(self) -> dict:
        return json.loads((self.only_evidence() / "summary.json").read_text())

    @staticmethod
    def successful_command(argv, **kwargs):
        kwargs["stdout"].write("Synthetic mocked command output; no native execution.\n")
        return subprocess.CompletedProcess(argv, 0)

    def cache(self, generator="Ninja", source=None, extra="") -> None:
        self.build.mkdir(exist_ok=True)
        (self.build / "CMakeCache.txt").write_text(
            f"CMAKE_HOME_DIRECTORY:INTERNAL={source or self.source}\n"
            f"CMAKE_GENERATOR:INTERNAL={generator}\n{extra}", encoding="utf-8")

    def test_dry_run_has_exact_arrays_and_no_processes_or_writes(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        # Even an unavailable SDK can be used to preview a plan.
        self.sdk.rmdir()
        with patch.object(builder.subprocess, "run") as run, \
                patch.object(builder.Path, "mkdir", side_effect=AssertionError("Dry run wrote a directory")), \
                patch.object(builder, "source_snapshot", side_effect=AssertionError("Dry run claimed source evidence")):
            plan = self.dry_plan()
        run.assert_not_called()
        self.assertEqual(plan["execution"], "planned-only")
        self.assertTrue(plan["dry_run"])
        self.assertEqual([item["stage"] for item in plan["commands"]],
                         ["starter-presets", "prealpha-demo", "configure", "build-all",
                          "build-vst3-checks", "ctest", "package"])
        self.assertEqual(plan["commands"][1]["argv"],
                         [sys.executable, str(self.source / "tools/generate_prealpha_demo.py"), "--check"])
        self.assertTrue(all(isinstance(arg, str) for item in plan["commands"] for arg in item["argv"]))
        self.assertFalse(self.build.exists())
        self.assertFalse(self.output.exists())
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.assertNotIn("source_hashes", plan)

    def test_success_builds_all_and_checks_then_full_ctest_before_packaging(self):
        with patch.object(builder.subprocess, "run", side_effect=self.successful_command) as run:
            result, stdout, stderr = self.invoke("--jobs", "3")
        self.assertEqual(result, 0, stderr)
        self.assertEqual(run.call_count, 7)
        evidence = self.only_evidence()
        plan = json.loads((evidence / "plan.json").read_text())
        self.assertFalse(plan["dry_run"])
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(commands, [item["argv"] for item in plan["commands"]])
        for call in run.call_args_list:
            self.assertIsInstance(call.args[0], list)
            self.assertEqual(call.kwargs["cwd"], str(self.source))
            self.assertFalse(call.kwargs["shell"])
            self.assertFalse(call.kwargs["check"])
            self.assertEqual(call.kwargs["stderr"], subprocess.STDOUT)
        self.assertEqual(commands[0], [sys.executable, str(self.source / "tools/generate_starter_presets.py"), "--check"])
        self.assertEqual(commands[1], [sys.executable, str(self.source / "tools/generate_prealpha_demo.py"), "--check"])
        for flag in ("-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=ON", "-DRHODES_BUILD_VST3=ON",
                     "-DRHODES_BUILD_VST3_EDITOR=ON", "-DSMTG_CREATE_PLUGIN_LINK=OFF"):
            self.assertIn(flag, commands[2])
        self.assertIn(f"-DRHODES_VST3_SDK_ROOT={self.sdk}", commands[2])
        self.assertNotIn("--target", commands[3])
        self.assertEqual(commands[4][-2:], ["--target", "rhodes_vst3_checks"])
        self.assertEqual(commands[5][0], "ctest")
        self.assertIn("--no-tests=error", commands[5])
        self.assertEqual(commands[5][commands[5].index("--output-junit") + 1], str(evidence / "ctest.xml"))
        self.assertEqual(commands[5][commands[5].index("--output-log") + 1], str(evidence / "ctest.log"))
        self.assertFalse(set(("-R", "-E", "-L", "-LE", "--tests-regex", "--exclude-regex")) & set(commands[5]))
        self.assertEqual(commands[6][commands[6].index("--bundle-root") + 1], str(self.build / "VST3/Release"))
        self.assertEqual(commands[6][commands[6].index("--source-root") + 1], str(self.source))
        summary = self.summary()
        self.assertEqual(summary["status"], "passed")
        self.assertTrue(summary["source_unchanged"])
        self.assertEqual([entry["returncode"] for entry in summary["results"]], [0] * 7)
        self.assertEqual([entry["status"] for entry in summary["results"]], ["passed"] * 7)
        before = json.loads((evidence / "source-before.json").read_text())
        tested = json.loads((evidence / "source-after-tests.json").read_text())
        after = json.loads((evidence / "source-after.json").read_text())
        self.assertEqual(before["inventory_sha256"], tested["inventory_sha256"])
        self.assertEqual(tested["inventory_sha256"], after["inventory_sha256"])
        for relative in ("src/fixture.txt", "demos/prealpha-demo.mid", "demos/README.md"):
            recorded = next(item for item in before["files"] if item["path"] == relative)
            self.assertEqual(recorded["sha256"], hashlib.sha256((self.source / relative).read_bytes()).hexdigest())
        self.assertEqual(len(list(evidence.glob("[0-9][0-9]-*.json"))), 7)
        self.assertIn("packaging completed", stdout)

    def test_every_command_failure_stops_the_pipeline_and_records_result(self):
        for failed_index in range(7):
            with self.subTest(failed_index=failed_index):
                self.build = self.root / f"failed-stage-{failed_index}"
                calls = []

                def fail_one(argv, **kwargs):
                    calls.append(argv)
                    kwargs["stdout"].write("Simulated command result\n")
                    return subprocess.CompletedProcess(argv, 29 if len(calls) == failed_index + 1 else 0)

                with patch.object(builder.subprocess, "run", side_effect=fail_one):
                    result, stdout, stderr = self.invoke()
                self.assertEqual(result, 1)
                self.assertEqual(len(calls), failed_index + 1)
                if failed_index < 6:
                    self.assertFalse(any("package_prealpha.py" in arg for cmd in calls for arg in cmd))
                if failed_index == 1:
                    self.assertFalse(any(cmd[0] in ("cmake", "ctest") for cmd in calls))
                self.assertFalse(self.output.exists())
                summary = self.summary()
                self.assertEqual(summary["status"], "failed")
                self.assertEqual(summary["results"][-1]["returncode"], 29)
                self.assertEqual(summary["failed_stage"], summary["results"][-1]["stage"])
                self.assertIn("29", stderr)
                self.assertNotIn("packaging completed", stdout)

    def test_missing_executable_is_recorded_and_does_not_package(self):
        def missing_cmake(argv, **kwargs):
            if argv[0] == "cmake":
                raise FileNotFoundError("cmake missing in synthetic test")
            return self.successful_command(argv, **kwargs)

        with patch.object(builder.subprocess, "run", side_effect=missing_cmake) as run:
            result, _, stderr = self.invoke()
        self.assertEqual(result, 1)
        self.assertEqual(run.call_count, 3)
        self.assertEqual(self.summary()["failed_stage"], "configure")
        self.assertIsNone(self.summary()["results"][-1]["returncode"])
        self.assertIn("cmake missing", stderr)

    def test_interrupt_is_retained_and_stops_before_packaging(self):
        with patch.object(builder.subprocess, "run", side_effect=KeyboardInterrupt) as run:
            result, _, stderr = self.invoke()
        self.assertEqual(result, 130)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(self.summary()["results"][0]["status"], "interrupted")
        self.assertIn("Interrupted", stderr)

    def test_source_change_during_tests_blocks_packaging(self):
        for index, relative in enumerate(("src/fixture.txt", "demos/prealpha-demo.mid", "demos/README.md")):
            with self.subTest(relative=relative):
                self.build = self.root / f"changed-source-{index}"

                def mutate_source(argv, **kwargs):
                    if argv[0] == "ctest":
                        self.write(relative, b"Changed after the simulated build\n")
                    return self.successful_command(argv, **kwargs)

                with patch.object(builder.subprocess, "run", side_effect=mutate_source) as run:
                    result, _, stderr = self.invoke()
                self.assertEqual(result, 1)
                self.assertEqual(run.call_count, 6)
                self.assertEqual(self.summary()["failed_stage"], "source-consistency")
                self.assertFalse(self.summary()["source_unchanged"])
                self.assertIn("packaging was not started", stderr)

    def test_final_snapshot_errors_retain_failed_verdict_and_published_outputs(self):
        original_snapshot = builder.source_snapshot
        failures = (builder.BuildError("Synthetic final snapshot rejected"),
                    OSError("Synthetic final snapshot unavailable"), KeyboardInterrupt())
        for index, failure in enumerate(failures):
            with self.subTest(failure=type(failure).__name__):
                self.build = self.root / f"snapshot-error-build-{index}"
                self.output = self.root / f"snapshot-error-output-{index}"
                self.output.mkdir()
                historical = self.output / "historical-package.marker"
                historical.write_bytes(b"Synthetic historical output; preserve unchanged\n")
                published = self.output / "new-package.marker"

                def publish_marker(argv, **kwargs):
                    if str(self.source / "tools/package_prealpha.py") in argv:
                        published.write_bytes(b"Synthetic package output, not a native bundle\n")
                    return self.successful_command(argv, **kwargs)

                def fail_final_snapshot(source):
                    if snapshot.call_count == 3:
                        raise failure
                    return original_snapshot(source)

                with patch.object(builder.subprocess, "run", side_effect=publish_marker) as run, \
                        patch.object(builder, "source_snapshot", side_effect=fail_final_snapshot) as snapshot:
                    result, stdout, stderr = self.invoke()
                interrupted = isinstance(failure, KeyboardInterrupt)
                self.assertEqual(result, 130 if interrupted else 1)
                self.assertEqual(run.call_count, 7)
                self.assertEqual(snapshot.call_count, 3)
                summary = self.summary()
                self.assertEqual(summary["status"], "failed")
                self.assertEqual(summary["failed_stage"], "source-snapshot")
                self.assertIsNone(summary["source_unchanged"])
                self.assertEqual(summary["error"], summary["source_snapshot_error"])
                self.assertIn("Interrupted" if interrupted else str(failure), summary["error"])
                if interrupted:
                    self.assertIn("source verification unavailable", summary["error"])
                self.assertIn(summary["error"], stderr)
                self.assertIn("finished_utc", summary)
                self.assertEqual([entry["status"] for entry in summary["results"]], ["passed"] * 7)
                evidence = self.only_evidence()
                self.assertTrue((evidence / "source-before.json").is_file())
                self.assertTrue((evidence / "source-after-tests.json").is_file())
                self.assertFalse((evidence / "source-after.json").exists())
                self.assertEqual(json.loads((evidence / "07-package.json").read_text())["status"], "passed")
                self.assertEqual(historical.read_bytes(), b"Synthetic historical output; preserve unchanged\n")
                self.assertEqual(published.read_bytes(), b"Synthetic package output, not a native bundle\n")
                self.assertNotIn("packaging completed", stdout)

    def test_final_snapshot_error_preserves_earlier_command_failure(self):
        original_snapshot = builder.source_snapshot
        for index, failure in enumerate((OSError("Synthetic snapshot unavailable"), KeyboardInterrupt())):
            with self.subTest(failure=type(failure).__name__):
                self.build = self.root / f"earlier-failure-{index}"

                def fail_final_snapshot(source):
                    if snapshot.call_count == 2:
                        raise failure
                    return original_snapshot(source)

                with patch.object(builder.subprocess, "run", return_value=subprocess.CompletedProcess([], 29)) as run, \
                        patch.object(builder, "source_snapshot", side_effect=fail_final_snapshot) as snapshot:
                    result, stdout, stderr = self.invoke()
                self.assertEqual(result, 130 if isinstance(failure, KeyboardInterrupt) else 1)
                self.assertEqual(run.call_count, 1)
                summary = self.summary()
                self.assertEqual(summary["status"], "failed")
                self.assertEqual(summary["failed_stage"], "starter-presets")
                self.assertIn("Command returned 29", summary["error"])
                self.assertIn("29", stderr)
                self.assertIsNone(summary["source_unchanged"])
                self.assertIn("Interrupted" if isinstance(failure, KeyboardInterrupt) else str(failure),
                              summary["source_snapshot_error"])
                self.assertEqual(summary["results"][0]["returncode"], 29)
                self.assertFalse(self.output.exists())
                self.assertNotIn("packaging completed", stdout)

    def test_source_change_during_packaging_retains_failed_verdict_and_output(self):
        published = self.output / "new-package.marker"

        def mutate_during_package(argv, **kwargs):
            if str(self.source / "tools/package_prealpha.py") in argv:
                self.output.mkdir()
                published.write_bytes(b"Synthetic package output, not a native bundle\n")
                self.write("demos/prealpha-demo.mid", b"Changed during synthetic packaging\n")
            return self.successful_command(argv, **kwargs)

        with patch.object(builder.subprocess, "run", side_effect=mutate_during_package) as run:
            result, stdout, stderr = self.invoke()
        self.assertEqual(result, 1)
        self.assertEqual(run.call_count, 7)
        summary = self.summary()
        self.assertEqual(summary["status"], "failed")
        self.assertEqual(summary["failed_stage"], "source-consistency")
        self.assertFalse(summary["source_unchanged"])
        self.assertEqual(summary["results"][-1]["status"], "passed")
        self.assertIn("Source changed during packaging", stderr)
        self.assertEqual(published.read_bytes(), b"Synthetic package output, not a native bundle\n")
        self.assertNotIn("packaging completed", stdout)

    def test_repeat_runs_keep_prior_logs_and_existing_output_files(self):
        self.output.mkdir()
        existing = self.output / "personal-notes.txt"
        existing.write_bytes(b"Leave this file alone\n")
        with patch.object(builder.subprocess, "run", side_effect=self.successful_command):
            self.assertEqual(self.invoke()[0], 0)
        first = self.only_evidence()
        previous = {p.name: p.read_bytes() for p in first.iterdir() if p.is_file()}
        with patch.object(builder.subprocess, "run", side_effect=self.successful_command):
            self.assertEqual(self.invoke()[0], 0)
        runs = list((self.build / "prealpha-runs").iterdir())
        self.assertEqual(len(runs), 2)
        self.assertEqual(previous, {p.name: p.read_bytes() for p in first.iterdir() if p.is_file()})
        package_commands = [json.loads((run / "plan.json").read_text())["commands"][-1]["argv"] for run in runs]
        self.assertNotEqual(package_commands[0][-1], package_commands[1][-1])
        self.assertEqual(existing.read_bytes(), b"Leave this file alone\n")

    def test_platform_defaults_and_visual_studio_architecture(self):
        cases = (("Linux", "x86_64", "Unix Makefiles", None, "x86_64"),
                 ("Darwin", "arm64", "Unix Makefiles", None, "arm64"),
                 ("Windows", "AMD64", None, "x64", "x86_64"),
                 ("Windows", "ARM64", None, "ARM64", "arm64"))
        for system, machine, generator, target, architecture in cases:
            with self.subTest(system=system, machine=machine), \
                    patch.object(builder.platform, "system", return_value=system), \
                    patch.object(builder.platform, "machine", return_value=machine):
                plan = self.dry_plan()
                configure = plan["commands"][2]["argv"]
                self.assertEqual(plan["generator"], generator)
                self.assertEqual(plan["architecture"], architecture)
                if generator:
                    self.assertEqual(configure[configure.index("-G") + 1], generator)
                else:
                    self.assertNotIn("-G", configure)
                if target:
                    self.assertEqual(configure[configure.index("-A") + 1], target)
                else:
                    self.assertNotIn("-A", configure)
                if system == "Darwin":
                    self.assertIn("-DCMAKE_OSX_DEPLOYMENT_TARGET=11.0", configure)
                    self.assertIn("-DCMAKE_OSX_ARCHITECTURES=arm64", configure)

    def test_supported_explicit_generators_preserve_native_architecture_flags(self):
        cases = (("Linux", "x86_64", "Unix Makefiles", None),
                 ("Linux", "x86_64", "Ninja", None),
                 ("Darwin", "arm64", "Unix Makefiles", None),
                 ("Darwin", "arm64", "Ninja", None),
                 ("Windows", "AMD64", "Visual Studio 17 2022", "x64"),
                 ("Windows", "ARM64", "Visual Studio 17 2022", "ARM64"))
        with patch.object(builder.subprocess, "run") as run:
            for system, machine, generator, target in cases:
                with self.subTest(system=system, machine=machine, generator=generator), \
                        patch.object(builder.platform, "system", return_value=system), \
                        patch.object(builder.platform, "machine", return_value=machine):
                    configure = self.dry_plan("--generator", generator)["commands"][2]["argv"]
                    self.assertEqual(configure[configure.index("-G") + 1], generator)
                    if target:
                        self.assertEqual(configure[configure.index("-A") + 1], target)
                    else:
                        self.assertNotIn("-A", configure)
            with patch.object(builder.platform, "system", return_value="Windows"), \
                    patch.dict(builder.os.environ, {"CMAKE_GENERATOR": "Visual Studio 17 2022"}):
                configure = self.dry_plan()["commands"][2]["argv"]
                self.assertIn("Visual Studio 17 2022", configure)
                self.assertEqual(configure[configure.index("-A") + 1], "x64")
        run.assert_not_called()
        self.assertFalse(self.build.exists())
        self.assertFalse(self.output.exists())

    def test_unsupported_generators_are_rejected_from_cli_environment_and_cache(self):
        cases = (("Linux", "x86_64", "Ninja Multi-Config"),
                 ("Darwin", "arm64", "Ninja Multi-Config"),
                 ("Darwin", "arm64", "Xcode"),
                 ("Windows", "AMD64", "Ninja"),
                 ("Windows", "AMD64", "Ninja Multi-Config"),
                 ("Windows", "AMD64", "NMake Makefiles"),
                 ("Windows", "AMD64", "Unix Makefiles"),
                 ("Windows", "ARM64", "Ninja"),
                 ("Linux", "x86_64", "Visual Studio 17 2022"),
                 ("Linux", "x86_64", "unknown generator"))
        for index, (system, machine, generator) in enumerate(cases):
            for origin in ("cli", "environment", "cache"):
                for dry_run in (False, True):
                    with self.subTest(system=system, machine=machine, generator=generator,
                                      origin=origin, dry_run=dry_run):
                        self.build = self.root / f"unsupported-{index}-{origin}-{dry_run}"
                        if origin == "cache":
                            self.cache(generator)
                        before = {p.relative_to(self.root): p.read_bytes()
                                  for p in self.root.rglob("*") if p.is_file()}
                        arguments = ["--generator", generator] if origin == "cli" else []
                        if dry_run:
                            arguments.append("--dry-run")
                        with patch.object(builder.platform, "system", return_value=system), \
                                patch.object(builder.platform, "machine", return_value=machine), \
                                patch.dict(builder.os.environ, {
                                    "CMAKE_GENERATOR": generator if origin == "environment" else ""}), \
                                patch.object(builder.subprocess, "run") as run:
                            result, _, stderr = self.invoke(*arguments)
                        self.assertEqual(result, 2)
                        self.assertIn("Unsupported CMake generator", stderr)
                        self.assertIn("--build-dir", stderr)
                        self.assertIn("Visual Studio" if system == "Windows" else "Unix Makefiles", stderr)
                        if system == "Windows":
                            self.assertIn("native x64" if machine == "AMD64" else "native ARM64", stderr)
                            if generator == "Ninja":
                                self.assertIn("Windows Ninja bundle output paths are not established", stderr)
                        run.assert_not_called()
                        self.assertFalse((self.build / "prealpha-runs").exists())
                        if origin != "cache":
                            self.assertFalse(self.build.exists())
                        self.assertFalse(self.output.exists())
                        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes()
                                                  for p in self.root.rglob("*") if p.is_file()})

    def test_custom_binary_cache_cannot_package_retained_default_bundles(self):
        for index, location in enumerate((str(self.root / "custom modules"), "relative-output", " ")):
            for dry_run in (False, True):
                with self.subTest(location=location, dry_run=dry_run):
                    self.build = self.root / f"custom-output-{index}-{dry_run}"
                    self.cache(extra=f"SMTG_CUSTOM_BINARY_LOCATION:PATH={location}\n")
                    stale = self.build / "VST3/Release/RhodesResearch.vst3/Contents/x86_64-linux/RhodesResearch.so"
                    stale.parent.mkdir(parents=True)
                    stale.write_bytes(b"Retained default-location module from an earlier build\n")
                    before = {p.relative_to(self.root): p.read_bytes()
                              for p in self.root.rglob("*") if p.is_file()}
                    arguments = ("--dry-run",) if dry_run else ()
                    with patch.object(builder.subprocess, "run") as run:
                        result, _, stderr = self.invoke(*arguments)
                    self.assertEqual(result, 2)
                    self.assertIn("SMTG_CUSTOM_BINARY_LOCATION", stderr)
                    self.assertIn("new --build-dir", stderr)
                    run.assert_not_called()
                    self.assertFalse((self.build / "prealpha-runs").exists())
                    self.assertFalse(self.output.exists())
                    self.assertEqual(before, {p.relative_to(self.root): p.read_bytes()
                                              for p in self.root.rglob("*") if p.is_file()})

    def test_explicit_generator_overrides_environment_but_must_match_cache(self):
        self.cache("Ninja")
        with patch.dict(builder.os.environ, {"CMAKE_GENERATOR": "Unix Makefiles"}), \
                patch.object(builder.subprocess, "run") as run:
            plan = self.dry_plan("--generator", "Ninja")
            result, _, stderr = self.invoke()
        self.assertEqual(plan["generator"], "Ninja")
        self.assertEqual(result, 2)
        self.assertIn("differs from the existing cache", stderr)
        run.assert_not_called()
        self.assertFalse((self.build / "prealpha-runs").exists())
        self.assertFalse(self.output.exists())

    def test_matching_cached_generator_is_reused_without_deleting_files(self):
        self.cache("Visual Studio 17 2022", extra="SMTG_CUSTOM_BINARY_LOCATION:PATH=\n")
        existing = self.build / "personal-notes.txt"
        existing.write_bytes(b"Preserve\n")
        cache_before = (self.build / "CMakeCache.txt").read_bytes()
        with patch.object(builder.platform, "system", return_value="Windows"), \
                patch.object(builder.subprocess, "run", side_effect=self.successful_command) as run:
            result, _, stderr = self.invoke()
        self.assertEqual(result, 0, stderr)
        configure = run.call_args_list[2].args[0]
        self.assertIn("Visual Studio 17 2022", configure)
        self.assertEqual(configure[configure.index("-A") + 1], "x64")
        self.assertEqual(existing.read_bytes(), b"Preserve\n")
        self.assertEqual((self.build / "CMakeCache.txt").read_bytes(), cache_before)

    def test_incompatible_cache_and_nonempty_unowned_directory_are_preserved(self):
        cases = (("foreign-source", "Ninja", self.root / "unrelated", "", ()),
                 ("different-generator", "Ninja", self.source, "", ("--generator", "Unix Makefiles")),
                 ("toolchain-build", "Ninja", self.source, "CMAKE_TOOLCHAIN_FILE:FILEPATH=/unused/toolchain.cmake\n", ()),
                 ("wrong-architecture", "Visual Studio 17 2022", self.source, "CMAKE_GENERATOR_PLATFORM:INTERNAL=Win32\n", ()))
        for name, generator, source, extra, arguments in cases:
            with self.subTest(name=name):
                self.build = self.root / name
                self.cache(generator, source, extra)
                before = (self.build / "CMakeCache.txt").read_bytes()
                with patch.object(builder.subprocess, "run") as run:
                    result, _, _ = self.invoke(*arguments)
                self.assertEqual(result, 2)
                run.assert_not_called()
                self.assertEqual((self.build / "CMakeCache.txt").read_bytes(), before)
                self.assertFalse((self.build / "prealpha-runs").exists())
        self.build = self.root / "personal folder"
        self.build.mkdir()
        personal = self.build / "keep.txt"
        personal.write_bytes(b"Personal file\n")
        with patch.object(builder.subprocess, "run") as run:
            result, _, stderr = self.invoke()
        self.assertEqual(result, 2)
        run.assert_not_called()
        self.assertIn("Nonempty", stderr)
        self.assertEqual(list(self.build.iterdir()), [personal])
        self.assertEqual(personal.read_bytes(), b"Personal file\n")

    def test_paths_inside_source_inputs_or_sdk_are_rejected_before_execution(self):
        for destination in (self.source, self.source / "src/new-build", self.source / "demos/new-build", self.sdk / "build"):
            with self.subTest(destination=destination), patch.object(builder.subprocess, "run") as run:
                result, _, _ = self.invoke("--build-dir", str(destination))
                self.assertEqual(result, 2)
                run.assert_not_called()
        for destination in (self.source / "presets/packages", self.source / "demos/packages"):
            with self.subTest(destination=destination), patch.object(builder.subprocess, "run") as run:
                result, _, _ = self.invoke("--output-dir", str(destination))
                self.assertEqual(result, 2)
                run.assert_not_called()
                self.assertFalse(destination.exists())
        self.assertFalse(self.build.exists())

    def test_symlink_destination_is_refused_without_touching_target(self):
        target = self.root / "link target"
        target.mkdir()
        try:
            self.build.symlink_to(target, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlinks are unavailable for this account")
        with patch.object(builder.subprocess, "run") as run:
            result, _, stderr = self.invoke()
        self.assertEqual(result, 2)
        run.assert_not_called()
        self.assertIn("symlink", stderr)
        self.assertEqual(list(target.iterdir()), [])

    def test_invalid_cli_values_are_rejected_before_execution(self):
        cases = (("--jobs", "0"), ("--jobs", "-1"), ("--jobs", str(builder.MAX_JOBS + 1)),
                 ("--jobs", "many"), ("--config", "Debug"))
        with patch.object(builder.subprocess, "run") as run:
            for arguments in cases:
                with self.subTest(arguments=arguments), self.assertRaises(SystemExit) as caught:
                    self.invoke(*arguments)
                self.assertEqual(caught.exception.code, 2)
        run.assert_not_called()
        self.assertFalse(self.build.exists())
        self.assertEqual(self.dry_plan("--jobs", "1")["jobs"], 1)
        self.assertEqual(self.dry_plan("--jobs", str(builder.MAX_JOBS))["jobs"], builder.MAX_JOBS)

    def test_empty_generator_is_rejected_before_execution(self):
        with patch.object(builder.subprocess, "run") as run:
            for generator in ("", "  "):
                with self.subTest(generator=generator):
                    result, _, stderr = self.invoke("--generator", generator)
                    self.assertEqual(result, 2)
                    self.assertIn("nonempty", stderr)
        run.assert_not_called()
        self.assertFalse(self.build.exists())

    def test_sdk_argument_is_required_and_default_paths_belong_to_repository(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as caught:
            builder.main(["--dry-run"])
        self.assertEqual(caught.exception.code, 2)
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            result = builder.main(["--sdk-root", str(self.sdk), "--dry-run"])
        self.assertEqual(result, 0)
        plan = json.loads(stdout.getvalue())
        self.assertEqual(plan["build_dir"], str(self.source / "build/prealpha"))
        self.assertEqual(plan["output_dir"], str(self.source / "build/prealpha-packages"))

    def test_stdlib_only_cli_can_preview_from_outside_repository(self):
        # The only real subprocess in this test module is the helper's dry run;
        # it must not require site packages, an SDK, CMake or a native toolchain.
        result = subprocess.run([sys.executable, "-S", str(SCRIPT), "--sdk-root", str(self.sdk),
                                 "--build-dir", str(self.build), "--output-dir", str(self.output), "--dry-run"],
                                cwd=self.root, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan["source_root"], str(ROOT))
        self.assertFalse(self.build.exists())
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
