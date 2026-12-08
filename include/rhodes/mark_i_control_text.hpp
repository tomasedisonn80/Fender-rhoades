#pragma once

#include "rhodes/mark_i_params.hpp"

#include <cstddef>
#include <cstdio>

namespace rhodes {

inline void mark_i_continuous_text(char* text, std::size_t size, MarkIParamId id, double value) {
    const double v = MarkIParams::clamp01(value);
    switch (id) {
        case MarkIParamId::Bass:
        case MarkIParamId::Treble:
            std::snprintf(text, size, "%+.1f dB", v * 24.0 - 12.0);
            break;
        case MarkIParamId::VibratoSpeed:
            std::snprintf(text, size, "%.2f Hz", 0.5 + 9.5 * v);
            break;
        case MarkIParamId::ChorusRate:
            std::snprintf(text, size, "%.2f Hz", 0.18 + 2.6 * v);
            break;
        case MarkIParamId::PhaserRate:
            std::snprintf(text, size, "%.2f Hz", 0.12 + 4.0 * v);
            break;
        case MarkIParamId::ReverbDecay:
            std::snprintf(text, size, "%.2f s", 0.5 + 3.8 * v);
            break;
        default:
            std::snprintf(text, size, "%.0f%%", v * 100.0);
            break;
    }
}

} // namespace rhodes
