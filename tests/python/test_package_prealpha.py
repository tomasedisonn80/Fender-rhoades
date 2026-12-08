"""Packaging regression tests using deliberately synthetic, non-loadable modules."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import shutil
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("package_prealpha", ROOT / "tools/package_prealpha.py")
packager = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(packager)

# General package tests need headers that match the host filesystem's permission
# model. Windows cannot set POSIX execute bits on the ELF/Mach-O fixture files.
FIXTURE_PLATFORM = "Windows" if os.name == "nt" else "Linux"

# Independent fixture values from plugins/vst3/plugin_ids.hpp, including both
# classes for every variant; the module bytes themselves remain non-loadable.
FIXTURE_CLASSES = (
    (("Rhodes Research Prototype", "BDDA70F46F9244C1A5639EE371A0B804"),
     ("Rhodes Research Controller", "EA801E8B97864ED9B3A0E6572D81CE61")),
    (("Rhodes Research Filtered", "4C0E773A24FC4BE9B804BC71B8B98B33"),
     ("Rhodes Filtered Controller", "0569EDDBD21D4568A9ED52C3D8545B6D")),
    (("Rhodes Research Quadrature", "D73B886A72E04FC892435F1DC5F0B6A9"),
     ("Rhodes Quadrature Controller", "A45F23E1B68A4D79AF31472C8E909D52")),
)

# Formatting captured from the pinned SDK's actual Linux moduleinfo.json. Both
# object and array entries have trailing commas; empty Snapshots arrays do not.
SDK_MODULEINFO = b'''{
  "Name": "RhodesResearch",
  "Version": "0.1.0",
  "Factory Info": {
    "Vendor": "Rhodes Research",
    "URL": "https://github.com/tomasedisonn80/Fender-rhoades",
    "E-Mail": "",
    "Flags": {
      "Unicode": true,
      "Classes Discardable": false,
      "Component Non Discardable": false,
    },
  },
  "Classes": [
    {
      "CID": "BDDA70F46F9244C1A5639EE371A0B804",
      "Category": "Audio Module Class",
      "Name": "Rhodes Research Prototype",
      "Vendor": "Rhodes Research",
      "Version": "0.1.0",
      "SDKVersion": "VST 3.8.1",
      "Sub Categories": [
        "Instrument",
        "Synth",
      ],
      "Class Flags": 1,
      "Cardinality": 2147483647,
      "Snapshots": [
      ],
    },
    {
      "CID": "EA801E8B97864ED9B3A0E6572D81CE61",
      "Category": "Component Controller Class",
      "Name": "Rhodes Research Controller",
      "Vendor": "Rhodes Research",
      "Version": "0.1.0",
      "SDKVersion": "VST 3.8.1",
      "Class Flags": 0,
      "Cardinality": 2147483647,
      "Snapshots": [
      ],
    },
  ],
}'''


def sdk_moduleinfo(stem, classes):
    data = SDK_MODULEINFO.replace(b'"RhodesResearch"', json.dumps(stem).encode())
    for index, (old_name, old_cid) in enumerate(FIXTURE_CLASSES[0]):
        data = data.replace(json.dumps(old_name).encode(), f"@NAME{index}@".encode())
        data = data.replace(json.dumps(old_cid).encode(), f"@CID{index}@".encode())
    for index, (name, cid) in enumerate(classes):
        data = data.replace(f"@NAME{index}@".encode(), json.dumps(name).encode())
        data = data.replace(f"@CID{index}@".encode(), json.dumps(cid).encode())
    return data


class ModuleMetadataJsonTests(unittest.TestCase):
    def test_actual_sdk_format_including_nested_objects_and_arrays(self):
        metadata = packager.module_metadata_json(SDK_MODULEINFO)
        self.assertEqual(metadata["Name"], "RhodesResearch")
        self.assertEqual(metadata["Factory Info"]["Flags"], {
            "Unicode": True, "Classes Discardable": False, "Component Non Discardable": False,
        })
        self.assertEqual(tuple((entry["Name"], entry["CID"]) for entry in metadata["Classes"]),
                         FIXTURE_CLASSES[0])
        self.assertEqual(metadata["Classes"][0]["Sub Categories"], ["Instrument", "Synth"])
        self.assertTrue(all(entry["Snapshots"] == [] for entry in metadata["Classes"]))

    def test_trailing_commas_after_each_json_value_type(self):
        data = b'[[],{},true,false,null,-1,0,1.5,1e2,"",{"x":[1,],},]'
        self.assertEqual(packager.module_metadata_json(data),
                         [[], {}, True, False, None, -1, 0, 1.5, 100, "", {"x": [1]}])
        self.assertEqual(packager.module_metadata_json(b'{"x": [1,\t\r\n],\r\n}'), {"x": [1]})

    def test_delimiters_and_escaped_quotes_and_backslashes_in_strings_are_unchanged(self):
        values = [",]", ",}", '"quoted ,} [,]"', "\\", "\\\\", '\\",]', '\\\\",}',
                  "comma, \t\r\n]", "caf\u00e9 \u266b ,}"]
        for expected in (values, dict(zip(values, reversed(values)))):
            with self.subTest(expected=expected):
                data = json.dumps(expected, ensure_ascii=False).encode("utf-8")
                sdk_data = data[:-1] + b"," + data[-1:]
                self.assertEqual(packager.module_metadata_json(sdk_data), expected)

    def test_duplicate_keys_still_fail_with_trailing_commas(self):
        for data in (b'{"Classes": [], "Classes": [],}',
                     b'{"outer": {"Name": 1, "Name": 2,},}',
                     b'{"Name": 1, "\\u004eame": 2,}'):
            with self.subTest(data=data):
                with self.assertRaisesRegex(packager.PackageError, "Duplicate JSON key"):
                    packager.module_metadata_json(data)

    def test_nonfinite_values_and_overflow_still_fail(self):
        for number in (b"NaN", b"Infinity", b"-Infinity", b"1e999", b"-1e999"):
            with self.subTest(number=number):
                with self.assertRaisesRegex(packager.PackageError, "Invalid JSON"):
                    packager.module_metadata_json(b'{"value":' + number + b',}')

    def test_other_malformed_json_and_json5_extensions_are_rejected(self):
        invalid = (
            b"[,]", b"{,}", b"[ , ]", b"{ , }", b"[,1,]", b'{,"x":1,}',
            b"[1,,]", b'{"x":1,,}', b'{"x":,}', b'{"x",}', b"[1,}", b'{"x":1,]',
            b'{"x":1 /* comment */,}', b'{"x":1, // comment\n}',
            b"{'x':1,}", b"{x:1,}", b'{"x":+1,}', b'{"x":0x10,}',
            b'{"x":01,}', b'{"x":1e,}', b'{"x":True,}', b'{"x":undefined,}',
            b'{"x":"unterminated,}', b'{"x":"\\q",}', b'{}{}',
        )
        for data in invalid:
            with self.subTest(data=data):
                with self.assertRaises(json.JSONDecodeError):
                    packager.module_metadata_json(data)

    def test_ordinary_strict_json_still_rejects_trailing_commas(self):
        for data in (SDK_MODULEINFO, b"[1,]", b'{"x":1,}'):
            with self.subTest(data=data):
                with self.assertRaises(json.JSONDecodeError):
                    packager.strict_json(data)


def synthetic_module(target_platform, architecture="x86_64"):
    """Only the packaging header is modeled, never a runnable executable."""
    content = bytearray(128)
    if target_platform == "Linux":
        content[:6] = b"\x7fELF\x02\x01"
        struct.pack_into("<HH", content, 16, 3, 62 if architecture == "x86_64" else 183)
    elif target_platform == "Windows":
        content[:2] = b"MZ"
        struct.pack_into("<I", content, 60, 80)
        content[80:84] = b"PE\x00\x00"
        struct.pack_into("<H", content, 84, 0x8664 if architecture == "x86_64" else 0xaa64)
    elif architecture == "universal":
        content[:4] = b"\xca\xfe\xba\xbe"
        struct.pack_into(">I", content, 4, 2)
        struct.pack_into(">I", content, 8, 0x01000007)
        struct.pack_into(">I", content, 28, 0x0100000c)
    else:
        content[:4] = b"\xcf\xfa\xed\xfe"
        struct.pack_into("<I", content, 4, 0x01000007 if architecture == "x86_64" else 0x0100000c)
    return content


class PrealphaPackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="rhodes-package-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.source = self.root / "source"
        self.bundles = self.root / "bundles"
        self.output = self.root / "out"
        self.source.mkdir()
        self.bundles.mkdir()
        self.write("CMakeLists.txt", b"# synthetic package fixture\n")
        self.write("RIGHTS.md", b"No license selected. Synthetic test input.\n")
        self.write("docs/PREALPHA.md", b"# Synthetic first-play instructions\n")
        for directory in ("cmake", "include", "src", "plugins/vst3"):
            (self.source / directory).mkdir(parents=True, exist_ok=True)
            self.write(f"{directory}/fixture.txt", b"synthetic source input\n")
        for name, relative in packager.PROJECT_RESOURCES.items():
            self.write(relative, b"synthetic resource: " + name.encode() + b"\n")
        shutil.copytree(ROOT / "presets", self.source / "presets")
        shutil.copytree(ROOT / "demos", self.source / "demos")
        self.licenses = {name: f"Synthetic notice {name}\n".encode() for name in packager.LICENSE_SHA256}
        self.addCleanup(patch.stopall)
        patch.object(packager, "LICENSE_SHA256", {k: hashlib.sha256(v).hexdigest()
                                                 for k, v in self.licenses.items()}).start()
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.git("add", ".")
        self.git("-c", "user.name=Packaging fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "Synthetic fixture")
        self.head = self.git("rev-parse", "HEAD").stdout.strip()

    def git(self, *arguments):
        return subprocess.run(["git", "-C", str(self.source), *arguments], check=True,
                              capture_output=True, text=True)

    def write(self, relative, data):
        destination = self.source / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)

    def fixture_bundles(self, target_platform=None, architecture="x86_64", crlf=False):
        target_platform = target_platform or FIXTURE_PLATFORM
        if target_platform != "Windows" and os.name != "posix":
            self.skipTest(f"{target_platform} bundle fixtures require POSIX executable permission bits")
        modules = {}
        for stem, classes in zip(packager.BUNDLES, FIXTURE_CLASSES):
            bundle = self.bundles / f"{stem}.vst3"
            resources = bundle / "Contents/Resources"
            resources.mkdir(parents=True)
            for name, data in self.licenses.items():
                (resources / name).write_bytes(data.replace(b"\n", b"\r\n") if crlf else data)
            for name, relative in packager.PROJECT_RESOURCES.items():
                (resources / name).write_bytes((self.source / relative).read_bytes())
            (resources / "moduleinfo.json").write_text(json.dumps({"Classes": [
                {"Name": name, "CID": cid} for name, cid in classes
            ]}), encoding="utf-8")
            if target_platform == "Linux":
                folder = "x86_64-linux" if architecture == "x86_64" else "aarch64-linux"
                module = bundle / "Contents" / folder / f"{stem}.so"
            elif target_platform == "Windows":
                folder = "x86_64-win" if architecture == "x86_64" else "arm64-win"
                module = bundle / "Contents" / folder / f"{stem}.vst3"
            else:
                module = bundle / "Contents/MacOS" / stem
                (bundle / "Contents/Info.plist").write_bytes(plistlib.dumps({
                    "CFBundleExecutable": stem, "CFBundlePackageType": "BNDL",
                }))
            module.parent.mkdir(parents=True)
            module.write_bytes(synthetic_module(target_platform, architecture))
            if target_platform != "Windows":
                module.chmod(0o755)
            modules[stem] = module
        return modules

    def package(self, target_platform=None, architecture="x86_64", name="test-package"):
        return packager.package(self.bundles, self.output, self.source,
                                target_platform or FIXTURE_PLATFORM, architecture, name)

    @property
    def first_resources(self):
        return self.bundles / "RhodesResearch.vst3/Contents/Resources"

    def test_mark_i_is_opt_in_and_requires_its_own_editor_resource(self):
        modules = self.fixture_bundles()
        stem = "RhodesMarkI"
        bundle = self.bundles / (stem + ".vst3")
        shutil.copytree(self.bundles / "RhodesResearch.vst3", bundle)
        module = bundle / modules["RhodesResearch"].relative_to(self.bundles / "RhodesResearch.vst3")
        module.rename(module.with_name(module.name.replace("RhodesResearch", stem)))
        resources = bundle / "Contents/Resources"
        (resources / "moduleinfo.json").write_text(json.dumps({"Classes": [
            {"Name": "Rhodes Mark I", "CID": "52484D31734B45599A2B4C8D1973F001"},
            {"Name": "Rhodes Mark I Controller", "CID": "52484D31734B45599A2B4C8D1973C001"},
        ]}), encoding="utf-8")
        default = json.loads(Path(self.package()["manifest"]).read_bytes())
        self.assertEqual(len(default["modules"]), 3)
        args = (self.bundles, self.output, self.source, FIXTURE_PLATFORM, "x86_64", "with-mark-i")
        with self.assertRaisesRegex(packager.PackageError, "rhodes-mark-i.uidesc"):
            packager.package(*args, include_mark_i=True)
        ui = b"Mark I test editor resource"
        self.write("plugins/vst3/resources/rhodes-mark-i.uidesc", ui)
        (resources / "rhodes-mark-i.uidesc").write_bytes(ui)
        packaged = packager.package(*args, include_mark_i=True)
        manifest = json.loads(Path(packaged["manifest"]).read_bytes())
        self.assertEqual(len(manifest["modules"]), 4)
        self.assertEqual(manifest["modules"][-1]["bundle"], bundle.name)

    def test_archive_preserves_all_files_modes_and_records_source_without_execution_claim(self):
        modules = self.fixture_bundles()
        self.write("docs/PREALPHA.md", b"# Updated synthetic first-play instructions\n")
        self.write("demos/notes/fixture.txt", b"Additional synthetic demo documentation\n")
        result = self.package()
        manifest_bytes = Path(result["manifest"]).read_bytes()
        manifest = json.loads(manifest_bytes)
        self.assertEqual(manifest["source"]["revision"], self.head)
        self.assertTrue(manifest["source"]["dirty"])
        self.assertIn("Not performed", manifest["verification"]["plugin_execution"])
        self.assertTrue(manifest["presets_included"])
        self.assertTrue(manifest["demos_included"])
        self.assertIn("generated MIDI demo", manifest["verification"]["scope"])
        self.assertGreater(len(manifest["source"]["build_input_files"]), 4)
        self.assertEqual(manifest["platform"], FIXTURE_PLATFORM)
        self.assertEqual(manifest["modules"], [
            {"bundle": f"{stem}.vst3", "module": module.relative_to(self.bundles).as_posix()}
            for stem, module in modules.items()
        ])
        with tarfile.open(result["archive"], "r:gz") as archive:
            self.assertEqual(archive.extractfile("MANIFEST.json").read(), manifest_bytes)
            self.assertEqual(archive.extractfile("QUICKSTART.md").read(),
                             (self.source / "docs/PREALPHA.md").read_bytes())
            for entry in manifest["entries"]:
                member = archive.getmember(entry["path"])
                self.assertEqual(member.mode, entry["mode"])
                if member.isfile():
                    data = archive.extractfile(member).read()
                    self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
                    self.assertEqual(len(data), entry["size_bytes"])
            self.assertEqual(len([name for name in archive.getnames()
                                  if name.endswith(".vstpreset")]), 18)
            self.assertEqual(archive.extractfile("presets/starter/manifest.json").read(),
                             (ROOT / "presets/starter/manifest.json").read_bytes())
            self.assertEqual(archive.extractfile("presets/README.md").read(),
                             (ROOT / "presets/README.md").read_bytes())
            for path in sorted((self.source / "demos").rglob("*")):
                if path.is_file():
                    relative = path.relative_to(self.source).as_posix()
                    self.assertEqual(archive.extractfile(relative).read(), path.read_bytes())
        observed = hashlib.sha256(Path(result["archive"]).read_bytes()).hexdigest()
        self.assertEqual(observed, result["archive_sha256"])
        self.assertEqual(Path(result["checksum"]).read_text(), f"{observed}  test-package.tar.gz\n")

    @unittest.skipUnless(os.name == "posix", "Requires POSIX executable permission bits")
    def test_posix_archive_preserves_file_and_directory_permission_bits(self):
        modules = self.fixture_bundles("Linux")
        expected_modes = {module: 0o751 for module in modules.values()}
        expected_modes[self.first_resources] = 0o750
        expected_modes[self.first_resources / "LICENSE.txt"] = 0o640
        for path, mode in expected_modes.items():
            path.chmod(mode)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), mode)
        result = self.package("Linux")
        manifest = json.loads(Path(result["manifest"]).read_bytes())
        entries = {entry["path"]: entry for entry in manifest["entries"]}
        with tarfile.open(result["archive"], "r:gz") as archive:
            for path, mode in expected_modes.items():
                relative = path.relative_to(self.bundles).as_posix()
                with self.subTest(path=relative):
                    self.assertEqual(entries[relative]["mode"], mode)
                    self.assertEqual(archive.getmember(relative).mode, mode)

    @unittest.skipUnless(os.name == "posix", "Requires POSIX executable permission bits")
    def test_nonexecutable_posix_module_cannot_publish(self):
        for target_platform in ("Linux", "Darwin"):
            with self.subTest(target_platform=target_platform):
                modules = self.fixture_bundles(target_platform)
                modules["RhodesResearch"].chmod(0o644)
                with self.assertRaisesRegex(packager.PackageError, "Native module is not executable"):
                    self.package(target_platform)
                self.assertFalse(self.output.exists())
            shutil.rmtree(self.bundles)
            self.bundles.mkdir()

    def test_universal_macos_package_retains_safe_internal_symlink(self):
        self.fixture_bundles("Darwin", "universal")
        link = self.first_resources / "NoticeAlias.txt"
        try:
            link.symlink_to("LICENSE.txt")
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation is unavailable")
        result = self.package("Darwin", "universal")
        with tarfile.open(result["archive"], "r:gz") as archive:
            member = archive.getmember("RhodesResearch.vst3/Contents/Resources/NoticeAlias.txt")
            self.assertTrue(member.issym())
            self.assertEqual(member.linkname, "LICENSE.txt")

    def test_sdk_format_metadata_is_preserved_byte_for_byte_in_archive_and_manifest(self):
        self.fixture_bundles()
        originals = {}
        for stem, classes in zip(packager.BUNDLES, FIXTURE_CLASSES):
            relative = f"{stem}.vst3/Contents/Resources/moduleinfo.json"
            data = sdk_moduleinfo(stem, classes)
            (self.bundles / relative).write_bytes(data)
            originals[relative] = data
        result = self.package()
        manifest = json.loads(Path(result["manifest"]).read_bytes())
        entries = {entry["path"]: entry for entry in manifest["entries"]}
        with tarfile.open(result["archive"], "r:gz") as archive:
            for relative, data in originals.items():
                with self.subTest(relative=relative):
                    self.assertEqual((self.bundles / relative).read_bytes(), data)
                    self.assertEqual(archive.extractfile(relative).read(), data)
                    self.assertEqual(entries[relative]["sha256"], hashlib.sha256(data).hexdigest())
                    self.assertEqual(entries[relative]["size_bytes"], len(data))

    def test_windows_arm64_package_and_crlf_notices(self):
        self.fixture_bundles("Windows", "arm64", crlf=True)
        result = self.package("Windows", "ARM64")
        self.assertEqual(json.loads(Path(result["manifest"]).read_bytes())["architecture"], "arm64")

    def test_linux_arm64_path_and_header(self):
        self.fixture_bundles("Linux", "arm64")
        result = self.package("Linux", "aarch64")
        self.assertTrue(Path(result["archive"]).is_file())

    def test_lowercase_class_ids_and_reordered_classes_are_accepted(self):
        self.fixture_bundles()
        for stem in packager.BUNDLES:
            info = self.bundles / f"{stem}.vst3/Contents/Resources/moduleinfo.json"
            metadata = json.loads(info.read_bytes())
            metadata["Classes"].reverse()
            for entry in metadata["Classes"]:
                entry["CID"] = entry["CID"].lower()
            info.write_text(json.dumps(metadata), encoding="utf-8")
        self.assertTrue(Path(self.package()["archive"]).is_file())

    def test_source_root_generators_are_never_executed(self):
        self.fixture_bundles()
        for filename in ("generate_starter_presets.py", "generate_prealpha_demo.py"):
            self.write(f"tools/{filename}",
                       b"raise AssertionError('source-root code must not be executed')\n")
        self.assertTrue(Path(self.package()["archive"]).is_file())

    def test_missing_presets_tree_or_empty_starter_bank_cannot_publish(self):
        self.fixture_bundles()
        shutil.rmtree(self.source / "presets")
        with self.assertRaisesRegex(packager.PackageError, "Presets must be a real directory"):
            self.package()
        self.write("presets/README.md", (ROOT / "presets/README.md").read_bytes())
        with self.assertRaisesRegex(packager.PackageError, "Starter bank must be a real directory"):
            self.package()
        (self.source / "presets/starter").mkdir()
        with self.assertRaisesRegex(packager.PackageError, "Starter bank files differ"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_each_required_preset_manifest_and_readme_cannot_be_missing(self):
        self.fixture_bundles()
        required = sorted(path for path in (self.source / "presets").rglob("*") if path.is_file())
        self.assertEqual(len(required), 20)
        for path in required:
            with self.subTest(path=path.relative_to(self.source)):
                original = path.read_bytes()
                path.unlink()
                try:
                    with self.assertRaisesRegex(packager.PackageError,
                                                "Starter bank files differ|Missing regular file"):
                        self.package()
                    self.assertFalse(self.output.exists())
                finally:
                    path.write_bytes(original)

    def test_changed_presets_and_changed_or_extra_manifest_payloads_are_rejected(self):
        self.fixture_bundles()
        bank = self.source / "presets/starter"
        preset = bank / "Direct/01-Init.vstpreset"
        manifest = bank / "manifest.json"
        original_preset, original_manifest = preset.read_bytes(), manifest.read_bytes()
        preset.write_bytes(original_preset[:-1] + bytes([original_preset[-1] ^ 1]))
        altered = json.loads(original_manifest)
        altered["presets"][0]["sha256"] = hashlib.sha256(preset.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(altered), encoding="utf-8")
        with self.assertRaisesRegex(packager.PackageError, "Starter bank generated file is stale or changed"):
            self.package()
        preset.write_bytes(original_preset)
        with self.assertRaisesRegex(packager.PackageError, "Starter bank generated file is stale or changed"):
            self.package()
        manifest.write_bytes(original_manifest)
        (bank / "unexpected.vstpreset").write_bytes(original_preset)
        with self.assertRaisesRegex(packager.PackageError, "Starter bank files differ"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_missing_demos_tree_cannot_publish(self):
        self.fixture_bundles()
        shutil.rmtree(self.source / "demos")
        with self.assertRaisesRegex(packager.PackageError, "Demos must be a real directory"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_each_required_demo_file_missing_or_empty_cannot_publish(self):
        self.fixture_bundles()
        for filename in ("README.md", "prealpha-demo.mid"):
            path = self.source / "demos" / filename
            original = path.read_bytes()
            with self.subTest(filename=filename):
                path.unlink()
                try:
                    with self.assertRaisesRegex(packager.PackageError, "Missing regular file"):
                        self.package()
                    path.write_bytes(b"")
                    with self.assertRaisesRegex(packager.PackageError, "Empty or oversized file"):
                        self.package()
                    self.assertFalse(self.output.exists())
                finally:
                    path.write_bytes(original)

    def test_changed_truncated_or_invalid_midi_demo_cannot_publish(self):
        self.fixture_bundles()
        path = self.source / "demos/prealpha-demo.mid"
        original = path.read_bytes()
        for content in (original[:-1] + bytes([original[-1] ^ 1]),
                        original[:-1], b"not a MIDI file\n"):
            with self.subTest(content_length=len(content)):
                path.write_bytes(content)
                with self.assertRaisesRegex(packager.PackageError, "Generated MIDI demo is stale or changed"):
                    self.package()
                self.assertFalse(self.output.exists())

    def test_demo_symlinks_cannot_publish(self):
        self.fixture_bundles()
        demos = self.source / "demos"
        for filename in ("README.md", "prealpha-demo.mid", "alias.mid"):
            path = demos / filename
            original = path.read_bytes() if path.exists() else None
            if original is not None:
                path.unlink()
            try:
                try:
                    path.symlink_to("prealpha-demo.mid" if filename != "prealpha-demo.mid" else "README.md")
                except (OSError, NotImplementedError):
                    self.skipTest("Symlink creation is unavailable")
                with self.subTest(filename=filename):
                    with self.assertRaisesRegex(packager.PackageError,
                                                "Missing regular file|Symlink outside a plug-in bundle"):
                        self.package()
                    self.assertFalse(self.output.exists())
            finally:
                if path.is_symlink():
                    path.unlink()
                if original is not None:
                    path.write_bytes(original)

    def test_symlink_demo_root_cannot_publish(self):
        self.fixture_bundles()
        demos = self.source / "demos"
        target = self.root / "original-demos"
        demos.rename(target)
        try:
            demos.symlink_to(target, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation is unavailable")
        with self.assertRaisesRegex(packager.PackageError, "Demos must be a real directory"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_case_colliding_demo_paths_cannot_publish(self):
        self.fixture_bundles()
        if (self.source / "demos/readme.md").exists():
            self.skipTest("Filesystem cannot represent both case-colliding filenames")
        self.write("demos/readme.md", b"Conflicting synthetic documentation\n")
        with self.assertRaisesRegex(packager.PackageError, "duplicate or case-colliding paths"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_missing_or_malformed_macos_plist_cannot_publish(self):
        self.fixture_bundles("Darwin")
        plist = self.bundles / "RhodesResearch.vst3/Contents/Info.plist"
        plist.unlink()
        with self.assertRaisesRegex(packager.PackageError, "Missing regular file.*Info.plist"):
            self.package("Darwin")
        for content in (b"not a plist", b"<?xml version='1.0'?><plist><dict>",
                        b"bplist00\x00\x01", plistlib.dumps(["not a dictionary"])):
            with self.subTest(content=content):
                plist.write_bytes(content)
                with self.assertRaisesRegex(packager.PackageError, "Info.plist"):
                    self.package("Darwin")
        self.assertFalse(self.output.exists())

    def test_wrong_or_unsafe_macos_executable_and_bundle_type_are_rejected(self):
        self.fixture_bundles("Darwin")
        for stem in packager.BUNDLES:
            plist = self.bundles / f"{stem}.vst3/Contents/Info.plist"
            original = plist.read_bytes()
            for executable in ("OtherModule", f"../{stem}", f"/{stem}", "", [stem], None):
                with self.subTest(stem=stem, executable=executable):
                    info = {"CFBundlePackageType": "BNDL"}
                    if executable is not None:
                        info["CFBundleExecutable"] = executable
                    plist.write_bytes(plistlib.dumps(info))
                    with self.assertRaisesRegex(packager.PackageError, "CFBundleExecutable"):
                        self.package("Darwin")
            for package_type in ("APPL", "FMWK", "", None):
                with self.subTest(stem=stem, package_type=package_type):
                    info = {"CFBundleExecutable": stem}
                    if package_type is not None:
                        info["CFBundlePackageType"] = package_type
                    plist.write_bytes(plistlib.dumps(info))
                    with self.assertRaisesRegex(packager.PackageError, "CFBundlePackageType"):
                        self.package("Darwin")
            plist.write_bytes(original)
        self.assertFalse(self.output.exists())

    def test_symlink_macos_plist_cannot_publish(self):
        self.fixture_bundles("Darwin")
        contents = self.bundles / "RhodesResearch.vst3/Contents"
        plist = contents / "Info.plist"
        plist.rename(contents / "ActualInfo.plist")
        try:
            plist.symlink_to("ActualInfo.plist")
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation is unavailable")
        with self.assertRaisesRegex(packager.PackageError, "Missing regular file.*Info.plist"):
            self.package("Darwin")
        self.assertFalse(self.output.exists())

    def test_source_metadata_preserves_clean_and_modified_git_status(self):
        clean = packager.source_metadata(self.source)
        self.assertFalse(clean["dirty"])
        self.assertEqual(clean["status_porcelain"], [])
        self.write("CMakeLists.txt", b"# modified synthetic input\n")
        changed = packager.source_metadata(self.source)
        self.assertTrue(changed["dirty"])
        self.assertIn(" M CMakeLists.txt", changed["status_porcelain"])
        record = next(item for item in changed["build_input_files"] if item["path"] == "CMakeLists.txt")
        self.assertEqual(record["sha256"], hashlib.sha256(b"# modified synthetic input\n").hexdigest())

    def test_missing_bundle_or_notice_cannot_publish(self):
        self.fixture_bundles()
        (self.first_resources / "LICENSE.txt").unlink()
        with self.assertRaisesRegex(packager.PackageError, "Missing regular file"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_notice_tampering_and_source_resource_mismatch_are_rejected(self):
        self.fixture_bundles()
        notice = self.first_resources / "LICENSE.txt"
        original = notice.read_bytes()
        notice.write_bytes(original + b"changed")
        with self.assertRaisesRegex(packager.PackageError, "Pinned license"):
            self.package()
        notice.write_bytes(original)
        (self.first_resources / "rhodes-suitcase.uidesc").write_bytes(b"different editor")
        with self.assertRaisesRegex(packager.PackageError, "differs from source"):
            self.package()

    def test_wrong_module_architecture_or_format_is_rejected(self):
        modules = self.fixture_bundles()
        module = modules["RhodesResearch"]
        module.write_bytes(synthetic_module(FIXTURE_PLATFORM, "arm64"))
        with self.assertRaisesRegex(packager.PackageError, "architecture"):
            self.package()
        module.write_bytes(b"not an executable\n")
        with self.assertRaisesRegex(packager.PackageError, "PE" if FIXTURE_PLATFORM == "Windows" else "ELF"):
            self.package()

    def test_swapped_module_metadata_and_duplicate_json_keys_are_rejected(self):
        self.fixture_bundles()
        info = self.first_resources / "moduleinfo.json"
        for data in (b'{"Classes": [], "Classes": []}', b'{"Classes": [], "Classes": [],}'):
            with self.subTest(data=data):
                info.write_bytes(data)
                with self.assertRaisesRegex(packager.PackageError, "Duplicate JSON"):
                    self.package()
        wrong_names = json.dumps({"Classes": [
            {"Name": name, "CID": "0" * 32} for name in packager.CLASS_NAMES[1]
        ]}).encode()
        for data in (wrong_names, sdk_moduleinfo("RhodesResearch", FIXTURE_CLASSES[1])):
            with self.subTest(data=data):
                info.write_bytes(data)
                with self.assertRaisesRegex(packager.PackageError, "class names"):
                    self.package()

    def test_wrong_swapped_and_duplicate_class_ids_cannot_publish(self):
        self.fixture_bundles()
        for stem in packager.BUNDLES:
            info = self.bundles / f"{stem}.vst3/Contents/Resources/moduleinfo.json"
            original = info.read_bytes()
            expected_ids = [entry["CID"] for entry in json.loads(original)["Classes"]]
            invalid_ids = (("0" * 32, expected_ids[1]), (expected_ids[0], "0" * 32),
                           tuple(reversed(expected_ids)), (expected_ids[0], expected_ids[0]),
                           (expected_ids[1], expected_ids[1]))
            for identifiers in invalid_ids:
                with self.subTest(stem=stem, identifiers=identifiers):
                    metadata = json.loads(original)
                    for entry, cid in zip(metadata["Classes"], identifiers):
                        entry["CID"] = cid
                    classes = [(entry["Name"], entry["CID"]) for entry in metadata["Classes"]]
                    for data in (json.dumps(metadata).encode(), sdk_moduleinfo(stem, classes)):
                        with self.subTest(sdk_format=data.startswith(b"{\n")):
                            info.write_bytes(data)
                            with self.assertRaisesRegex(packager.PackageError, "class identifier for its name"):
                                self.package()
                            self.assertFalse(self.output.exists())
            info.write_bytes(original)

    def test_escaping_dangling_and_absolute_symlinks_are_rejected(self):
        self.fixture_bundles()
        outside = self.root / "outside.txt"
        outside.write_bytes(b"outside")
        link = self.first_resources / "escaped.txt"
        for target in ("../../../../outside.txt", "absent.txt", str(outside)):
            with self.subTest(target=target):
                try:
                    link.symlink_to(target)
                except (OSError, NotImplementedError):
                    self.skipTest("Symlink creation is unavailable")
                try:
                    with self.assertRaises(packager.PackageError):
                        self.package()
                finally:
                    link.unlink()
        self.assertFalse(self.output.exists())

    def test_unsafe_file_names_are_rejected(self):
        self.fixture_bundles()
        if os.name == "nt":
            self.skipTest("Windows itself rejects this fixture filename")
        (self.first_resources / "unsafe\\name").write_bytes(b"payload")
        with self.assertRaisesRegex(packager.PackageError, "Unsafe archive path"):
            self.package()

    def test_existing_output_is_preserved(self):
        self.fixture_bundles()
        self.output.mkdir()
        sentinel = self.output / "test-package.tar.gz.sha256"
        sentinel.write_bytes(b"existing output")
        with self.assertRaisesRegex(packager.PackageError, "already exists"):
            self.package()
        self.assertEqual(sentinel.read_bytes(), b"existing output")
        self.assertEqual(list(self.output.iterdir()), [sentinel])

    def test_changed_input_is_detected_before_publication(self):
        self.fixture_bundles()
        original_add = packager.add_entry
        changed = False

        def change_then_add(archive, entry, path, data=None):
            nonlocal changed
            if entry["path"] == "QUICKSTART.md" and not changed:
                path.write_bytes(b"x" * entry["size_bytes"])
                changed = True
            return original_add(archive, entry, path, data)

        with patch.object(packager, "add_entry", side_effect=change_then_add):
            with self.assertRaisesRegex(packager.PackageError, "content mismatch"):
                self.package()
        self.assertEqual(list(self.output.iterdir()), [])

    def test_changed_demo_during_packaging_is_detected_before_publication(self):
        self.fixture_bundles()
        original_add = packager.add_entry

        def change_then_add(archive, entry, path, data=None):
            if entry["path"] == "demos/prealpha-demo.mid":
                path.write_bytes(b"x" * entry["size_bytes"])
            return original_add(archive, entry, path, data)

        with patch.object(packager, "add_entry", side_effect=change_then_add):
            with self.assertRaisesRegex(packager.PackageError, "content mismatch"):
                self.package()
        self.assertEqual(list(self.output.iterdir()), [])

    def test_publication_failure_rolls_back_only_new_outputs(self):
        self.fixture_bundles()
        original_link = os.link
        calls = 0

        def fail_second(source, destination):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("synthetic publication failure")
            return original_link(source, destination)

        with patch.object(packager.os, "link", side_effect=fail_second):
            with self.assertRaisesRegex(OSError, "synthetic publication failure"):
                self.package()
        self.assertEqual(list(self.output.iterdir()), [])

    def test_output_cannot_be_inside_input_bundles(self):
        self.fixture_bundles()
        self.output = self.bundles / "output"
        with self.assertRaisesRegex(packager.PackageError, "outside the bundle root"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_output_cannot_be_inside_demos(self):
        self.fixture_bundles()
        self.output = self.source / "demos/output"
        with self.assertRaisesRegex(packager.PackageError, "outside demos"):
            self.package()
        self.assertFalse(self.output.exists())

    def test_missing_quickstart_and_unsafe_name_are_actionable(self):
        self.fixture_bundles()
        with self.assertRaisesRegex(packager.PackageError, "filename stem"):
            self.package(name="../escape")
        (self.source / "docs/PREALPHA.md").unlink()
        with self.assertRaisesRegex(packager.PackageError, "PREALPHA.md"):
            self.package()

    def test_cli_returns_failure_without_traceback_for_missing_input(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools/package_prealpha.py"),
                                 "--bundle-root", str(self.root / "missing"),
                                 "--output-dir", str(self.output)],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Pre-alpha packaging failed", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
