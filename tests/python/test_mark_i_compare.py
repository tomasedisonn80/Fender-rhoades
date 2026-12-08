"""Check signed A/B reporting and handling of unavailable measurements."""

import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from mark_i_compare import compare_rows


def note(key, attack_peak=0.4):
    return {
        "key": key, "velocity": 76, "onset": 0, "release": 36_000, "end": 96_000,
        "attack_peak": attack_peak, "attack_peak_ms": 12.5,
        "held_decay_db": -3.0, "late_release_relative_to_hold_db": -30.0,
        "held_spectrum": {"cents_from_equal_temperament": 0.5,
                          "harmonics_db_relative_to_fundamental": {str(h): -10.0 for h in range(2, 7)}},
    }


class MarkICompareTests(unittest.TestCase):
    def test_gain_offset_does_not_erase_register_excursion(self):
        reference = [note(key) for key in (36, 60, 84)]
        candidate = [note(36, .2), note(60, .2), note(84, .1)]
        candidate[2]["held_decay_db"] = -6
        candidate[2]["held_spectrum"]["cents_from_equal_temperament"] = 8.0
        result = compare_rows(candidate, reference)
        self.assertAlmostEqual(result["global_attack_peak_level_offset_db"], -6.0206, places=4)
        first, _, last = [row["candidate_minus_reference"] for row in result["notes"]]
        self.assertEqual(first["attack_peak_level_minus_global_offset_db"], 0.0)
        self.assertAlmostEqual(last["attack_peak_level_minus_global_offset_db"], -6.0206, places=4)
        self.assertEqual(last["held_decay_db"], -3.0)
        self.assertEqual(last["held_fundamental_cents"], 7.5)
        self.assertEqual(result["summary"]["held_fundamental_cents"]["maximum_absolute"], 7.5)

    def test_missing_peaks_and_harmonics_do_not_imply_equal_sound(self):
        reference = [note(key) for key in (36, 60, 84)]
        candidate = copy.deepcopy(reference)
        candidate[0]["attack_peak"] = candidate[1]["attack_peak"] = 0
        candidate[0]["held_spectrum"]["harmonics_db_relative_to_fundamental"]["2"] = None
        result = compare_rows(candidate, reference)
        self.assertIsNone(result["global_attack_peak_level_offset_db"])
        self.assertEqual(result["summary"]["attack_peak_level_db"]["unavailable"], 2)
        self.assertEqual(result["summary"]["attack_peak_level_minus_global_offset_db"]["comparable"], 0)
        self.assertEqual(result["summary"]["held_h2_relative_db"]["unavailable"], 1)
        self.assertIsNone(result["notes"][0]["candidate_minus_reference"]["held_h2_relative_db"])

    def test_mismatched_stimulus_windows_are_rejected(self):
        before = note(36)
        after = dict(before, onset=1)
        with self.assertRaisesRegex(ValueError, "windows differ"):
            compare_rows([before], [after])
        with self.assertRaisesRegex(ValueError, "same nonempty note list"):
            compare_rows([before], [])
