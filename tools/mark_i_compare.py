#!/usr/bin/env python3
"""Compare aligned candidate and reference WAVs using the same Mark I v1 stimulus."""

import argparse
import hashlib
import json
from pathlib import Path
import statistics
import wave

from mark_i_analyze import db_ratio, read_capture
from mark_i_spectrum import HARMONICS


IDENTITY = ("key", "velocity", "onset", "release", "end")
BASIC_METRICS = (
    ("attack_peak_time_ms", "attack_peak_ms"),
    ("held_decay_db", "held_decay_db"),
    ("late_release_relative_to_hold_db", "late_release_relative_to_hold_db"),
)


def difference(candidate, reference):
    return candidate - reference if candidate is not None and reference is not None else None


def summary(values):
    comparable = [v for v in values if v is not None]
    return {
        "comparable": len(comparable),
        "unavailable": len(values) - len(comparable),
        "median_signed": statistics.median(comparable) if comparable else None,
        "median_absolute": statistics.median(map(abs, comparable)) if comparable else None,
        "maximum_absolute": max(map(abs, comparable)) if comparable else None,
    }


def compare_rows(candidate, reference):
    """Report signed candidate-minus-reference deltas, without a parity threshold."""
    if len(candidate) != len(reference) or not candidate:
        raise ValueError("Captures do not have the same nonempty note list")

    rows = []
    for sample, target in zip(candidate, reference):
        note = {key: sample[key] for key in IDENTITY}
        if any(value != target[key] for key, value in note.items()):
            raise ValueError("Capture note windows differ")
        deltas = {
            "attack_peak_level_db": db_ratio(sample["attack_peak"], target["attack_peak"]),
            **{metric: difference(sample[field], target[field]) for metric, field in BASIC_METRICS},
        }
        sample_spectrum, target_spectrum = sample["held_spectrum"], target["held_spectrum"]
        deltas["held_fundamental_cents"] = difference(
            sample_spectrum["cents_from_equal_temperament"],
            target_spectrum["cents_from_equal_temperament"],
        )
        for harmonic in map(str, HARMONICS):
            key = "harmonics_db_relative_to_fundamental"
            deltas[f"held_h{harmonic}_relative_db"] = difference(
                sample_spectrum[key][harmonic], target_spectrum[key][harmonic]
            )
        rows.append({"note": note, "candidate_minus_reference": deltas})

    # Describe one fixed level offset; do not normalize individual notes or
    # use a minority of valid peaks to infer the whole performance's offset.
    offsets = [row["candidate_minus_reference"]["attack_peak_level_db"] for row in rows]
    peak_summary = summary(offsets)
    level_offset = (peak_summary["median_signed"] if peak_summary["comparable"] > len(rows) / 2
                    else None)
    for row in rows:
        deltas = row["candidate_minus_reference"]
        deltas["attack_peak_level_minus_global_offset_db"] = difference(
            deltas["attack_peak_level_db"], level_offset
        )

    columns = rows[0]["candidate_minus_reference"]
    return {
        "global_attack_peak_level_offset_db": level_offset,
        "summary": {
            key: summary([row["candidate_minus_reference"][key] for row in rows])
            for key in columns
        },
        "notes": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--performance", action="store_true", help="compare v1 retriggers and pedal chord")
    parser.add_argument("--diagnostics", action="store_true", help="report PCM peaks and pre-roll for both exports")
    args = parser.parse_args()
    try:
        manifest_bytes = args.manifest.read_bytes()
        manifest = json.loads(manifest_bytes)
        candidate = read_capture(args.candidate, manifest, spectrum=True, performance=args.performance,
                                 diagnostics=args.diagnostics)
        reference = read_capture(args.reference, manifest, spectrum=True, performance=args.performance,
                                 diagnostics=args.diagnostics)
        report = {
            "version": 1,
            "scope": "Time-aligned single-note measurements. No alignment or parity verdict.",
            "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "candidate_wav_sha256": candidate["wav_sha256"],
            "reference_wav_sha256": reference["wav_sha256"],
            "spectrum_window_ms_after_note_on": candidate["spectrum_window_ms_after_note_on"],
            **compare_rows(candidate["notes"], reference["notes"]),
        }
        if args.diagnostics:
            report["export_diagnostics"] = {
                "candidate": candidate["export_diagnostics"],
                "reference": reference["export_diagnostics"],
            }
        if args.performance:
            report["scope"] = "Time-aligned note and performance windows. No alignment or parity verdict."
            report["performance_windows"] = {
                name: {
                    "start_frame": window["start_frame"], "end_frame": window["end_frame"],
                    "candidate_rms": window["rms"],
                    "reference_rms": reference["performance_windows"][name]["rms"],
                    "delta_db": db_ratio(window["rms"], reference["performance_windows"][name]["rms"]),
                }
                for name, window in candidate["performance_windows"].items()
            }
    except (OSError, ValueError, KeyError, TypeError, EOFError, wave.Error) as error:
        parser.exit(1, f"Capture comparison failed: {error}\n")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
