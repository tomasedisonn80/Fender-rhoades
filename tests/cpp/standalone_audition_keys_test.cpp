#include "../../apps/standalone/audition_keys.hpp"
#include "../../apps/standalone/sustain_sources.hpp"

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
    rhodes::standalone::SustainSources sustain;
    sustain.midi = 0.65;
    sustain.keyboard = true;
    sustain.demo = 0.8;
    const auto all_sources = sustain.amount();
    sustain.keyboard = false; // FocusOut or spacebar release.
    const auto still_demo = sustain.amount();
    sustain.demo = 0.0;
    const auto still_midi = sustain.amount();
    sustain.keyboard = true;
    sustain.midi = 0.0; // Pedal release must not cancel the spacebar.
    const auto still_keyboard = sustain.amount();
    sustain.keyboard = false;
    if (all_sources != 1.0 || still_demo != 0.8 || still_midi != 0.65 ||
        still_keyboard != 1.0 || sustain.amount() != 0.0) {
        std::cerr << "Releasing one sustain source cancelled another source\n";
        return 1;
    }
}
