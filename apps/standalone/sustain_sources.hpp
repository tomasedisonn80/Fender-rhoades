#pragma once

#include <algorithm>

namespace rhodes::standalone {

// A damper closes only as far as the most open active control permits.
struct SustainSources {
    double midi = 0.0;
    double demo = 0.0;
    bool keyboard = false;

    [[nodiscard]] double amount() const noexcept {
        return keyboard ? 1.0 : std::max(midi, demo);
    }
};

} // namespace rhodes::standalone
