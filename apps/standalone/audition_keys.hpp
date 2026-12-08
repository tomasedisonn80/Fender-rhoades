#pragma once

#include <algorithm>
#include <array>
#include <cstddef>

namespace rhodes::standalone {

// X11 keycodes identify the physical keys. Remember their note at press time
// rather than reapplying the current octave or keyboard layout at release.
class AuditionKeys {
public:
    AuditionKeys() noexcept { notes_.fill(-1); }

    template <typename NoteOn>
    void press(unsigned keycode, int note, NoteOn note_on) {
        if (keycode >= notes_.size() || note < 0 || notes_[keycode] >= 0) { return; }
        const bool already_playing = contains(note);
        notes_[keycode] = note;
        if (!already_playing) { note_on(note); }
    }

    template <typename NoteOff>
    void release(unsigned keycode, NoteOff note_off) {
        if (keycode >= notes_.size() || notes_[keycode] < 0) { return; }
        const int note = notes_[keycode];
        notes_[keycode] = -1;
        if (!contains(note)) { note_off(note); }
    }

    template <typename NoteOff>
    void release_all(NoteOff note_off) {
        for (unsigned code = 0; code < notes_.size(); ++code) { release(code, note_off); }
    }

private:
    bool contains(int note) const noexcept {
        return std::find(notes_.begin(), notes_.end(), note) != notes_.end();
    }

    std::array<int, 256> notes_{};
};

} // namespace rhodes::standalone
