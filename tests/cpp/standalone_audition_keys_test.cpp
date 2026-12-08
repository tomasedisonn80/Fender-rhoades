#include "../../apps/standalone/audition_keys.hpp"

#include <iostream>
#include <vector>

int main() {
    rhodes::standalone::AuditionKeys keys;
    std::vector<int> events;
    const auto on = [&](int note) { events.push_back(note); };
    const auto off = [&](int note) { events.push_back(-note); };
    keys.press(52, 48, on);
    keys.press(52, 60, on); // Repeat after an octave change must not strike 60.
    keys.release(52, off);
    keys.release(52, off); // Duplicate release is inert.
    keys.press(52, 60, on);
    keys.press(24, 60, on); // Two physical keys mapped to the same note.
    keys.release(52, off);
    keys.press(39, 64, on);
    keys.press(1000, 72, on); // Outside the X11 keycode domain.
    keys.release(1000, off);
    keys.release_all(off);
    keys.release_all(off);
    if (events != std::vector<int>{48, -48, 60, 64, -60, -64}) {
        std::cerr << "Audition key ownership did not survive octave shift, repeat or focus loss\n";
        return 1;
    }
}
