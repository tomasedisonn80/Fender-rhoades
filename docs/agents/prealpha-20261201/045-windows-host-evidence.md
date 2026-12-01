# Agent 045 — Windows VST3 diagnostic evidence

**Outcome:** the retained Windows x64 diagnostic archive supports successful native build and SDK-hosted verification of commit `36512d6e846c679173dc825648ae6a5ab729acb2`, within the limits below. This was an archive/source review; no build or test was rerun and no Git or canonical-state mutation was made.

## Identity and binding

- Inspected in place: `build/prealpha-ci-36512d6/vst3-diagnostics-Windows-X64.zip`, **6,100,001 bytes**; independently computed SHA-256 **`31ca65344388e5085ab7e3b10120ecc0a3e9dc727021070cad85ad340b8f25a8`**. Both match artifact **15526512565** in `docs/validation/prealpha-20261201/ci-36512d6/vst3-artifacts-observed-1.json`, run **46717637325**, attempt **1**. Assigned Windows job: **142894006474**; the archive records `GITHUB_JOB=vst3`, not that numeric job ID.
- `ci-evidence/metadata-before.json` and `metadata-after.json` both report valid, error-free, clean source and SDK snapshots. Source is the exact expected commit above, tree `11ae9404c30d936feeda0175fbb98434fe3f978c`; before/after source and SDK records are identical, and the after-record's before-snapshot hash matches the bytes. All **1,808** source paths, Git object IDs and modes match that commit's Git tree. Independently checked content hashes for the CMake registration, preset/editor/transaction test sources and all **18** preset files against the commit.
- SDK root is pinned to `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96` (validator reports **VST 3.8.1**); all five recorded SDK submodules match their expected clean pins, including VSTGUI `5db272256172557818b6158cf0bb2c4410bddb25`.
- Environment: GitHub-hosted **Windows X64**, image `win25-vs2026` / `20261123.321.1`, Windows build `10.0.26100`, **Visual Studio 18 2026**, **MSVC 19.52.37029.0**, **CMake 4.5.0**, Python **3.11.9**, Release, x64. VST3, editor and VSTGUI support are enabled. `toolchain-comparison.json` is valid/error-free and current/baseline toolchain dictionaries agree. All **seven** archived command records return 0, and their recorded log hashes match the archived bytes.

## Observed tests and limits

Sources: archive `ci-evidence/ctest-inventory.json`, `ctest-junit.xml`, `ctest.command.json`, `ctest.log`, and full `build/vst3/Testing/Temporary/LastTest.log`. JUnit abbreviates long output; the full log supplies the detailed counts.

| Evidence | Exact observation |
|---|---|
| Selected suite | `ctest --test-dir build/vst3 -C Release -R ^vst3\. ...`; inventory and JUnit contain the same **312 unique cases**, in the same order. **312 passed, 0 failed, 0 disabled, 0 skipped**; recorded real test time **85.02 s**. This is the selected VST3 suite, not all repository tests. |
| SDK/module validation | Direct, Filtered and Quadrature SDK validators each report **47 passed / 0 failed** (**141 internal SDK checks**). All **3** module-info validator CTests also pass. These six CTests are already included in 312. |
| Floating environment | All **18** registered FP CTests pass: 12 baseline/FTZ/DAZ/combined cases plus 6 Expression rounding/flush cases. Each model's Expression tests report **4 rounding** and **12 flush environments**. No log `SKIP` is present. MSVC x64 does not exercise the source's GNU/Clang x87-only or ARM FPCR branches. |
| Internal limitation | **18** Expression transaction cases explicitly report `host_arithmetic_injection=unavailable`; their passing status does not establish this absent injection coverage. |
| Starter presets | New `vst3.starter_presets` passes: **18 files, 2 sample formats, 36 cases, 324 rejections, 2,520 callbacks, 608,256 bit-compared scalar samples, 657,095 checks**. The SDK-only loader harness opens all three actual modules and uses SDK preset recall/export. It checks independent container/state decoding, matching identities, sustained-note clearing, nonzero stereo note output, exact save/reopen audio, foreign/malformed rejection and preserved running history. It uses a fixed stereo note workload; this is not named-DAW import or listening verification. |
| Windows editor | `vst3.photo_editor_contract` passes **5,283 checks**, **9 real controllers**, **24 created views**, **66 malformed scale rejections**, **66 host resize requests**. It advertises HWND support and exercises geometry/scaling before attachment. The log explicitly states **no native window attached or rendering assessed**. |

`cmake/Vst3.cmake` excludes **41 Linux-only cases** from this Windows inventory: 26 `photo_view.*`, 13 `photo_lifecycle.*`, one native-focus test and one X11-keyboard test. These are absent platform branches, not CTest skips. Passing editor-audition/loaded-audio checks also does not establish Windows window attachment, native interaction, rendering, lifecycle or display-DPI behavior.

## Retained legacy comparison

The raw run is `build/vst3/legacy-comparison/Release/run-20261201T184938-b9b6e6cfcf7d471fae601ed34c12d5f3/` inside the ZIP. Baseline commit is **`6c91dab00855b67a559e92edb79ae49e567be469`**; current observed head is the assigned commit. Its baseline-manifest hash matches `legacy-build/VST3/Release/manifest.json` and its embedded manifest object agrees. This is distinct from the larger `ci-evidence/baseline-manifest.json` provenance snapshot.

Observed **72 fixtures**, **216 valid loaded processes/captures**, **7,992 callbacks**, **144/144 successful baseline/current pairs**, **608,256 paired stereo frames**, and **36/36 dense partition groups**. Coverage is three variants × float32/float64 × 48/192 kHz × whole/fixed64/ragged blocks × dense/sparse gain, comparing baseline with default and explicit unity Expression. Sparse timelines are compared only across matching partitions.

Independently rehashed all **649** raw-manifest files with **zero mismatches**, verified the raw-manifest hash, compared all **144** raw audio pairs byte-for-byte, and checked all **144** metadata/state pairs with the driver's documented exclusions (`capture_id`, mode, parameter count and Expression point count). All agree. The expected parameter inventory grows from 18 baseline controls to 24 current controls; legacy metadata and state remain equal under the stated comparison.

## Boundary and handoff

The diagnostics ZIP contains no native module binaries; module/recorder hashes and CI logs bind the recorded observations, but this review does not independently attest compilation from source or rehash the separately packaged binaries. Exact legacy equality is within this Windows/compiler pair. It establishes neither cross-platform bit identity, audio-device deadlines, audible playback, named-DAW operation nor measured physical fidelity. Windows native editor qualification remains outstanding. Integrator should combine this report with the separately verified complete Windows package and retain these boundaries in pre-alpha documentation.

**Changed path:** this report only. **Methods:** read-only Python ZIP/JSON/XML/hash inspection and raw-byte comparisons; read-only `git ls-tree`/`git show` source binding; source inspection with `rg`. No tests rerun.
