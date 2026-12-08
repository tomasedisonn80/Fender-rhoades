"""Verify the DAW and native timelines address the same MIDI events."""

import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class MarkIStimulusTests(unittest.TestCase):
    def test_generated_midi_matches_native_capture_timeline(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "stimulus"
            result = subprocess.run([sys.executable, ROOT / "tools/mark_i_stimulus.py", output],
                                    check=True, capture_output=True, text=True)
            manifest = json.loads((output / "manifest.json").read_text())
            native = [tuple(map(int, line.split()))
                      for line in (output / "events.tsv").read_text().splitlines()]
            data = (output / "stimulus.mid").read_bytes()

        self.assertEqual(int(result.stdout), manifest["frames"])
        self.assertEqual(len(native), manifest["events"])
        self.assertEqual(struct.unpack(">4sIHHH4sI", data[:22]),
                         (b"MThd", 6, 0, 1, 480, b"MTrk", len(data) - 22))
        self.assertEqual(data[22:29], bytes.fromhex("00ff510307a120"))

        cursor, tick = 29, 0
        decoded = []
        frames_per_tick = manifest["sample_rate"] * 60 / (manifest["tempo_bpm"] * 480)
        self.assertTrue(math.isclose(frames_per_tick, 50))
        while cursor < len(data):
            delta = 0
            while True:
                byte = data[cursor]
                cursor += 1
                delta = (delta << 7) | (byte & 127)
                if byte < 128:
                    break
            tick += delta
            message = data[cursor:cursor + 3]
            cursor += 3
            if message == bytes.fromhex("ff2f00"):
                break
            decoded.append((int(tick * frames_per_tick), *message))
        self.assertEqual(cursor, len(data))
        self.assertEqual(int(tick * frames_per_tick), manifest["frames"])
        self.assertEqual(decoded, native)
        windows = manifest["note_windows"]
        self.assertEqual(len(windows), 18)
        self.assertEqual({window["key"] for window in windows}, {36, 60, 84})
        for window in windows:
            self.assertIn((window["onset"], 144, window["key"], window["velocity"]), native)
            self.assertIn((window["release"], 128, window["key"], 0), native)
