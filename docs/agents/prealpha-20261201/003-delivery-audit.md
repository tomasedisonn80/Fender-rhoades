# Agent 003 — Build and pre-alpha delivery audit

Date: 1 December 2026. Audited source: `fe5d935521368567e3bb26ca786da43c9da12245`.
Assignment: read-only build/CI/distribution and dependency-provenance review for
the requested usable pre-alpha. This report is the only file changed by this
agent. No binary build, native DAW trial, release or remote CI execution was
performed by this audit.

## Finding

The repository already has an unusually thorough experimental VST3 build and
validation path. The most useful bounded delivery work is making those tested
bundles obtainable and understandable, correcting current onboarding drift,
and retaining evidence for the actual revision being delivered. Replacing the
build framework or selecting a new SDK is unnecessary for that scope.

## Observed foundation

- `CMakeLists.txt` leaves `RHODES_BUILD_VST3` off by default, keeping the core
  independent of downloaded dependencies. Optional editor builds use the
  explicitly supplied SDK and default `RHODES_BUILD_VST3_EDITOR=ON`.
- `cmake/Vst3.cmake` verifies the root SDK and each required submodule commit,
  then rejects tracked changes. It builds three separate instruments without
  changing their established model/FUID identities. The dependency contract is
  documented in `docs/DEPENDENCIES.md`.
- `.github/workflows/vst3.yml` configures Linux, Windows x64, and native macOS
  builds. It builds a fixed legacy source with the same toolchain, then current
  editor modules, native host tests, metadata validators and SDK validators.
  The pinned legacy object `6c91dab00855b67a559e92edb79ae49e567be469` exists in
  this checkout; the workflow does not refer to a missing local history object.
- Successful VST3 jobs already archive all three whole bundles inside a tar.gz
  and upload that archive inside a GitHub artifact ZIP. The archive verifies
  entry membership, file bytes, modes and symlink targets. It is not merely an
  upload of three module binaries. It runs after the test step succeeds.
- `tests/cpp/vst3_bundle_resources.cmake` compares the required license,
  notice and editor files directly with their SDK/project sources. Headless
  builds check that stale editor resources are absent.
- Diagnostic uploads are separate, run after failure as well as success, and
  retain source/build identity. An available diagnostics ZIP does not establish
  a successful build.

## Concrete delivery gaps and priorities

### 1. Current discovery points to the previous repository

The README CI badge, the current workflow link in `docs/VST3.md`, and the factory
website in `plugins/vst3/factory.cpp` refer to `baabi-boo/Fender-rhoades`.
Current support/build discovery should point to `tomasedisonn80/Fender-rhoades`.
Historical run and source links in immutable evidence must remain unchanged.
Changing the factory website does not require changing processor/controller
FUIDs, model state IDs or the bundle identity.

### 2. Short-lived CI artifacts are not a first-play handoff

Complete bundles have seven-day retention; diagnostics have 90 days. The
existing guide is technically detailed but sends users through a lengthy
research and source-build narrative before trying a note. There is no short
top-level first-play guide or reusable local packaging command in the inspected
tree; the packaging implementation lives inline in the workflow.

Implement a standard-library packaging command that accepts a bundle root and
output destination, preserves the existing complete-bundle/resource checks and
writes a source/platform/architecture manifest with SHA-256 values. Reuse it in
CI and for local delivery so package behavior has one implementation. Include
a short installation/first-play guide and the original-code rights statement
beside the bundles. A packager should not silently call a package validated
without referencing actual applicable validation evidence.

A short quickstart should identify the intended instrument, complete bundle
copy, host rescan, MIDI input/track monitoring, note range, gain/expression,
sustain, and a reproducible troubleshooting sequence. Explain Windows/macOS/
Linux separately and preserve the whole bundle directory. Extend experimental
artifact retention to a practical period if repository settings permit it.

### 3. The manual DAW protocol has observable current-source drift

`docs/DAW_VALIDATION.md` currently tells users to expect 19 host parameters,
whereas current `docs/VST3.md` and the photo-editor implementation describe 24.
It describes stereo as two identical scalar channels without making the neutral
panel assumption explicit. The current panel has opposed stereo amplitude
modulation, so exact scalar comparisons require neutral/default panel controls.

Update the live manual protocol to 24 parameters, describe the five panel
controls, and explicitly set neutral panel state for legacy/scalar comparisons.
Its existing proposed cases must remain marked not run until a native named-DAW
trial is actually performed. Passing `tools/check_docs.py` does not detect this
semantic inconsistency.

### 4. Native build coverage and deployment coverage are different

The workflow's platform matrix is configuration, not evidence of the current
commit passing. Record current native outcomes and skips before claiming those
platforms. Linux GUI tests require Xvfb/xauth/xdpyinfo and the full documented
GUI development dependency set. `ubuntu-latest` does not define an older Linux
runtime baseline. The macOS job uses native architecture and deployment target
11.0; it is not a universal binary and does not establish execution on macOS
11. Windows selects x64. Signing/notarization and real DAW/device behavior are
separate from the existing SDK/module tests.

The workflow currently triggers on selected main-branch pushes and manual
dispatch, with no pull-request trigger. That is compatible with the present
main-branch campaign but should be reconsidered if review branches become the
normal integration route.

## Provenance and release boundary

`RIGHTS.md` explicitly records that the project-wide software license remains
an owner decision, and identifies software licensing and distribution identity
as prerequisites for a public binary/SDK release. This is not a reason to stop
building, testing, fixing or preparing the current original code. Do not invent
a license or label the present request as a choice of license.

The SDK and VSTGUI notices are already carefully recorded and bundled, with
RapidJSON, miniz and Expat notices retained. This review checked the project's
recorded provenance and byte-comparison logic; it did not independently fetch
or legally adjudicate every upstream license. The photograph's recorded
authorization covers using and committing the owner-supplied image for this
project; the repository does not assert authorship or a broader image license.
Preserve that distinction in any pre-alpha package.

An experimental build artifact, a source-built private evaluation, and a public
release are distinct deliverables. Prepare a concrete tested package and its
rights/status information before any final owner release decision is needed.

## Commands actually run

| Command | Observed outcome |
| --- | --- |
| `python3 tools/project.py validate` | Passed: 17 tasks, 35 evidence records, fidelity unvalidated. |
| `python3 tools/project.py sync --check` | Passed: generated state current. |
| `python3 tools/project.py next --json` | Listed PHY-002, RT-001 and HOST-003; specimen/data tasks remain blocked. No claim/status mutation performed. |
| `git cat-file -t 6c91dab00855b67a559e92edb79ae49e567be469` | Returned `commit`. |
| `python3 tools/check_docs.py` | Passed structural documentation integrity. |
| `python3 tools/verify_editor_assets.py` | Passed recorded WebP and PNG hashes; both 1536 × 1152. |

Read AGENTS.md, README.md, current generated state, roadmap, canonical task JSON,
both CI workflows, optional adapter CMake, resource verification, VST3 setup,
dependency/notice/provenance documents and the manual DAW protocol. No test suite
or native plug-in execution is claimed by this source review.

## Suggested integration order

1. Establish the current local core and optional VST3 baseline; record toolchain.
2. Correct current repository links and live first-play/DAW documentation.
3. Extract and improve bundle packaging without relaxing existing checks.
4. Produce and inspect a source-bound local package; obtain current native CI
   packages for each claimed platform.
5. Record a real named-DAW smoke trial if one is accessible. Report unavailable
   platforms and deployment/signing limits explicitly.

These delivery steps do not complete the independent physical-measurement,
contact-reference, numerical-error or audio-device-deadline research gates.
