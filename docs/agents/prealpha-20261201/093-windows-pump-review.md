# Agent 093 — Independent Windows pump repair review

## Disposition and binding

**Pass for source integration; native Windows execution remains pending.**
Reviewed agent 092's working-tree repair against
`3c7613540a67f7b569b5331179dd533a8e332d9d`, under HOST-005. The reviewed
`tests/cpp/vst3_windows_photo_window_test.cpp` SHA-256 is
`8208c1ae95314a5c24e46cea7611c4e5b0a64ae6d6246be3f91291a23ef9da9d`;
its baseline SHA-256 is
`3bcbcc8e0c9a29e558a64a7f4f02d57cdf70b26cd8bfff2b1f4ce2d3c1ac0ca1`.

The [retained failure](091-windows-native-delivery.md) remains a failure:
312/313 CTests passed, with only `vst3.windows_photo_window` failing at
`direct: pump native resize`. Its generic Boolean diagnostic cannot establish
whether a deadline, quit message or wait failure caused that observation.
This source correction addresses an identified ambiguity; it does not prove
the historical failure's cause or supply a new runtime result.

## Independent review

`DrainResult` distinguishes an empty queue, a reached deadline with pending
messages, and an observed `WM_QUIT`. Ordinary observation pumps may now finish
at their existing time budget with work queued. They record that condition and
continue into the unchanged explicit native size, focus and lifecycle checks.
The final output records the observation-deadline count. No photograph-paint
completion guarantee is inferred from an observation interval.

All **five** 50 ms retirement/cleanup sites explicitly require quiescence. Their
deadline-with-pending behavior remains failure, including the two destructor
barriers and the final barrier before `module_.reset()`. Normal removal still
immediately asserts destruction of the child HWND. The ordinary completion path
releases the view, controller and factory context, closes the parent, and drains
while the DLL remains resident. Assertion-failure cleanup preserves that ordering
and its fatal exit when cleanup cannot safely precede unload. Pending callbacks
are not silently discarded or accepted at these boundaries.

This distinction matters because Microsoft's [KillTimer contract](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-killtimer)
does not purge already-posted timer messages. The retained null-HWND filter covers
thread messages as documented by [PeekMessage](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-peekmessagea).
The deadline remains checked during draining and between waits; the 60-second
CTest timeout remains the outer guard. Individual native dispatch calls are not
preempted by this helper, so its budget is not a hard callback-duration bound.

An observed quit message and `WAIT_FAILED` now have distinct diagnostics; the
latter captures `GetLastError()` before logging. A strict teardown timeout names
its duration and pending-message condition. No blocking ownership, source-level
API or control-flow issue was found in this bounded change.

## Preservation checks and limits

A read-only Python comparison parsed all **58** `require(` occurrences, including
the helper definition. Every occurrence equals the baseline after normalizing
only the five new strict-pump arguments. Three variants, twelve planned attachment
and removal cycles, exact rectangles, reference ownership and timer assertions
remain unchanged. Root CMake, VST3 integration and the native workflow match the
baseline byte-for-byte; production and SDK-overlay paths have no diff. Existing
`/WX`, serial test registration and the timeout remain intact.

`project.py validate`, `sync --check`, `next --json`, and the scoped
`git diff --check` returned zero. Read operating/acceptance contracts, current task
state, reports 058/084/091, implementation and retained failure metadata. No build,
CTest, native module execution, Git mutation or canonical-state change occurred.
Only this report was written. The next required evidence is a fresh Windows
native run covering the exact repaired bytes, with any new failure retained.
