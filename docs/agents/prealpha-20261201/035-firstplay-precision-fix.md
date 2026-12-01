# Agent 035 — First-play control precision correction

**Date:** 2026-12-01. **Assignment:** bounded HOST-005 documentation correction
following the agent 032 source audit. **Result:** both requested instructions
now specify the exact control values needed for the described outcome.

## Changed files

| Path | Change |
| --- | --- |
| [Pre-alpha quickstart](../../PREALPHA.md) | The ringing-note troubleshooting row now says to set Expression to `0x` for immediate audible silence, or mute the track. It retains the explanation that this does not erase held notes. |
| [Starter preset guide](../../../presets/README.md) | Manual entry now explicitly sets Expression to `1x` and Sustain Off for every preset. Every Off modulation row additionally requires Vibrato Off, Intensity `0x` and Speed `6.25 Hz`, including when copying settings from a previously modulated configuration. |
| `docs/agents/prealpha-20261201/035-firstplay-precision-fix.md` | Adds this work record. |

This worker changed only those three documentation files. The root `README.md`,
DSP, generated presets, manifest and data were not edited. No Git operation,
canonical task-state update or nested worker was performed.

## Source and value confirmation

- The [processor output path](../../../plugins/vst3/processor.cpp) runs synthesis
  and panel effects before multiplying the output by Expression. Reducing a
  positive Expression value only attenuates that output; `0x` is the exact mute
  value. The [controller](../../../plugins/vst3/controller.cpp) exposes Expression
  as `0..1x`, with default `1x`.
- The same controller exposes Intensity in `x` with default `0x` and Speed in
  `Hz` with default `6.25 Hz`. The
  [front-panel state](../../../include/rhodes/front_panel_state.hpp) retains
  intensity and speed independently of the Vibrato switch, including inactive
  nondefault values. Turning the switch off alone does not restore them.
- The [generator](../../../tools/generate_starter_presets.py) specifies Intensity
  `0.0`, Speed `6.25 Hz` and Vibrato Off for Init, Warm Comp, Bright Bell and Mellow.
  The [current manifest](../../../presets/starter/manifest.json) agrees for all
  twelve corresponding entries across Direct, Filtered and Quadrature. Its
  normalized Speed `0.5` maps to `0.5 + 11.5 × 0.5 = 6.25 Hz`. All eighteen
  presets specify Expression `1.0` and Sustain `0.0`.

## Verification actually performed

Ran from the repository root:

```sh
python3 tools/generate_starter_presets.py --check
```

Result: exit code **0**, reporting that the bank is current with **18 presets
and its manifest**. This check regenerated expected bytes for comparison; it
did not modify the bank.

Ran a read-only inline Python 3 check importing `tools.check_docs.check_document`
for the two edited guides, loading the manifest with `json.loads`, and asserting
the following values and instructions:

- All eighteen presets have Expression `1.0` and Sustain `0.0`.
- Exactly twelve entries have Vibrato Off; each has Intensity `0.0` and
  normalized Speed `0.5`, which maps to `6.25 Hz`.
- The quickstart contains `set Expression to ` followed by the exact `0x` value
  and the track-mute alternative.
- The manual preset paragraph specifies Intensity `0x` and Speed `6.25 Hz`.

Result: exit code **0**; the two edited guides passed the local Markdown/link
integrity subset and all value/instruction assertions passed. The final report
was also checked with the same Markdown checker after creation.

## Limits and handoff

No build, CTest suite, audio render, module load, editor interaction or named-DAW
session was run for these prose-only corrections. The Markdown checker verifies
local link targets, fences and final newlines within its documented subset; it
does not check web availability or execute examples. Existing external links
were unchanged. These corrections establish no new platform, host, listening,
physical-calibration or release claim.

**Next actionable step:** the integrator can include these corrected guides in
the next verified pre-alpha package. Previously generated archives do not gain
the revised instructions automatically.
