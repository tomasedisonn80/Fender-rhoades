"""Check event anchors, stereo pooling, and v1 timeline validation."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from mark_i_performance_capture import measure_performance, performance_windows
from mark_i_stimulus import timeline


class MarkIPerformanceCaptureTests(unittest.TestCase):
    def manifest(self):
        events, end, notes = timeline()
        return {"frames": end * 50, "events": len(events), "note_windows": notes}

    def test_windows_and_stereo_power(self):
        expected = [
            (1752000, 1754400), (1765200, 1767600), (1848000, 1850400),
            (1872000, 1874400), (1958400, 1968000), (1975200, 1984800),
            (2008800, 2018400),
        ]
        self.assertEqual(list(performance_windows(self.manifest()).values()), expected)
        calls = []

        def read_fixture(audio, start, end):
            calls.append((start, end))
            # Out-of-phase stereo must not cancel.
            return [8192, -8192] * (end - start)

        result = measure_performance(self.manifest(), None, read_fixture)
        self.assertEqual(calls, expected)
        self.assertEqual([window["rms"] for window in result.values()], [0.25] * 7)

    def test_modified_timeline_is_rejected(self):
        manifest = self.manifest()
        manifest["note_windows"][0]["onset"] += 1
        with self.assertRaisesRegex(ValueError, "unmodified v1"):
            performance_windows(manifest)
