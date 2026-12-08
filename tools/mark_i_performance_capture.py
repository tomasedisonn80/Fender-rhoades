"""Fixed RMS windows for the retriggers and pedal chord in the v1 stimulus."""

import math

from mark_i_stimulus import FRAMES_PER_TICK, timeline


def performance_windows(manifest):
    events, end, notes = timeline()
    if (manifest["frames"] != end * FRAMES_PER_TICK or
            manifest["note_windows"] != notes or manifest["events"] != len(events)):
        raise ValueError("Performance windows require the unmodified v1 stimulus")
    tail = [event for event in events if event[0] >= notes[-1]["end"] // FRAMES_PER_TICK]
    strikes = [tick for tick, status, _, _ in tail if status == 0x90]
    releases = [tick for tick, status, _, _ in tail if status == 0x80]
    pedal_up = next(tick for tick, status, key, value in tail
                    if (status, key, value) == (0xB0, 64, 0))
    # At this tempo a tick is 50 frames. Keep the shortest retrigger
    # window clear of the next note-off, and chord windows clear of pedal-up.
    anchors = {
        "retrigger_25ms_first_attack": (strikes[0], 0, 48),
        "retrigger_25ms_second_attack": (strikes[1], 0, 48),
        "retrigger_250ms_first_attack": (strikes[2], 0, 48),
        "retrigger_250ms_second_attack": (strikes[3], 0, 48),
        "pedal_chord_held": (strikes[4], 240, 432),
        "pedal_chord_after_key_up": (releases[4], 96, 288),
        "pedal_chord_after_pedal_up": (pedal_up, 96, 288),
    }
    return {name: ((tick + start) * FRAMES_PER_TICK, (tick + stop) * FRAMES_PER_TICK)
            for name, (tick, start, stop) in anchors.items()}


def measure_performance(manifest, audio, read_pcm):
    result = {}
    for name, (start, end) in performance_windows(manifest).items():
        samples = read_pcm(audio, start, end)
        result[name] = {
            "start_frame": start, "end_frame": end,
            "rms": math.sqrt(sum(x * x for x in samples) / len(samples)) / 32768,
        }
    return result
