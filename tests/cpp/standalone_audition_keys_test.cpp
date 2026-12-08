#include "../../apps/standalone/audition_keys.hpp"
#include "../../apps/standalone/note_sources.hpp"
#include "../../apps/standalone/output_meter.hpp"
#include "rhodes/audition_drag.hpp"
#include "rhodes/mark_i_knob_drag.hpp"
#include "rhodes/mark_i_keybed.hpp"
#include "../../apps/standalone/sustain_sources.hpp"

#include <cmath>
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
    static_assert(rhodes::kMarkIWhiteKeys == 43);
    static_assert(rhodes::mark_i_key_at(0.0, 0.0) == 28);
    static_assert(rhodes::mark_i_key_at(0.999, 0.999) == 100);
    static_assert(rhodes::mark_i_key_at(1.0, 0.5) == -1);
    static_assert(rhodes::mark_i_key_at(0.5, -0.01) == -1);
    static_assert(rhodes::mark_i_mouse_velocity(0.1) == 0.25);
    int white = 0;
    for (int midi = 28; midi <= 100; ++midi) {
        const bool black = rhodes::mark_i_black_key(midi);
        const double x = (white + (black ? 0.0 : 0.5)) / 43.0;
        const double y = black ? 0.25 : 0.85;
        if (rhodes::mark_i_key_at(x, y) != midi ||
            (black && rhodes::mark_i_key_at(x + 0.01 / 43.0, 0.85) != midi + 1)) {
            std::cerr << "Keybed hit mismatch for MIDI note " << midi << '\n';
            return 1;
        }
        if (!black) { ++white; }
    }
    events.clear();
    rhodes::AuditionDrag drag;
    const auto play = [&](int note, double velocity) { events.push_back(velocity > 0.0 ? note : -note); };
    drag.move(60, 0.8, play); // A drag beginning off the keyboard is silent.
    drag.begin(60, 0.8, play);
    drag.move(60, 0.5, play); // Motion over the same key does not retrigger.
    drag.move(61, 0.5, play);
    drag.move(-1, 0.5, play);
    drag.move(64, 0.7, play);
    drag.end(play); // Also used for focus loss.
    drag.move(65, 0.7, play);
    if (events != std::vector<int>{60, -60, 61, -61, 64, -64}) {
        std::cerr << "Mouse drag did not release and restrike the right keys\n";
        return 1;
    }
    events.clear();
    drag.begin(60, 0.8, play);
    drag.move(61, 0.8, [&](int note, double velocity) {
        play(note, velocity);
        if (velocity == 0.0) { drag.end(play); }
    });
    if (events != std::vector<int>{60, -60} || drag.active() || drag.note() != -1) {
        std::cerr << "Synchronous cancellation repeated a release or struck a new key\n";
        return 1;
    }
    events.clear();
    drag.begin(62, 0.8, [&](int note, double velocity) {
        play(note, velocity);
        drag.end(play);
    });
    if (events != std::vector<int>{62, -62} || drag.active() || drag.note() != -1) {
        std::cerr << "Cancellation during strike did not release the key\n";
        return 1;
    }
    rhodes::standalone::SustainSources sustain;
    sustain.set_midi(0, 0.65);
    sustain.set_midi(15, 0.45);
    sustain.keyboard = true;
    sustain.demo = 0.8;
    const auto all_sources = sustain.amount();
    sustain.keyboard = false; // FocusOut or spacebar release.
    const auto still_demo = sustain.amount();
    sustain.demo = 0.0;
    const auto still_midi = sustain.amount();
    sustain.set_midi(0, 0.0);
    sustain.set_midi(16, 1.0); // Invalid channel is inert.
    const auto still_other_channel = sustain.amount();
    sustain.keyboard = true;
    sustain.set_midi(15, 0.0); // Pedal release must not cancel the spacebar.
    const auto still_keyboard = sustain.amount();
    sustain.keyboard = false;
    if (all_sources != 1.0 || still_demo != 0.8 || still_midi != 0.65 ||
        still_other_channel != 0.45 || still_keyboard != 1.0 || sustain.amount() != 0.0) {
        std::cerr << "Releasing one sustain source cancelled another source\n";
        return 1;
    }
    sustain.set_midi(2, 0.4);
    sustain.mouse_latch = true;
    sustain.keyboard = true;
    sustain.keyboard = false;
    const auto after_key_up = sustain.amount();
    sustain.demo = 0.6;
    sustain.mouse_latch = false;
    const auto after_latch_off = sustain.amount();
    sustain.demo = 0.0;
    if (after_key_up != 1.0 || after_latch_off != 0.6 || sustain.amount() != 0.4) {
        std::cerr << "Mouse sustain did not coexist with keys, demo and MIDI pedal\n";
        return 1;
    }
    rhodes::MarkIEngine engine;
    if (!engine.prepare(48000.0)) { return 1; }
    using rhodes::standalone::NoteSources;
    NoteSources notes;
    notes.update(engine, 0, 60, 0.8);
    notes.update(engine, 1, 60, 0.7);
    notes.update(engine, 1, 64, 0.7);
    notes.update(engine, NoteSources::keyboard, 60, 0.6);
    notes.update(engine, NoteSources::mouse, 60, 0.5);
    notes.update(engine, NoteSources::demo, 67, 0.5);
    notes.release(engine, 1); // MIDI CC123, one channel only.
    notes.release(engine, NoteSources::keyboard);
    notes.release(engine, NoteSources::demo);
    if (!engine.is_key_held(60) || engine.is_key_held(64) || engine.is_key_held(67)) {
        std::cerr << "Source-wide release affected another note owner\n";
        return 1;
    }
    notes.update(engine, NoteSources::mouse, 60, 0.0);
    if (!engine.is_key_held(60)) { return 1; }
    notes.update(engine, 0, 60, 0.0); // Zero-velocity MIDI note-on is a release.
    if (engine.is_key_held(60)) { return 1; }
    using rhodes::standalone::follow_peak;
    using rhodes::standalone::meter_fraction;
    const auto one_block = follow_peak(1.0F, 0.0F, 0.5);
    const auto two_blocks = follow_peak(follow_peak(1.0F, 0.0F, 0.25), 0.0F, 0.25);
    if (follow_peak(0.0F, 0.8F, 0.01) != 0.8F || std::abs(one_block - two_blocks) > 1e-6F ||
        std::abs(meter_fraction(one_block) - 0.8F) > 1e-6F ||
        meter_fraction(0.0F) != 0.0F || meter_fraction(1.0F) != 1.0F) {
        std::cerr << "Output meter attack, falloff, or scale is incorrect\n";
        return 1;
    }
    rhodes::mark_i_ui::KnobDrag knob_drag;
    knob_drag.begin(100.0, 0.5, false);
    const auto coarse = knob_drag.move(86.0, false);
    const auto shift_on = knob_drag.move(86.0, true);
    const auto fine = knob_drag.move(72.0, true);
    const auto shift_off = knob_drag.move(72.0, false);
    const auto final = knob_drag.move(58.0, false);
    if (std::abs(coarse - 0.6) > 1e-12 || shift_on != coarse ||
        std::abs(fine - 0.62) > 1e-12 || shift_off != fine ||
        std::abs(final - 0.72) > 1e-12 || knob_drag.move(-1000.0, false) != 1.0 ||
        knob_drag.move(1000.0, false) != 0.0) {
        std::cerr << "Knob drag changed scale discontinuously or exceeded its bounds\n";
        return 1;
    }
}
