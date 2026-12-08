#pragma once

#include "rhodes/mark_i_params.hpp"

namespace rhodes {

inline constexpr std::array<MarkIParamId, 3> kMarkIEffectMixControls{
    MarkIParamId::ChorusMix, MarkIParamId::PhaserMix, MarkIParamId::ReverbMix
};

[[nodiscard]] constexpr bool mark_i_effect_active(double mix) noexcept {
    return mix > kMarkIEffectMixBypassThreshold;
}

[[nodiscard]] constexpr double mark_i_toggle_effect_mix(
    std::size_t index, double current, double remembered, double preset_mix) noexcept {
    constexpr std::array<double, kMarkIEffectMixControls.size()> audition_mix{0.18, 0.35, 0.24};
    if (index >= audition_mix.size()) { return current; }
    if (mark_i_effect_active(current)) { return 0.0; }
    if (mark_i_effect_active(remembered)) { return remembered; }
    return mark_i_effect_active(preset_mix) ? preset_mix : audition_mix[index];
}

} // namespace rhodes
