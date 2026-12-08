#pragma once

#include "rhodes/mark_i_presets.hpp"
#include "rhodes/mark_i_user_config.hpp"

#include <array>
#include <charconv>
#include <cmath>
#include <fstream>
#include <limits>
#include <optional>
#include <string>
#include <string_view>

namespace rhodes::mark_i_ui {

struct UserSound {
    std::size_t factory_base = 0;
    MarkIParams params{};
};

inline constexpr std::string_view user_sound_version = "RhodesMarkI-UserSound-1\n";

inline std::optional<UserSound> decode_user_sound(std::string_view bytes) noexcept {
    if (!bytes.starts_with(user_sound_version)) { return std::nullopt; }
    bytes.remove_prefix(user_sound_version.size());
    const auto read_line = [&bytes](auto& value) {
        const auto end = bytes.find('\n');
        if (end == std::string_view::npos || end == 0) { return false; }
        const auto parsed = std::from_chars(bytes.data(), bytes.data() + end, value);
        if (parsed.ec != std::errc{} || parsed.ptr != bytes.data() + end) { return false; }
        bytes.remove_prefix(end + 1);
        return true;
    };
    UserSound candidate;
    if (!read_line(candidate.factory_base) || candidate.factory_base >= kMarkIPresetCount) {
        return std::nullopt;
    }
    for (const auto& control : kMarkIParamTable) {
        double value{};
        if (!read_line(value) || !std::isfinite(value) || value < 0.0 || value > 1.0) {
            return std::nullopt;
        }
        candidate.params.set_normalized(control.id, value);
        if (candidate.params.get_normalized(control.id) != value) { return std::nullopt; }
    }
    return bytes.empty() ? std::optional{candidate} : std::nullopt;
}

inline std::string encode_user_sound(const UserSound& sound) {
    if (sound.factory_base >= kMarkIPresetCount) { return {}; }
    std::string bytes(user_sound_version);
    bytes += std::to_string(sound.factory_base);
    bytes += '\n';
    for (const auto& control : kMarkIParamTable) {
        char value[32];
        const auto encoded = std::to_chars(value, value + sizeof(value),
            sound.params.get_normalized(control.id), std::chars_format::general,
            std::numeric_limits<double>::max_digits10);
        if (encoded.ec != std::errc{}) { return {}; }
        bytes.append(value, encoded.ptr);
        bytes += '\n';
    }
    return bytes;
}

#if defined(__linux__)
inline constexpr std::array<const char*, 4> kUserSoundSlotNames{"1", "2", "3", "4"};

inline std::filesystem::path user_sound_path(std::size_t slot = 0) {
    const auto directory = user_config_directory();
    if (directory.empty() || slot >= kUserSoundSlotNames.size()) { return {}; }
    if (slot == 0) { return directory / "user-sound-v1"; }
    return directory / (std::string("user-sound-v1-slot-") + kUserSoundSlotNames[slot]);
}

inline auto occupied_user_sound_slots() {
    std::array<bool, kUserSoundSlotNames.size()> occupied{};
    for (std::size_t i = 0; i < occupied.size(); ++i) {
        std::error_code error;
        const auto path = user_sound_path(i);
        occupied[i] = !path.empty() && std::filesystem::is_regular_file(path, error);
    }
    return occupied;
}

inline bool save_user_sound(const std::filesystem::path& file, const UserSound& sound) {
    const auto bytes = encode_user_sound(sound);
    return !bytes.empty() && save_user_config(file, bytes);
}

inline std::optional<UserSound> load_user_sound(const std::filesystem::path& file) {
    std::ifstream input(file, std::ios::binary);
    std::array<char, 1024> bytes{};
    input.read(bytes.data(), bytes.size());
    if (!input.eof() || input.bad()) { return std::nullopt; }
    return decode_user_sound({bytes.data(), static_cast<std::size_t>(input.gcount())});
}
#endif

} // namespace rhodes::mark_i_ui
