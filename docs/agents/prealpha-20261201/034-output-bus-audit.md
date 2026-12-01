# Agent 034 — output bus, latency and conversion audit

Date: 2026-12-01. Assignment: bounded read-only review of the shared pre-alpha
checkout. This worker changed only this report, made no Git or canonical-state
changes, and launched no nested workers. Source and existing tests were inspected;
no tests, builds, loaded modules, audio devices or DAW sessions were executed.

## Result

No concrete implementation defect was found in the inspected negotiation,
latency, conversion, silence-flag or buffer-bound paths. The current pre-alpha
guide accurately describes opposed stereo modulation folding to attenuation in
mono and reports the three variants' latency as 0/48/48 host frames.

One specific regression-coverage gap remains: the adapter's unequal-channel
mono fold is not exercised by the inspected positive-frame mono audio fixtures.
The underlying effect's channel sum and loaded stereo modulation are tested,
but those checks do not verify that a negotiated mono processor uses that sum.
This is a test gap, not a reproduced wrong-output result or a new DAW limitation.

## Newly identified limitation — active-panel mono integration coverage

Classification: targeted regression-coverage limitation; no demonstrated defect
or new pre-alpha blocker. No new tests are needed for this read-only assignment.

In [processor.cpp](../../../plugins/vst3/processor.cpp), `mono_sample` preserves
the left sample when both binary64 encodings match and otherwise computes
`0.5 * left + 0.5 * right`. `RhodesProcessor::render` calls it after panel DSP
and before Expression and final host-format conversion. Active opposed
modulation is the ordinary supported route that makes these channels differ.

The current tests cover adjacent pieces but leave this integration branch open:

- [vst3_mono_contract_test.cpp](../../../tests/cpp/vst3_mono_contract_test.cpp),
  `ScalarModel::advance` and `scalar_cases`, compare against the original scalar
  engine with Monitoring Gain and Expression. Their panel remains neutral;
  stereo and mono are required to be bit-identical. Its pointer, omission,
  cleanup and lifecycle cases also use that scalar fixture.
- [front_panel_effects_test.cpp](../../../tests/cpp/front_panel_effects_test.cpp)
  independently checks the effect's constant mono sum and depth ramps, but does
  not call the VST3 processor or negotiate its output bus.
- [vst3_loaded_panel_audio_test.cpp](../../../tests/cpp/vst3_loaded_panel_audio_test.cpp)
  renders two-channel outputs and checks `(L + R) = (2 - depth) * neutral`,
  substantial stereo separation and the switch-off envelope. It does not call
  `setBusArrangements` for mono.
- [vst3_loaded_expression_test.cpp](../../../tests/cpp/vst3_loaded_expression_test.cpp)
  has mono audio/layout coverage and newer v3 panel persistence coverage, but
  `panel_persistence_case` changes panel state through zero-frame flushes; its
  positive-frame callback before those changes uses neutral stereo state.
- [vst3_starter_presets_test.cpp](../../../tests/cpp/vst3_starter_presets_test.cpp)
  renders presets with `output.numChannels = 2`.

A regression replacing the unequal-channel fold with the left channel could
therefore evade these inspected assertions while contradicting the quickstart.
The next bounded test should instantiate the actual processor or loaded module
with standard mono, nonzero Intensity and Vibrato On, and compare its samples
with an independent `neutral * (1 - depth / 2)` expectation. Include a depth
transition, Expression zero/nonzero, and a neutral state to preserve the exact
legacy branch. Exercise float32/float64 and the three variants. Float32 mono
folds in binary64 before its one final cast, so averaging already-rounded
float32 stereo samples is not an exact byte oracle. Existing source assertions
are reported here as inspected coverage only; none was rerun by this worker.

## Contract checks

| Area | Source-derived observation | Assessment against current documentation |
| --- | --- | --- |
| Negotiation | `initialize` creates one stereo output and no audio input. `setBusArrangements` accepts exactly one standard mono/stereo output only after initialization. Rejections precede bus mutation; accepted requests update name and arrangement and preserve activation. | Matches `docs/VST3.md`, “Output layouts and buffer handling.” Negotiation while suspended remains the host contract; it is not a new live-switch feature. |
| Mono fold | Equal encodings return the left value directly, retaining neutral signed-zero/subnormal encodings. Unequal channels are halved before addition, avoiding an overflowing intermediate sum of finite channels. | Matches `docs/PREALPHA.md` and current `docs/VST3.md`. The older HOST-003 scalar-only wording predates the panel extension and should not be applied unconditionally to active modulation. |
| Opposed modulation | The effect defines gains `1 - d*(1+s)/2` and `1 - d*(1-s)/2`; their average is `1 - d/2`. At settled depth 1, mono is half the neutral tone amplitude, apart from ordinary arithmetic rounding. Changing depth follows the effect's ramp; “steady” describes fixed depth. | The quickstart correctly promises attenuation, not a cyclic mono tremolo. Stereo widening does not survive this fold as a cyclic gain change. |
| Latency | `plugin_ids.hpp` fixes Direct/Filtered/Quadrature at 0/48/48. `getLatencySamples` returns the constant without requiring setup. `processor.hpp` statically matches the two delayed engine declarations; panel effects declare zero added frames. | Both delayed paths are 48 **host frames**, not 48 internal oversampled frames or a constant millisecond value. The documented 1 ms at 48 kHz is correct. Device latency and host compensation are separate. |
| Float32/float64 | Both formats are advertised. Positive-frame calls must match the configured format. The processor computes/checks monitored binary64 audio, then panel DSP, mono fold and Expression; float32 output is cast and checked last. Finite values above full scale remain permitted. | Matches the guide's floating-point, no-limiter and Expression descriptions. Zero Expression does not conceal earlier engine/monitor/effect faults. Conversion also runs for an omitted inactive output. |
| Silence flags | Rendering starts with cleared supported buffers. A fully zero rendered block uses mask 1 for mono or 3 for stereo; any generated nonzero sample makes the bus mask 0. Failure after an audible prefix keeps that prefix and its nonsilent flag while the remaining precleared samples stay zero. | No erroneous assertion of whole-bus silence was found. The stereo mask is conservative across channels; it need not identify an individually silent channel. Inactive omitted output touches no flags. |
| Buffer bounds | Callback frame counts are bounded to 0–8192; positive-frame calls also respect the configured block maximum and supplied width must match the negotiated bus. Active supplied channels require every pointer. Inactive supplied channels still require the pointer array but individual buffers may be null. Active omission rejects; inactive omission advances DSP without output access. | Matches current VST3 buffer tables. The global bound is not permission to process above a smaller configured maximum. |
| Rejection cleanup and flush | Cleanup is bounded independently to one declared mono/stereo bus and up to 8192 frames. It clears only supplied non-null buffers, including supported declared-width mismatches, and does not traverse unsupported dimensions. Zero-frame cleanup never examines sample pointers; masks are 0/1/3 for empty/mono/stereo. | Matches current documented cleanup and flush semantics. Unsupported counts/formats remain untouched rather than implying that buffers were cleared. |

Sources for the implementation checks are
[processor.cpp](../../../plugins/vst3/processor.cpp),
[processor.hpp](../../../plugins/vst3/processor.hpp),
[plugin_ids.hpp](../../../plugins/vst3/plugin_ids.hpp), and
[front_panel_effects.hpp](../../../include/rhodes/front_panel_effects.hpp).

## Existing validation anchors inspected

The mono fixture has genuine guarded one-entry pointer arrays and verifies
metadata, rejection atomicity, exact neutral output at 32/48/96/192 kHz, null
buffer combinations, omission, zero-frame flushes, cleanup and lifecycle. Its
seven selectors are registered for all three variants in
[cmake/Vst3.cmake](../../../cmake/Vst3.cmake). The separate
[buffer contract fixture](../../../tests/cpp/vst3_buffer_contract_test.cpp)
and [expression fault fixture](../../../tests/cpp/vst3_expression_fault_test.cpp)
cover configuration rejection and fault/conversion behavior, including mono,
stereo and omitted output forms.

The 48-frame claim also has numerical assertions beyond metadata:
[audio_fir_test.cpp](../../../tests/cpp/audio_fir_test.cpp), `fir_group_delay`,
checks coefficient first moment, host-frame impulse peak and symmetry for the
internal-rate factors;
[quadrature_fir_test.cpp](../../../tests/cpp/quadrature_fir_test.cpp),
`qfir_delay`, checks fractional-node phase about frame 48 and proves that its
sinusoid fixture distinguishes an extra frame. These are source-inspected
assertions, not fresh execution evidence.

## Inherited and unrun limits

Named-DAW negotiation, actual delay compensation, routing/pan law, audio-device
deadlines, listening and current native Windows/macOS behavior were not observed
here. The quickstart and current VST3 guide already distinguish these limits
from synthetic/module verification. No new failure in those environments is
inferred. This report does not promote HOST-003 acceptance or establish measured
instrument fidelity.

## Work record and handoff

Read `AGENTS.md`, the repository overview, `docs/PROJECT_STATE.md`,
`docs/ROADMAP.md`, current pre-alpha/VST3/manual-DAW guidance, the relevant frozen
contracts, prior pre-alpha audit reports, implementation and test sources.
Used `rg`, `cat` and bounded `sed`/`head`/`tail` reads. Two exploratory search
paths (`include/rhodes/audio_fir.hpp` and `plugins/vst3/CMakeLists.txt`) did not
exist; the actual FIR tests and `cmake/Vst3.cmake` were then inspected. No
test-pass claim is made. Only this report was written.

Next action: retain the current documented output contract and record the narrow
active-panel negotiated-mono coverage limitation for a future scoped regression
task. No production source fix or additional test execution is required by this
audit.
