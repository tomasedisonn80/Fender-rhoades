# Agent 020 — MIDI boundary readiness review

Date: 2026-12-01. Actual scoped review worker 020/100, assigned by the
pre-alpha integrator. Scope: inherited MIDI ownership, event admission, CC64,
CC11, CC123 and the playable note range, compared with the current first-play
guide and existing test sources. This is a source/document review, with no
binary execution, listening session or named-DAW observation.

## Result

**No additional user-facing blocker was identified beyond reports
[001](001-product-audit.md) and [002](002-audio-audit.md).** The first-play
instructions describe the reviewed MIDI behavior accurately. The known absence
of a full panic, whole-block rejection of unsupported event kinds, and bounded
event/holder capacity remain inherited limitations already recorded by those
audits. This review neither reproduces a DAW fault nor qualifies a package.

The current [project state](../../PROJECT_STATE.md) and canonical
`project/state.json` keep HOST-005 in progress and fidelity unvalidated. No task
claim, status or acceptance gate was changed.

## Supported, ignored and rejected input

| Input | Current behavior | Source |
| --- | --- | --- |
| Note-on/note-off, input bus 0, SDK channels 0–15 | Accepted with ordered in-block offsets, finite PPQ/tuning, MIDI pitch 0–127 and normalized finite velocity. A zero-velocity note-on follows release semantics. | `RhodesProcessor::collect_notes` in [processor.cpp](../../../plugins/vst3/processor.cpp); `NoteTracker::apply` in [note_tracker.hpp](../../../include/rhodes/note_tracker.hpp) |
| MIDI pitches 28–100 inclusive | Map to the 73 physical keys, indices 0–72. | `NoteTracker::lowest_pitch`, `highest_pitch`, `apply` |
| Otherwise valid pitches 0–27 and 101–127 | Accepted and ignored before ownership lookup. They acquire no holder and do not retarget or release an existing in-range identity. Invalid channel/velocity/pitch metadata is still rejected. | `NoteTracker::apply`; `range_and_validation` in [note_tracker_test.cpp](../../../tests/cpp/note_tracker_test.cpp) |
| Valid `kPolyPressureEvent` | Validated no-op: no sound response or ownership lookup. Channel 0–15, pitch 0–127, normalized finite pressure, bus/offset/order/PPQ requirements still apply. Every signed note ID is allowed. Pressure counts toward the input-event budget and advances the ordering cursor. | `RhodesProcessor::collect_notes`; [vst3_pressure_test.cpp](../../../tests/cpp/vst3_pressure_test.cpp) |
| Finite note tuning/PPQ and note length metadata | Do not alter the fixed synthetic temperament or determine automatic release. An ordinary note-off is still needed. | `RhodesProcessor::collect_notes` |
| Other event discriminators | Reject the complete transaction. This includes data/note-expression events and the explicitly excluded output-only `kLegacyMIDICCOutEvent`. They are not silently treated as pressure or MIDI CC input. | `RhodesProcessor::collect_notes`, `process` |
| Other MIDI controller mapping requests | Return no mapping, preserving the caller's output tag. Only CC11, CC64 and CC123 are mapped. The host must deliver their mapped parameter changes; the processor does not decode an input `LegacyMIDICCOutEvent` as CC traffic. | `RhodesController::getMidiControllerAssignment` in [controller.cpp](../../../plugins/vst3/controller.cpp) |

For an ordinary valid output-buffer declaration, rejected input produces a
cleared output block while preserving prior ownership, mechanics and settings.
Consequently, a rejected block containing a needed note-off can leave its prior
holder active for later processing. This is the same source-derived limitation
as report 002 finding 3, not a newly observed host failure. The detailed
[VST3 guide](../../VST3.md), under “Automation and bounded input,” already states
the rejection contract.

## Ownership and performance controls

Identified notes use channel plus note ID; every signed ID except `-1` is an
identified value. Retriggering that identity on the same pitch strikes again
without creating another holder. Reusing it on a different in-range pitch while
still held rejects the transaction. Anonymous `-1` notes instead accumulate
channel/pitch holders, and each matching release removes one. Unmatched releases
are harmless. A physical key releases only when its final MIDI holder disappears;
an independently held photo-editor key can defer that physical release further.
These behaviors are explicit in `NoteTracker::apply`,
`RhodesProcessor::apply_editor_audition` and `render`.

| Control | Reviewed behavior | First-play comparison |
| --- | --- | --- |
| CC64 / Sustain | All sixteen channels map to parameter 1: one shared switched pedal. Normalized values below 0.5 select Off; values at or above 0.5 select On. This is not physical half-pedal modeling. Sustain does not acquire or remove MIDI holders. | [PREALPHA.md](../../PREALPHA.md), “Use the editor and controls,” correctly describes a shared pedal and release damping. |
| CC11 / Expression | All sixteen channels map to parameter 2: a global 0–1 multiplier, independent of Monitoring Gain. Zero mutes output while successful processing continues mechanics and tails. CC43 is unmapped; there is no 14-bit reconstruction. | The quickstart correctly says global, regardless of sending channel, and distinguishes mute from clearing notes. The detailed VST3 guide explains CC43 and host normalization. |
| CC123 / All Notes Off | Maps each channel to its own `0x1000 + channel` command. Every delivered normalized point, including repeated zero, commands release of that channel's holders. Other channels, photo-editor ownership, sustain and decay survive. Commands are excluded from saved configuration. | The quickstart correctly says channel release, not immediate silence. Its stuck-state recovery row does not claim CC120 or Escape is a full panic. |

At equal offsets, sustain is applied first, then channel commands in ascending
channel order, then notes in input-list order. A new strike at the command's
offset therefore survives that release. Parameter-only zero-frame calls can
apply offset-zero CC123 releases without advancing the mechanical cursor; any
nonempty input-event list in such a call is rejected. Sources:
`collect_parameters`, `translate_notes`, `process` and `render` in
[processor.cpp](../../../plugins/vst3/processor.cpp).

The fixed boundaries are 256 raw input events, 256 simultaneous MIDI holders,
256 raw channel-command points per block and 256 physical actions per sample,
including sustain. Ignored pressure/out-of-range notes still consume their raw
event-list slots. These limits are not a 256-key or unrestricted-polyphony
claim. Their rejection/recovery implication is already report 002 finding 4.

## Existing test coverage inspected — not executed here

| Area | Existing source assertions |
| --- | --- |
| Range and holder semantics | All six fixtures in [note_tracker_test.cpp](../../../tests/cpp/note_tracker_test.cpp), registered as `midi.range_and_validation`, `identified_overlap`, `anonymous_and_zero_velocity`, `conflict_atomicity`, `capacity_and_reuse` and `channel_release_and_reset` with the same `midi.` prefix. They include pitches 28/100, valid ignored edge pitches, signed IDs, zero-velocity release and capacity/reuse. |
| Processor overlap and atomic rejection | `overlapping_notes` and `invalid_atomicity` in [vst3_host_test.cpp](../../../tests/cpp/vst3_host_test.cpp) check shared-key audio, anonymous release, ignored outside-range notes, unsupported output-only events, identity conflicts and holder/dispatch overflow. |
| CC123, pressure and loaded boundaries | [vst3_channel_commands_test.cpp](../../../tests/cpp/vst3_channel_commands_test.cpp) compares commands with explicit releases. [vst3_loaded_midi_test.cpp](../../../tests/cpp/vst3_loaded_midi_test.cpp), `command_timeline` and `rejection_cases`, checks repeated commands, same-offset restrikes, shared-channel survival, pressure co-batches, zero-frame releases and malformed-input rejection through loaded interfaces. |
| All-channel mapping | `metadata_cases` in [vst3_expression_control_test.cpp](../../../tests/cpp/vst3_expression_control_test.cpp) checks every CC number 0–127 on every channel, admitting only 11/64/123. `controls` in [vst3_loaded_expression_test.cpp](../../../tests/cpp/vst3_loaded_expression_test.cpp) checks those mappings, actual CC11 parameter delivery, unmapped 43/120 and invalid bus/channel requests. |
| Editor independence | `overlap_and_boundary_order` and `zero_flush_and_emergency_isolation` in [vst3_editor_audition_test.cpp](../../../tests/cpp/vst3_editor_audition_test.cpp) explicitly preserve MIDI holders during UI release and UI ownership during CC123. |

The VST3 fixtures have Direct/Filtered/Quadrature registrations in
[cmake/Vst3.cmake](../../../cmake/Vst3.cmake); loaded tests take the three module
paths. Registration and assertions establish intended coverage, not a new pass.
The integrator owns the current build and execution results.

## Documentation decision and handoff

The quickstart's pitch-64 first-note example lies within the supported range;
its explicit 28–100 limit avoids host octave-label ambiguity. Its CC table and
ringing/stuck-state rows agree with the source. Unsupported pitch bend,
note-expression, half-pedal and CC120 mapping are already named in the detailed
VST3 guide. No MIDI-related quickstart correction is required by this review.

Retain the existing limitations and use the integrator's current source-bound
build/package evidence. A named-DAW session must separately observe MIDI routing,
all-channel CC mapping and delivery of repeated CC123 values; source tests cannot
show whether a host omits those messages. No feature addition or extra test run
is requested by this report.

## Review record

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, the
canonical state, the current quickstart, reports 001/002 and the cited source/test
files. Commands were read-only `rg`/`rg --files`, `cat`, `sed`, `nl`, `wc` and
Python JSON/hash inspection. Filename probes with unmatched names were resolved
using the file inventory. No build, test suite, project-state command, Git
operation or nested agent was invoked. The integrator had already assigned this
bounded work and owned the active full build.

Source binding, SHA-256 at review completion:

| File | SHA-256 |
| --- | --- |
| `plugins/vst3/processor.cpp` | `1ef121c4afb190c45fa1ff41a2127fb7487919dc69d8856c4a05e79844f760a9` |
| `plugins/vst3/controller.cpp` | `2c77542e1aeb58bceaab8e7d6dd59250d17b5e4bc8f7d489b367ea5e805a0e36` |
| `include/rhodes/note_tracker.hpp` | `76931b326daae3a112b56420f9be9ea5b03b1c30307f1dc68b6c13c710cd830f` |
| `plugins/vst3/plugin_ids.hpp` | `558491751250799eadce1eb95ad1cf59cde728c8bf9490a2962aafeaa8ca128d` |
| `docs/PREALPHA.md` | `24c3cbfec22c6f0552d8c04309cae10bdb30ffced74a3ceaf90b45e8bb1c793e` |

Changed path: only `docs/agents/prealpha-20261201/020-midi-boundary-review.md`.
