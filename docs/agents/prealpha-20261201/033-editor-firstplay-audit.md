# Agent 033 — First-play photo editor audit

## Scope and result

Read-only review of the current editor, first-play guidance, targeted test source,
and retained Linux results. Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`,
`docs/ROADMAP.md`, and the relevant `project/state.json` entries. No build, test,
GUI interaction, audio audition, Git operation, or canonical-state change was
performed. Only this report was written.

**No concrete first-play interaction defect was established. One minor README
claim should be corrected:** its description of the retained 136-check replay
says resizing through “all three supported sizes.” The implementation supports a
range, not three exclusive choices. At unit scale, `constrain_size()` in
`plugins/vst3/photo_editor.cpp` accepts widths from 768 through 1536 in four-pixel
increments, deriving an exact 4:3 height. `tests/cpp/vst3_photo_editor_test.cpp`
also checks intermediate requests (769, 803, 1001, 1217, 1535), and its DPI tests
use 1280 × 960. The retained native replay exercised minimum/default/maximum
sizes. Suggested README replacement: **“resizing through the minimum, default
and maximum supported sizes.”** `docs/VST3.md` already describes size limits
correctly. This is a documentation correction, not an editor restriction.

## Source findings

| Area | Observation and first-play implication |
| --- | --- |
| Mouse hits and range | `photo_geometry.hpp` defines 73 keys, MIDI 28–100, with black surfaces taking precedence and deterministic shared-edge handling. Drawing and input use the same `AspectFit` transform; out-of-image and nonfinite points are rejected. Geometry tests cover all 73 centers, photographed front anchors, black precedence, outer corners and transformed coordinates. The quickstart's pitch range agrees. |
| Drag and release | `PhotoView` releases the previous key before moving to another; leaving the keyboard clears the held key. Mouse-up, cancellation, focus loss, window deactivation and view removal cancel interaction. `move_audition()` handles cancellation during host callbacks and reports rejected delivery. Quickstart wording correctly preserves sustain and remaining decay after release. |
| Ownership | `RhodesController` registers each view separately, retains a sibling's holder of the same key, and retries failed emergency release. The processor tests exercise separate MIDI/UI ownership and preserve MIDI holders during UI emergency release. Escape is correctly described as editor cancellation, not global panic. These are source/test assertions, not a fresh host observation. |
| Keyboard controls | Tab/Shift-Tab cycle pictured parameters; arrows edit, Shift reduces the step, Home/End select limits, and Space/Enter toggle switches. Modified Ctrl/Alt/Super input is left unhandled. No letter-key piano mapping exists. The quickstart accurately distinguishes control editing from note audition and exposes Expression through host controls. |
| Generic controls | `createView()` returns no custom view in a headless build; parameters remain controller-owned. `docs/VST3.md` correctly says hosts **may** offer a generic editor. The quickstart's generic-control instructions depend on that host facility; they do not establish automatic fallback in every host. Its missing-editor troubleshooting correctly calls for complete PNG/UIDesc resources and the custom-view command. |

## Retained execution evidence inspected

Parsed `20261201T181941693945Z-9ff8a852/ctest.xml` directly inside
`docs/validation/prealpha-20261201/linux-prealpha-build-20261201.tar.gz`.
It records **577 tests, zero failures and zero skips**. Filtering testcase names
for `photo` or `editor_audition` finds **62 retained passing entries**, including
geometry, native focus, real view event handlers, three variant audition tests,
editor sizing and lifecycle cases. This inspection did not execute those tests.

Also read `docs/validation/photo-editor-linux-final-20261124.json`: its historical
native replay records **136/136 checks**, unit-scale minimum/default/maximum
viewports, and exact maximum-size idle pixels. It explicitly distinguishes
retained execution from new execution. Neither record establishes current named
DAW behavior, native Windows/macOS editor operation, or native non-unit-scale
interaction. The public guidance preserves those qualifications.

## Handoff

Integrator: make the single README wording correction above. No implementation
change or additional full-suite run is warranted by this bounded review.
