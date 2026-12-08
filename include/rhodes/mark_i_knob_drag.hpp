#pragma once

#include <algorithm>
#include <cmath>

namespace rhodes::mark_i_ui {

[[nodiscard]] inline double knob_scroll(double current, double delta, bool fine) noexcept {
    if (!std::isfinite(delta)) { return current; }
    return std::clamp(current + delta * (fine ? 0.002 : 0.02), 0.0, 1.0);
}

class KnobDrag {
public:
    void begin(double y, double value, bool fine) noexcept {
        origin_y_ = last_y_ = y;
        origin_value_ = last_value_ = value;
        fine_ = fine;
    }

    [[nodiscard]] double move(double y, bool fine) noexcept {
        if (fine != fine_) {
            // Re-anchor at the last reported position and value, not the
            // original press, so the modifier never rescales past motion.
            origin_y_ = last_y_;
            origin_value_ = last_value_;
            fine_ = fine;
        }
        last_y_ = y;
        const double delta = (origin_y_ - y) / (fine_ ? 700.0 : 140.0);
        last_value_ = std::clamp(origin_value_ + delta, 0.0, 1.0);
        return last_value_;
    }

private:
    double origin_y_ = 0.0;
    double origin_value_ = 0.0;
    double last_y_ = 0.0;
    double last_value_ = 0.0;
    bool fine_ = false;
};

} // namespace rhodes::mark_i_ui
