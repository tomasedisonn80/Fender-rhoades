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

// A keybed gesture stays active across gaps and re-entry, but a press that
// began elsewhere never plays notes when dragged over the keyboard.
class AuditionDrag {
public:
    template <typename Play>
    void begin(int note, double velocity, Play play) {
        if (note < 0 || active_) { return; }
        active_ = true;
        move(note, velocity, play);
    }

    template <typename Play>
    void move(int note, double velocity, Play play) {
        if (!active_ || note == note_) { return; }
        if (note_ >= 0) { play(note_, 0.0); }
        note_ = note;
        if (note_ >= 0) { play(note_, velocity); }
    }

    template <typename Play>
    void end(Play play) {
        move(-1, 0.0, play);
        active_ = false;
    }

private:
    int note_ = -1;
    bool active_ = false;
};

} // namespace rhodes::standalone
