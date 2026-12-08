#pragma once

#include "rhodes/mark_i_engine.hpp"

#include <array>
#include <cmath>
#include <cstdint>

namespace rhodes::standalone {

// Sources share a physical tine but release it independently. MIDI channels
// occupy slots 0 through 15, followed by the three local input sources.
class NoteSources {
public:
    static constexpr unsigned keyboard = 16;
    static constexpr unsigned mouse = 17;
    static constexpr unsigned demo = 18;

    void update(MarkIEngine& engine, unsigned source, int note, double velocity) noexcept {
        if (source > demo || note < kMarkIMinMidi || note > kMarkIMaxMidi ||
            !std::isfinite(velocity)) { return; }
        auto& owners = owners_[static_cast<std::size_t>(note - kMarkIMinMidi)];
        const auto bit = std::uint32_t{1} << source;
        if (velocity > 0.0) {
            owners |= bit;
            engine.note_on(note, velocity);
        } else if ((owners & bit) != 0) {
            owners &= ~bit;
            if (owners == 0) { engine.note_off(note); }
        }
    }

    void release(MarkIEngine& engine, unsigned source) noexcept {
        for (int note = kMarkIMinMidi; note <= kMarkIMaxMidi; ++note) {
            update(engine, source, note, 0.0);
        }
    }

private:
    std::array<std::uint32_t, kMarkIMaxMidi - kMarkIMinMidi + 1> owners_{};
};

} // namespace rhodes::standalone
