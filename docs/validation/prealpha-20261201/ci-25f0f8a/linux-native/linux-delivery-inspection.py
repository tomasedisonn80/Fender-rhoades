#!/usr/bin/env python3
"""Read-only artifact audit, followed by create-only lossless diagnostic retention.

Run after downloading the two original ZIPs to
the exact --input directory, supplying observed source/run/job/artifact IDs.
No module, build, test, or archive extraction is run.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import subprocess
import tarfile
import xml.etree.ElementTree as ET
import zipfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--revision", required=True)
parser.add_argument("--run-id", required=True, type=int)
parser.add_argument("--job-id", required=True, type=int)
parser.add_argument("--install-id", required=True, type=int)
parser.add_argument("--diagnostic-id", required=True, type=int)
parser.add_argument("--root", required=True, type=Path)
parser.add_argument("--input", required=True, type=Path)
args = parser.parse_args()
REV = args.revision
RUN_ID = args.run_id
JOB_ID = args.job_id
INSTALL_ID = args.install_id
DIAGNOSTIC_ID = args.diagnostic_id
BASELINE = "6c91dab00855b67a559e92edb79ae49e567be469"
ROOT = args.root.resolve(strict=True)
EVIDENCE = Path(__file__).resolve().parent
INPUT = args.input.resolve(strict=True)
assert re.fullmatch(r"[0-9a-f]{40}", REV)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def safe(name):
    assert name and not name.startswith("/") and "\\" not in name and ":" not in name
    assert all(part not in ("", ".", "..") for part in name.rstrip("/").split("/"))


def load_json(data):
    return json.loads(data)


def sdk_json(data):
    # Remove only syntactic trailing commas, never characters inside strings.
    text = data.decode()
    out = []
    quoted = escaped = False
    for i, char in enumerate(text):
        if quoted:
            out.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
            out.append(char)
        elif char == "," and text[i + 1:].lstrip().startswith(("}", "]")):
            continue
        else:
            out.append(char)
    return json.loads("".join(out))


def write_once(path, data):
    with path.open("xb") as target:
        target.write(data)


artifacts = load_json((EVIDENCE / "linux-artifacts-observed.json").read_bytes())
observed = {a["id"]: a for a in artifacts["artifacts"]}
zips = {}
for artifact_id, name in [(INSTALL_ID, "experimental-vst3-Linux-X64.zip"),
                          (DIAGNOSTIC_ID, "vst3-diagnostics-Linux-X64.zip")]:
    raw = (INPUT / name).read_bytes()
    a = observed[artifact_id]
    assert len(raw) == a["size_in_bytes"] and "sha256:" + digest(raw) == a["digest"]
    assert a["workflow_run"]["head_sha"] == REV
    z = zipfile.ZipFile(io.BytesIO(raw))
    assert z.testzip() is None
    infos = z.infolist()
    assert len({i.filename for i in infos}) == len(infos)
    assert len({i.filename.casefold() for i in infos}) == len(infos)
    for entry in infos:
        safe(entry.filename)
        assert not entry.flag_bits & 1
        assert not entry.is_dir()
        assert stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG)
    zips[artifact_id] = z

diag = zips[DIAGNOSTIC_ID]
before_bytes = diag.read("ci-evidence/metadata-before.json")
before = load_json(before_bytes)
after = load_json(diag.read("ci-evidence/metadata-after.json"))
assert before["valid"] and after["valid"] and not before["errors"] and not after["errors"]
assert after["before_snapshot_sha256"] == digest(before_bytes)
assert before["source"] == after["source"]
assert before["sdk"] == after["sdk"]
assert before["baseline_source"] == after["baseline_source"]
for snapshot in [before["source"], before["baseline_source"], *before["sdk"].values()]:
    assert snapshot["tracked_clean"] and not snapshot["tracked_status"]
    assert digest(json.dumps(snapshot["files"], sort_keys=True,
                             separators=(",", ":")).encode()) == snapshot["files_sha256"]
assert before["source"]["commit"] == before["source"]["expected_commit"] == REV
assert before["baseline_source"]["commit"] == BASELINE
expected_sdk = {
    ".": "3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96",
    "base": "fcf9da0bd27a16f7f03773a3a39822f28f5c8477",
    "cmake": "054c9143cbb8d47fc4694e473f2ee3b4d951a8f5",
    "pluginterfaces": "4f547e8e102b47de4a8b8aaf343c73b700786372",
    "public.sdk": "586dc5e6c8012c3e4b01c79389375cbe96bdb1da",
    "vstgui4": "5db272256172557818b6158cf0bb2c4410bddb25",
}
assert {key: value["commit"] for key, value in before["sdk"].items()} == expected_sdk
source_files = {x["path"]: x for x in before["source"]["files"]}
tree = subprocess.check_output(["git", "ls-tree", "-r", "-z", REV], cwd=ROOT)
tree_entries = {}
for row in tree.split(b"\0"):
    if row:
        metadata, path = row.split(b"\t", 1)
        mode, kind, object_id = metadata.decode().split()
        tree_entries[path.decode()] = (mode, kind, object_id)
assert set(source_files) == set(tree_entries)
proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
for path, entry in source_files.items():
    assert entry["kind"] == "file" and entry["git_stage"] == "0"
    assert tree_entries[path] == (entry["git_mode"], "blob", entry["git_object"])
    proc.stdin.write((entry["git_object"] + "\n").encode())
    proc.stdin.flush()
    oid, kind, size = proc.stdout.readline().decode().split()
    raw = proc.stdout.read(int(size))
    assert proc.stdout.read(1) == b"\n" and kind == "blob"
    assert len(raw) == entry["bytes"] and digest(raw) == entry["sha256"]
proc.stdin.close()
assert proc.wait() == 0

commands = {}
for name in diag.namelist():
    if name.startswith("ci-evidence/") and name.endswith(".command.json"):
        record = load_json(diag.read(name))
        assert record["status"] == "completed" and record["returncode"] == 0
        assert record["wrapper_returncode"] == 0
        log = diag.read("ci-evidence/" + record["log"])
        assert len(log) == record["log_bytes"] and digest(log) == record["log_sha256"]
        commands[name] = record
toolchains = load_json(diag.read("ci-evidence/toolchain-comparison.json"))
assert toolchains["valid"] and not toolchains["errors"]
junit = ET.fromstring(diag.read("ci-evidence/ctest-junit.xml"))
cases = junit.findall("testcase")
assert len(cases) == 371 == int(junit.attrib["tests"])
assert all(junit.attrib[x] == "0" for x in ["failures", "disabled", "skipped"])
assert len({x.attrib["name"] for x in cases}) == 371
assert all(x.attrib["status"] == "run" and x.find("failure") is None
           and x.find("error") is None and x.find("skipped") is None for x in cases)
names = {x.attrib["name"] for x in cases}
assert {"vst3.sdk_validator", "vst3.filtered_sdk_validator",
        "vst3.quadrature_sdk_validator", "vst3.moduleinfo_validator",
        "vst3.filtered_moduleinfo_validator", "vst3.quadrature_moduleinfo_validator",
        "vst3.starter_presets", "vst3.photo_lifecycle.reopen_cycles"} <= names
full_log = diag.read("build/vst3/Testing/Temporary/LastTest.log").decode()
assert full_log.count("Result: 47 tests passed, 0 tests failed") == 3
assert "PASS starter presets: files=18 formats=2 cases=36 rejections=324 callbacks=2520 bit_compared_samples=608256 checks=657095" in full_log
internal_skips = [line for line in full_log.splitlines() if "SKIP" in line]
assert internal_skips == ["SKIP comma-decimal locale: no installed candidate"] * 3
assert sum("photo_lifecycle" in name for name in names) == 13

legacy_base = "build/vst3/legacy-comparison/Release/"
legacy_bytes = diag.read(legacy_base + "report.json")
legacy = load_json(legacy_bytes)
raw_prefix = legacy_base + legacy["raw_directory"] + "/"
assert diag.read(raw_prefix + "report.json") == legacy_bytes
raw_manifest_bytes = diag.read(raw_prefix + "manifest.json")
raw_manifest = load_json(raw_manifest_bytes)
assert len(raw_manifest["files"]) == 649 == legacy["raw_manifest_file_count"]
assert digest(raw_manifest_bytes) == legacy["raw_manifest_sha256"]
for path, entry in raw_manifest["files"].items():
    raw = diag.read(raw_prefix + path)
    assert len(raw) == entry["bytes"] and digest(raw) == entry["sha256"]
assert legacy["status"] == "passed" and legacy["raw_records_match_manifest"]
assert legacy["observed_current_head"] == REV and legacy["baseline_revision"] == BASELINE
assert len(legacy["cases"]) == 72 and len(legacy["captures"]) == 216
assert len(legacy["dense_partition_comparisons"]) == 36
assert all(c["passed"] for c in legacy["cases"])
assert all(c["passed"] and c["exit_code"] == 0 for c in legacy["captures"])
assert all(c["three_partitions_exact"] for c in legacy["dense_partition_comparisons"])
captures = {c["capture_id"]: c for c in legacy["captures"]}
pair_count = 0
for case in legacy["cases"]:
    for comparison in case["comparisons"]:
        assert comparison["passed"] and comparison["sample_bytes_exact"]
        a = captures[comparison["baseline_capture_id"]]
        b = captures[comparison["current_capture_id"]]
        assert diag.read(raw_prefix + a["trace_path"]) == diag.read(raw_prefix + b["trace_path"])
        pair_count += 1
assert pair_count == 144 and legacy["summary"]["paired_stereo_frames"] == 608256
assert all(source_files[path]["sha256"] == value
           for path, value in legacy["source_fingerprints"].items())

package_zip = zips[INSTALL_ID]
assert len(package_zip.namelist()) == 3
tar_name = next(n for n in package_zip.namelist() if n.endswith(".tar.gz"))
manifest_name = tar_name.removesuffix(".tar.gz") + ".manifest.json"
tar_bytes = package_zip.read(tar_name)
manifest_bytes = package_zip.read(manifest_name)
manifest = load_json(manifest_bytes)
assert package_zip.read(tar_name + ".sha256").decode().split() == [digest(tar_bytes), tar_name]
assert manifest["source"]["revision"] == REV and not manifest["source"]["dirty"]
assert not manifest["source"]["status_porcelain"]
assert manifest["platform"] == "Linux" and manifest["architecture"] == "x86_64"
assert manifest["presets_included"] and manifest["demos_included"]
with tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as tar:
    members = tar.getmembers()
    assert len(members) == 73 and len({m.name for m in members}) == 73
    assert len({m.name.casefold() for m in members}) == 73
    payloads = {}
    entries = {e["path"]: e for e in manifest["entries"]}
    assert len(entries) == 72 and set(entries) | {"MANIFEST.json"} == {m.name for m in members}
    for member in members:
        safe(member.name)
        assert member.isfile() or member.isdir()
        assert member.uid == member.gid == member.mtime == 0
        assert not member.mode & 0o7022
        if member.name == "MANIFEST.json":
            assert tar.extractfile(member).read() == manifest_bytes
            continue
        entry = entries[member.name]
        assert member.mode == entry["mode"] and member.size == entry["size_bytes"]
        assert entry["type"] == ("file" if member.isfile() else "directory")
        if member.isfile():
            data = tar.extractfile(member).read()
            assert digest(data) == entry["sha256"]
            payloads[member.name] = data
        parent = PurePosixPath(member.name).parent.as_posix()
        if parent != ".":
            assert entries[parent]["type"] == "directory"

assert len(payloads) == 54
for entry in manifest["source"]["build_input_files"]:
    source = source_files[entry["path"]]
    assert source["bytes"] == entry["size_bytes"] and source["sha256"] == entry["sha256"]
current_modules = next(b["modules"] for b in after["bundles"]
                       if b["root"].endswith("/build/vst3/VST3/Release"))
for module in current_modules:
    data = payloads[module["path"]]
    assert len(data) == module["bytes"] and digest(data) == module["sha256"]
    assert data[:7] == b"\x7fELF\x02\x01\x01"
    assert struct.unpack_from("<HHI", data, 16) == (3, 62, 1)
for variant, bundle in legacy["modules"]["current"].items():
    for path, entry in bundle["files"].items():
        assert len(payloads[path]) == entry["bytes"] and digest(payloads[path]) == entry["sha256"]
ids = {
    "RhodesResearch": ("BDDA70F46F9244C1A5639EE371A0B804", "EA801E8B97864ED9B3A0E6572D81CE61"),
    "RhodesResearchFiltered": ("4C0E773A24FC4BE9B804BC71B8B98B33", "0569EDDBD21D4568A9ED52C3D8545B6D"),
    "RhodesResearchQuadrature": ("D73B886A72E04FC892435F1DC5F0B6A9", "A45F23E1B68A4D79AF31472C8E909D52"),
}
resources = {
    "rhodes-suitcase.png": ("source", "plugins/vst3/resources/rhodes-suitcase.png"),
    "rhodes-suitcase.uidesc": ("source", "plugins/vst3/resources/rhodes-suitcase.uidesc"),
    "THIRD_PARTY_NOTICES.md": ("source", "plugins/vst3/THIRD_PARTY_NOTICES.md"),
    "Expat-LICENSE.txt": ("source", "plugins/vst3/resources/Expat-LICENSE.txt"),
    "LICENSE.txt": (".", "LICENSE.txt"),
    "VSTGUI-LICENSE.txt": ("vstgui4", "LICENSE"),
    "RapidJSON-LICENSE.txt": ("vstgui4", "vstgui/thirdparty/rapidjson/license.txt"),
    "miniz-LICENSE.txt": ("vstgui4", "vstgui/thirdparty/miniz/LICENSE"),
}
for variant, expected in ids.items():
    prefix = variant + ".vst3/Contents/Resources/"
    info = sdk_json(payloads[prefix + "moduleinfo.json"])
    assert info["Name"] == variant and tuple(c["CID"] for c in info["Classes"]) == expected
    assert info["Classes"][0]["Sub Categories"] == ["Instrument", "Synth"]
    for name, (origin, path) in resources.items():
        inventory = source_files if origin == "source" else {x["path"]: x for x in before["sdk"][origin]["files"]}
        data = payloads[prefix + name]
        assert digest(data) == inventory[path]["sha256"] and len(data) == inventory[path]["bytes"]

for path, data in payloads.items():
    if path.startswith(("presets/", "demos/")) or path in ("RIGHTS.md", "QUICKSTART.md"):
        source = source_files["docs/PREALPHA.md" if path == "QUICKSTART.md" else path]
        assert digest(data) == source["sha256"] and len(data) == source["bytes"]
bank = load_json(payloads["presets/starter/manifest.json"])
assert bank["preset_count"] == len(bank["presets"]) == 18
assert {"presets/starter/" + p["path"] for p in bank["presets"]} == {p for p in payloads if p.endswith(".vstpreset")}
for preset in bank["presets"]:
    data = payloads["presets/starter/" + preset["path"]]
    assert len(data) == preset["bytes"] and digest(data) == preset["sha256"]
    magic, version, class_id, offset = struct.unpack_from("<4sI32sQ", data)
    assert magic == b"VST3" and version == 1 and class_id.decode() == preset["class_id"]
    assert data[offset:offset+4] == b"List" and struct.unpack_from("<I", data, offset+4)[0] == 2
    assert offset + 48 == len(data)
    chunks = [struct.unpack_from("<4sQQ", data, offset+8+i*20) for i in range(2)]
    assert [x[0] for x in chunks] == [b"Comp", b"Info"]
    assert chunks[0][1] == 48 and chunks[0][1] + chunks[0][2] == chunks[1][1]
    assert chunks[1][1] + chunks[1][2] == offset
    state = data[chunks[0][1]:chunks[0][1]+chunks[0][2]]
    assert state.hex() == preset["state_hex"] and len(state) == preset["state_bytes"]
    assert struct.unpack_from("<4sHH", state) == (b"RHST", preset["state_version"], preset["model"])
    ET.fromstring(data[chunks[1][1]:chunks[1][1]+chunks[1][2]])
assert digest(payloads["demos/prealpha-demo.mid"]) == "bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199"

# A source bridge supplements, but never substitutes for, the native execution above.
previous_revision = "3c7613540a67f7b569b5331179dd533a8e332d9d"
def git_blob(revision, path):
    return subprocess.check_output(["git", "show", revision + ":" + path], cwd=ROOT)
previous_tree_rows = subprocess.check_output(["git", "ls-tree", "-r", "-z", previous_revision], cwd=ROOT)
previous_tree = {}
for row in previous_tree_rows.split(b"\0"):
    if row:
        metadata, path = row.split(b"\t", 1)
        previous_tree[path.decode()] = tuple(metadata.decode().split())
production_prefixes = ("include/", "src/", "apps/", "plugins/", "assets/")
production_paths = {path for path in tree_entries if path.startswith(production_prefixes)}
assert production_paths == {path for path in previous_tree if path.startswith(production_prefixes)}
production_changes = sorted(path for path in production_paths if tree_entries[path] != previous_tree[path])
assert production_changes == ["plugins/vst3/photo_editor.cpp"]
old_photo = git_blob(previous_revision, production_changes[0])
new_photo = git_blob(REV, production_changes[0])
overload_lines = b"    // Keep the inherited host-coordinate overload in this overload set.\n    using VSTGUI::VST3Editor::findParameter;\n\n"
assert new_photo.count(overload_lines) == 1
assert new_photo.replace(overload_lines, b"", 1) == old_photo
preset_demo_paths = {path for path in tree_entries if path.startswith(("presets/", "demos/"))}
assert preset_demo_paths == {path for path in previous_tree if path.startswith(("presets/", "demos/"))}
assert all(tree_entries[path] == previous_tree[path] for path in preset_demo_paths)
source_bridge = {
    "previous_revision": previous_revision,
    "current_revision": REV,
    "production_files": len(production_paths),
    "unchanged_production_files": len(production_paths) - len(production_changes),
    "changed_production_paths": production_changes,
    "photo_change": "Only protected inherited-overload using declaration, explanatory comment and blank line; removing those exact bytes restores the previous complete source.",
    "photo_previous_sha256": digest(old_photo),
    "photo_current_sha256": digest(new_photo),
    "preset_demo_files_unchanged": len(preset_demo_paths),
    "source_equality_is_not_binary_or_runtime_proof": True,
}

retained = []
for entry in diag.infolist():
    data = diag.read(entry.filename)
    retained.append({"path": entry.filename, "bytes": len(data), "sha256": digest(data),
                     "zip_external_attr": entry.external_attr, "zip_create_system": entry.create_system,
                     "zip_date_time": list(entry.date_time), "zip_compress_type": entry.compress_type})
retention = {"schema_version": 1, "source_revision": REV, "run_id": RUN_ID,
             "artifact": observed[DIAGNOSTIC_ID], "entries": retained,
             "scope": "Every regular-file diagnostic ZIP payload preserved byte for byte under linux/. Original ZIP container metadata is described, not recreated."}
retention_bytes = encoded(retention)
archive_path = EVIDENCE / "linux-diagnostics-full.tar.xz"
assert not archive_path.exists()
with tarfile.open(archive_path, "x:xz", format=tarfile.PAX_FORMAT) as target:
    for name, data in [("RETENTION.json", retention_bytes), *[("linux/"+e["path"], diag.read(e["path"])) for e in retained]]:
        member = tarfile.TarInfo(name)
        member.size = len(data)
        member.mode = 0o644
        target.addfile(member, io.BytesIO(data))
with tarfile.open(archive_path, "r:xz") as retained_tar:
    assert len(retained_tar.getmembers()) == len(retained) + 1
    assert retained_tar.extractfile("RETENTION.json").read() == retention_bytes
    for entry in retained:
        assert retained_tar.extractfile("linux/"+entry["path"]).read() == diag.read(entry["path"])

summary = {
    "schema_version": 1, "source_revision": REV, "run_id": RUN_ID,
    "job_id": JOB_ID, "status": "passed", "inspection_script_sha256": digest(Path(__file__).read_bytes()),
    "source_tracked_files": len(source_files), "source_inventory_sha256": before["source"]["files_sha256"],
    "source_tree": before["source"]["tree"], "before_snapshot_sha256": digest(before_bytes),
    "source_git_objects_and_bytes_rechecked": True,
    "source_before_after_identical_clean": True, "sdk_before_after_identical_clean": True, "sdk_expected_revisions": expected_sdk,
    "source_bridge": source_bridge,
    "environment": before["environment"], "toolchain": after["builds"][1]["toolchain"],
    "ctest": {"passed": 371, "failed": 0, "skipped": 0, "internal_skips": internal_skips,
              "sdk_validator_passes_each": 47, "moduleinfo_validator_passes": 3,
              "photo_lifecycle_cases": 13},
    "legacy": legacy["summary"], "legacy_raw_files_rehashed": 649,
    "legacy_raw_manifest_sha256": digest(raw_manifest_bytes),
    "package": {"name": tar_name, "bytes": len(tar_bytes), "sha256": digest(tar_bytes),
                "manifest_sha256": digest(manifest_bytes), "payload_entries": 72, "payload_files": 54,
                "presets": 18, "demos": [p for p in payloads if p.startswith("demos/")],
                "modules": current_modules, "archive_members": 73,
                "all_payload_hashes_sizes_modes_verified": True,
                "all_bundle_files_match_observed_current_ci_modules": True},
    "diagnostic_retention": {"archive": archive_path.name, "bytes": archive_path.stat().st_size,
                "sha256": digest(archive_path.read_bytes()), "payload_files": len(retained),
                "payload_bytes": sum(e["bytes"] for e in retained),
                "empty_payload_files": sum(e["bytes"] == 0 for e in retained),
                "archive_members": len(retained)+1, "all_payloads_reread_equal": True},
    "scope": "Artifact, log, source/object and retained-byte inspection only. No fresh build, CTest, plug-in execution, installation, DAW session, listening, device timing, minimum-distro qualification or fidelity claim."}
write_once(EVIDENCE / "linux-install.manifest.json", manifest_bytes)
write_once(EVIDENCE / "linux-install.tar.gz.sha256", package_zip.read(tar_name + ".sha256"))
write_once(EVIDENCE / "linux-delivery-inspection.json", encoded(summary))
print(json.dumps({"status": "passed", "source_files": len(source_files), "ctest": summary["ctest"],
                  "package": summary["package"], "retention": summary["diagnostic_retention"]}, indent=2))
