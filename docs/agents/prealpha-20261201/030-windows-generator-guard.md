# Agent 030 — Windows generator guard

**Date:** 2026-12-01. **Assignment:** bounded HOST-005 helper correction following
[agent 028's Windows review](028-windows-runtime-review.md).
**Result:** the pre-alpha helper now rejects Ninja on Windows before commands or
run evidence are created. Its error directs an x86_64 Windows caller to Visual
Studio with native x64 and a new build directory. The focused helper suite passes
20 tests on Linux; this is not native Windows build or runtime evidence.

## Scope and source basis

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, and
`project/state.json`; the live task was HOST-005, owned by `prealpha-root`, with
fidelity unvalidated. No additional task was claimed.

Inspected `cmake/Vst3.cmake` and the installed pinned SDK sources under
`/workspace/scratch/65a43d553c6e/vst3sdk`. The SDK's
`SMTG_ConfigureCmakeGenerator.cmake` sets `CMAKE_CONFIGURATION_TYPES` through a
normal directory-scoped assignment. `SMTG_Global.cmake` invokes that setup inside
the SDK's `add_subdirectory`, while the project creates its own plug-in targets
afterwards in the parent. The Windows bundle code in
`SMTG_AddSMTGLibrary.cmake` assigns the per-configuration module directories in
a loop over that list. A fresh ordinary Ninja configuration does not establish
the corresponding parent list. Consequently Windows Ninja's complete bundle
output path cannot be assumed to match the helper's `VST3/Release` input.

This confirms the source basis for the conservative guard; it does not reproduce
a Windows build failure. The SDK was neither modified nor reconfigured. Native
Windows generator support can be reconsidered after a separate CMake correction
and observed configure/build/module/resource/package checks.

## Changes

- `tools/build_prealpha.py`: accepts only Visual Studio/default on Windows;
  reports the pinned-SDK Ninja path limitation and the native target platform;
  preserves the native x64/ARM64 architecture selection; updates its module
  documentation, comments and `--generator` help. Linux/macOS Ninja and Unix
  Makefiles handling is unchanged.
- `tests/python/test_build_prealpha.py`: adds Windows x86_64 Ninja to the
  existing rejection matrix, covering CLI, environment and cached selection in
  both dry and actual invocation modes. Checks require the actionable error,
  no subprocess execution, no run/package output and byte-preserved existing
  inputs. Updates supported Windows environment/cache cases to Visual Studio
  and verifies `-A x64`; existing ARM64 Visual Studio argument checks remain.
- This report records the actual source inspection, changes and verification.

Only those three assigned files were changed. No Git mutation, project-state
update, evidence registration, guide edit or nested worker was performed.

## Verification performed

| Command | Observed result |
| --- | --- |
| `python3 -m unittest discover -s tests/python -p 'test_build_prealpha.py' -v` | Exit 0; 20 tests passed in 0.521 seconds, no skips. Native build subprocesses are mocked; the suite also runs the real helper's stdlib-only dry-run subprocess. |
| `python3 tools/build_prealpha.py --help` | Exit 0; displayed Windows Visual Studio-only policy, Linux/macOS Ninja support, and the pinned-SDK limitation. |
| `python3 tools/project.py validate` | Exit 0; 18 tasks, 35 evidence records; fidelity unvalidated. |
| `python3 tools/project.py sync --check` | Exit 0; generated state current. |
| `python3 tools/project.py next --json` | Exit 0; read-only task selection output at revision 53; no new claim made. |

Read-only SHA-256 capture after the helper test run:

| Path | SHA-256 |
| --- | --- |
| `tools/build_prealpha.py` | `d9c997e8575bbfee84487fe6cb4573bcbe7583496c52206bd27c75ea15f317c6` |
| `tests/python/test_build_prealpha.py` | `67e42b84819ed8c05209f00bf62e501ba2b86a5a81eae931a00b107d37b0d1a2` |
| SDK `cmake/modules/SMTG_ConfigureCmakeGenerator.cmake` | `a0b66e923bf1380adffa0a5ad00fc00c2573edf882a315b9552ee7e9fa3e8a41` |
| SDK `cmake/modules/SMTG_AddSMTGLibrary.cmake` | `e6da26fa124a9a37aeab28738863bbfadc1ffd740d27cd150533e52e7a81875b` |

## Integration handoff

Reported the guide corrections to the integrator for agent 029: the Windows
Ninja instructions near `docs/VST3.md:199` and the unqualified helper Ninja
suggestion near `docs/PREALPHA.md:28` must agree with this policy. Agent 029 owns
those guides. The integrator should review this guard with those prose changes
and retain native Windows execution as a separate unperformed gate. No Windows
module loading, packaging, editor interaction, DAW behavior, OS baseline or
physical-fidelity result is claimed here.
