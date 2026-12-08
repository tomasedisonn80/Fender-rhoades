#!/usr/bin/env python3
"""Prepare a blinded, globally level-matched pair from aligned Mark I captures."""

import argparse
import array
import json
import math
from pathlib import Path
import secrets
import sys
import wave

from mark_i_analyze import RATE, read_capture, read_pcm


def reference_level(report):
    """Pool equal-duration held-early windows in power, not waveform."""
    notes = report["notes"]
    return math.sqrt(sum(row["held_early_rms"] ** 2 for row in notes) / len(notes))


def match_gains(levels):
    if any(not math.isfinite(level) or level <= 0 for level in levels):
        raise ValueError("Both renders need non-silent held-note windows")
    target = min(levels)
    return [target / level for level in levels]


def write_copy(source, destination, gain):
    with wave.open(str(source), "rb") as audio, wave.open(str(destination), "wb") as output:
        output.setparams((2, 2, RATE, audio.getnframes(), "NONE", "not compressed"))
        for start in range(0, audio.getnframes(), RATE):
            pcm = read_pcm(audio, start, min(start + RATE, audio.getnframes()))
            if gain != 1.0:
                pcm = array.array("h", (round(sample * gain) for sample in pcm))
            if sys.byteorder == "big":
                pcm.byteswap()
            output.writeframesraw(pcm.tobytes())


def prepare(manifest_path, candidate, reference, output):
    manifest = json.loads(manifest_path.read_bytes())
    frames = manifest["frames"]
    if type(frames) is not int or not 0 < frames <= 120 * RATE:
        raise ValueError("Expected a capture of at most 120 seconds")
    paths = (candidate, reference)
    reports = [read_capture(path, manifest) for path in paths]
    levels = [reference_level(report) for report in reports]
    gains = match_gains(levels)
    order = [0, 1]
    secrets.SystemRandom().shuffle(order)

    output.mkdir()
    clips = output / "listener"
    clips.mkdir()
    key = {}
    for label, index in zip(("A", "B"), order):
        write_copy(paths[index], clips / f"{label}.wav", gains[index])
        key[label] = {
            "role": ("candidate", "reference")[index],
            "source_sha256": reports[index]["wav_sha256"],
            "held_early_rms": levels[index],
            "gain": gains[index],
        }
    (clips / "instructions.txt").write_text(
        "Listen at a fixed playback level. Compare attack, timbre, held decay, "
        "release and sustain. Record your impressions before seeing the answer key. "
        "Use the original unmodified renders for measurements.\n",
        encoding="utf-8",
    )
    (output / "answer-key.json").write_text(json.dumps({
        "match": "One attenuation per track, based on pooled 50–150 ms held-note RMS.",
        "labels": key,
    }, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path, help="new directory")
    args = parser.parse_args()
    try:
        prepare(args.manifest, args.candidate, args.reference, args.output)
    except (OSError, ValueError, KeyError, TypeError, EOFError, wave.Error) as error:
        parser.exit(1, f"Listening pair failed: {error}\n")


if __name__ == "__main__":
    main()
