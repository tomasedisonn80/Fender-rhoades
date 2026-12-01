# Agent 001 — usable pre-alpha product audit

Date: 2026-12-01. Starting source: `fe5d935521368567e3bb26ca786da43c9da12245`.
Scope: source and documentation audit of musician onboarding, installation,
discoverability, presets, MIDI, and the native photo editor. No implementation,
binary execution, listening, or native DAW session was performed by this agent.

## Conclusion

The repository already contains a substantial experimental VST3 instrument:
three distinct audio paths, 73 persistent keys, MIDI ownership, sustain,
expression, panel EQ/modulation, versioned state, and a photographic editor.
The fastest route to a usable pre-alpha is to make a tested current build easy
to obtain, install, and verify, then remove a few practical performance-control
gaps. Completing the calibrated physical-model research is a separate objective
and cannot be claimed from this product work.

## High-priority bounded changes

| Priority | Finding and source | Recommended action | Acceptance evidence |
| --- | --- | --- | --- |
| P0 | README's live CI badge and the current-build workflow link in `docs/VST3.md` point to `baabi-boo/Fender-rhoades`, although this campaign targets `tomasedisonn80/Fender-rhoades`. Historical evidence links also point to the older repository and must retain their historical provenance. | Update only live entry points to this repository; preserve historical run and commit links. | Check exact link destinations and obtain a current target-repository workflow result. |
| P0 | `.github/workflows/vst3.yml` already validates and archives complete bundles, but downloadable bundle artifacts expire after seven days and documentation sends musicians through a long research/build guide. | Provide a short current-build entry point, longer practical artifact retention, an explicit package manifest/checksum, and an installation/first-sound guide. Keep bundle resources intact and mark experimental scope. | Extract the produced archive in a clean location, inspect required resources, load that extracted module, and verify note/audio/state behavior. |
| P0 | `docs/DAW_VALIDATION.md` still expects 19 parameters at lines 67 and 141, and describes scalar-duplicated stereo unconditionally near line 82. Current source has 24 parameters and active opposed stereo modulation. | Update the current manual validation protocol to the eight persistent controls plus sixteen channel commands and distinguish neutral-panel output from active modulation. | Compare the documented inventory with `RhodesController::initialize()` and loaded module metadata/control enumeration. |
| P1 | README's host-product status table still lists HOST-004 source-bound acceptance as remaining, although its current narrative and canonical state mark the recorded Linux scope complete. | Make the summary table agree with the scoped Linux completion while preserving Windows/macOS/DAW limits. | `tools/project.py validate`, `sync --check`, and source/evidence comparison. |
| P1 | There is no short installation procedure with OS-specific bundle locations or a five-minute first sound flow. Default CMake build produces the research CLI, because VST3 is optional. | Add a prominent musician quickstart: obtain the correct platform build, copy the complete bundle, rescan/restart as required, create an instrument track, select a MIDI input, enable monitoring, play MIDI 28–100, verify gain/expression/sustain. Clearly identify the source-build path as optional developer setup. | An independent reader follows the guide using the retained package. Record unavailable host-specific steps honestly. |
| P1 | No factory program list or factory preset files were found in the controller/source inventory; existing state and generic host presets are supported. | Add a small clearly synthetic factory preset collection with default/neutral plus useful EQ/modulation settings, using the existing versioned state rather than changing IDs or physical calibration. Prefer host-loadable presets or a simple preset helper before a large custom browser. | Decode each preset, confirm model identity, recall it in each applicable loaded module, verify finite audible output, then save/reload equivalence. |
| P1 | CC123 is implemented as channel ownership release and deliberately preserves sustain/tails. CC120 remains unmapped; there is no advertised global hard silence command. | Consider a separate bounded panic/All Sound Off operation for stuck-note recovery, with explicitly specified channel/global semantics. Preserve CC123 behavior. This is a feature addition, not proof of a current defect. | Exercise held notes, sustain, UI ownership, queued notes, zero-frame flushes, and subsequent new strikes through the actual loaded module. |
| P2 | The photo view can audition one mouse-held key per view at fixed velocity 0.75. It already supports knob/slider drag, wheel input, focus, keyboard control editing, and error feedback. No source evidence of a computer-keyboard musical mapping or touch-chord input was found. | Document the distinction between mouse audition and MIDI performance. A later keyboard mapping can improve casual trial, but need not delay a MIDI-first pre-alpha. | Explicit key down/up, focus loss, window close, and shared MIDI/UI ownership checks if added. |

## Existing behavior worth preserving

- Controller registration preserves the original parameter positions and appends
  the five panel controls; processor/controller class identities distinguish the
  three variants. A new feature should not silently reorder or rename these
  identities.
- `include/rhodes/instrument_state.hpp` defaults Monitoring Gain to 16x,
  Expression to 1x, and sustain off. `front_panel_state.hpp` defaults to neutral
  shelves and modulation off. These are useful first-run settings; a volume
  change should be based on actual rendered/listened levels rather than guessing.
- `plugins/vst3/photo_editor.cpp` already cancels UI notes on teardown/focus loss
  and handles failed parameter edits and failed audition delivery. Preserve that
  control/processor connection and its ownership rules.
- The workflow preserves complete bundle structure, resource licenses, file
  hashes, modes, and internal symlinks. Replacing it with a bare shared-library
  download would lose necessary packaging behavior.
- `RIGHTS.md` retains an unresolved project-wide software license and describes
  distribution prerequisites. This audit does not select a license, claim new
  rights, or publish a release.

## Platform and acceptance limits

Current source documents retained Linux native photo-editor coverage. Older
cross-platform build results do not establish current Windows/macOS editor or
named-DAW operation. The current manual DAW protocol is a proposed protocol and
marks its test rows as not run. At least one actual current-platform loaded
bundle result is needed for any concrete pre-alpha usability claim; host/device
latency and listening claims need their own observations.

A practical pre-alpha acceptance boundary can therefore be: current source
builds, a complete identified package loads, MIDI/mouse audition yields finite
audio, release/sustain and panic behavior are understood, parameters and state
recall work, and the user has an installation guide and explicit tested-platform
limits. This would not complete SPEC-001, DATA-001, PHY-002, RT-001, or measured
Rhodes fidelity.

## Inspected evidence

- `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`,
  `project/state.json`, `RIGHTS.md`.
- `docs/VST3.md`, `docs/DAW_VALIDATION.md`, `.github/workflows/vst3.yml`.
- `plugins/vst3/controller.cpp`, `controller.hpp`, `plugin_ids.hpp`,
  `photo_editor.cpp`; references to processor note handling and MIDI translation.
- `include/rhodes/instrument_state.hpp`, `front_panel_state.hpp`,
  `note_tracker.hpp`, and `editor_audition.hpp`.

## Commands and actual outcomes

- `python3 tools/project.py validate`: passed; 17 tasks and 35 evidence records,
  fidelity remains `unvalidated`.
- `python3 tools/project.py sync --check`: passed; generated state is current.
- `python3 tools/project.py next --json`: read-only listing succeeded; available
  expired-lease work includes PHY-002, RT-001, and HOST-003. No claim was acquired
  by this bounded review worker.
- `git rev-parse HEAD`: returned the source revision recorded above.
- `rg` and targeted source/document reads: confirmed live-link destinations,
  parameter-count drift, missing advertised CC120 mapping, and absence of a
  factory program/preset implementation in the inspected plugin files.

Changed path: only this report. Next actionable step: assign installation/package
and current-guide work, while the integrator establishes current native build
and loaded-module evidence.
