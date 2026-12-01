"""Independent file-format and compatibility checks for the starter preset bank."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/generate_starter_presets.py"
SPEC = importlib.util.spec_from_file_location("starter_presets", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Cannot load starter preset generator")
generator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generator)


def read_container(data: bytes) -> tuple[str, dict[bytes, bytes]]:
    """Test oracle: walk the documented SDK format independently of generation."""
    if len(data) < 56 or data[:4] != b"VST3" or int.from_bytes(data[4:8], "little") != 1:
        raise ValueError("Invalid container header")
    class_id = data[8:40].decode("ascii")
    if re.fullmatch(r"[A-F0-9]{32}", class_id) is None:
        raise ValueError("Noncanonical class ID")
    table = int.from_bytes(data[40:48], "little", signed=True)
    if table < 48 or table + 8 > len(data) or data[table:table + 4] != b"List":
        raise ValueError("Invalid chunk-list offset")
    count = int.from_bytes(data[table + 4:table + 8], "little", signed=True)
    if not 1 <= count <= 128 or table + 8 + 20 * count != len(data):
        raise ValueError("Invalid chunk count or trailing data")
    chunks = {}
    extents = []
    for index in range(count):
        pos = table + 8 + 20 * index
        name = data[pos:pos + 4]
        offset = int.from_bytes(data[pos + 4:pos + 12], "little", signed=True)
        size = int.from_bytes(data[pos + 12:pos + 20], "little", signed=True)
        if name in chunks or offset < 48 or size <= 0 or offset + size > table:
            raise ValueError("Invalid chunk bounds or duplicate ID")
        chunks[name] = data[offset:offset + size]
        extents.append((offset, offset + size))
    extents.sort()
    if extents[0][0] != 48 or extents[-1][1] != table:
        raise ValueError("Unaccounted payload bytes")
    if any(left[1] != right[0] for left, right in zip(extents, extents[1:])):
        raise ValueError("Overlapping chunks or gaps")
    return class_id, chunks


class StarterPresetTests(unittest.TestCase):
    def run_cli(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-S", str(SCRIPT), *args], cwd=cwd,
                              capture_output=True, text=True, check=False, timeout=10)

    def snapshot_directory(self, directory: Path) -> dict:
        """Capture names, kinds, timestamps and regular bytes without opening FIFOs."""
        snapshot = {}
        for path in (directory, *sorted(directory.rglob("*"))):
            status = path.lstat()
            snapshot[path.relative_to(directory).as_posix()] = (
                status.st_mode, status.st_mtime_ns,
                path.read_bytes() if stat.S_ISREG(status.st_mode) else None)
        return snapshot

    def test_committed_bank_and_manifest_match(self):
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((generator.DEFAULT_OUTPUT / "manifest.json").read_text())
        self.assertEqual(manifest["preset_count"], 18)
        self.assertEqual(len({entry["path"] for entry in manifest["presets"]}), 18)
        for entry in manifest["presets"]:
            with self.subTest(path=entry["path"]):
                data = (generator.DEFAULT_OUTPUT / entry["path"]).read_bytes()
                uid, chunks = read_container(data)
                self.assertEqual(len(data), entry["bytes"])
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
                self.assertEqual(uid, entry["class_id"])
                self.assertEqual(chunks[b"Comp"].hex(), entry["state_hex"])
                self.assertEqual(len(chunks[b"Comp"]), entry["state_bytes"])
                self.assertEqual(set(chunks), {b"Comp", b"Info"})
                attributes = {node.attrib["id"]: node.attrib["value"]
                              for node in ET.fromstring(chunks[b"Info"])}
                self.assertEqual(attributes["PlugInName"], entry["variant"])
                self.assertEqual(attributes["PlugInCategory"], "Instrument|Synth")
                # VST3 SDK vstpresetkeys.h: MusicalInstrument::kKeyboardEPiano.
                self.assertEqual(attributes["MusicalInstrument"], "Keyboard|E. Piano")
                self.assertEqual(attributes["Name"], entry["name"])

    def test_processor_ids_follow_source_and_portable_text_order(self):
        header = (ROOT / "plugins/vst3/plugin_ids.hpp").read_text()
        source_ids = re.findall(r"kProcessorUID\{([^}]+)\}", header)
        canonical_ids = {"".join(f"{int(word, 16):08X}" for word in re.findall(r"0x([0-9A-Fa-f]+)", definition))
                         for definition in source_ids}
        self.assertEqual(canonical_ids, {variant["class_id"] for variant in generator.VARIANTS})
        for uid in canonical_ids:
            # Windows FUID stores Data1/2/3 in native little-endian GUID fields;
            # the canonical textual form returns the same words, not those raw bytes.
            guid = bytes.fromhex(uid)
            windows_bytes = guid[0:4][::-1] + guid[4:6][::-1] + guid[6:8][::-1] + guid[8:]
            text = (f"{int.from_bytes(windows_bytes[:4], 'little'):08X}"
                    f"{int.from_bytes(windows_bytes[4:6], 'little'):04X}"
                    f"{int.from_bytes(windows_bytes[6:8], 'little'):04X}"
                    + windows_bytes[8:].hex().upper())
            self.assertEqual(text, uid)

    def test_init_is_exact_legacy_golden(self):
        for model, directory in enumerate(("Direct", "Filtered", "Quadrature"), 1):
            data = (generator.DEFAULT_OUTPUT / directory / "01-Init.vstpreset").read_bytes()
            _, chunks = read_container(data)
            # RHST, v1, immutable model, binary32 0.5 gain, binary32 +0 pedal.
            self.assertEqual(chunks[b"Comp"], bytes.fromhex(
                f"524853540100{model:02x}000000003f00000000"))

    def test_shaped_presets_have_valid_full_state_and_conservative_gain(self):
        for path in generator.DEFAULT_OUTPUT.glob("*/*.vstpreset"):
            if path.name == "01-Init.vstpreset":
                continue
            with self.subTest(path=path):
                _, chunks = read_container(path.read_bytes())
                state = chunks[b"Comp"]
                self.assertEqual(len(state), 40)
                self.assertEqual(state[:6], b"RHST\x03\x00")
                values = struct.unpack("<8f", state[8:])
                self.assertTrue(all(math.isfinite(v) and 0 <= v <= 1 for v in values))
                self.assertLess(values[0], 0.5)
                self.assertEqual(values[1:3], (0, 1))
                self.assertIn(values[7], (0, 1))
                self.assertEqual(values[7] != 0, path.name.startswith(("05-", "06-")))

    def test_expression_compatibility_and_canonical_signed_zero(self):
        state = list(generator.DEFAULT_STATE)
        state[2] = 0.25
        encoded = generator.encode_state(2, tuple(state))
        self.assertEqual(encoded, bytes.fromhex("52485354020002000000003f000000000000803e"))
        state[2] = 1.0
        state[1] = -0.0
        state[5] = -0.0
        self.assertEqual(generator.encode_state(2, tuple(state)),
                         bytes.fromhex("52485354010002000000003f00000000"))

    def test_state_encoder_rejects_invalid_controls_and_models(self):
        for index in (0, 2, 3, 4, 5, 6):
            for bad in (float("nan"), float("inf"), -1e-30, 1.01):
                state = list(generator.DEFAULT_STATE)
                state[index] = bad
                with self.subTest(index=index, bad=bad), self.assertRaises(ValueError):
                    generator.encode_state(1, tuple(state))
        for index in (1, 7):
            state = list(generator.DEFAULT_STATE)
            state[index] = 0.25
            with self.assertRaises(ValueError):
                generator.encode_state(1, tuple(state))
        for model in (0, 4, -1, True, 1.0):
            with self.assertRaises(ValueError):
                generator.encode_state(model, generator.DEFAULT_STATE)

    def test_oracle_rejects_corrupt_offsets_counts_and_class(self):
        good = bytearray(next(v for k, v in generator.generated_files().items() if k.endswith(".vstpreset")))
        table = int.from_bytes(good[40:48], "little")
        mutations = ((40, (0).to_bytes(8, "little")), (8, b"G"),
                     (table + 4, (3).to_bytes(4, "little")),
                     (table + 12, (0).to_bytes(8, "little")),
                     (table + 20, (len(good)).to_bytes(8, "little")))
        for offset, replacement in mutations:
            with self.subTest(offset=offset):
                data = good.copy()
                data[offset:offset + len(replacement)] = replacement
                with self.assertRaises(ValueError):
                    read_container(bytes(data))

    def test_cli_generation_is_independent_of_cwd_and_site_packages(self):
        with tempfile.TemporaryDirectory(prefix="rhodes presets ") as temp:
            # Platform temp prefixes can themselves be symlinks; these fixtures
            # introduce only the links each test explicitly intends to exercise.
            root = Path(temp).resolve()
            output = root / "bank"
            result = self.run_cli("--output-dir", str(output), cwd=root)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = self.run_cli("--output-dir", str(output), "--check", cwd=root)
            self.assertEqual(result.returncode, 0, result.stderr)
            for name, expected in generator.generated_files().items():
                self.assertEqual((output / name).read_bytes(), expected)

    def test_check_missing_stale_and_extra_is_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp).resolve() / "bank"
            result = self.run_cli("--output-dir", str(output), "--check")
            self.assertEqual(result.returncode, 1)
            self.assertFalse(output.exists())
            generator.write_directory(output, generator.generated_files())
            path = output / "Direct/01-Init.vstpreset"
            path.write_bytes(b"leave this stale data alone")
            before = path.stat().st_mtime_ns
            extra = output / "my-personal-preset.vstpreset"
            extra.write_bytes(b"keep")
            result = self.run_cli("--output-dir", str(output), "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("is stale", result.stderr)
            self.assertIn("Unexpected file", result.stderr)
            self.assertEqual(path.read_bytes(), b"leave this stale data alone")
            self.assertEqual(path.stat().st_mtime_ns, before)
            result = self.run_cli("--output-dir", str(output))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(extra.read_bytes(), b"keep")
            self.assertEqual(path.read_bytes(), b"leave this stale data alone")

    def test_symlink_targets_are_not_modified(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            output = root / "bank"
            outside = root / "outside"
            outside.mkdir()
            try:
                output.symlink_to(outside, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"Symlinks unavailable: {error}")
            for flag in ((), ("--check",)):
                result = self.run_cli("--output-dir", str(output), *flag)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(list(outside.iterdir()), [])
            output.unlink()
            output.mkdir()
            (output / "Direct").symlink_to(outside, target_is_directory=True)
            result = self.run_cli("--output-dir", str(output))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(list(outside.iterdir()), [])

    def test_symlink_ancestors_refuse_both_modes_and_preserve_targets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            outside = root / "outside"
            bank = outside / "bank"
            generator.write_directory(bank, generator.generated_files())
            (bank / "Direct/01-Init.vstpreset").write_bytes(b"preserve existing target")
            link = root / "linked-parent"
            try:
                link.symlink_to(outside, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"Symlinks unavailable: {error}")
            before = self.snapshot_directory(outside)
            outputs = (link / "bank", Path("linked-parent/bank"),
                       link / "new-parent/bank", link / ".." / "outside/bank")
            for output in outputs:
                for flag in ((), ("--check",)):
                    with self.subTest(output=output, flag=flag):
                        result = self.run_cli("--output-dir", str(output), *flag, cwd=root)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertIn("symlink", result.stderr)
                        self.assertEqual(self.snapshot_directory(outside), before)
                        self.assertTrue(link.is_symlink())

    def test_dangling_symlink_ancestor_refuses_both_modes_without_creating_target(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            missing = root / "missing"
            link = root / "dangling-parent"
            try:
                link.symlink_to(missing, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"Symlinks unavailable: {error}")
            before = self.snapshot_directory(root)
            for flag in ((), ("--check",)):
                with self.subTest(flag=flag):
                    result = self.run_cli("--output-dir", str(link / "bank"), *flag)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn("symlink", result.stderr)
                    self.assertFalse(missing.exists())
                    self.assertEqual(self.snapshot_directory(root), before)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFOs unavailable on this platform")
    def test_special_files_refuse_both_modes_and_preserve_the_bank(self):
        for name in ("unexpected-fifo", "Direct/unexpected-fifo", "Direct/01-Init.vstpreset"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                output = Path(temp).resolve() / "bank"
                generator.write_directory(output, generator.generated_files())
                (output / "Filtered/02-Warm-Comp.vstpreset").write_bytes(b"preserve stale file")
                special = output / name
                if special.exists():
                    special.unlink()
                os.mkfifo(special)
                before = self.snapshot_directory(output)
                for flag in ((), ("--check",)):
                    with self.subTest(flag=flag):
                        result = self.run_cli("--output-dir", str(output), *flag)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertRegex(result.stderr, "nonregular|not a regular")
                        self.assertEqual(self.snapshot_directory(output), before)
                        self.assertTrue(stat.S_ISFIFO(special.lstat().st_mode))


if __name__ == "__main__":
    unittest.main()
