# Agent 086 — Windows Foundation followthrough

## Observed result

The current Windows Foundation jobs at
`3c7613540a67f7b569b5331179dd533a8e332d9d` passed. The integrator's one
unchanged retry of the earlier `8ca56c4` compiler failure also passed. The
original failure remains retained; this observation does not identify its cause.

| Source / run / attempt | Job | Actual outcome |
| --- | --- | --- |
| `8ca56c4` / `46728350584` / 1 | `142932500957` | Build failed with MSVC C1001; CTest did not run |
| `8ca56c4` / `46728350584` / 2 | `142947785107` | Build passed; 204/204 CTests passed |
| `3c76135` / `46732361498` / 1 | `142946914669` | Build passed; 204/204 CTests passed |
| `3c76135` / `46732361498` / 1 | `142946915049` | Contract gates and Python suite passed: 1,065 total, 993 successful, 72 skipped |

## Source and compiler comparison

All four artifacts have valid, clean tracked-source snapshots with identical
before/after source objects and correctly bound before-snapshot hashes. The
failed run and its retry have the same complete 1,881-file source manifest,
SHA-256 `ba4bb63b86a2437f81acfa0efc532d9baab35490f35d6d0ab8effc1acbd22dd3`.
Both new-commit jobs have 1,888 files with source-manifest SHA-256
`c0f0e5de88bfa69d8363d9512938878ad2382160ddd1f8da8eb403b98ae6ced9`.
Every recorded path, Git mode and object ID matches its actual committed tree.
This verifies source binding; the diagnostic ZIPs contain hashes, not full source
copies or compiled executables.

All three core runs have identical recorded CMake/build-derived settings and
identical configure/build command arrays. Their toolchain is MSVC
`19.52.37029.0`, Visual Studio 18 2026, CMake/CTest `4.5.0`, Windows image
`20261123.321.1`, and Python `3.11.9`. `RHODES_BUILD_VST3=OFF` in each cache.
The new CMake lines are guarded by Apple/VST3 conditions and do not enter this
core build. The highlight test and its headers are unchanged; the existing
`/constexpr:steps1000000` setting was not increased.

The unchanged retry establishes that C1001 was not reproduced on that attempt.
It does not establish a compiler fix, diagnose a transient resource condition,
or justify changing optimization, warning policy or the constexpr budget.

## Counts and explicit limits

Both successful core artifacts have exactly 204 unique, matching inventory and
JUnit cases, zero JUnit failures/disabled/skipped cases, and 204 `LastTest.log`
passes. Both retain the internal `cli.filtered_render` subcheck skip:
“SKIP read-only-directory rejection: current account can write there.”

The Python log contains all 1,065 test starts and reports 142.948 seconds,
`OK (skipped=72)`. Skips comprise 50 optional NumPy/SciPy checks, one optional
Pillow check and 21 platform/filesystem capability checks.

| Targeted Python module | Successful | Skipped |
| --- | ---: | ---: |
| Build helper | 23 | 0 |
| Package builder | 35 | 9 |
| Starter presets | 12 | 1 |
| MIDI demo | 7 | 1 |
| Pre-alpha campaign | 23 | 1 |

These Foundation observations do not establish loaded Windows VST3 execution,
native editor attachment, named-DAW operation, audio-device deadlines, signing or
measured fidelity. Those need their separate source-bound evidence.

## Retention and procedure

The [retrieval mapping](../../validation/prealpha-20261201/ci-3c76135/windows-foundation/artifact-mapping.json)
records the four public artifact IDs and API digests. Downloads matched those
digests and byte counts. Read-only analysis checked ZIP CRCs and paths, snapshot
and command/log hashes, Git-tree objects, CTest inventory/JUnit/LastTest agreement,
and Python counts. The initial analysis parser rejected CRLF-anchored summary
text; using `splitlines()` for parsing resolved that inspection error without
changing retained bytes. No archived test command was rerun by this worker.

The [raw archive](../../validation/prealpha-20261201/ci-3c76135/windows-foundation/windows-foundation-raw.tar.xz)
retains every decoded file from all four original ZIPs plus four decoded GitHub
job logs and an exhaustive inventory: 503 members, 247,780 compressed bytes,
SHA-256 `38f7157b6a4a33a5ad23415027937f42164ceb8947e86e2f95aab14c91f0c794`.
Every retained payload was read back and byte-compared. Original ZIP container
metadata is not reconstructed. The [structured review](../../validation/prealpha-20261201/ci-3c76135/windows-foundation/review.json)
preserves complete comparisons and hashes. No signed download URL was saved.

Only this report and the assigned evidence were written. No production source,
compiler flags, tests, Git state or canonical project state were changed.
