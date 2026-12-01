#!/usr/bin/env python3
"""Audit downloaded Foundation evidence and retain every diagnostic payload.

Reads pinned Git objects and the original ZIPs; does not build or run tests.
Outputs are create-only. Run from any directory after restoring the three ZIPs
under build/prealpha-ci-3c76135/linux-foundation.
"""
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import subprocess
import tarfile
import xml.etree.ElementTree as ET
import zipfile

REV = "3c7613540a67f7b569b5331179dd533a8e332d9d"
RUN = 46732361498
HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[5]
INPUT = ROOT / "build/prealpha-ci-3c76135/linux-foundation"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def write_once(path, raw):
    with path.open("xb") as target:
        target.write(raw)


def safe_name(name):
    assert name and not name.startswith("/") and "\\" not in name and ":" not in name
    assert all(part not in ("", ".", "..") for part in name.split("/"))


observation = json.loads((HERE / "jobs-and-artifacts-observed.json").read_bytes())
assert observation["source_commit"] == REV and observation["run_id"] == RUN
assert len(observation["jobs"]) == 3
assert all(job["status"] == "completed" and job["conclusion"] == "success"
           for job in observation["jobs"])
artifacts = {a["id"]: a for a in observation["artifacts"]}
assignments = {
    "cpp": (15532534287, 142946914705),
    "sanitizers": (15534397048, 142946914519),
    "contracts": (15532304202, 142946915087),
}
payloads = {}
retention = {"schema_version": 1, "source_commit": REV, "run_id": RUN,
             "scope": "Exact uncompressed payload bytes from three original Linux Foundation artifact ZIPs; this TAR does not reproduce their ZIP containers.",
             "original_artifacts": [], "files": []}
report = {"schema_version": 1, "source_commit": REV, "run_id": RUN,
          "scope": "Three Linux Foundation jobs only; separate from native VST3, Windows/macOS and the overall workflow.",
          "jobs": {}}
source = None

for role, (artifact_id, job_id) in assignments.items():
    filename = f"foundation-{role}-Linux-X64.zip"
    raw_zip = (INPUT / filename).read_bytes()
    a = artifacts[artifact_id]
    assert len(raw_zip) == a["size_in_bytes"] and "sha256:" + sha(raw_zip) == a["digest"]
    assert a["workflow_run"]["head_sha"] == REV and a["workflow_run"]["id"] == RUN
    z = zipfile.ZipFile(io.BytesIO(raw_zip))
    assert z.testzip() is None
    assert len({i.filename for i in z.infolist()}) == len(z.infolist())
    assert len({i.filename.casefold() for i in z.infolist()}) == len(z.infolist())
    retention["original_artifacts"].append({"role": role, "artifact_id": artifact_id,
        "job_id": job_id, "local_zip_name": filename, "bytes": len(raw_zip),
        "sha256": sha(raw_zip), "payloads": len(z.infolist())})
    for entry in z.infolist():
        safe_name(entry.filename)
        assert not entry.is_dir() and not entry.flag_bits & 1
        assert stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG)
        data = z.read(entry.filename)
        destination = role + "/" + entry.filename
        assert destination not in payloads
        payloads[destination] = data
        retention["files"].append({"path": destination, "original_zip_member": entry.filename,
            "artifact_id": artifact_id, "bytes": len(data), "sha256": sha(data),
            "zip_crc32": entry.CRC, "zip_external_attr": entry.external_attr,
            "zip_create_system": entry.create_system, "zip_flag_bits": entry.flag_bits,
            "zip_compress_type": entry.compress_type})
    prefix = "" if role == "contracts" else "ci-evidence/"
    before_raw = z.read(prefix + "metadata-before.json")
    before = json.loads(before_raw)
    after = json.loads(z.read(prefix + "metadata-after.json"))
    assert before["valid"] and after["valid"] and not before["errors"] and not after["errors"]
    assert after["before_snapshot_sha256"] == sha(before_raw)
    assert before["source"] == after["source"]
    s = before["source"]
    assert s["commit"] == s["expected_commit"] == REV
    assert s["tracked_clean"] and not s["tracked_status"]
    assert sha(json.dumps(s["files"], sort_keys=True, separators=(",", ":")).encode()) == s["files_sha256"]
    if source is None:
        source = s
    else:
        assert source == s
    env = after["environment"]
    assert env["github"]["GITHUB_SHA"] == REV
    assert env["github"]["GITHUB_RUN_ID"] == str(RUN)
    assert env["github"]["GITHUB_RUN_ATTEMPT"] == "1"
    assert env["github"]["CI_JOB_STATUS"] == "success"
    commands = {}
    for name in z.namelist():
        if name.endswith(".command.json"):
            command = json.loads(z.read(name))
            assert command["status"] == "completed"
            assert command["returncode"] == command["wrapper_returncode"] == 0
            log = z.read(prefix + command["log"])
            assert len(log) == command["log_bytes"] and sha(log) == command["log_sha256"]
            commands[name] = command
    jr = {"artifact_id": artifact_id, "job_id": job_id, "environment": env,
          "source_files": len(s["files"]), "source_files_sha256": s["files_sha256"],
          "before_metadata_sha256": sha(before_raw),
          "after_metadata_sha256": sha(z.read(prefix + "metadata-after.json")),
          "source_clean_unchanged": True, "successful_commands": len(commands),
          "commands": commands}
    if role == "contracts":
        text = z.read("python-tests.log").decode()
        outcomes = Counter(re.findall(r"\.\.\. (ok|skipped|FAIL|ERROR)", text))
        assert outcomes == {"ok": 1014, "skipped": 51}
        assert "Ran 1065 tests in 46.274s" in text and "OK (skipped=51)" in text
        skipped = [line for line in text.splitlines() if " ... skipped " in line]
        assert len(skipped) == 51
        reasons = Counter(line.split(" ... skipped ", 1)[1] for line in skipped)
        assert sum("Pillow" in line for line in skipped) == 1
        assert sum("NumPy" in line or "SciPy" in line for line in skipped) == 50
        suites = {}
        for name, expected in [("test_build_prealpha", 23), ("test_package_prealpha", 44),
                               ("test_prealpha_demo", 8), ("test_prealpha_campaign", 24),
                               ("test_starter_presets", 13)]:
            lines = [line for line in text.splitlines() if "(" + name + "." in line]
            assert len(lines) == expected and all(line.endswith(" ... ok") for line in lines)
            suites[name] = {"successful": expected, "skipped": 0}
        jr["python_results"] = {"total": 1065, "successful": 1014, "skipped": 51,
            "failures": 0, "errors": 0, "reported_seconds": 46.274,
            "skip_reasons": dict(reasons), "skipped_case_lines": skipped,
            "selected_prealpha_suites": suites,
            "limitation": "Optional NumPy/SciPy and Pillow tests were skipped; this CI inventory does not replace the separately recorded local Python run."}
    else:
        inventory = json.loads(z.read(prefix + "ctest-inventory.json"))
        junit = ET.fromstring(z.read(prefix + "ctest-junit.xml"))
        cases = junit.findall("testcase")
        names = {case.attrib["name"] for case in cases}
        assert len(cases) == len(names) == int(junit.attrib["tests"]) == 207
        assert all(junit.attrib[key] == "0" for key in ["failures", "disabled", "skipped"])
        assert all(case.attrib["status"] == "run" and case.find("failure") is None
                   and case.find("error") is None and case.find("skipped") is None for case in cases)
        assert names == {test["name"] for test in inventory["tests"]}
        last_test = z.read(next(name for name in z.namelist() if name.endswith("/LastTest.log"))).decode()
        skipped = [line for line in last_test.splitlines() if "SKIP" in line]
        assert skipped == ["SKIP comma-decimal locale: no installed candidate"]
        assert not re.search(r"AddressSanitizer|UndefinedBehaviorSanitizer|runtime error:", last_test)
        build = after["builds"][0]
        build_prefix = "build/sanitize/" if role == "sanitizers" else "build/"
        cache_record = next(entry for entry in build["files"] if entry["path"] == "CMakeCache.txt")
        assert sha(z.read(build_prefix + "CMakeCache.txt")) == cache_record["sha256"]
        assert build["settings"]["RHODES_ENABLE_SANITIZERS"] == ("ON" if role == "sanitizers" else "OFF")
        assert build["settings"]["RHODES_BUILD_VST3"] == "OFF"
        assert build["settings"]["BUILD_TESTING"] == "ON"
        jr["toolchain"] = build["toolchain"]
        jr["ctest_results"] = {"tests": 207, "passed": 207, "failed": 0, "skipped": 0,
            "disabled": 0, "internal_skips": skipped, "inventory_matches_executed_names": True,
            "reported_seconds": 92.67 if role == "sanitizers" else 9.54}
    report["jobs"][role] = jr

entries = {}
for row in subprocess.check_output(["git", "ls-tree", "-r", "-z", REV], cwd=ROOT).split(b"\0"):
    if row:
        metadata, name = row.split(b"\t", 1)
        entries[name.decode()] = tuple(metadata.decode().split())
files = {entry["path"]: entry for entry in source["files"]}
assert len(files) == 1888 and set(files) == set(entries)
proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for path, entry in files.items():
    assert entry["kind"] == "file" and entry["git_stage"] == "0"
    assert entries[path] == (entry["git_mode"], "blob", entry["git_object"])
    proc.stdin.write((entry["git_object"] + "\n").encode())
    proc.stdin.flush()
    object_id, kind, size = proc.stdout.readline().decode().split()
    data = proc.stdout.read(int(size))
    assert proc.stdout.read(1) == b"\n" and kind == "blob" and object_id == entry["git_object"]
    assert len(data) == entry["bytes"] and sha(data) == entry["sha256"]
proc.stdin.close()
assert proc.wait() == 0
report["source_verification"] = {"commit": REV, "tree": source["tree"],
    "files": len(files), "files_sha256": source["files_sha256"],
    "all_git_modes_objects_sizes_and_bytes_match": True,
    "all_three_before_and_after_source_inventories_identical": True}

retention["files"].sort(key=lambda entry: entry["path"])
retention["payload_files"] = len(payloads)
retention["payload_bytes"] = sum(map(len, payloads.values()))
archive = HERE / "linux-foundation-diagnostics-full.tar.xz"
assert not archive.exists()
with archive.open("xb") as output:
    with tarfile.open(fileobj=output, mode="w:xz", format=tarfile.PAX_FORMAT) as tar:
        for path, data in sorted({**payloads, "RETENTION.json": encoded(retention)}.items()):
            info = tarfile.TarInfo(path)
            info.size = len(data)
            info.mode = 0o644
            info.mtime = 0
            info.uid = info.gid = 0
            tar.addfile(info, io.BytesIO(data))
with tarfile.open(archive, "r:xz") as tar:
    assert set(tar.getnames()) == set(payloads) | {"RETENTION.json"}
    assert tar.extractfile("RETENTION.json").read() == encoded(retention)
    for path, data in payloads.items():
        assert tar.getmember(path).isfile() and tar.extractfile(path).read() == data
report["retention"] = {"archive": archive.name, "bytes": archive.stat().st_size,
    "sha256": sha(archive.read_bytes()), "payload_files": len(payloads),
    "payload_bytes": retention["payload_bytes"], "all_original_payloads_byte_compared_after_retention": True,
    "original_zip_container_metadata_not_reconstructed": True}
write_once(HERE / "inspection-result.json", encoded(report))
print(json.dumps({"source": report["source_verification"], "retention": report["retention"],
    "results": {role: data.get("ctest_results", data.get("python_results"))
                for role, data in report["jobs"].items()}}, indent=2))
