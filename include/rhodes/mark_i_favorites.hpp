#pragma once

#include "rhodes/mark_i_presets.hpp"
#include "rhodes/mark_i_user_config.hpp"

#include <array>
#include <bitset>
#include <fstream>

namespace rhodes::mark_i_ui {

using Favorites = std::bitset<kMarkIPresetCount>;

#if defined(__linux__)
inline std::filesystem::path favorites_path() {
    const auto directory = user_config_directory();
    return directory.empty() ? directory : directory / "favorites-v1";
}

inline Favorites load_favorites(const std::filesystem::path& path) {
    std::ifstream input(path, std::ios::binary);
    Favorites favorites;
    // One marker per factory preset in bank order. Older shorter lists remain
    // readable if the bank is extended with new slots.
    for (std::size_t i = 0; i < favorites.size(); ++i) {
        const int c = input.get();
        if (c == '\n') { return input.peek() == EOF ? favorites : Favorites{}; }
        if (c != '0' && c != '1') { return {}; }
        favorites.set(i, c == '1');
    }
    return input.get() == '\n' && input.peek() == EOF ? favorites : Favorites{};
}

inline bool save_favorites(const std::filesystem::path& path, const Favorites& favorites) {
    std::array<char, kMarkIPresetCount + 1> bytes{};
    for (std::size_t i = 0; i < favorites.size(); ++i) { bytes[i] = favorites[i] ? '1' : '0'; }
    bytes.back() = '\n';
    return save_user_config(path, {bytes.data(), bytes.size()});
}

#endif

} // namespace rhodes::mark_i_ui
