#!/usr/bin/env python3
"""Configure, build, test and package the native development pre-alpha.

    python tools/build_prealpha.py --sdk-root /path/to/pinned/vst3sdk
    python tools/build_prealpha.py --sdk-root /path/to/pinned/vst3sdk --dry-run

Python 3.11+, CMake 3.25+, Git, a native C++20 toolchain and the documented
editor/test prerequisites must already be installed; see docs/VST3.md and
docs/DEPENDENCIES.md. Configuration verifies the supplied SDK's pinned commits
and tracked contents. This helper does not download, install or modify the SDK.

Only Release and native x86_64/arm64 builds are supported. Linux and macOS support
Unix Makefiles (default) and single-configuration Ninja. Windows supports Visual
Studio only (default); the pinned SDK's Windows Ninja bundle output paths are not
established. An explicit --generator, CMAKE_GENERATOR, or existing build cache
takes precedence. Ninja users on Linux/macOS must supply the native compiler
environment themselves. On macOS the deployment setting is 11.0, matching the
documented build, not a tested OS floor.

Relative arguments use the invocation directory; default output paths are in the
repository's build directory. Existing matching CMake builds may be reused; this
helper never cleans a build tree or overwrites an earlier evidence/package name.
Each actual run records commands, results, logs and source hashes under
BUILD_DIR/prealpha-runs/. Dry runs print planned argument arrays only, create no
files, and execute no commands. Packaging is gated on every preceding stage.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import uuid


ROOT = Path(__file__).resolve().parents[1]
MAX_JOBS = 64
SOURCE_FILES = ("CMakeLists.txt", "CMakePresets.json", "RIGHTS.md", "docs/PREALPHA.md")
SOURCE_DIRECTORIES = ("cmake", "include", "src", "apps", "plugins/vst3", "tests", "tools", "presets", "demos")


class BuildError(ValueError):
    """An unsafe/incompatible destination or incomplete build pipeline."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def absolute(path: Path) -> Path:
    # Do not resolve away a symlink before the write-destination checks.
    return Path(os.path.abspath(path.expanduser()))


def jobs_argument(value: str) -> int:
    try:
        jobs = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"--jobs must be an integer from 1 to {MAX_JOBS}") from exc
    if not 1 <= jobs <= MAX_JOBS:
        raise argparse.ArgumentTypeError(f"--jobs must be an integer from 1 to {MAX_JOBS}")
    return jobs


def native_architecture(machine: str) -> str:
    aliases = {"x86_64": "x86_64", "amd64": "x86_64", "x64": "x86_64",
               "aarch64": "arm64", "arm64": "arm64"}
    try:
        return aliases[machine.lower()]
    except KeyError as exc:
        raise BuildError(f"Unsupported native architecture: {machine}") from exc


def read_cache(build: Path) -> dict[str, str]:
    cache = build / "CMakeCache.txt"
    if not cache.exists() and not cache.is_symlink():
        return {}
    if cache.is_symlink() or not cache.is_file():
        raise BuildError(f"CMake cache must be a regular file: {cache}")
    values = {}
    for line in cache.read_text(encoding="utf-8", errors="strict").splitlines():
        if line.startswith(("#", "//")) or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if ":" in key:
            values[key.split(":", 1)[0]] = value
    if not values.get("CMAKE_HOME_DIRECTORY") or not values.get("CMAKE_GENERATOR"):
        raise BuildError(f"Incomplete CMake cache; use a new --build-dir: {cache}")
    return values


def make_plan(args: argparse.Namespace) -> dict:
    source, sdk = ROOT, absolute(args.sdk_root)
    build, output = absolute(args.build_dir), absolute(args.output_dir)
    system = platform.system()
    if system not in ("Linux", "Windows", "Darwin"):
        raise BuildError(f"Unsupported native platform: {system}")
    architecture = native_architecture(platform.machine())
    cache = read_cache(build)
    generator = args.generator if args.generator is not None else (
        os.environ.get("CMAKE_GENERATOR") or cache.get("CMAKE_GENERATOR"))
    if generator is not None and (not generator.strip() or "\x00" in generator):
        raise BuildError("--generator must be a nonempty CMake generator name")
    if generator is None and system != "Windows":
        generator = "Unix Makefiles"
    if cache:
        if Path(cache["CMAKE_HOME_DIRECTORY"]).resolve() != source.resolve():
            raise BuildError("Existing CMake cache belongs to another source tree; use a new --build-dir")
        if generator != cache["CMAKE_GENERATOR"]:
            raise BuildError("Requested generator differs from the existing cache; use a new --build-dir")
        if cache.get("CMAKE_TOOLCHAIN_FILE"):
            raise BuildError("This native helper does not reuse a toolchain-file build; use a new --build-dir")
        if cache.get("SMTG_CUSTOM_BINARY_LOCATION"):
            raise BuildError("Existing CMake cache sets SMTG_CUSTOM_BINARY_LOCATION, but this helper packages "
                             "build/VST3/Release; use a new --build-dir without a custom binary location")
        cached_platform = cache.get("CMAKE_GENERATOR_PLATFORM")
        expected_platform = "x64" if architecture == "x86_64" else "ARM64"
        if cached_platform and cached_platform.lower() != expected_platform.lower():
            raise BuildError("Existing CMake cache targets another architecture; use a new --build-dir")

    # The pinned SDK's bundle paths require a single-configuration generator on
    # POSIX. Windows needs Visual Studio's configuration list in the parent
    # directory to place each module inside the bundle packaged by this helper.
    if system == "Windows":
        supported = generator is None or generator.startswith("Visual Studio ")
        target_platform = "x64" if architecture == "x86_64" else "ARM64"
        supported_names = f"Visual Studio (the default, native {target_platform})"
    else:
        supported = generator in ("Ninja", "Unix Makefiles")
        supported_names = "Ninja or Unix Makefiles"
    if not supported:
        reason = ("the pinned SDK's Windows Ninja bundle output paths are not established; "
                  if system == "Windows" and generator == "Ninja" else "")
        raise BuildError(f"Unsupported CMake generator {generator!r} for {system}/{architecture}; "
                         f"{reason}select {supported_names} and use a new --build-dir")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex[:8]
    evidence = build / "prealpha-runs" / run_id
    configure = ["cmake", "-S", str(source), "-B", str(build)]
    if generator:
        configure += ["-G", generator]
    # Native Windows builds use Visual Studio with an explicit target platform.
    if system == "Windows":
        configure += ["-A", "x64" if architecture == "x86_64" else "ARM64"]
    configure += ["-DCMAKE_BUILD_TYPE=Release", "-DBUILD_TESTING=ON",
                  "-DRHODES_BUILD_VST3=ON", "-DRHODES_BUILD_VST3_EDITOR=ON",
                  f"-DRHODES_VST3_SDK_ROOT={sdk}", f"-DPython3_EXECUTABLE={sys.executable}",
                  "-DSMTG_CREATE_PLUGIN_LINK=OFF"]
    if system == "Darwin":
        configure += ["-DCMAKE_OSX_DEPLOYMENT_TARGET=11.0", f"-DCMAKE_OSX_ARCHITECTURES={architecture}"]
    common_build = ["cmake", "--build", str(build), "--config", args.config,
                    "--parallel", str(args.jobs)]
    commands = [
        {"stage": "starter-presets", "argv": [sys.executable, str(source / "tools/generate_starter_presets.py"), "--check"]},
        {"stage": "prealpha-demo", "argv": [sys.executable, str(source / "tools/generate_prealpha_demo.py"), "--check"]},
        {"stage": "configure", "argv": configure},
        # Omitting --target selects the generator's all/default target, which
        # builds the core tests as well as the ordinary plug-in targets.
        {"stage": "build-all", "argv": common_build},
        {"stage": "build-vst3-checks", "argv": [*common_build, "--target", "rhodes_vst3_checks"]},
        {"stage": "ctest", "argv": ["ctest", "--test-dir", str(build), "-C", args.config,
                                     "--parallel", str(args.jobs), "--output-on-failure", "--no-tests=error",
                                     "--output-junit", str(evidence / "ctest.xml"),
                                     "--output-log", str(evidence / "ctest.log")]},
        {"stage": "package", "argv": [sys.executable, str(source / "tools/package_prealpha.py"),
                                       "--bundle-root", str(build / "VST3" / args.config),
                                       "--output-dir", str(output), "--source-root", str(source),
                                       "--platform", system, "--architecture", architecture,
                                       "--name", f"rhodes-prealpha-{system.lower()}-{architecture}-{run_id}"]},
    ]
    return {"schema_version": 1, "execution": "planned-only", "dry_run": args.dry_run,
            "source_root": str(source), "sdk_root": str(sdk), "build_dir": str(build),
            "output_dir": str(output), "evidence_dir": str(evidence), "cwd": str(source),
            "platform": system, "architecture": architecture, "config": args.config,
            "generator": generator, "jobs": args.jobs, "commands": commands}


def check_directory_path(path: Path) -> None:
    for component in (path, *path.parents):
        if component.is_symlink():
            raise BuildError(f"Write destination has a symlink component: {component}")
        if component.exists() and not component.is_dir():
            raise BuildError(f"Write destination is not a directory: {component}")


def validate_destinations(plan: dict) -> None:
    source, sdk, build, output = (Path(plan[name]) for name in ("source_root", "sdk_root", "build_dir", "output_dir"))
    if not sdk.is_dir():
        raise BuildError(f"--sdk-root must be an existing pinned SDK checkout: {sdk}")
    protected = [source / name for name in SOURCE_DIRECTORIES]
    protected += [source / "docs", source / "assets", source / "project", source / ".git", sdk.resolve()]
    for path in (build, output):
        check_directory_path(path)
        if source.is_relative_to(path) or any(path.is_relative_to(item) or item.is_relative_to(path) for item in protected):
            raise BuildError(f"Build/package destination overlaps the source inputs or SDK: {path}")
    if build == output or build.is_relative_to(output):
        raise BuildError("--output-dir must not contain or equal --build-dir")
    if output.is_relative_to(build / "VST3") or output.is_relative_to(build / "prealpha-runs"):
        raise BuildError("--output-dir must be outside the bundles and run evidence")
    check_directory_path(Path(plan["evidence_dir"]))
    if build.is_dir() and not (build / "CMakeCache.txt").exists():
        # A failed pre-configure run may have left only our uniquely named logs.
        if any(child.name != "prealpha-runs" for child in build.iterdir()):
            raise BuildError("Nonempty --build-dir has no CMake cache; preserve it and choose a new directory")


def source_snapshot(source: Path) -> dict:
    """Hash source, test, helper and packaged input bytes, excluding Python caches."""
    selected = [source / name for name in SOURCE_FILES if (source / name).exists()]
    for name in SOURCE_DIRECTORIES:
        directory = source / name
        if not directory.is_dir() or directory.is_symlink():
            raise BuildError(f"Missing regular source input directory: {directory}")
        selected.extend(directory.rglob("*"))
    files = []
    for path in sorted(selected):
        if "__pycache__" in path.parts or path.suffix in (".pyc", ".pyo"):
            continue
        if path.is_symlink():
            raise BuildError(f"Symlink source input refused: {path}")
        if path.is_file():
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            files.append({"path": path.relative_to(source).as_posix(),
                          "size_bytes": path.stat().st_size, "sha256": digest})
    inventory_hash = hashlib.sha256(json.dumps(files, sort_keys=True).encode("utf-8")).hexdigest()
    return {"captured_utc": utc_now(), "inventory_sha256": inventory_hash, "files": files,
            "scope": "Current project build/test/helper and packaged input bytes; excludes the external SDK and Python caches. SDK pins/content are checked by CMake. This is local run evidence, not a release or DAW qualification."}


def write_json(path: Path, value: object) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def run_command(command: dict, index: int, plan: dict) -> dict:
    log_path = Path(plan["evidence_dir"]) / f"{index:02d}-{command['stage']}.log"
    result = {**command, "cwd": plan["cwd"], "started_utc": utc_now(),
              "log": str(log_path), "returncode": None, "status": "failed"}
    started = time.monotonic()
    print(f"[{index}/{len(plan['commands'])}] {command['stage']}: {json.dumps(command['argv'])}", flush=True)
    print(f"  Log: {log_path}", flush=True)
    with log_path.open("x", encoding="utf-8", newline="\n") as log:
        try:
            completed = subprocess.run(command["argv"], cwd=plan["cwd"], stdout=log,
                                       stderr=subprocess.STDOUT, shell=False, check=False)
            result["returncode"] = completed.returncode
            result["status"] = "passed" if completed.returncode == 0 else "failed"
        except OSError as exc:
            result["error"] = str(exc)
            log.write(f"Cannot start command: {exc}\n")
        except KeyboardInterrupt:
            result["status"] = "interrupted"
            result["error"] = "Interrupted by the user"
            log.write("Interrupted by the user\n")
    result.update(finished_utc=utc_now(), duration_seconds=time.monotonic() - started)
    write_json(log_path.with_suffix(".json"), result)
    return result


def execute(plan: dict) -> int:
    validate_destinations(plan)
    before = source_snapshot(Path(plan["source_root"]))
    evidence = Path(plan["evidence_dir"])
    evidence.mkdir(parents=True, exist_ok=False)
    write_json(evidence / "plan.json", plan)
    write_json(evidence / "source-before.json", before)
    summary = {"schema_version": 1, "started_utc": utc_now(), "status": "failed",
               "results": [], "failed_stage": None, "evidence_dir": str(evidence)}
    exit_code = 1
    current_stage = "setup"
    try:
        for index, command in enumerate(plan["commands"], 1):
            current_stage = command["stage"]
            if current_stage == "package":
                tested = source_snapshot(Path(plan["source_root"]))
                write_json(evidence / "source-after-tests.json", tested)
                if tested["inventory_sha256"] != before["inventory_sha256"]:
                    current_stage = "source-consistency"
                    raise BuildError("Source inputs changed during build/tests; packaging was not started")
            result = run_command(command, index, plan)
            summary["results"].append(result)
            if result["status"] != "passed":
                exit_code = 130 if result["status"] == "interrupted" else 1
                summary["failed_stage"] = current_stage
                summary["error"] = result.get("error", f"Command returned {result['returncode']}; see {result['log']}")
                break
        else:
            summary["status"], exit_code = "passed", 0
    except (BuildError, OSError) as exc:
        summary["failed_stage"], summary["error"] = current_stage, str(exc)
    except KeyboardInterrupt:
        summary["failed_stage"], summary["error"], exit_code = current_stage, "Interrupted by the user", 130
    try:
        after = source_snapshot(Path(plan["source_root"]))
        write_json(evidence / "source-after.json", after)
        summary["source_unchanged"] = before["inventory_sha256"] == after["inventory_sha256"]
        if not summary["source_unchanged"] and exit_code == 0:
            summary.update(status="failed", failed_stage="source-consistency",
                           error="Source changed during packaging; retain this run for inspection and rebuild")
            exit_code = 1
    except (BuildError, OSError, KeyboardInterrupt) as exc:
        interrupted = isinstance(exc, KeyboardInterrupt)
        error = ("Interrupted by the user during final source snapshot; source verification unavailable"
                 if interrupted else str(exc))
        summary["source_unchanged"] = None
        summary["source_snapshot_error"] = error
        if exit_code == 0:
            summary.update(status="failed", failed_stage="source-snapshot", error=error)
            exit_code = 1
        if interrupted:
            # Keep any earlier stage failure while retaining the user's interrupt.
            exit_code = 130
    summary["finished_utc"] = utc_now()
    write_json(evidence / "summary.json", summary)
    if exit_code:
        print(f"Pre-alpha build failed: {summary.get('error', summary.get('source_snapshot_error'))}", file=sys.stderr)
    else:
        print(f"Pre-alpha build, full CTest suite and packaging completed. Packages: {plan['output_dir']}")
    print(f"Run evidence: {evidence}")
    return exit_code


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sdk-root", type=Path, required=True, help="Complete, already installed pinned SDK checkout")
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build/prealpha",
                        help="CMake build directory (default: repository build/prealpha)")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "build/prealpha-packages",
                        help="Package directory (default: repository build/prealpha-packages)")
    parser.add_argument("--jobs", type=jobs_argument, default=2, help=f"Parallel build/test jobs, 1..{MAX_JOBS} (default: 2)")
    parser.add_argument("--config", choices=("Release",), default="Release")
    parser.add_argument("--generator", help="CMake generator: Visual Studio only on Windows; Ninja or Unix Makefiles on Linux/macOS. Otherwise use environment/cache or the native platform default")
    parser.add_argument("--dry-run", action="store_true", help="Print the planned argv arrays; execute nothing and create no files")
    args = parser.parse_args(argv)
    try:
        plan = make_plan(args)
        if args.dry_run:
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        return execute(plan)
    except (BuildError, OSError, UnicodeError) as exc:
        print(f"Pre-alpha build failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
