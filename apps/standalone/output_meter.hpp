#pragma once

#include <algorithm>
#include <cmath>

namespace rhodes::standalone {

inline constexpr float meter_floor_db = -60.0F;

// Preserve transients between GUI frames and drop by 24 dB per second.
[[nodiscard]] inline float follow_peak(float previous, float block_peak, double seconds) noexcept {
    const auto decay = static_cast<float>(std::pow(10.0, -24.0 * seconds / 20.0));
    return std::max(previous * decay, block_peak);
}

[[nodiscard]] inline float meter_fraction(float peak) noexcept {
    if (peak <= 0.0F) { return 0.0F; }
    return std::clamp(1.0F - 20.0F * std::log10(peak) / meter_floor_db, 0.0F, 1.0F);
}

} // namespace rhodes::standalone
