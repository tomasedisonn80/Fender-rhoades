#include "rhodes/mark_i_engine.hpp"
#include "rhodes/mark_i_presets.hpp"
#include "standalone/wav_writer.hpp"

#include <algorithm>
#include <charconv>
#include <cmath>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <string_view>
#include <vector>

namespace {

constexpr unsigned sample_rate = 48000;
constexpr unsigned max_frames = 120 * sample_rate;

struct Event {
    unsigned frame;
    unsigned status;
    int note;
    int value;
};

bool read_events(std::istream& input, std::vector<Event>& events, unsigned frames) {
    std::string line;
    while (std::getline(input, line)) {
        std::istringstream row(line);
        Event event{};
        std::string extra;
        if (!(row >> event.frame >> event.status >> event.note >> event.value) ||
            row >> extra || event.frame >= frames ||
            (!events.empty() && event.frame < events.back().frame) ||
            event.value < 0 || event.value > 127 ||
            (event.status == 176 ? event.note != 64 :
                ((event.status != 144 && event.status != 128) ||
                 event.note < rhodes::kMarkIMinMidi || event.note > rhodes::kMarkIMaxMidi))) {
            return false;
        }
        events.push_back(event);
    }
    return input.eof() && !input.bad() && !events.empty();
}

} // namespace

int main(int argc, char** argv) {
    const bool preset_requested = argc == 6 || argc == 7;
    const bool dry = !preset_requested || argc == 7;
    if ((argc != 4 && !preset_requested) ||
        (preset_requested && std::string_view(argv[4]) != "--preset") ||
        (argc == 7 && std::string_view(argv[6]) != "--dry")) {
        std::cerr << "Usage: rhodes_mark_i_capture EVENTS.tsv FRAME_COUNT OUTPUT.wav [--preset INDEX [--dry]]\n";
        return 1;
    }
    unsigned preset = 0;
    if (preset_requested) {
        const std::string_view option(argv[5]);
        const auto index = std::from_chars(option.data(), option.data() + option.size(), preset);
        if (index.ec != std::errc{} || index.ptr != option.data() + option.size() ||
            preset >= rhodes::kMarkIPresetCount) {
            std::cerr << "Invalid factory preset index\n";
            return 1;
        }
    }
    unsigned frames{};
    const std::string count(argv[2]);
    const auto parsed = std::from_chars(count.data(), count.data() + count.size(), frames);
    std::ifstream input(argv[1]);
    std::vector<Event> events;
    if (parsed.ec != std::errc{} || parsed.ptr != count.data() + count.size() ||
        frames == 0 || frames > max_frames || !read_events(input, events, frames)) {
        std::cerr << "Invalid frame count or event timeline\n";
        return 1;
    }
    rhodes::MarkIEngine engine;
    if (!engine.prepare(sample_rate)) { return 1; }
    rhodes::MarkIParams params;
    if (preset_requested) { params = rhodes::kMarkIPresets[preset].params; }
    if (dry) {
        params.cabinet = rhodes::CabinetMode::DirectDI;
        params.vibrato_on = false;
        params.vibrato_depth = params.damper_noise = params.drive = 0.0;
        params.chorus_mix = params.phaser_mix = params.reverb_mix = 0.0;
        params.bass = params.treble = 0.5;
    }
    engine.set_params(params);

    std::vector<float> left(frames), right(frames);
    std::size_t next = 0;
    double peak = 0.0;
    for (unsigned frame = 0; frame < frames; ++frame) {
        while (next < events.size() && events[next].frame == frame) {
            const auto& event = events[next++];
            if (event.status == 176) { engine.set_sustain(event.value / 127.0); }
            else if (event.status == 144 && event.value != 0) {
                engine.note_on(event.note, event.value / 127.0);
            } else { engine.note_off(event.note); }
        }
        const auto output = engine.process_sample();
        if (!std::isfinite(output.left) || !std::isfinite(output.right)) {
            std::cerr << "Nonfinite output at frame " << frame << '\n';
            return 1;
        }
        peak = std::max({peak, std::abs(output.left), std::abs(output.right)});
        left[frame] = static_cast<float>(output.left);
        right[frame] = static_cast<float>(output.right);
    }
    if (peak >= 1.0) {
        std::cerr << "Peak reaches PCM full scale: " << peak << '\n';
        return 1;
    }
    if (!rhodes::standalone::write_stereo_wav_16bit(argv[3], left, right, sample_rate)) {
        std::cerr << "Failed to write capture\n";
        return 1;
    }
    if (preset_requested) {
        std::cout << "Factory preset " << preset << " (" << rhodes::kMarkIPresets[preset].name
                  << "), " << (dry ? "dry DI" : "original rig") << '\n';
    }
    std::cout << "Captured " << frames << " frames; peak " << peak << '\n';
}
