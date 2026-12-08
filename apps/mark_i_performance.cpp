#include "rhodes/mark_i_engine.hpp"
#include "rhodes/mark_i_presets.hpp"

#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <memory>
#include <span>
#include <string_view>
#include <vector>

#if defined(__linux__)
#include <time.h>
#endif

namespace {

constexpr unsigned default_rate = 48000;

unsigned read_unsigned(std::string_view text, unsigned max) {
    unsigned value{};
    const auto result = std::from_chars(text.data(), text.data() + text.size(), value);
    return result.ec == std::errc{} && result.ptr == text.data() + text.size() && value <= max
        ? value : 0;
}

constexpr unsigned controls_cycle = 16;
constexpr unsigned controls_release = 8;
constexpr std::array phase_names{"retrigger", "held", "release", "pedal_tail"};

constexpr std::size_t controls_phase(unsigned block) noexcept {
    const unsigned step = block % controls_cycle;
    if (step == 0) { return 0; }
    if (step < controls_release) { return 1; }
    return step == controls_release ? 2 : 3;
}

struct PhaseTimings {
    std::vector<double> wall;
#if defined(__linux__)
    std::vector<double> cpu;
#endif
};

void write_phase_stats(std::string_view clock, std::vector<double>& samples, double deadline) {
    std::sort(samples.begin(), samples.end());
    const auto missed = std::count_if(samples.begin(), samples.end(),
        [deadline](double duration) { return duration > deadline; });
    std::cout << ",\"" << clock << "_median_us\":" << samples[samples.size() / 2]
              << ",\"" << clock << "_p99_us\":" << samples[(samples.size() - 1) * 99 / 100]
              << ",\"" << clock << "_over_deadline\":" << missed;
}

#if defined(__linux__)
bool read_thread_cpu_ns(std::uint64_t& value) noexcept {
    timespec time{};
    if (::clock_gettime(CLOCK_THREAD_CPUTIME_ID, &time) != 0) { return false; }
    value = static_cast<std::uint64_t>(time.tv_sec) * 1000000000ULL +
            static_cast<std::uint64_t>(time.tv_nsec);
    return true;
}
#endif

} // namespace

int main(int argc, char** argv) {
    const bool valid_count = argc == 5 || argc == 6;
    const unsigned rate = argc == 6 ? read_unsigned(argv[5], 192000) : default_rate;
    const std::string_view scenario = valid_count ? argv[1] : "";
    const unsigned voices = valid_count ? read_unsigned(argv[2], 73) : 0;
    const unsigned frames = valid_count ? read_unsigned(argv[3], 4096) : 0;
    const unsigned blocks = valid_count ? read_unsigned(argv[4], 100000) : 0;
    const bool damper = scenario == "damper";
    const bool live_controls = scenario == "controls" || scenario == "controls_spread" || damper;
    if ((scenario != "center" && scenario != "held" && scenario != "moving" && !live_controls) ||
        voices == 0 || frames == 0 || blocks == 0 || rate < 32000) {
        std::cerr << "Usage: rhodes_mark_i_performance center|held|moving|controls|controls_spread|damper VOICES BLOCK_FRAMES BLOCK_COUNT [SAMPLE_RATE]\n";
        return 1;
    }

    auto engine = std::make_unique<rhodes::MarkIEngine>();
    if (!engine->prepare(rate)) { return 1; }
    engine->set_params(rhodes::kMarkIPresets[0].params);
    engine->set_sustain(0.66);

    const auto note_at = [voices](unsigned v) {
        const unsigned offset = voices == 1 ? 32 : v * 72 / (voices - 1);
        return rhodes::kMarkIMinMidi + static_cast<int>(offset);
    };
    const auto play = [&] {
        for (unsigned v = 0; v < voices; ++v) {
            const double velocity = (scenario == "controls_spread" || damper)
                ? 0.52 + 0.46 * v / std::max(1U, voices - 1)
                : 0.65 + 0.06 * (v % 5);
            engine->note_on(note_at(v), velocity);
        }
    };
    std::vector<double> left(frames), right(frames), times;
    times.reserve(blocks);
    std::array<PhaseTimings, phase_names.size()> phases;
    if (live_controls) {
        for (auto& phase : phases) {
            phase.wall.reserve(blocks);
#if defined(__linux__)
            phase.cpu.reserve(blocks);
#endif
        }
    }
#if defined(__linux__)
    std::vector<double> cpu_times;
    cpu_times.reserve(blocks);
    unsigned wall_only_misses = 0;
#endif
    std::uint64_t fingerprint = 0xcbf29ce484222325ULL;
    double peak = 0;
    const double deadline_us = static_cast<double>(frames) * 1e6 / rate;

    for (unsigned block = 0; block < blocks + 8; ++block) {
#if defined(__linux__)
        std::uint64_t cpu_before{}, cpu_after{};
        if (!read_thread_cpu_ns(cpu_before)) {
            std::cerr << "Could not read the Linux thread CPU clock\n";
            return 1;
        }
#endif
        const auto before = std::chrono::steady_clock::now();
        if (block % (live_controls ? controls_cycle : 128) == 0) { play(); }
        if (scenario == "held") {
            engine->set_pitch_bend(0.73);
        } else if (scenario == "moving") {
            // Bend in alternating directions, with regular returns to center.
            engine->set_pitch_bend((static_cast<int>(block % 33) - 16) / 16.0);
        }
        if (live_controls) {
            const double ramp = static_cast<double>(block % 17) / 16.0;
            engine->set_param(rhodes::MarkIParamId::Decay, ramp);
            engine->set_param(rhodes::MarkIParamId::Bell, 1.0 - ramp);
            engine->set_param(rhodes::MarkIParamId::Bark, ramp);
            engine->set_sustain(damper ? 0.0 : 0.25 + 0.5 * ramp);
            if (block % controls_cycle == controls_release) {
                if (damper) {
                    for (unsigned v = 0; v < voices; ++v) { engine->note_off(note_at(v)); }
                } else {
                    engine->all_notes_off();
                }
            }
        }
        engine->process_double(left, right);
        const auto after = std::chrono::steady_clock::now();

#if defined(__linux__)
        if (!read_thread_cpu_ns(cpu_after) || cpu_after < cpu_before) {
            std::cerr << "Invalid Linux thread CPU clock reading\n";
            return 1;
        }
#endif
        if (block < 8) { continue; }
        const double wall = std::chrono::duration<double, std::micro>(after - before).count();
        times.push_back(wall);
        if (live_controls) { phases[controls_phase(block)].wall.push_back(wall); }
#if defined(__linux__)
        const double cpu = static_cast<double>(cpu_after - cpu_before) / 1000.0;
        cpu_times.push_back(cpu);
        if (live_controls) { phases[controls_phase(block)].cpu.push_back(cpu); }
        if (wall > deadline_us && cpu <= deadline_us) { ++wall_only_misses; }
#endif
        for (const auto buffer : {std::span<const double>(left), std::span<const double>(right)}) {
            for (const double sample : buffer) {
                if (!std::isfinite(sample)) { return 1; }
                peak = std::max(peak, std::abs(sample));
                fingerprint ^= std::bit_cast<std::uint64_t>(sample);
                fingerprint *= 0x100000001b3ULL;
            }
        }
    }
    if (peak == 0.0 || (!live_controls && engine->active_voice_count() != voices)) { return 1; }
    std::sort(times.begin(), times.end());
    const auto missed = std::count_if(times.begin(), times.end(),
        [&](double duration) { return duration > deadline_us; });
    std::cout << std::fixed << std::setprecision(4)
              << "{\"scenario\":\"" << scenario << "\",\"sample_rate\":" << rate
              << ",\"voices\":" << voices << ",\"block_frames\":" << frames
              << ",\"blocks\":" << blocks << ",\"deadline_us\":" << deadline_us
              << ",\"median_us\":" << times[times.size() / 2]
              << ",\"p99_us\":" << times[(times.size() - 1) * 99 / 100]
              << ",\"max_us\":" << times.back() << ",\"over_deadline\":" << missed
#if defined(__linux__)
              << ",\"wall_only_over_deadline\":" << wall_only_misses
#endif
              << ",\"peak\":" << peak << ",\"fingerprint\":\"" << std::hex << fingerprint
              << "\"" << std::dec;
#if defined(__linux__)
    std::sort(cpu_times.begin(), cpu_times.end());
    const auto cpu_missed = std::count_if(cpu_times.begin(), cpu_times.end(),
        [&](double duration) { return duration > deadline_us; });
    std::cout << ",\"thread_cpu_median_us\":" << cpu_times[cpu_times.size() / 2]
              << ",\"thread_cpu_p99_us\":" << cpu_times[(cpu_times.size() - 1) * 99 / 100]
              << ",\"thread_cpu_max_us\":" << cpu_times.back()
              << ",\"thread_cpu_over_deadline\":" << cpu_missed;
#endif
    if (live_controls) {
        std::cout << ",\"phases\":[";
        bool first = true;
        for (std::size_t i = 0; i < phases.size(); ++i) {
            auto& phase = phases[i];
            if (phase.wall.empty()) { continue; }
            if (!first) { std::cout << ','; }
            first = false;
            std::cout << "{\"name\":\"" << phase_names[i] << "\",\"blocks\":" << phase.wall.size();
            write_phase_stats("wall", phase.wall, deadline_us);
#if defined(__linux__)
            write_phase_stats("thread_cpu", phase.cpu, deadline_us);
#endif
            std::cout << '}';
        }
        std::cout << ']';
    }
    std::cout << "}\n";
}
