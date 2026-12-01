# Agent 096 — Final Linux native delivery

## Decision and exact scope

**Accept the recorded Linux x86_64 development package.** Actual VST3 run
`46736783778`, attempt 1, [job 142962696533](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/job/142962696533)
completed successfully at source `25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`.
This review covers that job and its install archive, not the entire platform
matrix or a later working tree. No product tests were rerun by this reviewer.

## Source, execution and compatibility binding

The [public artifact mapping](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/linux-artifacts-observed.json)
retains the terminal job steps and both artifact identities. Original downloads
in ignored `build/prealpha-ci-25f0f8a/linux-native/` match their API lengths and
digests, and all ZIP CRCs pass.

| Object | Bytes | SHA-256 |
|---|---:|---|
| Install ZIP, artifact `15536204107` | 8,007,788 | `e86ec0b99763964cdebd1809063fef675038224b44051b4ba11bcb402ff63423` |
| Inner install TAR.GZ | 7,982,134 | `f2553b52994182d47cf077bd4bb370ffd010953805a0fa00193f9574f585f2f8` |
| Diagnostics ZIP, artifact `15536258957` | 6,156,712 | `369f54b8d5d013bb82329bd8fef63247b98fb5165904dda3ccbe986ea07b83ba` |

All **1,940 project files** independently match the exact commit's Git objects,
modes, lengths and content hashes. Tree:
`79f31030bd50cec98dc53d7b3ba9d5b2e15b5b3f`; source inventory SHA-256:
`34b338b5fc899ddbab6855dae7dde83aa5d083096d6e720625750e5607025da8`.
Before/after project, legacy and SDK snapshots are valid, clean and unchanged;
all six SDK revisions match their prescribed pins. Every retained command reports
zero command/wrapper exit codes, and its complete log length and hash recheck.
Build commands, toolchain comparison, subsequent actual tests and module
inventories establish the execution binding beyond packaging provenance alone.

The runner records GNU **15.2.0**, CMake **4.5.1**, Python **3.11.18**, Ubuntu 26
image `20261122.9.1`, Release and Unix Makefiles. These are observed build details,
not a minimum supported distribution.

The [committed source comparison](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/source-delta.json)
confirms **47/48 production files** and all **22 preset/demo/guide files** are
unchanged from `3c76135`. The remaining production difference is precisely the
protected inherited-overload declaration, comment and blank line in PhotoEditor;
removing them restores the prior complete file. Separately, the verified current
module byte counts and SHA-256 values [match all three earlier `8ca56c4` modules](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/linux-module-identity-comparison.json).
Source comparison and binary identities are recorded separately from execution.

## Observed tests and install archive

JUnit contains **371 distinct VST3 cases**, all passed, with zero failed, disabled
or skipped CTest cases. This includes **13 native photo lifecycle cases**, the
reopen repair, all three SDK validators (**47 passes each**) and all three
module-info validators. Three internal comma-decimal-locale subchecks explicitly
skip because no candidate locale is installed. These are VST3 results, not a
fresh core or sanitizer result.

Actual starter-preset loading covers **18 files, 36 format cases, 324 rejection
checks, 2,520 callbacks and 608,256 compared samples**. Legacy verification against
`6c91dab00855b67a559e92edb79ae49e567be469` records **72 fixtures, 216 valid captures,
144 exact pairs, 36 dense partition groups and 608,256 paired stereo frames**.
All **649 raw-manifest files** rehash correctly, and every pair's recorded sample
bytes was directly compared.

The TAR contains **73 unique safe members**, including **72 payload entries** and
the embedded manifest. Every payload type, mode, length and all **54 file hashes**
match; embedded and external manifests are identical. No links, special files,
unsafe paths, missing parents or unexpected entries occur. All three ELF modules
and bundle files match the observed current CI inventories. Photos, UI resources,
notices and licenses match project or pinned SDK inputs. The package contains
**18 correctly identified presets**, current source-bound guides, rights notices,
the **812-byte MIDI demo** and its guide. Preset containers, chunk bounds, XML,
class identities and exact RHST component bytes were independently parsed.

## Preservation and limits

The [lossless diagnostic archive](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/linux-diagnostics-full.tar.xz)
preserves all **1,053 diagnostic payloads**, totaling **22,075,565 bytes**, plus
`RETENTION.json`. Each payload was reread and byte-compared with the original ZIP.
The archive is **1,006,548 bytes**, SHA-256
`c802f390f6fd4d398d4b0b6113250de78f376adc0be162085c2addf6b069d5e5`.
Original ZIP container metadata is described, not reconstructed. No signed URL
was saved in repository evidence.

The retained [inspection script](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/linux-delivery-inspection.py),
[command record](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/inspection-command.json)
and [structured result](../../validation/prealpha-20261201/ci-25f0f8a/linux-native/linux-delivery-inspection.json)
document the read-only analysis and create-only retention, which exited zero
using Python **3.12.16**. Operating/task checks passed before this bounded review.
Only assigned evidence and this report were written; no build, module execution,
installation, Git or canonical-state mutation occurred. Windows/macOS, Wayland,
named DAWs, listening, device deadlines, signing and physical fidelity receive no
qualification from this Linux artifact audit.
