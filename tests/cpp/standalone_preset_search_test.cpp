#include "rhodes/mark_i_preset_search.hpp"

#include <iostream>

int main() {
    const auto all = rhodes::mark_i_ui::matching_presets(" \t");
    const auto exact = rhodes::mark_i_ui::matching_presets("tWiN\tDiRtY");
    const auto category = rhodes::mark_i_ui::matching_presets("ROCK / BLUES");
    const auto description = rhodes::mark_i_ui::matching_presets("springy ambience");
    if (all.size() != rhodes::kMarkIPresetCount || all.front() != 0 ||
        all.back() != rhodes::kMarkIPresetCount - 1 ||
        exact != std::vector<std::size_t>{7} || category != exact || description != exact ||
        !rhodes::mark_i_ui::matching_presets("unrecognized query 9931").empty()) {
        std::cerr << "Factory preset search lost ordering, identity, or keyword behavior\n";
        return 1;
    }
    const auto& styles = rhodes::mark_i_ui::preset_styles();
    if (styles.empty() || !styles.front().empty() || !std::is_sorted(styles.begin(), styles.end()) ||
        std::adjacent_find(styles.begin(), styles.end()) != styles.end() ||
        rhodes::mark_i_ui::matching_presets("", "Ballad") != std::vector<std::size_t>{3} ||
        rhodes::mark_i_ui::matching_presets("warmth", "Soul / R&B") != std::vector<std::size_t>{9} ||
        !rhodes::mark_i_ui::matching_presets("dirty twin", "Ballad").empty()) {
        std::cerr << "Style filters lost exact categories or stopped composing with search\n";
        return 1;
    }
    const auto classic = rhodes::mark_i_ui::preset_rig_summary(rhodes::kMarkIPresets[0].params);
    const auto dry = rhodes::mark_i_ui::preset_rig_summary(rhodes::kMarkIPresets[1].params);
    const auto mono = rhodes::mark_i_ui::preset_rig_summary(rhodes::kMarkIPresets[13].params);
    if (classic != "Suitcase cabinet  ·  Stereo vibrato  ·  Chorus  ·  Reverb" ||
        dry != "Direct DI  ·  Reverb" || mono.find("Mono tremolo") == std::string::npos) {
        std::cerr << "Preset preview does not reflect its cabinet and effect settings\n";
        return 1;
    }
}
