# Agent 082 — macOS Objective-C++ language scope

## Assignment and source

Agent `/root/a082_macos_language_fix` investigated the native Intel macOS configure failure and prepared a bounded build-system repair for HOST-005. The reviewed baseline is `8ca56c496dbad166de5d988557baaf81004caf99`; only `CMakeLists.txt` and this report are assigned writes. The original CMake Git blob is `da10dafff23c26f5d3d2acead74e3ada87dfc379`. Its original SHA-256 is `aa7d1e9f2db5686323e60de4e95ebfd3f9e5fcdddd5364569e160164175771e8`; the repaired file SHA-256 is `fa7d237fe3ec44a85b89c4b34451396adb1089488e65c42c783d02ea2cc3127a`.

## Finding and repair

The integrator retained [Intel macOS run 46728350976](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46728350976), job `142932501901`. Its current-source generation failed with five missing `CMAKE_OBJCXX_COMPILE_OBJECT` diagnostics after the legacy build succeeded. This is a build configuration failure, not a failed plug-in execution.

The root project declares only CXX. Its included `cmake/Vst3.cmake` first adds the external SDK subdirectory, then creates targets in the root directory. In particular, `rhodes_vst3_loader_support` compiles the pinned SDK's `module_mac.mm`. The pinned VSTGUI initialization enables OBJCXX inside its SDK subtree. That enablement cannot be assumed to initialize the ancestor's language rules under this project's policy settings.

The repair enables `OBJCXX` at root file scope, after `project()` and before including `cmake/Vst3.cmake`, guarded by both `RHODES_BUILD_VST3` and `APPLE`. It follows CMake's [language enablement contract](https://cmake.org/cmake/help/latest/command/enable_language.html) and [CMP0220 compatibility rule](https://cmake.org/cmake/help/latest/policy/CMP0220.html): older behavior requires the highest directory shared by the language users. CMake 4.5 does not activate the new propagation behavior automatically for this minimum-version declaration.

This adds no Objective-C++ requirement to core-only or non-Apple builds. It preserves the existing SDK pins, source files, warnings, tests, ARC setting, frameworks, bundle metadata, deployment settings, and plug-in identities. No policy relaxation, SDK edit, or diagnostic suppression is used.

## Actual verification and limits

Read the operating contract, acceptance contract, README, roadmap, canonical task state, root build file, VST3 integration and pinned SDK/VSTGUI source. Local execution initially failed because the previous workspace was unavailable; the integrator restored a fresh clone. In that restored checkout, `python3 tools/project.py validate`, `sync --check`, and `next --json` returned zero. Validation reported 18 tasks and 35 evidence records; generated state was current. These commands did not change task status.

The edit script verified the complete pre-edit CMake bytes against the stated baseline before writing. `git diff --check -- CMakeLists.txt` passed. Native configure, compilation, module loading and tests were not run by this worker. The next required observation is a new Intel macOS CI run containing this repair, preserving the failed run and evaluating any later failure independently. No macOS usability, signing, DAW, listening, or physical-fidelity pass is claimed.
