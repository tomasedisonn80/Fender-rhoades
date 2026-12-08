#pragma once

#include <algorithm>
#include <array>
#include <cmath>

namespace rhodes::standalone {

// A damper closes only as far as the most open active control permits.
struct SustainSources {
    double demo = 0.0;
    bool keyboard = false;
    bool mouse_latch = false;

    void set_midi(unsigned channel, double amount) noexcept {
        if (channel < midi_.size() && std::isfinite(amount)) {
            midi_[channel] = std::clamp(amount, 0.0, 1.0);
        }
    }

    [[nodiscard]] double amount() const noexcept {
        return (keyboard || mouse_latch) ? 1.0 : std::max(*std::max_element(midi_.begin(), midi_.end()), demo);
    }

private:
    std::array<double, 16> midi_{};
};

} // namespace rhodes::standalone
