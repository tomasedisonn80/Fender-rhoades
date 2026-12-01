# Agent 037 — Windows core CI evidence

## Result and scope

**Verified retained Windows x64 core evidence: 204/204 CTests passed**, with zero CTest failures, disabled tests or skips. One passing test contains a skipped filesystem subcheck, recorded below. This was an in-place archive review; no build or test was rerun, no archive member was extracted, and no Git or canonical-state operation was performed.

Input: `docs/validation/prealpha-20261201/ci-36512d6/foundation-cpp-Windows-X64.zip`.

## Artifact and source binding

| Item | Verified observation |
| --- | --- |
| Archive size | 384,143 bytes; 221 members, including 204 empty CTest stamp files |
| Archive SHA-256 | `ce6aef6d35649aa08aa0cf581744fc0909bd5506e7f5b7b24bab84a25ce1dad8` — matches the supplied GitHub artifact digest |
| Embedded workflow | Foundation CI; repository `tomasedisonn80/Fender-rhoades`; job key `cpp`; run `46717637329`, attempt `1`, event `push` |
| Commit / expected commit / workflow SHA | All `36512d6e846c679173dc825648ae6a5ab729acb2` in both metadata snapshots |
| Recorded tree | `11ae9404c30d936feeda0175fbb98434fe3f978c` in both snapshots |
| Source manifest | 1,808 regular-file records, identical before and after |
| Recomputed manifest SHA-256 | `84ffe14b318f154b43c0ad0db488d7e6d2e89a5cd05bad7e5fc306e6b2bdb6a3` — matches both recorded values |
| Before snapshot SHA-256 | `208b256ae2aa86c104406e0957130723987e98165d51b37955646f581c34c797` — matches `metadata-after.json.before_snapshot_sha256` |
| Source cleanliness | Both snapshots report `tracked_clean=true`, empty tracked status, `valid=true`, and no errors |
| Capture interval | `2026-12-01T18:41:27.266312+00:00` to `2026-12-01T18:42:53.048581+00:00` |

The supplied retrieval attribution is artifact **15525226494** and numeric job **142894006908**. Those numeric IDs are not embedded in this ZIP; this review confirms the supplied artifact digest and embedded run identity, and does not independently query GitHub. Retain the integrator's retrieval record for that external ID mapping.

“Clean” is the capture tool's tracked-source check, which excludes untracked files and ignores submodule status. The archive retains file hashes rather than source contents. This review therefore confirms internal source binding, not an independent reconstruction of the Git tree. The current workflow, capture tool and root CMake file hashes were also checked against their recorded source entries and matched.

## Recorded execution

All four command records have `status=completed`, command return code 0, wrapper return code 0, and matching archived log byte lengths and SHA-256 digests.

| Record | Elapsed | Command / wrapper exit | Log binding |
| --- | --- | --- | --- |
| configure | 18.344 s | 0 / 0 | matches |
| build | 52.641 s | 0 / 0 | matches |
| ctest-inventory | 0.203 s | 0 / 0 | matches |
| ctest | 10.047 s | 0 / 0 | matches |

Recorded commands:

```text
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel 2
ctest --test-dir build -C Release --output-on-failure --no-tests=error --show-only=json-v1
ctest --test-dir build -C Release --output-on-failure --no-tests=error --output-log D:\a\Fender-rhoades\Fender-rhoades\ci-evidence\ctest-output.log --output-junit D:\a\Fender-rhoades\Fender-rhoades\ci-evidence\ctest-junit.xml
```

The retained toolchain is Windows/AMD64, 64-bit, runner image `win25-vs2026` version `20261123.321.1`, Visual Studio 18 2026, MSVC `19.52.37029.0` for x64, CMake/CTest `4.5.0`, and Python `3.11.9`. Build output records MSBuild `18.12.3-1.26559.12+8df097b6f`. Configure warns that `CMAKE_BUILD_TYPE` is unused by the multi-configuration generator; the build and CTest explicitly select Release, and inventory executable paths use `build/Release/`.

The archived `CMakeCache.txt` matches the metadata digest. Three compiler/system `.cmake` files have hashes in metadata but are not included in this ZIP, so their bytes could not be rehashed here; compiler identity is also present in the retained configure log.

## Counts, subchecks and coverage boundary

- Inventory and JUnit have exactly the same ordered 204 unique test names. Every JUnit case has `status=run`; there are no failure, error or skipped elements. JUnit reports `tests=204`, `failures=0`, `disabled=0`, `skipped=0`.
- The console CTest log contains 204 passed result lines; `LastTest.log` contains 204 `Test Passed.` results. The console summary reports 204 passed and 10.02 seconds total real test time. The stamp files are supporting output, not another 204 tests.
- `cli.filtered_render` passes while reporting **“SKIP read-only-directory rejection: current account can write there.”** Preserve this internal coverage limit even though CTest's skipped count is zero.
- `expression_state.floating_point_modes` reports **16 executed, 0 skipped**, with 24,195 always-active checks. A “skip” word in this output does not indicate an omitted mode.
- The cache explicitly has `RHODES_BUILD_VST3=OFF`, `RHODES_ENABLE_SANITIZERS=OFF`, and `BUILD_TESTING=ON`. Both snapshots have `sdk=null` and `bundles=[]`. `RHODES_BUILD_VST3_EDITOR=ON` is an option value under a disabled VST3 build, not evidence of native editor construction or execution.
- Plugin-state, photo-geometry, key-highlight, editor-audition, front-panel, expression, MIDI and control unit tests belong to this core suite. They do not establish a loaded Windows VST3 module, SDK validator success, native editor lifecycle, starter-preset recall through a module, package installation, named-DAW operation, audio-device deadlines, or measured Rhodes fidelity. No executable or VST3 bundle is retained in this ZIP.

## Review operations and handoff

Read repository essentials and the capture/workflow implementation. Ran inline `python3` inspection with `zipfile.ZipFile.read`, `testzip`, JSON parsing, `hashlib.sha256`, and `xml.etree.ElementTree`, plus bounded `rg` and text reads. ZIP CRC verification returned no corrupt member; no duplicate or unsafe member paths were found. Recomputed all four command-log bindings, the source-manifest digest, the before-snapshot binding, the archived cache binding, and independent test counts. The final assertion-based inspection completed successfully without executing the archived commands.

Additional retained-member SHA-256 values:

- `ci-evidence/metadata-after.json`: `2a0da99f7c159d7b9eed043b516adcd57eeee82447897595fe1cd66c7c5bdb80`
- `ci-evidence/ctest-junit.xml`: `9649067bd58f5b2b24febd759fc091b8e42b98b58e6e63b4fd916088c7e96dcd`

**Next action:** use this evidence for the Windows core build/test row at the recorded commit, including the read-only-directory subcheck limit. Keep Windows VST3/package/DAW conclusions tied to their own artifacts. No implementation fix is indicated by this core artifact review.

Changed path: `docs/agents/prealpha-20261201/037-windows-core-evidence.md` only.
