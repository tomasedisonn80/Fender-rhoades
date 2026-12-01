# Agent 041 — Sustain and audition ownership review

Date: 2026-12-01. Actual scoped worker 041/100. Read-only implementation/test
review under the integrator's HOST-005 assignment; no tests or binaries executed.
Read the repository operating contract, README, roadmap, current project state,
PREALPHA guide and report 020. No Git, claim or canonical-state changes.

## Result

**No source-to-quickstart mismatch identified in the reviewed ordinary paths.**
The additional boundary is recovery after the final editor closes during a
transport failure: retained cleanup intent is covered, but autonomous recovery
with no surviving editor is not established by the inspected fixture.

The [quickstart](../../PREALPHA.md#4-use-the-editor-and-controls) correctly
distinguishes shared sustain, channel-specific CC123 and editor cancellation.
`ResearchEngine::note_on` copies the existing key state and adds an impulse;
`note_off` changes its held flag and damping without erasing modal motion.
Pedal-up updates damping using each key's remaining held state. Retrigger and
release therefore preserve the synthetic mechanics.

`RhodesProcessor::apply_editor_audition` consults MIDI ownership at the block
boundary before releasing an editor key; `render` suppresses MIDI physical
release while the editor still holds it. The existing
`overlap_and_boundary_order` fixture checks both release directions and future
MIDI events. `zero_flush_and_emergency_isolation` checks that CC123 preserves
editor ownership and that editor emergency release preserves MIDI holders and
the pedal. This supplements report 020 without reopening its broader MIDI audit.

Focus loss, Escape, removal and close reach `cancel_interaction`, which releases
the view's audition key. Controller owner aggregation preserves a sibling view's
same-key holder; `shared_and_distinct_keys` checks both same-key and different-key
close sequences. Cancellation is therefore not a request to stop sustained tails.

Expression is multiplied after engine and panel processing. `muted_resume_for`
asserts continued mechanical evolution, MIDI releases and pedal-up while muted,
then an audible remaining tail without invented ownership. This supports the
guide's instruction that Expression zero silences without clearing performance
state; it does not establish host track-mute behavior.

## Coverage boundary and handoff

`failed_final_close_retains_emergency` simulates failed ordered release and
emergency delivery, unregisters the last owner, then explicitly invokes
`retryAuditionRelease` to prove the pending cleanup survives. Production retries
come from a live view's idle handler or subsequent controller audition/cleanup
activity. If delivery keeps failing through final teardown, that fixture does
not demonstrate a later retry without another caller. This is a scoped evidence
limit, not a reproduced stuck-note defect. Preserve the documented silence and
deactivate/reload recovery instructions. A named-host observation combining
sustain, overlapping mouse/MIDI holders, focus/close and Expression restoration
remains separate from these source assertions.

## Code anchors inspected

- [Core mechanics](../../../src/research_engine.cpp): `note_on`, `note_off`, `set_sustain`.
- [Processor](../../../plugins/vst3/processor.cpp): `apply_editor_audition`, `translate_notes`, `render`.
- [Editor](../../../plugins/vst3/photo_editor.cpp): `cancel_interaction`, `onIdle`, `onFocus`, `willClose`.
- [Controller](../../../plugins/vst3/controller.cpp): `auditionNote`, `unregisterAuditionOwner`, `retryAuditionRelease`.
- [Processor ownership fixtures](../../../tests/cpp/vst3_editor_audition_test.cpp).
- [Controller ownership fixtures](../../../tests/cpp/vst3_audition_ownership_test.cpp).
- [Expression audio fixtures](../../../tests/cpp/vst3_expression_audio_test.cpp): `muted_resume_for`.

Only this report was written. Inspection used `rg`, `cat`, `sed` and Python JSON
reads; filename probes were resolved through the file inventory. No new pass,
platform qualification or listening result is claimed.
