#pragma once

#include <cerrno>
#include <charconv>
#include <cmath>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <string_view>
#include <type_traits>

namespace rhodes::cli {

// Portable strict numeric parser for CLI tools.
// Uses std::from_chars for integral types everywhere, and strict C-locale
// strtod/strtof fallback for floating-point types where Apple libc++ with
// older macOS deployment targets lacks floating-point std::from_chars.
template<typename T>
[[nodiscard]] T parse_number(std::string_view text, std::string_view error_message) {
    if (text.empty()) {
        throw std::runtime_error(std::string(error_message));
    }
    if constexpr (std::is_integral_v<T>) {
        T value{};
        const auto parsed = std::from_chars(text.data(), text.data() + text.size(), value);
        if (parsed.ec != std::errc{} || parsed.ptr != text.data() + text.size()) {
            throw std::runtime_error(std::string(error_message));
        }
        return value;
    } else {
        static_assert(std::is_floating_point_v<T>);
        // Reject leading whitespace, leading '+', or hex floats to match std::from_chars.
        const unsigned char first = static_cast<unsigned char>(text.front());
        if (first <= 0x20U || first == '+') {
            throw std::runtime_error(std::string(error_message));
        }
        if (text.size() >= 2 && (text[0] == '0' && (text[1] == 'x' || text[1] == 'X'))) {
            throw std::runtime_error(std::string(error_message));
        }
        if (text.size() >= 3 && text[0] == '-' && text[1] == '0' &&
            (text[2] == 'x' || text[2] == 'X')) {
            throw std::runtime_error(std::string(error_message));
        }
        std::string copy(text);
        char* end = nullptr;
        errno = 0;
        const double parsed = std::strtod(copy.c_str(), &end);
        if (errno == ERANGE || end != copy.c_str() + copy.size()) {
            throw std::runtime_error(std::string(error_message));
        }
        return static_cast<T>(parsed);
    }
}

} // namespace rhodes::cli
