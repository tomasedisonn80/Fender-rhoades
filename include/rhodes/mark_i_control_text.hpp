#pragma once

#include "rhodes/mark_i_params.hpp"

#include <cstddef>
#include <cstdio>

namespace rhodes {

inline void mark_i_continuous_text(char* text, std::size_t size, MarkIParamId id, double value) {
    const double plain = mark_i_control_scale(id).plain(MarkIParams::clamp01(value));
    switch (id) {
        case MarkIParamId::Bass:
        case MarkIParamId::Treble:
            std::snprintf(text, size, "%+.1f dB", plain);
            break;
        case MarkIParamId::VibratoSpeed:
            std::snprintf(text, size, "%.2f Hz", plain);
            break;
        case MarkIParamId::ChorusRate:
            std::snprintf(text, size, "%.2f Hz", plain);
            break;
        case MarkIParamId::PhaserRate:
            std::snprintf(text, size, "%.2f Hz", plain);
            break;
        case MarkIParamId::ReverbDecay:
            std::snprintf(text, size, "%.2f s", plain);
            break;
        default:
            std::snprintf(text, size, "%.0f%%", plain);
            break;
    }
}

} // namespace rhodes
