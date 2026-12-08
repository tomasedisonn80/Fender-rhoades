#include "../../apps/standalone/panel_view.hpp"

#include <cmath>
#include <iostream>

int main() {
    using rhodes::standalone::PanelView;
    const auto exact = PanelView::fit(1040, 560);
    const auto smaller = PanelView::fit(780, 420);
    const auto wide = PanelView::fit(1440, 560);
    const auto tall = PanelView::fit(1248, 800);
    constexpr double tolerance = 1e-9;
    const auto near = [](double a, double b) { return std::abs(a - b) < tolerance; };
    const auto round_trip = [&](PanelView view) {
        const auto point = view.to_panel(view.left + view.scale * 973, view.top + view.scale * 31);
        return view.contains(point) && near(point.x, 973) && near(point.y, 31);
    };
    if (!near(exact.scale, 1) || !near(smaller.scale, 0.75) ||
        !near(wide.left, 200) || !near(tall.top, 64) ||
        !round_trip(exact) || !round_trip(smaller) || !round_trip(wide) || !round_trip(tall) ||
        wide.contains(wide.to_panel(20, 31)) || tall.contains(tall.to_panel(973, 30)) ||
        !(PanelView::fit(0, 0).scale > 0)) {
        std::cerr << "Panel draw and input coordinate spaces disagree\n";
        return 1;
    }
}
