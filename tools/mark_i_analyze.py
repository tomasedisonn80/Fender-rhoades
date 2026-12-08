#!/usr/bin/env python3
"""Measure fixed note windows from aligned Mark I v1 stimulus renders."""

import argparse
import array
import hashlib
import json
import math
from pathlib import Path
import sys
import wave

from mark_i_performance_capture import measure_performance
from mark_i_spectrum import measure_spectrum

RATE = 48_000
SPECTRUM_WINDOW_MS = (100, 550)
# Milliseconds, relative to the named MIDI event.
WINDOWS = {
    "attack": ("onset", 0, 50),
    "held_early": ("onset", 50, 150),
    "held_late": ("onset", 550, 700),
    "release_early": ("release", 0, 50),
    "release_late": ("release", 100, 200),
}


def db_ratio(value, reference):
    return 20 * math.log10(value / reference) if value and reference else None


def read_pcm(wav, start, end):
    wav.setpos(start)
    samples = array.array("h")
    samples.frombytes(wav.readframes(end - start))
    if sys.byteorder == "big":
        samples.byteswap()
    if len(samples) != 2 * (end - start):
        raise ValueError("Truncated stereo audio")
    return samples


def analyze(manifest, wav, spectrum=False):
    if manifest["format_version"] != 1 or manifest["sample_rate"] != RATE:
        raise ValueError("Expected the Mark I v1 stimulus manifest at 48 kHz")
    if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()) != (
        2, 2, RATE, manifest["frames"]
    ):
        raise ValueError("Expected stereo 16-bit PCM at 48 kHz and exact manifest frame count")

    rows = []
    previous_end = 0
    for note in manifest["note_windows"]:
        if not previous_end <= note["onset"] < note["release"] < note["end"] <= wav.getnframes():
            raise ValueError("Invalid or overlapping note window")
        previous_end = note["end"]
        row = {key: note[key] for key in ("key", "velocity", "onset", "release", "end")}
        for name, (event, start_ms, end_ms) in WINDOWS.items():
            start = note[event] + start_ms * (RATE // 1000)
            end = note[event] + end_ms * (RATE // 1000)
            limit = note["release"] if event == "onset" else note["end"]
            if end > limit:
                raise ValueError(f"{name} crosses the next event")
            samples = read_pcm(wav, start, end)
            row[name + "_rms"] = math.sqrt(sum(x * x for x in samples) / len(samples)) / 32768
            if name == "attack":
                peak_index = max(range(len(samples)), key=lambda i: abs(samples[i]))
                row["attack_peak"] = abs(samples[peak_index]) / 32768
                row["attack_peak_ms"] = (peak_index // 2) * 1000 / RATE if row["attack_peak"] else None
        row["held_decay_db"] = db_ratio(row["held_late_rms"], row["held_early_rms"])
        row["late_release_relative_to_hold_db"] = db_ratio(
            row["release_late_rms"], row["held_late_rms"]
        )
        if spectrum:
            start, end = (note["onset"] + ms * (RATE // 1000) for ms in SPECTRUM_WINDOW_MS)
            if end > note["release"]:
                raise ValueError("spectral window crosses note release")
            row["held_spectrum"] = measure_spectrum(read_pcm(wav, start, end), note["key"], RATE)
        rows.append(row)
    if len(rows) != 18 or len({(row["key"], row["velocity"]) for row in rows}) != 18:
        raise ValueError("Expected 18 distinct note windows")
    return rows


def export_diagnostics(wav, first_onset):
    """Report PCM observations without adjusting gain or inferring alignment."""
    peak = preroll_peak = full_scale_frames = 0
    for start in range(0, wav.getnframes(), RATE):
        samples = read_pcm(wav, start, min(start + RATE, wav.getnframes()))
        peak = max(peak, max(map(abs, samples)))
        full_scale_frames += sum(
            left in (-32768, 32767) or right in (-32768, 32767)
            for left, right in zip(samples[::2], samples[1::2])
        )
        if start < first_onset:
            prefix = samples[:2 * (first_onset - start)]
            preroll_peak = max(preroll_peak, max(map(abs, prefix)))
    return {
        "peak_pcm": peak,
        "full_scale_frames": full_scale_frames,
        "preroll_frames": first_onset,
        "preroll_peak_pcm": preroll_peak,
        "all_digital_silence": peak == 0,
    }


def read_capture(path, manifest, spectrum=False, performance=False, diagnostics=False):
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
        source.seek(0)
        with wave.open(source) as audio:
            rows = analyze(manifest, audio, spectrum)
            windows = measure_performance(manifest, audio, read_pcm) if performance else None
            export = export_diagnostics(audio, rows[0]["onset"]) if diagnostics else None
    report = {"version": 1, "wav_sha256": digest, "notes": rows}
    if export is not None:
        report["export_diagnostics"] = export
    if windows is not None:
        report["performance_windows"] = windows
    if spectrum:
        report["spectrum_window_ms_after_note_on"] = SPECTRUM_WINDOW_MS
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("--spectrum", action="store_true", help="measure held pitch and harmonics")
    parser.add_argument("--performance", action="store_true", help="measure v1 retriggers and pedal chord")
    parser.add_argument("--diagnostics", action="store_true", help="report PCM peaks and pre-roll")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        report = read_capture(args.wav, manifest, args.spectrum, args.performance, args.diagnostics)
    except (OSError, ValueError, KeyError, TypeError, EOFError, wave.Error) as error:
        parser.exit(1, f"Capture analysis failed: {error}\n")
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
