# Agent 052 — Windows module runtime imports

**Date:** 2026-12-01. **Result:** the actual packaged modules are x64 DLLs with
dynamic Microsoft C/C++ runtime imports. The runtime prerequisite in
[PREALPHA.md](../../PREALPHA.md#2-install-and-scan) and archived `QUICKSTART.md`
agrees with these binaries. No additional bundle-file omission was found within
this inspection; destination loading remains untested.

## Inputs and observed identity

Read `build/prealpha-ci-36512d6/experimental-vst3-Windows-X64.zip` (SHA-256
`0c71b35c8aa99c7835ff0e3269d00f7b67ed55c2a29ccd46205bc982ee03925b`). Its inner
tar SHA-256 is `73f15b32e65bfd90a61af31d9bd8126cdc52adc2712511eb17e876d9abf583b9`.
Each module is `<name>.vst3/Contents/x86_64-win/<name>.vst3`:

| Name | Bytes | Module SHA-256 |
| --- | ---: | --- |
| RhodesResearch | 5,182,976 | `00c6eadc3eda5e3e4cec1ed9611b1ccc98c7b8d58a5ea72ff3e72d651d2ac454` |
| RhodesResearchFiltered | 5,192,704 | `28bfb1773938005df81ba0c1a1a0c259039289c6d9ee9ac19dbbef2bbc8cc266` |
| RhodesResearchQuadrature | 5,192,192 | `d4911632f739953459761201b6cd69e7fbf4171622af9bb605da2f4d90a06eb6` |

All three have PE machine `0x8664`, PE32+ magic `0x20b`, characteristics `0x2022`
(including DLL), linker version **14.52**, identical **25 direct DLL imports**,
and an empty delay-import directory. `objdump` identifies `pei-x86-64`.

## Complete direct-import inventory

| Group | DLL names, identical across all three |
| --- | --- |
| Microsoft C++ runtime (4) | `MSVCP140.dll`, `MSVCP140_CODECVT_IDS.dll`, `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll` |
| Universal CRT API sets (9) | `api-ms-win-crt-<group>-l1-1-0.dll`, where group is **math, string, heap, stdio, convert, filesystem, utility, time, runtime** |
| Windows graphics (6) | `GDI32.dll`, `d2d1.dll`, `DWrite.dll`, `d3d11.dll`, `dwmapi.dll`, `OPENGL32.dll` |
| Windows services/UI (6) | `KERNEL32.dll`, `USER32.dll`, `SHELL32.dll`, `ole32.dll`, `SHLWAPI.dll`, `IMM32.dll` |

The diagnostics ZIP's `ci-evidence/configure.log` and
`toolchain-comparison.json` record **MSVC 19.52.37029.0**, toolset directory
**14.52.37025**, Visual Studio 18 2026, x64/Release, and
`SMTG_USE_STATIC_CRT=OFF`. This corroborates the guide's requirement for an
**X64 v14 redistributable at least as recent as the build tools**; the `140`
filenames alone do not establish an adequate redistributable version. The
package contains no separate `.dll` files, including runtime DLLs.

## Resources and limits

Every bundle contains the photo PNG, `.uidesc`, `moduleinfo.json`, notices and
five license texts. The archived `.uidesc` explicitly references
`rhodes-suitcase.png`; the binary names `rhodes-suitcase.uidesc`. The PE resource
tree contains only a 381-byte application manifest requesting `asInvoker`, so
its embedded resources do not replace these external editor files.

Direct imports are not an exhaustive runtime inventory: all modules import
`LoadLibraryA`, `GetProcAddress` and `CoCreateInstance`, and contain `Shcore.dll`
and `dcomp.dll` strings. The inspected VSTGUI `win32dll.h`,
`win32directcomposition.cpp` and `win32factory.cpp` explain dynamic loading and
WIC COM activation. These observations identify additional resolution paths,
not missing private DLLs or a proven Windows-version floor. No separate VSTGUI,
Expat or PNG DLL appears in the direct-import table.

**Method/outcome:** Python ZIP/TAR/hash/header/resource inspection and GNU
Binutils 2.44 `objdump -p` on all three modules completed successfully. Only the
three module byte streams were copied, using fixed basenames, into ignored
`build/prealpha-review052/`; no archive extraction operation or binary execution
occurred. This report is the sole source-tree change. No installation,
clean-machine load, native editor or DAW verification was performed.

**Handoff:** retain the import inventory with these artifact identities and
exercise the complete bundles on a fresh Windows destination with the documented
runtime before making deployment claims.
