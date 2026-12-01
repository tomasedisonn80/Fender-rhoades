# Agent 092 — Windows observation and teardown pumps

## Assignment and observed boundary

This bounded HOST-005 repair changes only the SDK-only Windows smoke host and
this report. The baseline is `3c7613540a67f7b569b5331179dd533a8e332d9d`.
Agent [091](091-windows-native-delivery.md) independently retained the actual
Windows native job: **312/313 CTests passed**, with only
`vst3.windows_photo_window` failing after 0.384375 seconds at “pump native resize”.
The repaired identifier compiled, but the full native gate did not pass and no
Windows install package was accepted.

The old Boolean result conflates a received `WM_QUIT`, `WAIT_FAILED`, and a
deadline reached while another message remains queued. Its diagnostic does not
identify which happened. A busy repaint queue is a plausible explanation, not
an established cause. This change corrects that ambiguous test contract and adds
the observations needed to diagnose the next run.

## Implemented distinction

`drain_messages` now returns a typed result: idle, deadline, or quit. It still
uses the whole-thread null-HWND filter, dispatches messages, counts HWND-less
timers, and checks its clock inside the drain. `pump_for` keeps its original
bounded waits and gains an explicit `require_quiescence` argument.

Ordinary 20/100 ms observation calls may finish with queued messages when their
observation interval ends. That event prints the context and budget, increments
a reported counter, and returns to the existing geometry, focus and lifecycle
assertions. An observation interval does not promise that every repaint has
finished within that time.

**All five existing 50 ms retirement/teardown calls explicitly require
quiescence.** Their previous deadline-and-pending rejection remains intact,
including the normal finish path and assertion-failure destructor. The module
stays resident through those drains. An unsafe cleanup still calls `_Exit`
before normal DLL unload. Queue emptiness is an observation at the end of the
drain, not a guarantee that unrelated threads can never post future messages.

`WM_QUIT`, a failed wait with its immediate `GetLastError` value, and a teardown
deadline with pending messages have distinct failure diagnostics. A final
counter identifies observation deadlines reached with queued work. No test is
skipped, no observation/teardown duration is increased, and the existing serial
60-second CTest timeout and warning policy are unchanged. Dispatching an external
window procedure is not preempted by this helper; the test timeout remains the
outer hang bound.

## Actual checks and source binding

Read the operating and acceptance contracts, current task state, roadmap, source,
and reports 058/091. `project.py validate`, `sync --check`, and `next --json`
each returned zero. Scoped `git diff --check` passed.

A read-only Python comparison confirmed all **58 textual `require(` occurrences** remain.
After reversing the five strict-drain selectors and the final diagnostic-counter
text, every byte from `OleApartment` through `main` equals the baseline. All
three identities, twelve cycles, three sizes, timer assertion and cleanup guard
are preserved. Root CMake, VST3 registration and native workflow still match the
baseline exactly.

| Smoke-host source | SHA-256 |
| --- | --- |
| Baseline | `3bcbcc8e0c9a29e558a64a7f4f02d57cdf70b26cd8bfff2b1f4ce2d3c1ac0ca1` |
| Repaired | `8208c1ae95314a5c24e46cea7611c4e5b0a64ae6d6246be3f91291a23ef9da9d` |

No compilation, Windows execution, broad test rerun, production/SDK edit, Git
mutation or canonical-state change occurred. Independent source review and a new
native Windows gate are required before accepting the repair or a package.
Named-DAW behavior, pixels, display scaling, listening and device timing remain
outside this smoke test.
