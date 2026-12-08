"""Known-amplitude fixtures for the fixed-window capture analyzer."""

import array
import io
import struct
from pathlib import Path
import sys
import unittest
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from mark_i_analyze import RATE, analyze, export_diagnostics
from mark_i_stimulus import FRAMES_PER_TICK, timeline


class MarkIAnalyzeTests(unittest.TestCase):
    def fixture(self):
        _, end, windows = timeline()
        frames = end * FRAMES_PER_TICK
        samples = array.array("h", [0]) * (2 * frames)
        for note in windows:
            for event, start_ms, end_ms, amplitude in (
                ("onset", 50, 150, 8192),
                ("onset", 550, 700, 4096),
                ("release", 100, 200, 1024),
            ):
                start = note[event] + start_ms * 48
                end = note[event] + end_ms * 48
                samples[2 * start:2 * end] = array.array("h", [amplitude, -amplitude]) * (end - start)
            samples[2 * (note["onset"] + 480) + 1] = -16384
        if sys.byteorder == "big":
            samples.byteswap()
        audio = io.BytesIO()
        with wave.open(audio, "wb") as writer:
            writer.setparams((2, 2, RATE, frames, "NONE", "not compressed"))
            writer.writeframes(samples.tobytes())
        audio.seek(0)
        return {"format_version": 1, "sample_rate": RATE, "frames": frames,
                "note_windows": windows}, audio

    def test_attack_levels_and_ratios(self):
        manifest, audio = self.fixture()
        with wave.open(audio, "rb") as reader:
            results = analyze(manifest, reader)
        self.assertEqual(len(results), 18)
        for row in results:
            self.assertEqual(row["attack_peak"], 0.5)
            self.assertEqual(row["attack_peak_ms"], 10)
            self.assertEqual(row["held_early_rms"], 0.25)
            self.assertEqual(row["held_late_rms"], 0.125)
            self.assertAlmostEqual(row["held_decay_db"], -6.0206, places=4)
            self.assertAlmostEqual(row["late_release_relative_to_hold_db"], -12.0412, places=4)

    def test_wrong_length_and_crossing_windows_are_rejected(self):
        manifest, audio = self.fixture()
        with wave.open(audio, "rb") as reader:
            with self.assertRaisesRegex(ValueError, "exact manifest frame count"):
                analyze(dict(manifest, frames=1), reader)
            manifest["note_windows"][0]["release"] = manifest["note_windows"][0]["onset"] + 100
            with self.assertRaisesRegex(ValueError, "crosses"):
                analyze(manifest, reader)


class MarkIExportDiagnosticsTests(unittest.TestCase):
    def test_maximum_pcm_and_preroll_boundary(self):
        data = io.BytesIO()
        with wave.open(data, "wb") as writer:
            writer.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
            writer.writeframes(struct.pack("<8h", 0, 0, 10, -20, 32767, -32768, 0, 32767))
        data.seek(0)
        with wave.open(data, "rb") as reader:
            self.assertEqual(export_diagnostics(reader, 2), {
                "peak_pcm": 32768, "full_scale_frames": 2,
                "preroll_frames": 2, "preroll_peak_pcm": 20,
                "all_digital_silence": False,
            })
