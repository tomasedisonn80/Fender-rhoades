#pragma once

#include "rhodes/mark_i_presets.hpp"

#include <algorithm>
#include <string>
#include <string_view>
#include <vector>

namespace rhodes::mark_i_ui {

// Describe the preset's actual signal-chain settings without applying it.
inline std::string preset_rig_summary(const MarkIParams& params) {
    std::string result;
    switch (params.cabinet) {
        case CabinetMode::DirectDI: result = "Direct DI"; break;
        case CabinetMode::Suitcase4x12: result = "Suitcase cabinet"; break;
        case CabinetMode::TwinTubeAmp: result = "Twin tube amp"; break;
        default: result = "Unknown cabinet"; break;
    }
    if (params.vibrato_on && params.vibrato_depth > 1e-5) {
        result += params.vibrato_stereo > 1e-5 ? "  ·  Stereo vibrato" : "  ·  Mono tremolo";
    }
    if (params.chorus_mix > kMarkIEffectMixBypassThreshold) { result += "  ·  Chorus"; }
    if (params.phaser_mix > kMarkIEffectMixBypassThreshold) { result += "  ·  Phaser"; }
    if (params.reverb_mix > kMarkIEffectMixBypassThreshold) { result += "  ·  Reverb"; }
    return result;
}

inline std::string lowercase_ascii(std::string_view text) {
    std::string result(text);
    for (auto& c : result) {
        if (c >= 'A' && c <= 'Z') { c = static_cast<char>(c + ('a' - 'A')); }
    }
    return result;
}

inline std::vector<std::size_t> matching_presets(std::string_view query) {
    std::vector<std::string> terms;
    constexpr std::string_view whitespace = " \t\r\n";
    while (true) {
        const auto first = query.find_first_not_of(whitespace);
        if (first == std::string_view::npos) { break; }
        query.remove_prefix(first);
        const auto end = query.find_first_of(whitespace);
        terms.push_back(lowercase_ascii(query.substr(0, end)));
        if (end == std::string_view::npos) { break; }
        query.remove_prefix(end);
    }
    std::vector<std::size_t> result;
    for (std::size_t i = 0; i < kMarkIPresetCount; ++i) {
        const auto& preset = kMarkIPresets[i];
        const auto haystack = lowercase_ascii(std::string(preset.name) + "\n" +
                                              preset.category + "\n" + preset.description);
        if (std::all_of(terms.begin(), terms.end(), [&](const std::string& term) {
            return haystack.find(term) != std::string::npos;
        })) { result.push_back(i); }
    }
    return result;
}

} // namespace rhodes::mark_i_ui
