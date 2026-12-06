#include "mark_i_controller.hpp"
#include "mark_i_processor.hpp"
#include "public.sdk/source/main/pluginfactory.h"

BEGIN_FACTORY("Rhodes Research", "https://github.com/tomasedisonn80/Fender-rhoades", "",
              Steinberg::PFactoryInfo::kNoFlags)

DEF_CLASS2(INLINE_UID_FROM_FUID(rhodes::mark_i_vst3::kMarkIProcessorUID),
           Steinberg::PClassInfo::kManyInstances, kVstAudioEffectClass,
           rhodes::mark_i_vst3::kMarkIPluginName, Steinberg::Vst::kDistributable,
           "Instrument|Piano", rhodes::mark_i_vst3::kMarkIPluginVersion,
           kVstVersionString, rhodes::mark_i_vst3::MarkIProcessor::createInstance)

DEF_CLASS2(INLINE_UID_FROM_FUID(rhodes::mark_i_vst3::kMarkIControllerUID),
           Steinberg::PClassInfo::kManyInstances, kVstComponentControllerClass,
           rhodes::mark_i_vst3::kMarkIControllerName, 0, "",
           rhodes::mark_i_vst3::kMarkIPluginVersion,
           kVstVersionString, rhodes::mark_i_vst3::MarkIController::createInstance)

END_FACTORY
