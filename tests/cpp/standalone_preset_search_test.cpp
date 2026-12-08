#include "../../apps/standalone/preset_search.hpp"

#include <iostream>

int main() {
    const auto all = rhodes::standalone::matching_presets(" \t");
    const auto exact = rhodes::standalone::matching_presets("tWiN\tDiRtY");
    const auto category = rhodes::standalone::matching_presets("ROCK / BLUES");
    const auto description = rhodes::standalone::matching_presets("springy ambience");
    if (all.size() != rhodes::kMarkIPresetCount || all.front() != 0 ||
        all.back() != rhodes::kMarkIPresetCount - 1 ||
        exact != std::vector<std::size_t>{7} || category != exact || description != exact ||
        !rhodes::standalone::matching_presets("unrecognized query 9931").empty()) {
        std::cerr << "Factory preset search lost ordering, identity, or keyword behavior\n";
        return 1;
    }
}
