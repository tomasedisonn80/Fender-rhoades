# Agent 013 — Independent pre-alpha delivery pipeline review

Date: 2026-12-01. Bounded read-only review under the integrator's HOST-005
assignment. The only written file is this new immutable report. No implementation
edit, Git command, task/state operation, native build, test-suite rerun, or nested
agent was performed.

## Decision and reviewed scope

**Changes requested.** The default macOS packaging path has a plist-type
mismatch; a retained custom-output cache can break the connection between tested
and packaged modules; and the helper accepts generator/architecture combinations
that the pinned SDK's output rules do not support as presently integrated.

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, canonical
state revision 53, the helper and packager, relevant focused tests and prior
008/009/010 reports, the VST3 workflow, project CMake registration, CI diagnostics,
and the locally supplied SDK CMake implementation. The SDK CMake pin declared by
`cmake/Vst3.cmake` is `054c9143cbb8d47fc4694e473f2ee3b4d951a8f5`.
This review does not independently attest Git checkout cleanliness.

## Findings

### P1 — Default macOS build output conflicts with the new plist gate

`tools/package_prealpha.py:237–240` requires `CFBundlePackageType == BNDL`.
The workflow explicitly selects Unix Makefiles on macOS
(`.github/workflows/vst3.yml:50–53`), as does the helper by default
(`tools/build_prealpha.py:108–109`). But the repository supplies only a bundle
identifier/company to `smtg_target_set_bundle` (`cmake/Vst3.cmake:129–131`),
and the pinned `SMTG_Bundle.cmake:80–126` places its plist customization inside
Xcode-only branches. `SMTG_AddSMTGLibrary.cmake:303–335` sets `BUNDLE` and the
extension/output paths without supplying another plist template.

CMake's `CreateCFBundle` calls `GenerateAppleInfoPList`, whose default template is
`MacOSXBundleInfo.plist.in`; that template hard-codes `APPL`. This was cross-checked
against the local CMake 4.5 template and its parsed package-type value, and the
[upstream CFBundle generation source](https://fuchsia.googlesource.com/third_party/cmake/+/refs/tags/v3.31.0/Source/cmOSXBundleGenerator.cxx)
and [upstream plist generation source](https://fuchsia.googlesource.com/third_party/cmake/+/64f4bb57288c334acd1f1b1393e47945e38b3758/Source/cmLocalGenerator.cxx),
mirrored by Fuchsia. The pinned SDK's `again/mac/Info.plist` cited by the
packager is an example-specific file; this project does not select it.

**Consequence inferred from those code paths:** a normal non-Xcode macOS bundle
can build and pass its existing loaded checks yet fail the newly added packaging
step with `CFBundlePackageType must be BNDL`. The synthetic Darwin package
fixtures supply BNDL themselves, so their passing tests do not exercise this
build/packager integration.

**Correction:** select a project-owned plist template for every macOS plug-in
target through `MACOSX_BUNDLE_INFO_PLIST`, including BNDL, the configured
executable name and intended metadata; retain the packager's plist validation.
Verify the generated non-Xcode plist and actual native archive. No native macOS
execution is claimed here.

### P2 — Reused custom-output cache can package different modules from those tested

`tools/build_prealpha.py:110–120` accepts an existing cache after checking the
source, generator, toolchain file and generator platform. It neither rejects nor
resets `SMTG_CUSTOM_BINARY_LOCATION`. The pinned SDK explicitly honors that
cached option (`SMTG_AddSMTGLibrary.cmake:272–281`), while the helper always sends
`build_dir/VST3/Release` to the packager (`tools/build_prealpha.py:150–154`).
The project's CTests instead use `SMTG_PLUGIN_PACKAGE_PATH` from the configured
targets (`cmake/Vst3.cmake:618–623`).

A compatible reused build tree can therefore retain old default-location bundles
while its current cache builds and tests new modules at the custom location.
Packaging then reads the old default-location modules. The packager correctly
states that source metadata alone is not binary/build correspondence; its
resource, identity and header checks cannot distinguish these old binaries when
those checked inputs are unchanged. Source snapshots around the run also do not
bind the tested module path to the packaged one.

**Correction:** reject a nonempty custom-output cache before executing stages,
or derive the package input from actual configured target paths and bind those
same tested module hashes into run evidence. The narrow rejection preserves the
helper's existing fixed bundle-root contract. This is a static scenario, not a
reported executed reproduction.

### P2 — Explicit generator support exceeds the pinned SDK path/architecture rules

The helper accepts arbitrary nonempty generator names, including environment and
cache selection (`tools/build_prealpha.py:104–109`), and expressly discusses
Ninja Multi-Config (`:127–130`). Two accepted combinations have concrete
incompatibilities:

- **Linux/macOS with Ninja Multi-Config:** the SDK sets a literal
  `LIBRARY_OUTPUT_DIRECTORY` containing `CMAKE_BUILD_TYPE`, without a generator
  expression or per-configuration property on those platforms
  (`SMTG_AddSMTGLibrary.cmake:329–334, 434–438`). CMake's documented
  `LIBRARY_OUTPUT_DIRECTORY` behavior appends a configuration subdirectory for
  multi-configuration generators. Actual module output consequently gains an
  extra configuration directory that the SDK's bundle path and helper's fixed
  package root do not include.
- **Native Windows ARM64 with Ninja/NMake:** these generators do not provide
  the Visual Studio platform names used by the SDK's architecture helper. Its
  fallback maps any eight-byte pointer target to `x86_64-win`
  (`SMTG_AddSMTGLibrary.cmake:26–56`), whereas the helper/packager require the
  native ARM64 module at `Contents/arm64-win`.

**Correction:** reject these combinations with an actionable supported-generator
message before building, or fix and verify their target-property integration.
Unix Makefiles/single-configuration Ninja on Linux/macOS and the default Visual
Studio path on Windows are outside these two generator findings. Native execution
of the affected combinations was not performed.

## Accepted aspects and verification boundary

The helper executes argument arrays with `shell=False`, stops after a failed
stage, builds the default targets plus VST3 checks before unfiltered CTest,
requires a nonempty test selection, and compares project source inventories
before packaging. CI retains source/SDK/module diagnostics with `always()` while
leaving package/upload steps under normal success gating. The diagnostic wrapper
propagates child failures, and before/after metadata mismatches return failure.
The registered `vst3.starter_presets` test is included by CI's VST3 test selection.

For default output settings, the selected Release roots and normal Linux/Windows
architecture directory mappings agree with the SDK. The package manifest's
source-versus-binary provenance limitation is explicit. Header validation and
archive integrity are not represented as plug-in execution, signing, a named-DAW
result, fidelity evidence, or release authorization.

The integrator's reported helper 17-test and packager 26-test successes were not
rerun. Actual review operations were source reads/searches, SHA-256 calculation,
a read-only plist parse, and primary CMake source lookup. There was no native
configure/build, CTest run, module load, archive publication or source mutation
other than this report.

## Reviewed source hashes

| File | SHA-256 |
| --- | --- |
| `tools/build_prealpha.py` | `d34d493c969f1187dd279debfa3564f150606c3724981eba2e20f5110fb56137` |
| `.github/workflows/vst3.yml` | `4f213800002f077a21a388db134317283534475858561ec2dca4b3211164d845` |
| `tools/package_prealpha.py` | `8f4696fd14019f31b8b6a4e11e3247b4903595bc8019c92dd27a84f757503880` |
| `cmake/Vst3.cmake` | `aacdbd2d4c2230065937ca9026ed1e0e500df8e9f1c9446f2ff5376b3dd6e978` |
| SDK `cmake/modules/SMTG_Bundle.cmake` | `a8825c608dda76da90b41955283e23953e519122603c7f93585874340e1a2955` |
| SDK `cmake/modules/SMTG_AddSMTGLibrary.cmake` | `e6da26fa124a9a37aeab28738863bbfadc1ffd740d27cd150533e52e7a81875b` |
| Local CMake 4.5 `Modules/MacOSXBundleInfo.plist.in` | `7b9a77a3e42769065d961cf0174b85c8f0765e48be8961e83a5d53ed8161930c` |

Next action: the integrator should assign the narrow plist and helper guards,
retain focused correction evidence, and evaluate actual platform runs separately
before accepting the delivery scope.
