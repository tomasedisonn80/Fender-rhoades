"""Check level matching and audio copy invariants."""

import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from mark_i_listening_pair import match_gains, reference_level, write_copy


class MarkIListeningPairTests(unittest.TestCase):
    def test_power_pooling_and_attenuation(self):
        report = {"notes": [{"held_early_rms": 0.25}, {"held_early_rms": 0.5}]}
        self.assertAlmostEqual(reference_level(report) ** 2, (0.25**2 + 0.5**2) / 2)
        self.assertEqual(match_gains([0.5, 0.25]), [0.5, 1.0])
        self.assertEqual(match_gains([0.25, 0.25]), [1.0, 1.0])
        with self.assertRaisesRegex(ValueError, "non-silent"):
            match_gains([0.5, 0.0])

    def test_attenuation_preserves_stereo_order_and_timeline(self):
        with tempfile.TemporaryDirectory() as directory:
            original, copy = (Path(directory) / name for name in ("source.wav", "A.wav"))
            frames = struct.pack("<6h", 0, 0, 32766, -32768, 2048, 4096)
            with wave.open(str(original), "wb") as audio:
                audio.setparams((2, 2, 48000, 3, "NONE", "not compressed"))
                audio.writeframes(frames)
            source = original.read_bytes()
            write_copy(original, copy, 0.5)
            self.assertEqual(original.read_bytes(), source)
            with wave.open(str(copy), "rb") as audio:
                self.assertEqual(audio.getparams()[:4], (2, 2, 48000, 3))
                self.assertEqual(struct.unpack("<6h", audio.readframes(3)),
                                 (0, 0, 16383, -16384, 1024, 2048))
