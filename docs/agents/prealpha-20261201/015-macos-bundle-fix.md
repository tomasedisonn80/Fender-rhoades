# Agent 015 — Explicit macOS VST3 bundle metadata

Date: 2026-12-01. Bounded implementation under the integrator's HOST-005
assignment, following agent 013's packaging review. Read `AGENTS.md`, `README.md`,
`docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, the current canonical task records
(revision 53), the relevant project CMake and packager, and the pinned SDK bundle
helpers. No Git command, canonical state update, project configure/build, or
nested agent was used.

## Change

The pinned SDK's `smtg_target_set_bundle` supplies its plist metadata only in its
Xcode branches. The project now explicitly sets `MACOSX_BUNDLE_INFO_PLIST` in the
existing shared `SMTG_MAC` target block, after that SDK helper. Both Xcode and
non-Xcode generators therefore select the project-owned
`plugins/vst3/resources/Info.plist.in`, which declares `CFBundlePackageType` as
`BNDL` rather than CMake's default `APPL`.

The template uses CMake's `MACOSX_BUNDLE_EXECUTABLE_NAME` substitution for the
executable. The target properties supply its package name, the existing
`bundle_id` argument, and the function's existing per-variant `PROJECT_VERSION`
for both bundle-version fields. No identifiers or version numbers were changed:

| Executable and bundle name | Bundle identifier | Short and bundle version |
| --- | --- | --- |
| `RhodesResearch` | `org.rhodesresearch.experimental` | `0.1.0` |
| `RhodesResearchFiltered` | `org.rhodesresearch.filtered` | `0.2.0` |
| `RhodesResearchQuadrature` | `org.rhodesresearch.quadrature` | `0.3.0` |

The existing copyright/info/version substitutions supplied by the SDK for Xcode
are retained in the template. Resource and notice-copy commands, plug-in class
identities, starter-preset test registration, and signing commands were not
modified. No new dependency or signing/notarization claim was introduced.

## Actual verification

On the local Linux workspace with CMake **4.5.1**, ran:

```sh
env PATH=/workspace/scratch/65a43d553c6e/.tools/bin:"$PATH" python3 -m unittest discover -s tests/python -p test_macos_bundle_metadata.py -v
```

Result: **1 test passed, covering all three variant subcases**, in 0.733 seconds.
Each subcase invokes `cmake -P` to run `configure_file` on the actual project
template in a disposable directory, then parses the result with Python
`plistlib`. It verifies `BNDL`, executable, bundle name, identifier, both version
fields, dictionary version, and absence of unresolved CMake/Xcode placeholders.
The test uses the frozen metadata expectations, not a duplicate plist-generation
implementation. It reports a skip when CMake is unavailable.

Source inspection confirms the new target-property assignment is outside any
Xcode-specific condition and uses the existing per-variant function scope. This
is separate from the template test: no native generator, macOS binary, bundle
load, code signature, or complete archive was exercised by this worker. The
integrator's ongoing Linux build was not reconfigured or rebuilt by this worker.

## Changed paths and hashes

| Path | SHA-256 at verification |
| --- | --- |
| `cmake/Vst3.cmake` | `b89e14e36bb67a23ebb3f5032ac2801c8cbeab5191c47338f910b79c4a12b0e0` |
| `plugins/vst3/resources/Info.plist.in` | `49de2bac0025faf0f2d133e700920a7aa7719c698cc2f8fc15d3f1a353a4d375` |
| `tests/python/test_macos_bundle_metadata.py` | `2f783a8b1c89c3d8086272603d021289850daa9c69a517eba3a4b66ac9b95732` |

The only additional written repository file is this new report.

Next action: inspect the generated `Contents/Info.plist` and run the complete
bundle/package verification on an actual macOS build. Xcode and non-Xcode
platform execution remain unverified here; this report closes the scoped source
correction and host-independent template check only.
