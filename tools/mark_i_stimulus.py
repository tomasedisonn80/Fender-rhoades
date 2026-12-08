#!/usr/bin/env python3
"""Generate matching DAW MIDI and sample-indexed Mark I capture events."""

import argparse
import json
import struct
from pathlib import Path

SAMPLE_RATE = 48_000
FRAMES_PER_TICK = 50  # 480 PPQ at 120 BPM
VELOCITIES = (16, 32, 52, 76, 100, 120)
NOTES = (36, 60, 84)


def timeline():
    events = []
    windows = []
    start = 480

    def note(tick, key, velocity, duration):
        events.extend(((tick, 0x90, key, velocity), (tick + duration, 0x80, key, 0)))

    for key in NOTES:
        for velocity in VELOCITIES:
            note(start, key, velocity, 720)
            windows.append(dict(key=key, velocity=velocity, onset=start * FRAMES_PER_TICK,
                                release=(start + 720) * FRAMES_PER_TICK,
                                end=(start + 1920) * FRAMES_PER_TICK))
            start += 1920
    for gap in (24, 240):
        note(start, 60, 60, 240)
        note(start + 240 + gap, 60, 112, 480)
        start += 1920
    events.extend(((start, 0xB0, 64, 127), (start + 1200, 0xB0, 64, 0)))
    for key in (45, 52, 55, 60, 64, 69):
        note(start + 48, key, 94, 480)
    return sorted(events), start + 2880, windows


def vlq(value):
    result = [value & 0x7F]
    while value > 127:
        value >>= 7
        result.insert(0, (value & 0x7F) | 0x80)
    return bytes(result)


def midi(events, end):
    track = bytearray(b"\x00\xff\x51\x03\x07\xa1\x20")  # 500,000 us per quarter
    previous = 0
    for tick, status, key, value in events:
        track += vlq(tick - previous) + bytes((status, key, value))
        previous = tick
    track += vlq(end - previous) + b"\xff\x2f\x00"
    return struct.pack(">4sIHHH4sI", b"MThd", 6, 0, 1, 480, b"MTrk", len(track)) + track


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for events, MIDI, and manifest")
    output = parser.parse_args().output
    output.mkdir()
    events, end, windows = timeline()
    (output / "stimulus.mid").write_bytes(midi(events, end))
    (output / "events.tsv").write_text(
        "".join(f"{tick * FRAMES_PER_TICK}\t{status}\t{key}\t{value}\n"
                for tick, status, key, value in events), encoding="ascii")
    (output / "manifest.json").write_text(json.dumps({
        "format_version": 1, "sample_rate": SAMPLE_RATE, "tempo_bpm": 120,
        "frames": end * FRAMES_PER_TICK, "events": len(events), "note_windows": windows,
    }, indent=2) + "\n", encoding="ascii")
    print(end * FRAMES_PER_TICK)


if __name__ == "__main__":
    main()
