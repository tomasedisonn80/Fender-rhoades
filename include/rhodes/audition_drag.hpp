#pragma once

#include <utility>

namespace rhodes {

// A keybed gesture stays active across gaps and re-entry, but a press that
// began elsewhere never plays notes when dragged over the keyboard.
class AuditionDrag {
public:
    [[nodiscard]] bool active() const noexcept { return active_; }
    [[nodiscard]] int note() const noexcept { return note_; }

    template <typename Play>
    void begin(int note, double velocity, Play play) {
        if (note < 0 || active_) { return; }
        active_ = true;
        move(note, velocity, play);
    }

    template <typename Play>
    void move(int note, double velocity, Play play) {
        if (!active_ || note == note_) { return; }
        const auto released = std::exchange(note_, -1);
        if (released >= 0) { play(released, 0.0); }
        // A host callback can synchronously close the editor. Do not
        // strike the destination key after cancellation.
        if (!active_ || note_ >= 0) { return; }
        note_ = note;
        if (note_ >= 0) { play(note_, velocity); }
    }

    template <typename Play>
    void end(Play play) {
        active_ = false;
        const auto released = std::exchange(note_, -1);
        if (released >= 0) { play(released, 0.0); }
    }

private:
    int note_ = -1;
    bool active_ = false;
};

} // namespace rhodes
