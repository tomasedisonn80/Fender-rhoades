#pragma once

#include "rhodes/mark_i_engine.hpp"

#include <algorithm>

namespace rhodes {

[[nodiscard]] constexpr bool mark_i_black_key(int note) noexcept {
    const int pitch_class = note % 12;
    return pitch_class == 1 || pitch_class == 3 || pitch_class == 6 ||
           pitch_class == 8 || pitch_class == 10;
}

inline constexpr int kMarkIWhiteKeys = [] {
    int count = 0;
    for (int note = kMarkIMinMidi; note <= kMarkIMaxMidi; ++note) {
        if (!mark_i_black_key(note)) { ++count; }
    }
    return count;
}();

inline constexpr double kMarkIBlackKeyWidth = 0.64;
inline constexpr double kMarkIBlackKeyHeight = 0.62;

// Coordinates are relative to the keybed, normalized to [0, 1).
[[nodiscard]] constexpr int mark_i_key_at(double x, double y) noexcept {
    if (!(x >= 0.0 && x < 1.0 && y >= 0.0 && y < 1.0)) { return -1; }
    const double column = x * kMarkIWhiteKeys;
    int white = 0;
    int hit = -1;
    for (int note = kMarkIMinMidi; note <= kMarkIMaxMidi; ++note) {
        if (mark_i_black_key(note)) {
            if (y < kMarkIBlackKeyHeight && column >= white - kMarkIBlackKeyWidth * 0.5 &&
                column < white + kMarkIBlackKeyWidth * 0.5) { return note; }
        } else {
            if (column >= white && column < white + 1) { hit = note; }
            ++white;
        }
    }
    return hit;
}

[[nodiscard]] constexpr double mark_i_mouse_velocity(double y) noexcept {
    return std::clamp(y, 0.25, 1.0);
}

} // namespace rhodes
