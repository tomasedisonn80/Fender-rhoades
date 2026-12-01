# Agent 038 — Linux core and sanitizer CI evidence audit

Reviewed on 2026-12-01. Bounded read-only review of retained CI archives from
Foundation CI run **46717637329**, attempt **1**, source commit
**36512d6e846c679173dc825648ae6a5ab729acb2**. The recorded CI jobs executed the
builds and tests; this reviewer did not configure, compile, execute CTest, extract
archives, or modify Git or canonical project state. Only this report was written.

## Archive identity and integrity

Both SHA-256 values were recomputed from the ZIP bytes and match the supplied
expected values. Archives are under `docs/validation/prealpha-20261201/ci-36512d6/`.

| Archive | SHA-256 | Result |
|---|---|---|
| `foundation-cpp-Linux-X64.zip` | `4e2cd7dfabb5c1b470839d59ba2ff6447b90b10cca348bedb3dddfb820b45d20` | Match |
| `foundation-sanitizers-Linux-X64.zip` | `00bd719d905512e1049ad6ff4058186b070f7088f16b3b5520158e8763d71a74` | Match |

In each archive, `ci-evidence/metadata-before.json` and `metadata-after.json`
report the expected commit, a clean tracked source tree, `valid: true`, and no
errors. Their source records are identical. Both bind tree
`11ae9404c30d936feeda0175fbb98434fe3f978c` and 1,808 source entries to manifest
SHA-256 `84ffe14b318f154b43c0ad0db488d7e6d2e89a5cd05bad7e5fc306e6b2bdb6a3`.
The manifest digest, after-to-before snapshot digest, archived CMake cache digest,
and configure/build/inventory/CTest log lengths and digests were independently
checked. GitHub metadata identifies repository `tomasedisonn80/Fender-rhoades`,
`refs/heads/main`, the stated run/attempt/commit, and jobs `cpp` / `sanitizers`.

## Recorded execution and toolchain

| Recorded property | Linux core | Linux sanitizer |
|---|---|---|
| Platform | Linux x86_64, GitHub-hosted `ubuntu26` | Linux x86_64, GitHub-hosted `ubuntu26` |
| Runner image | `20261122.9.1` | `20261129.15.1` |
| C++ compiler | GNU 15.2.0, `/usr/bin/c++` | GNU 15.2.0, `/usr/bin/c++` |
| CMake / CTest | 4.5.1 / 4.5.1 | 4.5.1 / 4.5.1 |
| Configuration / generator | Release / Unix Makefiles | Debug / Ninja |
| Configure | `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release` | `cmake --preset sanitize` |
| Build | `cmake --build build --config Release --parallel 2` | `cmake --build --preset sanitize --parallel 2` |
| CTest | `ctest --test-dir build -C Release --output-on-failure --no-tests=error` | `ctest --preset sanitize --no-tests=error` |
| Test window, UTC | 18:42:02–18:42:11 | 18:42:06–18:43:14 |
| Recorded real test time | 9.47 s | 68.69 s |
| Inventory / JUnit cases / passed | 207 / 207 / 207 | 207 / 207 / 207 |
| Failures / errors / skipped / disabled | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

CTest commands also specify the retained output-log and JUnit destinations.
All four recorded commands per archive (configure, build, inventory, CTest)
completed with process and wrapper return codes zero. The 207 unique inventory
names equal the 207 unique JUnit testcase names; every JUnit status is `run`.
`LastTest.log` independently contains 207 passed and zero failed entries in each
archive. `ctest.log` and `ctest-output.log` are byte-identical. No AddressSanitizer,
LeakSanitizer, or undefined-behavior diagnostic matching the reviewed error
patterns was present in either `LastTest.log`.

## Sanitizer flags and evidence limit

The retained sanitizer cache explicitly sets `RHODES_ENABLE_SANITIZERS=ON`,
`CMAKE_BUILD_TYPE=Debug`, and `CMAKE_CXX_FLAGS_DEBUG=-g`; the core cache sets
sanitizers `OFF` and Release flags `-O3 -DNDEBUG`.

The local `CMakeLists.txt`, `CMakePresets.json`, `.github/workflows/ci.yml`, and
`tools/capture_ci_diagnostics.py` each hash-identically to their entries in both
archived source manifests. That source-bound CMake implementation adds
`-fsanitize=address,undefined -fno-omit-frame-pointer` to compilation and
`-fsanitize=address,undefined` to linking through `rhodes_target_options`.
The sanitizer preset and workflow set
`UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1`.

These are verified configured flags from the bound source and cache. The ZIPs
contain no `compile_commands.json`, `build.ninja`, `flags.make`, `link.txt`, or
compiled binaries; their build logs are nonverbose and contain no emitted
compiler command lines. Consequently this review cannot independently establish
per-target emitted flags or inspect binary instrumentation. A future CI capture
should retain verbose compile/link commands to close that narrow evidence gap.

Both builds have `RHODES_BUILD_VST3=OFF` and no SDK snapshot. Their recorded
207/207 successes support this Linux foundation suite at the specified commit;
they do not establish VST3 packaging, native DAW behavior, other platforms,
audio deadlines, or measured instrument fidelity.

## Review method and handoff

Used read-only `rg`, `cat`/`sed`, and inline Python with `zipfile`, `hashlib`,
`json`, and `xml.etree.ElementTree`; final assertions checked archive and log
bindings, unchanged source manifests, command success, and exact inventory/JUnit
agreement. No CI tests were rerun. Changed path:
`docs/agents/prealpha-20261201/038-linux-sanitizer-evidence.md` only.
Integrator may cite the two retained 207/207 results with the source binding and
sanitizer-command limitation above.
