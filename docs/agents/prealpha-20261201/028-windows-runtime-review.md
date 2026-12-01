# Agent 028 — Windows runtime and bundle source review

**Date:** 2026-12-01. **Assignment:** bounded HOST-005 source review; report only.
**Result:** one missing installation prerequisite and one source-derived Windows
Ninja path defect need integration attention. The default Visual Studio x64
bundle layout, filesystem resources, and PE architecture check agree at source
level. None of these observations establishes native Windows execution.

## Scope and evidence boundary

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, and
`project/state.json` before reviewing the implementation. State revision 53
records HOST-005 in progress and fidelity unvalidated. This worker did not claim
another task or change canonical state.

Reviewed the project CMake integration, build/packaging helper, workflow, current
installation guide, and primary SDK sources under
`/workspace/scratch/65a43d553c6e/vst3sdk`. The project declares SDK root pin
`3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`, CMake pin
`054c9143cbb8d47fc4694e473f2ee3b4d951a8f5`, public SDK pin
`586dc5e6c8012c3e4b01c79389375cbe96bdb1da`, and VSTGUI pin
`5db272256172557818b6158cf0bb2c4410bddb25` in `cmake/Vst3.cmake:34–41`.
These are the configured identities; this review did not rerun Git checkout
verification.

No configure, compilation, package creation, unit/full test, native module load,
PE import-table inspection, Windows editor interaction, or named-DAW session
was performed. Findings describe source behavior and clearly identified
inferences, not observed Windows failures or passes.

## Findings requiring action

### P2 — The installed guide omits the dynamic MSVC runtime prerequisite

The pinned SDK declares `SMTG_USE_STATIC_CRT` with default `OFF`, then adds
`/MD` for Release and `/MDd` for Debug in
`cmake/modules/SMTG_PlatformToolset.cmake:2–4,114–120`
([official pinned source](https://github.com/steinbergmedia/vst3_cmake/blob/054c9143cbb8d47fc4694e473f2ee3b4d951a8f5/modules/SMTG_PlatformToolset.cmake)).
The project does not set `MSVC_RUNTIME_LIBRARY`, `CMAKE_MSVC_RUNTIME_LIBRARY`,
or a static-runtime override. Its own core and plug-in targets therefore use
CMake's default dynamic runtime under the documented MSVC configuration;
the SDK's directory-specific compiler options are not the reason the parent
project targets use `/MD`. CMake documents the default as
`MultiThreaded$<$<CONFIG:Debug>:Debug>DLL`
([CMake 3.25 property documentation](https://cmake.org/cmake/help/v3.25/prop_tgt/MSVC_RUNTIME_LIBRARY.html)).
Microsoft identifies `/MD` as the DLL form of its multithreaded runtime
([compiler option documentation](https://learn.microsoft.com/en-us/cpp/build/reference/md-mt-ld-use-run-time-library)).

`docs/PREALPHA.md:49–79` documents installation paths and Linux/macOS deployment
limits but no Windows C/C++ runtime prerequisite. `docs/DEPENDENCIES.md:180–198`
describes Windows build tools and native GUI APIs, not the end user's runtime
installation. `tools/package_prealpha.py:454–457` places the same pre-alpha guide
in every package as `QUICKSTART.md`; neither the build helper nor the packer
installs the Microsoft runtime. Thus the omission reaches the installed guide.

Microsoft's current instructions require the redistributable architecture to
match the application and its version to be at least as recent as the build
tools used. For the documented Windows x64 build this means an appropriate x64
Visual C++ Redistributable. Cite the
[official supported downloads page](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
instead of freezing an uninspected patch version or assuming that a developer
machine's installed toolchain is present on the destination computer.

**Action:** add this prerequisite to the pre-alpha installation/troubleshooting
guide and Windows dependency notes, qualified to the documented MSVC build.
Record the actual compiler and runtime import inventory when a native package
is available. Do not advertise a minimum Windows version or list exact imported
DLLs from this source-only review. Simply turning the SDK's static-runtime knob
on is not a reviewed substitute: runtime selection must remain consistent
across the project and SDK objects, and would require its own native validation.

### P1 — Windows single-configuration Ninja support has a source-level output-path mismatch

`tools/build_prealpha.py:12–16,128–151` explicitly accepts Windows x86_64 with
`Ninja`; `docs/VST3.md:199–203` supplies corresponding instructions. The helper
sets `CMAKE_BUILD_TYPE=Release`, then packages `build/VST3/Release`.

The relevant source chain is:

1. `cmake/Vst3.cmake:60` enters the SDK with `add_subdirectory`, then creates
   the three project plug-ins in the parent directory at lines 100 and 182–184.
2. The SDK's `SMTG_Global.cmake:21–22` invokes its configuration macro.
   `SMTG_ConfigureCmakeGenerator.cmake:21–27` assigns
   `CMAKE_CONFIGURATION_TYPES` with a normal `set`, without `CACHE` or
   `PARENT_SCOPE`. That assignment remains inside the SDK directory.
3. `SMTG_AddSMTGLibrary.cmake:278–287` initially gives a plug-in
   `LIBRARY_OUTPUT_DIRECTORY=${CMAKE_BINARY_DIR}/VST3`. Its Windows bundle
   branch redirects the actual module into `Contents/<architecture>` only
   inside `foreach(OUTPUTCONFIG ${CMAKE_CONFIGURATION_TYPES})` at lines 392–405.
4. Fresh ordinary Ninja configuration does not provide the parent's
   multi-configuration list. The parent does not call the SDK initialization
   macro or set an equivalent variable. Consequently that loop has no
   configurations when it handles the project plug-ins. The source-derived
   output remains `build/VST3/<name>.vst3`, while the declared package and
   module-info paths are `build/VST3/Release/<name>.vst3/...`.

The CMake premises are documented in
[normal-variable scope](https://cmake.org/cmake/help/v3.25/command/set.html)
and [multi-configuration types](https://cmake.org/cmake/help/v3.25/variable/CMAKE_CONFIGURATION_TYPES.html).
The SDK sources are
[generator setup](https://github.com/steinbergmedia/vst3_cmake/blob/054c9143cbb8d47fc4694e473f2ee3b4d951a8f5/modules/SMTG_ConfigureCmakeGenerator.cmake)
and [bundle output selection](https://github.com/steinbergmedia/vst3_cmake/blob/054c9143cbb8d47fc4694e473f2ee3b4d951a8f5/modules/SMTG_AddSMTGLibrary.cmake).

This is a static inference for a fresh, ordinary Ninja build without a manually
supplied configuration list. The expected failure is module-info generation or
later validation/packaging against a bundle missing its module; no such command
was executed here. Visual Studio's normal generator-created configuration list
does not have this particular scope problem.

**Action:** either restrict the documented/helper Windows path to Visual Studio
until qualified, or explicitly set the Windows single-configuration module
output path in the project integration. Verify the resulting generated target
path and then run native Windows configure/build/module/resource/package checks.
Do not infer that helper argument-array tests validate the SDK-generated paths.

## Reviewed behavior without another concrete defect

| Area | Source conclusion and practical limit |
| --- | --- |
| Visual Studio x64 module path | `.github/workflows/vst3.yml:48–49` and `docs/VST3.md:190–196` select `-A x64`. SDK `SMTG_AddSMTGLibrary.cmake:26–61,344–405` maps it to `x86_64-win` and a Release bundle. Expected modules are `RhodesResearch.vst3/Contents/x86_64-win/RhodesResearch.vst3`, `RhodesResearchFiltered.vst3/Contents/x86_64-win/RhodesResearchFiltered.vst3`, and `RhodesResearchQuadrature.vst3/Contents/x86_64-win/RhodesResearchQuadrature.vst3`. The inner module extension is `.vst3`. |
| Resources and lookup | Windows bundle mode defaults on in SDK `SMTG_AddCommonOptions.cmake:14–17`. `cmake/Vst3.cmake:142–166` stages resources separately for each target, preserving the SDK notice, third-party notice, PNG, UIDescription, VSTGUI, RapidJSON, miniz and Expat notices. SDK resource copying targets `Contents/Resources`. `SMTG_VstGuiSupport.cmake:27–37,117–119` enables filesystem bundle support; `vstgui_win32_bundle_support.cpp:41–62` derives `Contents/Resources` by ascending twice from the module path. The photo editor uses `rhodes-suitcase.uidesc`, whose bitmap references `rhodes-suitcase.png`. These external resources must remain beside the architecture folder. |
| GUI dependency distinction | The pinned VSTGUI `win32factory.cpp:32–41` links Windows Imaging Component, Direct2D and DirectWrite imports. The VSTGUI library itself is built static in `vstgui/lib/CMakeLists.txt:380`; `vstgui_support` is static and links the required SDK/GUI archives. There is no source basis here for asking users to install a separate VSTGUI runtime. This does not remove the MSVC runtime prerequisite or establish an OS baseline. |
| PE architecture gate | `native_architectures` checks `MZ`, a bounded PE offset, `PE\0\0`, and machine `0x8664` or `0xaa64`; `validate_bundle` requires that observed machine to match the selected architecture and expected directory (`tools/package_prealpha.py:138–159,267–290`). The values agree with Microsoft's [PE machine definitions](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#machine-types). It rejects an ARM64 module presented as x64 and does not accept x86, ARM64EC, or ARM64X as those supported package architectures. |
| Gate boundary | The PE check does not validate the complete optional header/DLL characteristics, inspect imports, resolve runtime dependencies, or load the module. Its docstring and manifest explicitly limit it to architecture/header/package integrity. `tests/python/test_package_prealpha.py:162–181` deliberately creates nonrunnable header fixtures. Passing that gate cannot justify a Windows runtime or DAW claim. |
| Installed guide | `docs/PREALPHA.md` correctly requires complete bundles, matching OS/CPU, rescan, and preserving resources. Its common and per-user Windows locations agree with the pinned SDK's `module_win32.cpp:557–586`. It explicitly disclaims named-DAW and minimum-OS certification. The concrete omission is the runtime prerequisite above, not a claim that Windows editor interaction was already verified. |

## Inspection record and handoff

Actual work comprised read-only `cat`, `rg -n`, and `nl -ba`/`sed -n` inspection
of the paths above; read-only Python SHA-256 calculations; and retrieval of
official Microsoft and CMake documentation on 2026-12-01. A requested historical
report filename was absent; no conclusion relies on it. No tests were run or
reported passed. No production source, Git state, SDK contents, or project state
was modified. The only created file is this report.

Key project bytes at review time:

| Path | SHA-256 |
| --- | --- |
| `cmake/Vst3.cmake` | `b89e14e36bb67a23ebb3f5032ac2801c8cbeab5191c47338f910b79c4a12b0e0` |
| `CMakeLists.txt` | `aa7d1e9f2db5686323e60de4e95ebfd3f9e5fcdddd5364569e160164175771e8` |
| `tools/build_prealpha.py` | `dad7a34dc26e6e0fc8ebb1631883c051d500273799538f6f21f7857d48aaf07e` |
| `tools/package_prealpha.py` | `78bf4a210fa69997fad93251bff747476cf53220ff2ce91ebf0313aa1bd1ac05` |
| `docs/PREALPHA.md` | `efc6f3a4b26a50e5b6473629a73881495e1d4933c24c6175914226d50011931f` |
| SDK `cmake/modules/SMTG_PlatformToolset.cmake` | `57f94d9fc125aae7b1e5c790a62a740ec7d843c485251761cea008cc5c6d6ef2` |
| SDK `cmake/modules/SMTG_AddSMTGLibrary.cmake` | `e6da26fa124a9a37aeab28738863bbfadc1ffd740d27cd150533e52e7a81875b` |
| SDK `cmake/modules/SMTG_ConfigureCmakeGenerator.cmake` | `a0b66e923bf1380adffa0a5ad00fc00c2573edf882a315b9552ee7e9fa3e8a41` |

**Next actionable step:** integrate the Windows runtime instructions and resolve
the Ninja support claim, then retain native Windows evidence for the exact
package: compiler identity, PE imports, SDK/module/resource validation, and a
load on the intended destination environment. Preserve the separate editor,
DAW, OS-baseline, physical-calibration and release gates.
