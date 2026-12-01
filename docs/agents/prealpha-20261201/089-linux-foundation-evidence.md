# Agent 089 — Current Linux Foundation evidence

## Decision and scope

**Pass for the recorded Linux core, sanitizer and Python-contract jobs.** This
bounded HOST-005/C04 evidence review evaluates commit
`3c7613540a67f7b569b5331179dd533a8e332d9d` in
[Foundation run 46732361498](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46732361498).
It does not declare the overall cross-platform workflow green or replace the
separate loaded VST3/editor evidence. No product build or test was rerun locally.

## Source and execution binding

The [observed job/artifact mapping](../../validation/prealpha-20261201/ci-3c76135/linux-foundation/jobs-and-artifacts-observed.json)
records three terminal successful Linux jobs and their original artifact IDs,
sizes and published SHA-256 digests. All three downloaded ZIPs match those sizes
and digests and pass their ZIP CRC checks. Their six before/after snapshots are
valid, error-free and source-identical; each after snapshot correctly hashes its
own before snapshot. All record clean tracked source at the exact expected commit.

Independent `git ls-tree` and `git cat-file --batch` inspection verified every
recorded Git mode, object ID, byte length and content SHA-256 for **1,888 files**.
Tree: `e9535a801fa29eb1e0abf816c861f39b50aa0412`. Canonical source-inventory SHA-256:
`c0f0e5de88bfa69d8363d9512938878ad2382160ddd1f8da8eb403b98ae6ced9`.
The **31 recorded command wrappers** all completed with child and wrapper exit
codes zero; each command's retained log length and hash match. Both CTest
inventories match the exact executed case-name sets, and both retained CMake
caches match their metadata hashes.

## Observed results

| Linux job | Actual result | Qualifications |
|---|---|---|
| [Core, 142946914705](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46732361498/job/142946914705) | **207/207 CTests passed**, 0 failed/disabled/skipped; 9.54 seconds | One internal comma-decimal-locale subcheck skipped because no candidate locale was installed. |
| [ASan/UBSan, 142946914519](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46732361498/job/142946914519) | **207/207 CTests passed**, 0 failed/disabled/skipped; 92.67 seconds | Same internal locale skip. No sanitizer error diagnostic appears in retained test output. |
| [Contracts, 142946915087](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46732361498/job/142946915087) | **1,065 Python tests: 1,014 successful, 51 skipped**, 0 failures/errors; 46.274 seconds | Fifty skips require optional NumPy/SciPy; one photo-evidence check requires Pillow. Exact names/reasons are retained. |

The selected pre-alpha Python suites all passed without skips: build helper
**23**, packager **44**, starter presets **13**, MIDI demo **8**, campaign validator
**24**. Contract commands also passed source-state, data, documentation, campaign,
generated-coefficient and retained-evidence checks. The pre-alpha campaign check
evaluates the partial ledger committed at this revision; it is not evidence of
final 100-agent completion.

Both native jobs used GNU **15.2.0**, CMake/CTest **4.5.1** and Python **3.11.18** on
Ubuntu image `20261122.9.1` (`ubuntu26`), x86_64, kernel `7.0.0-1020-azure`, glibc
2.43. Core used Release/Unix Makefiles; sanitizer used Debug/Ninja with
`RHODES_ENABLE_SANITIZERS=ON`. The pinned CMake source applies address/undefined
instrumentation, and its sanitize preset sets
`UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1`. Both builds have VST3 disabled.

## Retention and limits

The [inspection result](../../validation/prealpha-20261201/ci-3c76135/linux-foundation/inspection-result.json)
and [reproduction script](../../validation/prealpha-20261201/ci-3c76135/linux-foundation/inspect_linux_foundation.py)
record the checks. The [lossless diagnostic archive](../../validation/prealpha-20261201/ci-3c76135/linux-foundation/linux-foundation-diagnostics-full.tar.xz)
contains all **496 original payload files**, totaling **5,198,978 bytes**, plus
`RETENTION.json`. Every payload was reread and byte-compared with its original ZIP.
Archive size: **216,852 bytes**; SHA-256:
`780f61340aa7909b94aea940a3884c17b4895569da90bd8d9539d8945511a542`.
The archive preserves payload bytes and original member metadata, not identical
ZIP-container reconstruction. No signed download URLs are retained.

This CI Python inventory differs from the earlier local 1,077-test run; neither
is substituted for the other. Passing finite synthetic tests and sanitizer
observations do not establish physical calibration, exhaustive memory safety,
device deadlines, native DAW operation, listening, or platform results outside
these three Linux jobs. Only this report and its assigned evidence paths were
written; Git and canonical task state were not changed.
