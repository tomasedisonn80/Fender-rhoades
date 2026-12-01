# Agent 043 — event capacity and recovery review

Date: 2026-12-01. Actual scoped worker 043/100. Read-only implementation
review; this report is the sole written path. Reports
[002](002-audio-audit.md) and [020](020-midi-boundary-review.md) supply the
existing panic, ownership and unsupported-event findings.

## Result

No new implementation defect or documentation contradiction was identified.
The detailed [VST3 guide](../../VST3.md), under “Automation and bounded input”
and “Output layouts and buffer handling,” accurately distinguishes atomic input
rejection from arithmetic failure. The [quickstart](../../PREALPHA.md) correctly
describes released tails, Expression mute, and lifecycle/preset recovery.
One additional actionable troubleshooting clarification would help.

## Source and test evidence

In `plugins/vst3/processor.cpp`, `collect_parameters` bounds raw counts before
reading queue points; `collect_notes` bounds the raw event list, including
ignored pressure. `process` completes syntax and ownership/dispatch preflight
before committing live state or installing a pending recall. A rejected batch
therefore does not partially apply its note-offs, pedal changes or automation.
Previously released mechanics and filter history also remain intact; they resume
on an accepted callback instead of advancing during rejection.

`silence_outputs` clears supplied buffers only inside its supported declaration
envelope. A callback exceeding the configured maximum but within 8192 frames can
be cleared; a callback above the global 8192-frame maximum leaves samples and
silence flags untouched. The guide states this distinction correctly. The core
`BasicEventProcessor` has a separate 4096-frame span contract, so its full-span
clearing behavior must not be substituted for the host adapter's behavior.

Existing assertions in `tests/cpp/vst3_host_test.cpp::dense_automation` cover
accepted 8192-point queues, late getter failure, unchanged state, untouched
8193-frame buffers/flags, and cleared output after an 8193-point queue rejection.
`invalid_atomicity` checks retained note identity and holder/dispatch overflow.
`allocation_guard_commands_at_rate` checks that a zero-frame CC123 flush releases
holders without advancing mechanics and that subsequent audio retains a nonzero
ringing tail. These tests were inspected, not executed.

## Actionable handoff

Add a quickstart row for silence or stuck notes after dense MIDI/automation:
mute the track, stop the offending input, simplify the event/automation stream,
then retry a short supported note and the documented reset operation. A valid
preset recall remains pending until an accepted audio boundary; repeatedly
rejected input can prevent that recovery from taking effect. Explain that a
larger audio buffer addresses a different possible cause and can collect more
events into one callback; it does not raise the event/holder limits. Keep
CC123's pedal/tail preservation explicit.

Read AGENTS, README, project state, roadmap, prior reports and cited source using
`rg`, `cat`, `sed` and Python JSON inspection. No build, tests, Git operations,
state mutations or nested workers were performed. Named-DAW behavior remains
unobserved.
