# Agent 072 — isolated macOS Intel pre-alpha probe workflow

Date: 2026-12-01. Scope: one new workflow and this report. The integrator owns
publication and the actual native run; this worker did not run Git or modify
canonical state.

## Result and boundary

Added [macos-intel-prealpha.yml](../../../.github/workflows/macos-intel-prealpha.yml)
as a bounded alternate native-runner probe. It neither replaces nor changes
[Foundation CI](../../../.github/workflows/ci.yml) or
[Experimental VST3 CI](../../../.github/workflows/vst3.yml).

[Agent 069's availability review](069-macos-ci-availability.md) records two
attempts in which the original `macos-latest` jobs ended before recorded runner
assignment. Their cause remains unknown. This workflow requests a different
runner; it does not establish a remedy. No macOS build, CTest, package, editor
operation, or minimum-OS result was observed by this worker. Any successful
native result would apply to Intel/x86_64; current arm64 qualification remains
separate.

## Trigger and execution scope

- Only `workflow_dispatch` and a `push` to `main` changing this new workflow file
  trigger this workflow. The initial commit qualifies; ordinary later source or
  report changes do not repeatedly consume fallback capacity.
- The workflow name, job identity, and concurrency prefix are distinct. The
  original concurrency expression still preserves explicit dispatches and retry
  attempts from automatic supersession.
- The only matrix entry is `macos-15-intel`, with `Unix Makefiles` and
  `CMAKE_OSX_DEPLOYMENT_TARGET=11.0`. Matrix fail-fast remains false and the job
  timeout remains 45 minutes.
- Candidate source is bound to `github.sha`; existing metadata capture records
  workflow revision, run/attempt, runner image, OS, architecture, source content,
  SDK/submodules, compiler settings, and native module hashes.

## Required supported Xcode selection

[Development requirements](../../DEVELOPMENT.md) require Xcode 26 or later for
Apple's nonexperimental `std::jthread` support in retained concurrency tests.
The official [macOS 15 runner image inventory][1], checked on 2026-12-01,
identifies image `20260824.0482.1`, Xcode 16.4 as its default, and Xcode 26.3 at
`/Applications/Xcode_26.3.app`. The official [runner reference][2] identifies
`macos-15-intel` as Intel.

The need for an explicit selection was reported to the integrator before adding
it; the integrator confirmed this choice. The job uses the documented installed
Xcode through `DEVELOPER_DIR=/Applications/Xcode_26.3.app/Contents/Developer`.
There is no compiler download or unsupported-library override. The existing
diagnostics wrapper retains `xcodebuild -version`,
`xcrun --sdk macosx clang++ --version`, and
`xcrun --sdk macosx --show-sdk-path` output and exit status. An unavailable
selection fails the version step instead of silently falling back. The inventory
is an advertised setup assumption; the actual job diagnostics must establish the
image and tools that were used.

## Preserved gates and deliberate differences

The new workflow was compared structurally against the current VST3 workflow.
Every retained existing step is identical except the CTest step's descriptive
name and removal of its host-only `-R '^vst3\.'` selector.

| Area | Preserved behavior or isolated difference |
|---|---|
| Actions | Exact existing checkout, Python setup, and upload-artifact commit pins; Python 3.11; read-only contents permission; checkout credentials not persisted |
| Legacy baseline | Same-repository source `6c91dab00855b67a559e92edb79ae49e567be469`; same headless Release configure; all three explicit module targets; source/module/SHA-256 manifest |
| Official SDK | Revision `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`; identical initialization of base, cmake, pluginterfaces, public.sdk and vstgui4; existing exact submodule verification |
| Candidate | Release with testing, VST3 and native photo editor enabled; identical SDK and legacy bundle roots; identical SDK support/example/link flags |
| Source/toolchain gates | Reproducible presets and original MIDI demo; original/lossless editor asset checks; before/after metadata; exact baseline/candidate compiler and generator comparison |
| VST3 build | Original `rhodes_vst3_checks` command retained unchanged, including its dependencies outside the SDK's default build |
| Complete build | Added `cmake --build build/vst3 --config Release --parallel 2`, wrapped with the distinct `build-all` diagnostics label, to build the default core, application and test targets |
| Complete CTests | Same wrapper and Release configuration, with only the VST3 regex removed; `--output-on-failure --no-tests=error` retained; includes the configured core and host tests, legacy unity comparisons and SDK validators |
| Packaging | Identical package command, naming, architecture argument and success-dependent package upload; no failure bypass |
| Diagnostics | Identical always-run final metadata and raw diagnostic upload, including CTest logs, legacy captures, build caches, configure logs and baseline manifest |
| Retention | Both bundle and raw diagnostic uploads retain artifacts for 90 days; missing files remain errors |
| Platform-only setup | Omitted the Linux-only apt installation step because the isolated matrix has no Linux entry |

No existing workflow, CMake file, SDK revision, numerical threshold, source gate,
legacy comparison, or package failure gate was changed. The new job runs the
configured C++ suite; it is not a replacement for the separate Foundation
contract/Python job.

## Static validation performed

1. Inspected `tools/capture_ci_diagnostics.py`, including its CLI and `ctest`
   handler. Ran `python3 tools/capture_ci_diagnostics.py ctest --help`: exit 0.
   The handler derives inventory and execution from the same supplied command:
   it appends `--show-only=json-v1` for inventory, then appends retained output-log
   and JUnit paths for execution. Both therefore use the full same test
   selection in this workflow.
2. Ran a one-shot Python/PyYAML 6.0.3 structural validation using `BaseLoader`
   (preserving the YAML `on` key). Parsing, event/path restrictions, the single
   matrix entry, distinct identities, permissions, timeout, fail-fast,
   environment, default shell and concurrency checks passed.
3. In the same command, compared every retained original step against its new
   counterpart. Only the allowed CTest selector/name difference was accepted;
   both added steps were identified separately. Verified exact action pins,
   90-day retention, no `continue-on-error`, and the added all-target build.
   Printed and inspected the complete text diff between the old and new
   workflow files. All these static checks passed.

Files at validation:

| File | SHA-256 |
|---|---|
| Existing `.github/workflows/vst3.yml` | `aaf147aacc05d564e78a3132a3ec53a0e41ab3ad11091950425b4f2fa828d23f` |
| New `.github/workflows/macos-intel-prealpha.yml` | `4d0f33e9c292779bff4f72d85cfe9e783413755169f8350cc8cd121132695266` |

No native configure, build, CTest or GitHub execution was performed here. The
next gate is the integrator's one bounded published Intel attempt, followed by
review of actual runner assignment, complete CTest inventory/results, legacy
comparison, metadata, and package/diagnostic artifacts. If no runner is assigned,
retain the blocker without treating the workflow definition as execution evidence.

[1]: https://github.com/actions/runner-images/blob/main/images/macos/macos-15-Readme.md
[2]: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
