# Agent 006 — First-play and current-host documentation

## Assignment and source

Actual campaign worker `/root/a006_first_play_docs`, assigned by `prealpha-root`
under HOST-005 on 1 December 2026. Starting Git revision:
`fe5d935521368567e3bb26ca786da43c9da12245`. The checkout includes concurrent
campaign work; this report does not claim a clean committed tested snapshot.

Read `AGENTS.md`, `README.md`, the current project state/task graph and roadmap.
Inspected the current VST3 guide, manual DAW protocol, `plugin_ids.hpp`,
`factory.cpp`, `photo_editor.cpp`, `photo_geometry.hpp`,
`front_panel_state.hpp` and the versioned state descriptions. Installation paths
were checked against the pinned official SDK's `module_win32.cpp`,
`module_mac.mm` and `module_linux.cpp` host-discovery implementations under
`public.sdk/source/vst/hosting/`. No external code or dependency was added.

## Changes

- Added `docs/PREALPHA.md`: complete-bundle acquisition, native installation
  locations, VST3 host scanning, first MIDI note and routing, conservative level
  setup, MIDI range/controllers, editor interaction, variant-specific external
  preset import, saved-project check, troubleshooting and exact evidence limits.
  Advanced references use repository web URLs so the packaging worker can copy
  this document to archive-root `QUICKSTART.md` without breaking local doc links.
- Added prominent quickstart and starter-preset links in `README.md` and
  `docs/VST3.md`.
- Corrected current CI/badge discovery links and the factory website to
  `tomasedisonn80/Fender-rhoades`. Historical evidence/run links remain unchanged.
- Corrected README's host status summary to distinguish the completed historical
  Linux HOST-004 scope from current native-platform/DAW qualification work.
- Updated `docs/DAW_VALIDATION.md` to the actual 24-parameter inventory, preserved
  first-19 ordering, explicit neutral-panel scalar/legacy conditions and active
  stereo-modulation mono fold-down. Added a proposed panel-modulation case.
- Corrected that guide's stale v1/v2-only state discussion: exact panel defaults
  are necessary for v1/v2 export, nondefault inactive panel settings need v3,
  all eight persistent controls are recalled, and rollback has both v1-only and
  v2-only limits. Added a proposed panel-state recall case. All manual case
  results remain **Not run**.
- Documented 90-day complete-bundle retention, coordinated with the integrator's
  planned workflow update. This report does not assert that an artifact already
  exists or that a native CI job has executed.

The only C++ edit is the factory website string. Plug-in identities, versions,
parameters, audio behavior and state encoding are unchanged by this worker.

## Executed checks

| Command/check | Actual result |
| --- | --- |
| `python3 tools/project.py validate` | Passed: 18 tasks, 35 evidence records; fidelity remains `unvalidated`. |
| `python3 tools/project.py sync --check` | Passed: generated state current. |
| `python3 tools/project.py next --json` | Succeeded; output inspected for the assigned work context. No claim/state mutation by this worker. |
| `python3 tools/check_docs.py` | Passed after document edits. Checks local Markdown targets/structure; does not check web availability or run recipes. |
| `git diff --check -- README.md docs/DAW_VALIDATION.md docs/VST3.md plugins/vst3/factory.cpp` | Passed. |
| Source/diff review | Current parameter inventory, gain range, keyboard range, editor gestures, Escape scope, modulation/fold-down and state descriptions checked against implementation. |

No new C++ build, native window execution, audio-device run, listening evaluation
or named-DAW session was performed by this worker. Installation locations describe
SDK conventions, not executed installation tests on Windows/macOS/Linux.

## Authored-file snapshot

Hashes were captured after the checks above and before this report was written.
They identify this worker's delivered bytes, not later integrated revisions.

| Path | SHA-256 |
| --- | --- |
| `README.md` | `c2155aaad264e03be145544bb31fb9a9fd4b24a75a525512a5bbeca30428f4a8` |
| `docs/PREALPHA.md` | `ef9ef09e5420ae60eb68444f02a5d95894555ed8bff2ae497746dfd82416af2c` |
| `docs/DAW_VALIDATION.md` | `5aa7e45c8a43f01566cf543bcee8f6997f3b3387e56918eec79d055410c95061` |
| `docs/VST3.md` | `e0929b1a57f9a6c44e3d919e15e2aebbf1c17baeeaf1792ba3f26abac3d21133` |
| `plugins/vst3/factory.cpp` | `88ae5d4868c6b543369feb3c909d86280c4324f251b7ecccad6aa7a4bc5b0356` |

## Integration handoff

Keep the preset generator's `Direct`, `Filtered`, `Quadrature` folder names and
`02-Warm-Comp.vstpreset` example synchronized with the quickstart. The starter
worker specified its 10x gain and modest EQ; this document makes no universal
clipping guarantee. The integrator should confirm 90-day bundle retention in the
final workflow and include this factory URL edit in the normal native build.
Any later native CI results should be recorded as new evidence, without replacing
the manual protocol's unexecuted observations or this immutable report.
