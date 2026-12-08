#include "mark_i_controller.hpp"
#include "mark_i_editor.hpp"
#include "mark_i_state.hpp"
#include "rhodes/mark_i_presets.hpp"

#include "pluginterfaces/base/ustring.h"
#include "pluginterfaces/vst/ivstmidicontrollers.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string_view>
#include <cstring>

namespace rhodes::mark_i_vst3 {

using namespace Steinberg;
using namespace Steinberg::Vst;

namespace {
void ascii_to_string128(const char* src, String128 dst) {
    UString(dst, 128).fromAscii(src);
}
} // namespace

FUnknown* MarkIController::createInstance(void*) {
    return static_cast<IEditController*>(new MarkIController());
}

tresult PLUGIN_API MarkIController::initialize(FUnknown* context) {
    const tresult res = EditControllerEx1::initialize(context);
    if (res != kResultOk) { return res; }

    // Register all 22 Mark I synthesis & FX parameters
    const auto& default_params = kMarkIPresets[0].params;
    for (std::size_t i = 0; i < kMarkIParamCount; ++i) {
        const auto& info = kMarkIParamTable[i];
        String128 title{};
        String128 unit_str{};
        ascii_to_string128(info.name, title);
        ascii_to_string128(info.unit, unit_str);
        const double def = default_params.get_normalized(info.id);
        parameters.addParameter(
            title, unit_str, static_cast<int32>(info.step_count), def,
            ParameterInfo::kCanAutomate, static_cast<ParamID>(i));
    }

    // Preset selector parameter
    {
        String128 title{};
        String128 unit_str{};
        ascii_to_string128("Preset", title);
        ascii_to_string128("", unit_str);
        parameters.addParameter(
            title, unit_str, static_cast<int32>(kMarkIPresetCount - 1), 0.0,
            ParameterInfo::kCanAutomate | ParameterInfo::kIsList, kParamPreset);
    }

    // MIDI expression hidden parameters
    auto add_midi_param = [&](ParamID id, const char* name, double def, int32 steps) {
        String128 title{};
        String128 unit_str{};
        ascii_to_string128(name, title);
        ascii_to_string128("", unit_str);
        parameters.addParameter(title, unit_str, steps, def, ParameterInfo::kCanAutomate, id);
    };
    add_midi_param(kParamSustain, "Sustain Pedal", 0.0, 0);
    add_midi_param(kParamModWheel, "Mod Wheel", 0.0, 0);
    add_midi_param(kParamExpression, "Expression", 1.0, 0);
    add_midi_param(kParamPitchBend, "Pitch Bend", 0.5, 0);
    add_midi_param(kParamAllNotesOff, "All Notes Off", 0.0, 1);

    return kResultOk;
}

tresult PLUGIN_API MarkIController::terminate() {
    return EditControllerEx1::terminate();
}

tresult PLUGIN_API MarkIController::setComponentState(IBStream* state) {
    if (state == nullptr) { return kInvalidArgument; }
    const auto loaded = read_mark_i_state(*state);
    if (!loaded) { return kResultFalse; }
    remembered_effect_mix_.fill(0.0);

    setParamNormalized(kParamPreset,
        static_cast<double>(loaded->preset) / static_cast<double>(kMarkIPresetCount - 1));
    for (std::size_t i = 0; i < kMarkIParamCount; ++i) {
        setParamNormalized(static_cast<ParamID>(i),
                            loaded->params.get_normalized(static_cast<MarkIParamId>(i)));
    }
    return kResultOk;
}

IPlugView* PLUGIN_API MarkIController::createView(FIDString name) {
    if (name != nullptr && std::strcmp(name, ViewType::kEditor) == 0) {
#if defined(RHODES_HAS_PHOTO_EDITOR)
        return create_mark_i_editor(this);
#else
        return nullptr;
#endif
    }
    return nullptr;
}

tresult PLUGIN_API MarkIController::getParamStringByValue(
    ParamID id, ParamValue valueNormalized, String128 string) {
    const double v = std::clamp(valueNormalized, 0.0, 1.0);
    char buf[64]{};

    if (id == kParamPreset) {
        const auto idx = static_cast<std::size_t>(
            std::lround(v * static_cast<double>(kMarkIPresetCount - 1)));
        ascii_to_string128(kMarkIPresets[std::min(idx, kMarkIPresetCount - 1)].name, string);
        return kResultOk;
    }
    if (id < static_cast<ParamID>(kMarkIParamCount)) {
        switch (static_cast<MarkIParamId>(id)) {
            case MarkIParamId::Bass:
            case MarkIParamId::Treble:
                std::snprintf(buf, sizeof(buf), "%+.1f dB", v * 24.0 - 12.0);
                break;
            case MarkIParamId::Cabinet: {
                const int idx = std::clamp(static_cast<int>(std::lround(v * 2.0)), 0, 2);
                const char* names[3] = {"Direct DI", "Suitcase 4x12", "Twin Tube Amp"};
                std::snprintf(buf, sizeof(buf), "%s", names[idx]);
                break;
            }
            case MarkIParamId::VibratoOn:
                std::snprintf(buf, sizeof(buf), "%s", v >= 0.5 ? "On" : "Off");
                break;
            case MarkIParamId::VibratoSpeed:
                std::snprintf(buf, sizeof(buf), "%.2f Hz", 0.5 + 9.5 * v);
                break;
            case MarkIParamId::ChorusRate:
                std::snprintf(buf, sizeof(buf), "%.2f Hz", 0.18 + 2.6 * v);
                break;
            case MarkIParamId::PhaserRate:
                std::snprintf(buf, sizeof(buf), "%.2f Hz", 0.12 + 4.0 * v);
                break;
            case MarkIParamId::ReverbDecay:
                std::snprintf(buf, sizeof(buf), "%.2f s", 0.5 + 3.8 * v);
                break;
            default:
                std::snprintf(buf, sizeof(buf), "%.0f%%", v * 100.0);
                break;
        }
        ascii_to_string128(buf, string);
        return kResultOk;
    }
    return EditControllerEx1::getParamStringByValue(id, valueNormalized, string);
}


tresult PLUGIN_API MarkIController::getParamValueByString(
    ParamID id, TChar* string, ParamValue& valueNormalized) {
    if (string == nullptr) { return kInvalidArgument; }
    char ascii[128]{};
    UString(string, 128).toAscii(ascii, sizeof(ascii));
    std::string_view sv(ascii);

    if (id == kParamPreset) {
        for (std::size_t i = 0; i < kMarkIPresetCount; ++i) {
            if (sv == kMarkIPresets[i].name) {
                valueNormalized = static_cast<double>(i) / static_cast<double>(kMarkIPresetCount - 1);
                return kResultOk;
            }
        }
        return kResultFalse;
    }
    if (id == kParamAllNotesOff || id == static_cast<ParamID>(MarkIParamId::VibratoOn)) {
        if (sv == "On" || sv == "on" || sv == "1") { valueNormalized = 1.0; return kResultOk; }
        if (sv == "Off" || sv == "off" || sv == "0") { valueNormalized = 0.0; return kResultOk; }
        return kResultFalse;
    }
    if (id == static_cast<ParamID>(MarkIParamId::Cabinet)) {
        if (sv == "Direct DI" || sv == "DI") { valueNormalized = 0.0; return kResultOk; }
        if (sv == "Suitcase 4x12" || sv == "Suitcase") { valueNormalized = 0.5; return kResultOk; }
        if (sv == "Twin Tube Amp" || sv == "Twin") { valueNormalized = 1.0; return kResultOk; }
        return kResultFalse;
    }
    if (id < static_cast<ParamID>(kMarkIParamCount)) {
        char* end = nullptr;
        const double num = std::strtod(ascii, &end);
        if (end == ascii || !std::isfinite(num)) { return kResultFalse; }
        switch (static_cast<MarkIParamId>(id)) {
            case MarkIParamId::Bass:
            case MarkIParamId::Treble:
                valueNormalized = std::clamp((num + 12.0) / 24.0, 0.0, 1.0);
                return kResultOk;
            case MarkIParamId::VibratoSpeed:
                valueNormalized = std::clamp((num - 0.5) / 9.5, 0.0, 1.0);
                return kResultOk;
            case MarkIParamId::ChorusRate:
                valueNormalized = std::clamp((num - 0.18) / 2.6, 0.0, 1.0);
                return kResultOk;
            case MarkIParamId::PhaserRate:
                valueNormalized = std::clamp((num - 0.12) / 4.0, 0.0, 1.0);
                return kResultOk;
            case MarkIParamId::ReverbDecay:
                valueNormalized = std::clamp((num - 0.5) / 3.8, 0.0, 1.0);
                return kResultOk;
            default:
                valueNormalized = std::clamp(num / 100.0, 0.0, 1.0);
                return kResultOk;
        }
    }
    return EditControllerEx1::getParamValueByString(id, string, valueNormalized);
}

tresult PLUGIN_API MarkIController::getMidiControllerAssignment(
    int32 busIndex, int16 /*channel*/, CtrlNumber midiControllerNumber, ParamID& id) {
    if (busIndex != 0) { return kResultFalse; }
    switch (midiControllerNumber) {
        case ControllerNumbers::kCtrlSustainOnOff:
            id = kParamSustain;
            return kResultTrue;
        case ControllerNumbers::kCtrlModWheel:
            id = kParamModWheel;
            return kResultTrue;
        case ControllerNumbers::kCtrlExpression:
            id = kParamExpression;
            return kResultTrue;
        case ControllerNumbers::kPitchBend:
            id = kParamPitchBend;
            return kResultTrue;
        case ControllerNumbers::kCtrlAllNotesOff:
            id = kParamAllNotesOff;
            return kResultTrue;
        default:
            return kResultFalse;
    }
}

void MarkIController::send_audition_note(int midi_note, double velocity) {
    if (auto* msg = allocateMessage()) {
        msg->setMessageID("AuditionNote");
        if (auto* attrs = msg->getAttributes()) {
            attrs->setInt("note", static_cast<int64>(midi_note));
            attrs->setFloat("velocity", velocity);
        }
        sendMessage(msg);
        msg->release();
    }
}

void MarkIController::select_preset(std::size_t preset_index) {
    const std::size_t idx = std::min(preset_index, kMarkIPresetCount - 1);
    remembered_effect_mix_.fill(0.0);
    remembered_mix_preset_ = idx;
    const double norm_preset = static_cast<double>(idx) / static_cast<double>(kMarkIPresetCount - 1);
    beginEdit(kParamPreset);
    setParamNormalized(kParamPreset, norm_preset);
    performEdit(kParamPreset, norm_preset);
    endEdit(kParamPreset);

    const auto& preset_params = kMarkIPresets[idx].params;
    for (std::size_t i = 0; i < kMarkIParamCount; ++i) {
        const auto pid = static_cast<ParamID>(i);
        const double val = preset_params.get_normalized(static_cast<MarkIParamId>(i));
        beginEdit(pid);
        setParamNormalized(pid, val);
        performEdit(pid, val);
        endEdit(pid);
    }
}

bool MarkIController::recall_user_sound(std::size_t factory_base, const MarkIParams& params) {
    if (factory_base >= kMarkIPresetCount) { return false; }
    const IPtr<MarkIController> keep_alive{this};
    struct Edit { ParamID id; double previous; double target; };
    std::array<Edit, kMarkIParamCount + 1> edits{};
    edits[0] = {kParamPreset, getParamNormalized(kParamPreset),
                static_cast<double>(factory_base) / static_cast<double>(kMarkIPresetCount - 1)};
    for (std::size_t i = 0; i < kMarkIParamCount; ++i) {
        const auto id = static_cast<ParamID>(i);
        edits[i + 1] = {id, getParamNormalized(id), params.get_normalized(static_cast<MarkIParamId>(i))};
    }

    const bool grouped = startGroupEdit() == kResultOk;
    std::size_t opened = 0;
    while (opened < edits.size() && beginEdit(edits[opened].id) == kResultOk) { ++opened; }
    std::size_t accepted = 0;
    if (opened == edits.size()) {
        for (const auto& edit : edits) {
            if (setParamNormalized(edit.id, edit.target) != kResultOk ||
                performEdit(edit.id, edit.target) != kResultOk) { break; }
            ++accepted;
        }
        if (accepted != edits.size()) {
            for (const auto& edit : edits) { (void)setParamNormalized(edit.id, edit.previous); }
            if (accepted > 0) {
                // Loading a factory base can reset every control. Restore all
                // previous values if the host accepts compensation.
                for (const auto& edit : edits) { (void)performEdit(edit.id, edit.previous); }
            }
        }
    }
    for (std::size_t i = 0; i < opened; ++i) { (void)endEdit(edits[i].id); }
    if (grouped) { (void)finishGroupEdit(); }
    if (accepted != edits.size()) { return false; }

    remembered_effect_mix_.fill(0.0);
    remembered_mix_preset_ = factory_base;
    return true;
}

void MarkIController::toggle_effect_mix(MarkIParamId id) {
    const auto control = std::find(effect_mix_controls.begin(), effect_mix_controls.end(), id);
    if (control == effect_mix_controls.end()) { return; }
    const auto index = static_cast<std::size_t>(control - effect_mix_controls.begin());
    const auto preset = static_cast<std::size_t>(std::lround(
        MarkIParams::clamp01(getParamNormalized(kParamPreset)) * static_cast<double>(kMarkIPresetCount - 1)));
    if (preset != remembered_mix_preset_) {
        remembered_effect_mix_.fill(0.0);
        remembered_mix_preset_ = preset;
    }

    const auto parameter = static_cast<ParamID>(id);
    const double current = getParamNormalized(parameter);
    const bool active = mark_i_effect_active(current);
    const auto preset_mix = kMarkIPresets[preset].params.get_normalized(id);
    const double proposed = mark_i_toggle_effect_mix(index, current, remembered_effect_mix_[index], preset_mix);

    const IPtr<MarkIController> keep_alive{this};
    if (beginEdit(parameter) != kResultOk) { return; }
    if (setParamNormalized(parameter, proposed) == kResultOk) {
        if (performEdit(parameter, proposed) == kResultOk) {
            if (active && remembered_mix_preset_ == preset) { remembered_effect_mix_[index] = current; }
        } else if (getParamNormalized(parameter) == proposed) {
            (void)setParamNormalized(parameter, current);
        }
    }
    (void)endEdit(parameter);
}

} // namespace rhodes::mark_i_vst3
