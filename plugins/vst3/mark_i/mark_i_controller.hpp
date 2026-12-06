#pragma once

#include "mark_i_ids.hpp"
#include "public.sdk/source/vst/vsteditcontroller.h"

namespace rhodes::mark_i_vst3 {

class MarkIController final : public Steinberg::Vst::EditControllerEx1,
                              public Steinberg::Vst::IMidiMapping {
public:
    static Steinberg::FUnknown* createInstance(void* context);

    Steinberg::tresult PLUGIN_API initialize(Steinberg::FUnknown* context) override;
    Steinberg::tresult PLUGIN_API terminate() override;
    Steinberg::tresult PLUGIN_API setComponentState(Steinberg::IBStream* state) override;
    Steinberg::IPlugView* PLUGIN_API createView(Steinberg::FIDString name) override;
    Steinberg::tresult PLUGIN_API getParamStringByValue(
        Steinberg::Vst::ParamID id, Steinberg::Vst::ParamValue valueNormalized,
        Steinberg::Vst::String128 string) override;
    Steinberg::tresult PLUGIN_API getParamValueByString(
        Steinberg::Vst::ParamID id, Steinberg::Vst::TChar* string,
        Steinberg::Vst::ParamValue& valueNormalized) override;
    Steinberg::tresult PLUGIN_API getMidiControllerAssignment(
        Steinberg::int32 busIndex, Steinberg::int16 channel,
        Steinberg::Vst::CtrlNumber midiControllerNumber,
        Steinberg::Vst::ParamID& id) override;

    void send_audition_note(int midi_note, double velocity);
    void select_preset(std::size_t preset_index);

    OBJ_METHODS(MarkIController, EditControllerEx1)
    DEFINE_INTERFACES
        DEF_INTERFACE(Steinberg::Vst::IMidiMapping)
    END_DEFINE_INTERFACES(EditControllerEx1)
    REFCOUNT_METHODS(EditControllerEx1)
};

} // namespace rhodes::mark_i_vst3
