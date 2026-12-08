#pragma once

#include "rhodes/mark_i_presets.hpp"

#include <array>
#include <bitset>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>
#include <system_error>
#if defined(__linux__)
#include <unistd.h>
#endif

namespace rhodes::mark_i_ui {

using Favorites = std::bitset<kMarkIPresetCount>;

#if defined(__linux__)
inline std::filesystem::path favorites_path() {
    if (const auto* config = std::getenv("XDG_CONFIG_HOME"); config && config[0] == '/') {
        return std::filesystem::path(config) / "fender-rhoades" / "favorites-v1";
    }
    if (const auto* home = std::getenv("HOME"); home && home[0] == '/') {
        return std::filesystem::path(home) / ".config" / "fender-rhoades" / "favorites-v1";
    }
    return {};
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
    if (path.empty()) { return false; }
    std::error_code ec;
    std::filesystem::create_directories(path.parent_path(), ec);
    if (ec) { return false; }
    std::string temporary = path.string() + ".XXXXXX";
    const int fd = mkstemp(temporary.data());
    if (fd < 0) { return false; }
    std::array<char, kMarkIPresetCount + 1> bytes{};
    for (std::size_t i = 0; i < favorites.size(); ++i) { bytes[i] = favorites[i] ? '1' : '0'; }
    bytes.back() = '\n';
    const auto written = write(fd, bytes.data(), bytes.size());
    const bool closed = close(fd) == 0;
    const bool saved = written == static_cast<ssize_t>(bytes.size()) && closed &&
                       std::rename(temporary.c_str(), path.c_str()) == 0;
    if (!saved) { std::filesystem::remove(temporary, ec); }
    return saved;
}

#endif

} // namespace rhodes::mark_i_ui
