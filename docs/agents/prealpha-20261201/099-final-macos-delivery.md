# Agent 099 — final Intel macOS delivery audit

## Result: native qualification blocked; no accepted macOS package

This frozen audit covers source `25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`, [run 46736783856, job 142962695108](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783856/job/142962695108). The job concluded **failure**. Step 17 compiled all three current native editor modules and `rhodes_vst3_checks`; step 18 failed while building all targets. Compiling the checks is not evidence of executing them. The subsequent full CTest and package gates did not run. See the [terminal status](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/status-terminal.json), [complete job log](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/job-142962695108.log), and [qualification record](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/qualification.json).

## Exact failure and coverage

The all-target build returned 2 after 6.332 seconds. Apple Clang reported:

```text
source/apps/contact_reference.cpp:152:30: error: 'from_chars' is unavailable: introduced in macOS 26.0
source/apps/render.cpp:64:30: error: 'from_chars' is unavailable: introduced in macOS 26.0
```

Both refer to the floating-point declaration in `MacOSX.sdk/usr/include/c++/v1/__charconv/from_chars_floating_point.h:63:1`. The render diagnostic includes the `number<double>` instantiation used by `--seconds`. The earlier editor-overload failure is absent from this build; the current native module/host-check build completed successfully in 612.429 seconds. These observations do not replace the earlier retained failure records.

The [workflow status](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/status-terminal.json) explicitly skips step 19 (all core/host tests, legacy comparisons and SDK validators), step 21 (bundle archive), step 22 (bundle upload), and post-setup step 45. There are no executed CTest cases or per-case skip results to count, no three-module SDK/moduleinfo validation results, no actual preset-application results, and no executed legacy comparisons. The fixed baseline's three modules did compile. Prebuild starter-preset reproducibility, original MIDI-demo reproducibility, and editor-asset verification succeeded; these checks do not establish plug-in behavior.

## Source and toolchain binding

The [diagnostic inspector and result](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/macos-native-inspection-25f0f8a.json) independently verified all **1,940** tracked source files against exact Git objects, sizes, modes and SHA-256 values. Source tree is `79f31030bd50cec98dc53d7b3ba9d5b2e15b5b3f`; inventory SHA-256 is `34b338b5fc899ddbab6855dae7dde83aa5d083096d6e720625750e5607025da8`. The source, fixed baseline `6c91dab00855b67a559e92edb79ae49e567be469`, SDK and all five required SDK submodules were clean and identical before/after. All ten recorded command/log pairs passed byte/hash verification: nine commands succeeded and the all-target build failed. Final metadata validation reported `valid: true`, with no errors; this validates evidence consistency, not native acceptance.

Observed environment: macOS **15.7.9**, x86_64, Xcode **26.3** build **17C529**, selected SDK **MacOSX26.2.sdk**, Apple Clang **17.0.0.17000604**, CMake **4.4.2** and Python **3.11.9**. Baseline/candidate compiler and generator comparison passed. Both configurations use deployment target **11.0**; no minimum supported macOS runtime was demonstrated.

## Retained evidence and package boundary

[Diagnostics artifact 15535244817](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/macos-diagnostic-artifact.json) is the only artifact: original ZIP **1,067,792 bytes**, SHA-256 `c4f46bbbc061c6723250528a519832278d08873237d7b7fc1e2a6b86d1aab5a8`. The [lossless retained archive](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/macos-diagnostics-full-25f0f8a.tar.xz) is **308,652 bytes**, SHA-256 `d759aab97c8359c2c6e2a58c46d5f43c3250344cadcc26782917123cc4a90653`. Its 29 original payloads contain **5,322,199 decoded bytes**; a retention manifest makes 30 total members. Every payload was reread and compared byte-for-byte with the original ZIP.

No install TAR/ZIP exists for this run. The prepared [package inspector](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/inspect-package.py) was syntax-checked only. Package member/hash/mode/link, Mach-O, dependency, plist, resource, preset, guide, notice and diagnostic-module agreement checks remain unexecuted. No ARM/universal, attached Mac window, DAW, listening, device deadline, signing or physical-fidelity claim follows from this audit.

## Actionable follow-up

[Source-bound parser excerpts](../../validation/prealpha-20261201/ci-25f0f8a/macos-native/cli-parser-followup.json) preserve all six application sites: `audio_probe.cpp:59`, `benchmark.cpp:49`, `contact_reference.cpp:152`, `render.cpp:64`, `vst3_benchmark.cpp:76` and `runtime_benchmark.cpp:75`. Only the two errors above were observed in this job. A subsequent repair should review every floating instantiation and preserve numeric grammar, complete consumption, range/error handling and finite-value checks using a portable parser. Keep the all-target, full-test and package gates. This audit changes no parser, product, acceptance criterion or canonical project state and reruns no product tests.
