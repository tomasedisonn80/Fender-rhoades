"""Exercise note tracking and partial ratios with independent PCM fixtures."""

import array
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from mark_i_spectrum import measure_spectrum

RATE = 48_000
FRAMES = 21_600


def render(fundamental, second_ratio=0, phase=0.0):
    pcm = array.array("h")
    for frame in range(FRAMES):
        x = math.tau * fundamental * frame / RATE + phase
        sample = round(32768 * (.25 * math.sin(x) + .25 * second_ratio * math.sin(2 * x)))
        pcm.extend((sample, -sample))  # A mono downmix would be silent.
    return pcm


class MarkISpectrumTests(unittest.TestCase):
    def test_held_lower_register_pitch_and_second_harmonic(self):
        nominal = 65.40639132514966  # MIDI 36, C2
        exact = nominal * 2 ** (17.4 / 1200)
        pcm = render(exact, .25, phase=1.21)
        result = measure_spectrum(pcm, 36, RATE)
        self.assertAlmostEqual(result["nominal_hz"], nominal, places=8)
        self.assertAlmostEqual(result["fundamental_hz"], exact, delta=0.008)
        self.assertAlmostEqual(result["cents_from_equal_temperament"], 17.4, delta=0.2)
        self.assertAlmostEqual(result["fundamental_peak"], .25, delta=.001)
        harmonics = result["harmonics_db_relative_to_fundamental"]
        self.assertAlmostEqual(harmonics["2"], -12.0412, delta=.04)
        self.assertIsNone(harmonics["4"])

    def test_missing_or_out_of_window_fundamentals_are_not_estimated(self):
        self.assertIsNone(measure_spectrum(array.array("h", [0]) * (2 * FRAMES),
                                           69, RATE)["fundamental_hz"])
        self.assertIsNone(measure_spectrum(render(466.16), 69, RATE)["fundamental_hz"])
        self.assertIsNone(measure_spectrum(render(880.0), 69, RATE)["fundamental_hz"])

    def test_malformed_window_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Invalid spectral window"):
            measure_spectrum([0] * 9, 69, RATE)
