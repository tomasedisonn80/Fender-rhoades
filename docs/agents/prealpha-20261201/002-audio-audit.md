# Agent 002 — audio and host pre-alpha audit

Date: 2026-12-01. Role: bounded review assigned by the campaign integrator.
Inspected checkout: the initially cloned `fe5d935` source; no implementation,
canonical state, Git staging, commit or push was performed by this worker.

## Result

The audio adapter already contains substantial defensive behavior: staged
parameter/event validation, fixed storage, ownership tracking, sample-offset
automation, explicit arithmetic-fault handling, model-specific state, mono/stereo
negotiation and host-lifecycle resets. This review did not reproduce a crash or
establish a failure of those existing contracts.

The strongest practical pre-alpha improvements are an accessible full panic,
safe starting gain/presets with a clear headroom explanation, and narrower
handling of valid unsupported VST3 input metadata. These are engineering scope
extensions; the existing research contract deliberately rejects unsupported
events and preserves unbounded diagnostic audio.

## Findings

### 1. There is no mapped emergency full-silence command

Evidence:

- `plugins/vst3/controller.cpp::getMidiControllerAssignment` maps only global
  Expression CC11, global Sustain CC64 and channel-specific All Notes Off CC123.
- `include/rhodes/note_tracker.hpp::release_channel` releases ownership without
  resetting the pedal or resonator state.
- `plugins/vst3/processor.cpp::translate_notes` converts CC123 to normal key
  release; `render` correctly retains a key held by independent editor audition.
- `setProcessing`, `setActive`, state recall and termination provide full reset,
  but these are host lifecycle operations rather than an ordinary musician
  control.

Consequence: CC123 is correctly implemented as release, but is not a panic when
the shared sustain pedal remains down. A musician recovering from a lost note-off
must release the pedal or depend on the host's suspend/reset behavior. Host
behavior was not observed in a named DAW during this review.

Recommended bounded change: add an explicit full-instrument panic command with
declared semantics and a discoverable UI action. If CC120 is also mapped, define
the global scope clearly because the current mechanical/pedal model is shared
across channels. Do not silently change CC123 to reset sustain or tails.
The panic should clear host ownership, editor-held state, queued stale audition,
mechanics, filter/effect tails and fault state while preserving saved controls;
test subsequent fresh note-on and same-block ordering. A release-only UI command
must not be advertised as full silence.

### 2. Ordinary dense voicings can exceed full scale at the default monitoring gain

This was reproduced with the actual direct `ResearchEngine` and
`FrontPanelEffects` at 48 kHz, velocity 1, gain 16 (the plug-in default
`32 * 0.5`), expression 1 and one second of held audio. No host, audio device or
limiter was involved. Finite floating-point output above 1 is allowed by the
existing diagnostic contract; it can clip farther down a playback chain.

| Held keys | Tone shelves | Peak absolute sample | RMS | Samples above absolute 1 / 48,000 |
| --- | --- | ---: | ---: | ---: |
| 1 | Neutral | 0.149427 | 0.0643903 | 0 |
| 1 | Both +12 dB | 0.543622 | 0.207566 | 0 |
| 6 | Neutral | 0.885724 | 0.157180 | 0 |
| 6 | Both +12 dB | 3.26173 | 0.420686 | 888 |
| 10 | Neutral | 1.47095 | 0.202777 | 9 |
| 10 | Both +12 dB | 5.43622 | 0.506903 | 2,296 |
| 73 | Neutral | 10.5908 | 0.551228 | 3,017 |
| 73 | Both +12 dB | 39.1408 | 1.62517 | 24,370 |

For fewer than 73 notes, physical key indices are `24 + 4*k` for
`k = 0 .. count-1` (MIDI 52 upward in major thirds). The 73-note case uses every
physical index. The processor's native direct path applies the same gain and
panel effect ordering. The numbers above do **not** claim filtered/Q6 output
peaks or a loaded-module reproduction.

Recommended bounded change: provide conservative initial audition/preset gain
and explain the existing Monitoring Gain range in musician-facing units. A new
optional output meter would reveal headroom directly. Preserve frozen legacy
default/state behavior unless the integrator explicitly scopes a compatibility
change. Do not inject an undocumented limiter into the physical core.

### 3. Unsupported valid VST3 event kinds reject accompanying releases

Evidence:

- `plugins/vst3/processor.cpp::collect_notes` accepts note-on, note-off and
  validated polyphonic pressure. Other types return false.
- `process` runs complete input preflight before copying ownership and changes
  nothing on that failure, clearing the current output block instead.

Therefore a host block containing a valid note-expression or other unsupported
input event plus a necessary note-off is rejected as a whole. The prior holder
remains active. A following empty block resumes its prior mechanics. This is
source-derived behavior, not a named-DAW failure reproduced here. Malformed
events should remain rejected; output-only Legacy MIDI CC events should not be
interpreted as input controllers.

Recommended bounded change: define a small allow-list of valid input metadata
types that can be validated and ignored, preserving co-batched supported notes.
Avoid blindly accepting every event discriminator or dereferencing arbitrary
host string/data pointers. Test one unsupported-but-valid metadata event together
with the final note-off and compare the audible release against an independent
reference. Add a corresponding malformed-metadata rejection test.

Existing regression anchors to retain or deliberately extend:
`tests/cpp/vst3_host_test.cpp::invalid_atomicity` injects
`kLegacyMIDICCOutEvent`; its direct selector is `vst3.invalid_atomicity`, with
`vst3.filtered_regression_invalid_atomicity` and
`vst3.quadrature_regression_invalid_atomicity` variants.
`tests/cpp/vst3_expression_transaction_test.cpp` injects `kDataEvent` into a
combined transaction; selectors are `vst3.expression_transaction_late_co_batches`,
`vst3.filtered_expression_transaction_late_co_batches`, and
`vst3.quadrature_expression_transaction_late_co_batches`.
These are actual source assertions, not newly executed
test results. A note-expression no-op acceptance fixture must be separate from
the output-only event rejection fixture.

### 4. Hard event/holder limits need a musician-facing recovery path

The adapter intentionally bounds an input event list to 256 and note ownership
to 256. A rejected over-capacity batch leaves previous ownership intact. The
limits are coherent with the current deterministic transaction contract and are
covered by extensive source tests. A musical session may nonetheless continue
after a rejected batch without resending its note-offs. The accessible panic in
finding 1 is the bounded first remedy; do not silently raise all arrays or discard
release events without a separately defined admission policy.

## Reviewed strengths and remaining qualification

- Rate support is explicitly 32,000 through 192,000 Hz; both sample formats and
  mono/stereo layouts have bounded checks.
- Rejected `setupProcessing` is staged before installation, preserving prior
  live configuration.
- Expression zero retains mechanics while output is muted; unity preserves the
  compatibility path.
- Pedal state is shared and CC123 channel ownership is separate, as documented.
- Arithmetic faults latch until explicit reset instead of continuing through
  NaN/Inf. Normal floating output is not peak-limited.
- Front-panel shelves and amplitude modulation are synthetic effects with
  smoothing; they are not established measurements of a historical circuit.
- No conclusion about subjective sound quality, device deadlines, Windows,
  macOS, named DAWs, or measured Rhodes fidelity follows from this review.

## Commands and reproduction

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`,
`project/state.json`, the relevant processor/controller/core headers and sources,
`docs/VST3.md`, and selected existing host ownership/layout test code. Used `rg`
and `sed` for bounded searches and reads. No full CTest suite was run by this
worker; the integrator owns the configured builds.

For the peak probe, compiled a temporary C++20 program from stdin using:

```sh
c++ -std=c++20 -O2 -Iinclude -x c++ - src/research_engine.cpp -o /workspace/scratch/65a43d553c6e/audit002/headroom
/workspace/scratch/65a43d553c6e/audit002/headroom
```

Probe algorithm: for key counts `{1,6,10,73}` and neutral/boosted shelves,
construct `ResearchEngine` and `FrontPanelEffects`, prepare at 48000, reset
effects to the selected shelf settings, strike the listed indices at intensity
1, then run 48,000 one-sample `engine.process` calls and
`fx.process(16 * volts, controls)`. Accumulate absolute peak, squared samples and
the number of `abs(sample) > 1`. Compilation succeeded; it emitted two
`nodiscard` warnings for setup/strike return values in this throwaway probe.
The fixed input values are within the inspected supported domains. All process
calls succeeded. The temporary executable is analysis scratch, not a product
deliverable or part of the repository.

## Handoff

Integrate a clearly scoped panic and playback-oriented preset/headroom workflow
first. Define unsupported-event handling before assigning implementation; retain
the original physical-model and historical-compatibility claims and their limits.
