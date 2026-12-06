#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <span>
#include <string>

namespace rhodes::standalone {

inline bool write_stereo_wav_16bit(const std::string& path,
                                   std::span<const float> left,
                                   std::span<const float> right,
                                   std::uint32_t sample_rate_hz) {
    const std::size_t frames = std::min(left.size(), right.size());
    if (frames == 0 || sample_rate_hz == 0) { return false; }

    std::ofstream out(path, std::ios::binary);
    if (!out) { return false; }

    const std::uint16_t num_channels = 2;
    const std::uint16_t bits_per_sample = 16;
    const std::uint32_t byte_rate = sample_rate_hz * num_channels * (bits_per_sample / 8U);
    const std::uint16_t block_align = num_channels * (bits_per_sample / 8U);
    const std::uint32_t data_bytes = static_cast<std::uint32_t>(frames * block_align);
    const std::uint32_t riff_size = 36U + data_bytes;

    auto write_u16 = [&](std::uint16_t v) {
        const char b[2] = {static_cast<char>(v & 0xFFU), static_cast<char>((v >> 8U) & 0xFFU)};
        out.write(b, 2);
    };
    auto write_u32 = [&](std::uint32_t v) {
        const char b[4] = {
            static_cast<char>(v & 0xFFU),
            static_cast<char>((v >> 8U) & 0xFFU),
            static_cast<char>((v >> 16U) & 0xFFU),
            static_cast<char>((v >> 24U) & 0xFFU)};
        out.write(b, 4);
    };

    out.write("RIFF", 4);
    write_u32(riff_size);
    out.write("WAVE", 4);
    out.write("fmt ", 4);
    write_u32(16U);
    write_u16(1U); // PCM
    write_u16(num_channels);
    write_u32(sample_rate_hz);
    write_u32(byte_rate);
    write_u16(block_align);
    write_u16(bits_per_sample);
    out.write("data", 4);
    write_u32(data_bytes);

    for (std::size_t i = 0; i < frames; ++i) {
        const float l = std::clamp(left[i], -1.0F, 1.0F);
        const float r = std::clamp(right[i], -1.0F, 1.0F);
        const auto sl = static_cast<std::int16_t>(std::lround(l * 32767.0F));
        const auto sr = static_cast<std::int16_t>(std::lround(r * 32767.0F));
        write_u16(static_cast<std::uint16_t>(sl));
        write_u16(static_cast<std::uint16_t>(sr));
    }
    return static_cast<bool>(out);
}

} // namespace rhodes::standalone
