#pragma once

#if defined(__linux__)

#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <string>
#include <string_view>
#include <system_error>
#include <unistd.h>

namespace rhodes::mark_i_ui {

inline std::filesystem::path user_config_directory() {
    if (const auto* config = std::getenv("XDG_CONFIG_HOME"); config && config[0] == '/') {
        return std::filesystem::path(config) / "fender-rhoades";
    }
    if (const auto* home = std::getenv("HOME"); home && home[0] == '/') {
        return std::filesystem::path(home) / ".config" / "fender-rhoades";
    }
    return {};
}

inline bool save_user_config(const std::filesystem::path& path, std::string_view bytes) {
    if (path.empty()) { return false; }
    std::error_code ec;
    std::filesystem::create_directories(path.parent_path(), ec);
    if (ec) { return false; }
    std::string temporary = path.string() + ".XXXXXX";
    const int fd = ::mkstemp(temporary.data());
    if (fd < 0) { return false; }
    while (!bytes.empty()) {
        const auto written = ::write(fd, bytes.data(), bytes.size());
        if (written < 0 && errno == EINTR) { continue; }
        if (written <= 0) { break; }
        bytes.remove_prefix(static_cast<std::size_t>(written));
    }
    const bool closed = ::close(fd) == 0;
    const bool saved = bytes.empty() && closed && std::rename(temporary.c_str(), path.c_str()) == 0;
    if (!saved) { std::filesystem::remove(temporary, ec); }
    return saved;
}

} // namespace rhodes::mark_i_ui

#endif
