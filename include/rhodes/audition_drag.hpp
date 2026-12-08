#pragma once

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

} // namespace rhodes
