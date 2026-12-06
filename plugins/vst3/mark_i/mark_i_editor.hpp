#pragma once

namespace Steinberg { class IPlugView; }

namespace rhodes::mark_i_vst3 {

class MarkIController;

[[nodiscard]] Steinberg::IPlugView* create_mark_i_editor(MarkIController* controller);

} // namespace rhodes::mark_i_vst3
