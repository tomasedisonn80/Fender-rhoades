"""Bounded, note-aware spectrum measurements for the aligned capture analyzer."""

import math


SEARCH_LIMIT_CENTS = 75
SEARCH_STEP_CENTS = 5
HARMONICS = (2, 3, 4, 5, 6)
MIN_PEAK = 1e-4  # -80 dBFS peak, comfortably above 16-bit quantization.


def note_frequency(midi_note):
    return 440.0 * 2 ** ((midi_note - 69) / 12)


def _peak_power(samples, frequency, rate, weight_sum):
    """Squared peak of a sinusoid, averaged across channels after projection."""
    coeff = 2 * math.cos(math.tau * frequency / rate)
    l1 = l2 = r1 = r2 = 0.0
    for left, right in samples:
        l1, l2 = left + coeff * l1 - l2, l1
        r1, r2 = right + coeff * r1 - r2, r1
    power_left = l1 * l1 + l2 * l2 - coeff * l1 * l2
    power_right = r1 * r1 + r2 * r2 - coeff * r1 * r2
    return max(0.0, 2 * (power_left + power_right) / (weight_sum * weight_sum))


def measure_spectrum(pcm, key, rate):
    """Measure a held stereo PCM16 note without phase-cancelling the channels."""
    if not 0 <= key <= 127 or rate <= 0 or len(pcm) < 8 or len(pcm) % 2:
        raise ValueError("Invalid spectral window, MIDI note, or sample rate")
    nominal = note_frequency(key)
    result = {
        "nominal_hz": nominal,
        "fundamental_hz": None,
        "cents_from_equal_temperament": None,
        "fundamental_peak": None,
        "harmonics_db_relative_to_fundamental": {str(h): None for h in HARMONICS},
    }
    rms_power = sum(sample * sample for sample in pcm) / (len(pcm) * 32768**2)
    if rms_power == 0 or nominal * 2 ** (SEARCH_LIMIT_CENTS / 1200) >= rate / 2:
        return result

    frames = len(pcm) // 2
    # Periodic Hann, coherent gain = 1/2. Window both channels before projection.
    samples = []
    for frame in range(frames):
        weight = (0.5 - 0.5 * math.cos(math.tau * frame / frames)) / 32768
        samples.append((pcm[2 * frame] * weight, pcm[2 * frame + 1] * weight))
    weight_sum = frames / 2
    def at_frequency(hz):
        return _peak_power(samples, hz, rate, weight_sum)

    cents = range(-SEARCH_LIMIT_CENTS, SEARCH_LIMIT_CENTS + 1, SEARCH_STEP_CENTS)
    powers = [at_frequency(nominal * 2 ** (offset / 1200)) for offset in cents]
    candidate = max(range(len(powers)), key=powers.__getitem__)
    # A boundary peak is out of search range or unresolved. Do not report it
    # as a valid estimate, nor treat tiny leakage as a measured fundamental.
    if candidate in (0, len(powers) - 1) or powers[candidate] < max(MIN_PEAK**2, 0.04 * rms_power):
        return result

    before, mid, after = (math.log(max(powers[i], 1e-30))
                          for i in (candidate - 1, candidate, candidate + 1))
    curvature = before - 2 * mid + after
    shift = 0.5 * (before - after) / curvature if curvature < 0 else 0.0
    estimated_cents = cents[candidate] + SEARCH_STEP_CENTS * min(0.5, max(-0.5, shift))
    fundamental = nominal * 2 ** (estimated_cents / 1200)
    power = at_frequency(fundamental)

    result.update(fundamental_hz=fundamental, cents_from_equal_temperament=estimated_cents,
                  fundamental_peak=math.sqrt(power))
    for harmonic in HARMONICS:
        if harmonic * fundamental < rate / 2 and power > 0:
            partial_power = at_frequency(harmonic * fundamental)
            if partial_power >= MIN_PEAK**2:
                result["harmonics_db_relative_to_fundamental"][str(harmonic)] = (
                    10 * math.log10(partial_power / power)
                )
    return result
