#pragma once

#include <algorithm>

namespace rhodes::standalone {

inline constexpr int panel_width = 1040;
inline constexpr int panel_height = 560;

struct PanelPoint { double x, y; };

struct PanelView {
    double scale = 1.0;
    double left = 0.0;
    double top = 0.0;

    [[nodiscard]] static constexpr PanelView fit(int width, int height) noexcept {
        const auto w = static_cast<double>(std::max(width, 1));
        const auto h = static_cast<double>(std::max(height, 1));
        const double scale = std::min(w / panel_width, h / panel_height);
        return {scale, (w - panel_width * scale) * 0.5, (h - panel_height * scale) * 0.5};
    }

    [[nodiscard]] constexpr PanelPoint to_panel(double x, double y) const noexcept {
        return {(x - left) / scale, (y - top) / scale};
    }

    [[nodiscard]] constexpr bool contains(PanelPoint point) const noexcept {
        return point.x >= 0 && point.x < panel_width && point.y >= 0 && point.y < panel_height;
    }
};

} // namespace rhodes::standalone
