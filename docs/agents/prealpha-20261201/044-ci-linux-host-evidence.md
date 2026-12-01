# Agent 044 — Linux CI host evidence

Date: 2026-12-01. Bounded HOST-005 review; only this report was written. Read
the operating contract, project context, relevant workflow/CMake/helper sources,
and retained evidence using `rg`, source reads, and Python standard-library
ZIP/TAR, JSON, XML and SHA-256 inspection. No tests, builds, Git/state writes,
workflow actions or nested agents were performed.

## Observed result and exact inventory

Inspected `build/prealpha-ci-36512d6/vst3-diagnostics-Linux-X64.zip`:
6,135,086 bytes; SHA-256
`89362b0c29f0c9bd6111b2b852524e3112c9e34cf1cfab5ffe9982a17b4bba52`.
It matches the [retained artifact mapping](../../validation/prealpha-20261201/ci-36512d6/vst3-artifacts-observed-1.json):
run **46717637325**, artifact **15526951199**, source
**36512d6e846c679173dc825648ae6a5ab729acb2**.

`ci-evidence/ctest-junit.xml` and `ctest-inventory.json` contain the identical
371-name set; the CTest command and build return codes are zero.

| Evidence | Tests | Failures/errors | Skips/disabled |
| --- | ---: | ---: | ---: |
| Linux VST3 CI | 371 | 0 | 0 |
| Retained successful local helper run | 577 | 0 | 0 |
| Local names beginning `vst3.` | 370 | 0 | 0 |
| Local names excluded by CI's `^vst3\.` filter | 207 | 0 | 0 |

The [successful local archive](../../validation/prealpha-20261201/linux-prealpha-build-20261201.tar.gz)
contains run `20261201T181941693945Z-9ff8a852`. Its 370 VST3 names all recur in CI;
the sole additional CI name is `vst3.legacy_unity_comparison`.
[CMake](../../../cmake/Vst3.cmake) registers that test only when a baseline bundle
root is supplied. Both sets include three SDK validators, three module-metadata
validators, loaded starter presets and Linux editor cases. Many other VST3
fixtures compile processor/controller sources directly; **371 is not a count
of independently loaded-module tests**. Matching names does not merge the
local working-tree evidence with this committed CI source.

## Legacy comparison and binding

The retained comparison report records 72 fixtures, 216 valid loaded processes,
144/144 exact baseline/current pairs, 36/36 exact dense-partition groups and
608,256 paired stereo frames. All pair records assert exact sample bytes and
metadata/state. Coverage spans three variants, binary32/64, 48/192 kHz, three
partitions and dense/sparse gain workloads, with default and explicit-unity
candidate modes against baseline `6c91dab00855b67a559e92edb79ae49e567be469`.
Independently checked all **649 raw-manifest entries**: no size/hash mismatch.

Before/after metadata is valid, error-free and binds the expected clean commit;
all 1,808 source inventory records are unchanged. SDK and five required
submodules remain pinned, clean and unchanged. Baseline/candidate use GNU
15.2.0, Release and Unix Makefiles; toolchain comparison passes. All six native
module hashes agree between the legacy report and final metadata. Reviewed
workflow, CMake, comparator and packager bytes match the CI source fingerprints.

## Package gate and applicability

The [workflow](../../../.github/workflows/vst3.yml) runs packaging and bundle
upload after successful host tests; diagnostics upload uses `always()`.
The [packager](../../../tools/package_prealpha.py) checks complete bundles,
identities, resources/notices, presets, ELF architecture, executable modes and
archive integrity. It does not execute plug-ins. Final diagnostic metadata
precedes packaging, so it alone cannot establish package success; package
inspection belongs to the separate assigned review. These results establish
the recorded Linux engineering checks, not named-DAW operation, device
audibility, physical fidelity or other-platform results. Next: bind the
separately inspected package to these candidate module hashes.
