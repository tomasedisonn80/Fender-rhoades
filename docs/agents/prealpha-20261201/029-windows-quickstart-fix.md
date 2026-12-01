# Agent 029 — Windows quickstart prerequisite correction

**Date:** 2026-12-01. **Assignment:** bounded HOST-005 documentation fix.
**Result:** the pre-alpha quickstart now includes the Windows x64 MSVC runtime
prerequisite and limits its Ninja recommendation to Linux/macOS.

## Exact changed files

| Path | Change |
| --- | --- |
| `docs/PREALPHA.md` | Adds the X64 Microsoft Visual C++ v14 Redistributable before plug-in scanning, links Microsoft's official downloads, and states matching architecture plus a runtime version at least as recent as the package's MSVC build tools. Qualifies `--generator Ninja` as Linux/macOS and specifies Visual Studio on Windows. |
| `docs/agents/prealpha-20261201/029-windows-quickstart-fix.md` | Adds this immutable work record. |

No other file was modified by this worker. The helper and its tests belong to
agent 030; `docs/VST3.md` and canonical state integration belong to the integrator.
This worker made no Git, task-state, or evidence-registry changes.

## Evidence and reasoning

Read the repository operating contract, overview, roadmap and current state;
HOST-005 remained in progress at state revision 53 with fidelity unvalidated.
The assigned scope did not require another task claim.

The [agent 028 source review](028-windows-runtime-review.md) identified the
runtime omission. Readback of
`/workspace/scratch/65a43d553c6e/vst3sdk/cmake/modules/SMTG_PlatformToolset.cmake`
confirmed `SMTG_USE_STATIC_CRT` defaults to `OFF` and the dynamic Release branch
adds `/MD`. The project declares CMake-module pin
`054c9143cbb8d47fc4694e473f2ee3b4d951a8f5` in `cmake/Vst3.cmake`. This is source
evidence for the documented configuration, not inspection of a Windows binary.

Microsoft's [supported Visual C++ Redistributable downloads](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/),
retrieved on 2026-12-01, requires the runtime architecture to match the
application and the runtime version to be at least as recent as the build tools.
Its current download table identifies the X64 v14 package. The guide points to
that maintained page without freezing an uninspected patch version or inferring
a minimum Windows version for this instrument.

The integrator additionally requested the Ninja qualification after agent 028's
Windows output-path finding. Readback of the agent 030 helper edit confirmed its
Windows generator branch accepts Visual Studio and rejects Ninja. This worker
changed only the matching quickstart prose and did not test the helper.

`tools/package_prealpha.py` copies `docs/PREALPHA.md` into newly produced packages
as `QUICKSTART.md`. Existing archives are not changed by this documentation edit;
the integrator must produce a new package to include the corrected instructions.

## Verification actually performed

Ran from the repository root:

```sh
python3 tools/check_docs.py
```

Result: exit code **0**, `Documentation integrity checks passed.` The checker
checks its documented local Markdown/link subset; it does not check web
availability or execute examples. The official Microsoft page was retrieved
separately. Read back both changed quickstart paragraphs and the helper's updated
Windows generator branch. No new test was needed for these documentation edits.

The read-only SHA-256 calculation retained the following source identities:

| Input or output | SHA-256 |
| --- | --- |
| `docs/PREALPHA.md` before this worker's edit | `efc6f3a4b26a50e5b6473629a73881495e1d4933c24c6175914226d50011931f` |
| `docs/PREALPHA.md` after this worker's edit | `352dcc494cc547371ea17bee0186f4c75b418ebe8310efe4c9e455a594c32f1c` |
| Agent 028 report reviewed | `159ccd0e79d384127f5e9d31fa21dc6d5f31f83335481ec9d08c942ef4a9c304` |
| SDK `SMTG_PlatformToolset.cmake` reviewed | `57f94d9fc125aae7b1e5c790a62a740ec7d843c485251761cea008cc5c6d6ef2` |

## Limits and handoff

No Windows runtime installation, configure/build, package creation, PE import
inspection, module load, editor interaction or named-DAW session was performed.
The documentation check does not establish any of those results, platform
compatibility, a minimum OS, physical calibration or release readiness.

**Next actionable step:** integrate the helper and current Windows build-guide
corrections, then include this guide in a newly verified package. Retain native
Windows compiler/runtime-import and destination-load evidence for that exact
package before making runtime or host compatibility claims.
