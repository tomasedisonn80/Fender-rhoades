"""Independent SMF decoding, musical bounds and safe deterministic generation."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools/generate_prealpha_demo.py"
ASSET = ROOT / "demos/prealpha-demo.mid"
SPEC = importlib.util.spec_from_file_location("prealpha_demo", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Cannot load pre-alpha MIDI generator")
generator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generator)


def read_smf(data: bytes) -> tuple[int, list[tuple[int, int, bytes]]]:
    """Decode chunks/VLQs independently; this asset requires explicit statuses."""
    if len(data) < 22 or data[:4] != b"MThd":
        raise ValueError("Missing MIDI header")
    if int.from_bytes(data[4:8], "big") != 6:
        raise ValueError("Unexpected MIDI header length")
    if int.from_bytes(data[8:10], "big") != 0 or int.from_bytes(data[10:12], "big") != 1:
        raise ValueError("Expected format 0 with exactly one track")
    division = int.from_bytes(data[12:14], "big")
    if not 0 < division < 0x8000 or data[14:18] != b"MTrk":
        raise ValueError("Expected PPQN time division and track chunk")
    length = int.from_bytes(data[18:22], "big")
    if len(data) != 22 + length:
        raise ValueError("Truncated track or trailing chunk/data")
    track = data[22:]
    cursor = 0

    def take(count: int) -> bytes:
        nonlocal cursor
        if count < 0 or cursor + count > len(track):
            raise ValueError("Truncated event")
        result = track[cursor:cursor + count]
        cursor += count
        return result

    def vlq() -> int:
        number = 0
        for index in range(4):
            value = take(1)[0]
            if index == 0 and value == 0x80:
                raise ValueError("Noncanonical VLQ")
            number = 128 * number + (value & 0x7F)
            if value < 128:
                return number
        raise ValueError("VLQ exceeds four bytes")

    tick = 0
    events = []
    ended = False
    while cursor < len(track):
        tick += vlq()
        status = take(1)[0]
        if status == 0xFF:
            kind = take(1)[0]
            payload = take(vlq())
            events.append((tick, kind, payload))
            if kind == 0x2F:
                if payload or cursor != len(track):
                    raise ValueError("Malformed or nonfinal end-of-track")
                ended = True
        elif 0x80 <= status <= 0xEF:
            size = 1 if status >> 4 in (0xC, 0xD) else 2
            payload = take(size)
            if any(byte >= 128 for byte in payload):
                raise ValueError("Channel data contains a status byte")
            events.append((tick, status, payload))
        else:
            raise ValueError("Unexpected system event or running status")
    if not ended:
        raise ValueError("Missing end-of-track")
    return division, events


class PrealphaDemoTests(unittest.TestCase):
    def run_cli(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-S", str(SCRIPT), *args], cwd=cwd,
                              capture_output=True, text=True, check=False, timeout=10)

    def snapshot(self, directory: Path) -> dict:
        result = {}
        for path in (directory, *sorted(directory.rglob("*"))):
            status = path.lstat()
            result[path.relative_to(directory).as_posix()] = (
                status.st_mode, status.st_mtime_ns,
                path.read_bytes() if stat.S_ISREG(status.st_mode) else None)
        return result

    def test_header_metadata_and_exact_duration(self):
        division, events = read_smf(ASSET.read_bytes())
        self.assertEqual(division, 480)
        metadata = [(tick, kind, payload) for tick, kind, payload in events if kind < 0x80]
        self.assertEqual({kind for _, kind, _ in metadata}, {3, 0x51, 0x58, 0x2F})
        self.assertEqual(len(metadata), 4)
        self.assertEqual([(t, p) for t, k, p in metadata if k == 0x51],
                         [(0, bytes((7, 161, 32)))])
        self.assertEqual([(t, p) for t, k, p in metadata if k == 0x58],
                         [(0, bytes((4, 2, 24, 8)))])
        self.assertEqual(events[-1], (15360, 0x2F, b""))
        tempo = int.from_bytes(next(p for _, k, p in metadata if k == 0x51), "big")
        self.assertEqual(events[-1][0] * tempo / (division * 1000000), 16)

    def test_supported_notes_ownership_polyphony_and_pedal_cleanup(self):
        division, events = read_smf(ASSET.read_bytes())
        held = {}
        sustained = set()
        pedal = False
        max_owners = 0
        max_sounding = 0
        pitches = []
        velocities = []
        notes_per_bar = [0] * 8
        pedal_cycles = 0
        last_release = 0
        first_channel = next(event for event in events if event[1] >= 0x80)
        self.assertEqual(first_channel, (0, 0xB0, bytes((64, 0))))
        for tick, status, payload in events:
            if status < 0x80:
                continue
            self.assertIn(status, (0x80, 0x90, 0xB0), "Unsupported type or channel")
            first, second = payload
            if status == 0xB0:
                self.assertEqual(first, 64)
                self.assertIn(second, (0, 127))
                if second:
                    self.assertFalse(pedal)
                    pedal_cycles += 1
                else:
                    self.assertFalse(held, "Pedal rises only after all note-offs")
                    sustained.clear()
                    last_release = tick
                pedal = bool(second)
            elif status == 0x90:
                self.assertTrue(28 <= first <= 100)
                self.assertTrue(48 <= second <= 80, "Moderate, nonzero velocity required")
                self.assertNotIn(first, held, "No overlapping owners for the same pitch")
                held[first] = tick
                sustained.discard(first)
                pitches.append(first)
                velocities.append(second)
                notes_per_bar[tick // (4 * division)] += 1
            else:
                self.assertEqual(second, 0)
                self.assertIn(first, held, "Every release owns a previous note-on")
                self.assertGreater(tick, held.pop(first))
                if pedal:
                    sustained.add(first)
            max_owners = max(max_owners, len(held))
            max_sounding = max(max_sounding, len(set(held) | sustained))
        self.assertTrue(all(1 <= count <= 16 for count in notes_per_bar))
        self.assertEqual((min(pitches), max(pitches)), (41, 74))
        self.assertEqual((min(velocities), max(velocities)), (55, 76))
        self.assertEqual(max_owners, 5)
        self.assertEqual(max_sounding, 6)
        self.assertEqual(pedal_cycles, 8)
        self.assertEqual(events[-1][0] - last_release, division)
        self.assertFalse(held)
        self.assertFalse(sustained)
        self.assertFalse(pedal)

    def test_deterministic_cli_from_other_cwd_without_site_packages(self):
        with tempfile.TemporaryDirectory(prefix="rhodes demo ") as temporary:
            root = Path(temporary).resolve()
            for name in ("first/demo.mid", "second.mid"):
                output = root / name
                result = self.run_cli("--output", str(output), cwd=root)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(output.read_bytes(), ASSET.read_bytes())
                before = self.snapshot(root)
                for flags in ((), ("--check",)):
                    result = self.run_cli("--output", str(output), *flags, cwd=root)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(self.snapshot(root), before)
        result = self.run_cli("--check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_check_and_stale_output_are_read_only(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            output = root / "missing/demo.mid"
            before = self.snapshot(root)
            result = self.run_cli("--output", str(output), "--check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("Missing", result.stderr)
            self.assertEqual(self.snapshot(root), before)
            output = root / "my-composition.mid"
            output.write_bytes(b"preserve my composition")
            before = self.snapshot(root)
            for flags in ((), ("--check",)):
                result = self.run_cli("--output", str(output), *flags)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(self.snapshot(root), before)

    def test_symlink_leaf_ancestors_and_dangling_links_are_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            outside = root / "outside"
            outside.mkdir()
            existing = outside / "existing.mid"
            existing.write_bytes(generator.generated_midi())
            links = ((root / "leaf.mid", existing, False),
                     (root / "linked", outside, True),
                     (root / "dangling", root / "absent", True))
            try:
                for link, target, directory in links:
                    link.symlink_to(target, target_is_directory=directory)
            except OSError as error:
                self.skipTest(f"Symlinks unavailable: {error}")
            before = self.snapshot(root)
            paths = (root / "leaf.mid", root / "linked/existing.mid",
                     Path("linked/new.mid"), root / "linked/../outside/new.mid",
                     root / "dangling/new.mid")
            for output in paths:
                for flags in ((), ("--check",)):
                    with self.subTest(output=output, flags=flags):
                        result = self.run_cli("--output", str(output), *flags, cwd=root)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertIn("symlink", result.stderr)
                        self.assertEqual(self.snapshot(root), before)

    def test_directory_destination_and_regular_file_ancestor_are_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            directory = root / "directory.mid"
            directory.mkdir()
            regular = root / "regular"
            regular.write_bytes(b"keep")
            before = self.snapshot(root)
            for output in (directory, regular / "demo.mid"):
                for flags in ((), ("--check",)):
                    result = self.run_cli("--output", str(output), *flags)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertEqual(self.snapshot(root), before)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFOs unavailable on this platform")
    def test_fifo_is_refused_without_reading_or_writing(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            output = root / "fifo.mid"
            os.mkfifo(output)
            before = self.snapshot(root)
            for flags in ((), ("--check",)):
                result = self.run_cli("--output", str(output), *flags)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("not a regular file", result.stderr)
                self.assertEqual(self.snapshot(root), before)

    def test_independent_decoder_rejects_malformed_structure_and_vlqs(self):
        def container(track: bytes) -> bytes:
            return (b"MThd\x00\x00\x00\x06\x00\x00\x00\x01\x01\xe0MTrk"
                    + len(track).to_bytes(4, "big") + track)

        # Hand-authored delta 128 demonstrates actual multi-byte decoding.
        self.assertEqual(read_smf(container(b"\x81\x00\xff\x2f\x00"))[1],
                         [(128, 0x2F, b"")])
        invalid_tracks = (
            b"\x80\x00\xff\x2f\x00",  # Noncanonical quantity.
            b"\x81\x80\x80\x80\x00\xff\x2f\x00",  # Five-byte quantity.
            b"\x81",  # Truncated quantity.
            b"\x00\x90\x3c",  # Truncated channel event.
            b"\x00\x90\x3c\x80\x00\xff\x2f\x00",  # Non-data byte.
            b"\x00\xff\x51\x03\x07",  # Truncated meta event.
            b"\x00\x90\x3c\x40",  # No end-of-track.
            b"\x00\xff\x2f\x01\x00",  # Nonempty end-of-track.
            b"\x00\xff\x2f\x00\x00\xff\x2f\x00",  # Data after end.
        )
        for track in invalid_tracks:
            with self.subTest(track=track), self.assertRaises(ValueError):
                read_smf(container(track))
        valid = container(b"\x00\xff\x2f\x00")
        for offset, replacement in ((4, b"\x00\x00\x00\x07"), (8, b"\x00\x01"),
                                    (10, b"\x00\x02"), (12, b"\xe7\x28"),
                                    (14, b"JUNK"), (18, b"\x00\x00\x00\x05")):
            damaged = bytearray(valid)
            damaged[offset:offset + len(replacement)] = replacement
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                read_smf(bytes(damaged))
        with self.assertRaises(ValueError):
            read_smf(valid + b"extra")


if __name__ == "__main__":
    unittest.main()
