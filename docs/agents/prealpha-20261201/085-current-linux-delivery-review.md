# Agent 085 — Current Linux CI delivery and evidence

**Result: Pass within the recorded Linux x86_64 development scope.** This is an
independent inspection of the actual artifacts from source
`8ca56c496dbad166de5d988557baaf81004caf99`, VST3 workflow **46728350588**, attempt
**1**, Linux job **142932501057**. It does not apply later native-platform fixes
to these frozen artifacts or declare the whole cross-platform workflow green.

## Acquisition and source binding

The [observed public artifact mapping](../../validation/prealpha-20261201/ci-8ca56c4/linux-artifacts-observed-1.json)
records install artifact **15533461854** and diagnostics artifact **15533078176**.
Both downloaded ZIPs match the API's byte lengths and SHA-256 digests exactly;
all member CRCs pass. Originals are in ignored `build/prealpha-ci-8ca56c4/`.
No temporary download URL is retained in repository evidence.

| Object | Bytes | SHA-256 |
|---|---:|---|
| Install ZIP | 8,007,793 | `fed7d76ebb9e4d291e2944d3ea96a3fc01d29092df552c3d4b409bb0d299d173` |
| Inner install TAR.GZ | 7,982,139 | `fda25855ec57df7715b40d26a5e54169cc68ebcb2f15dbc9f34a0ce0fb646a99` |
| Diagnostics ZIP | 6,147,316 | `c721e810ec34833986d56f402f2c019d97e21ba88e0ddd910e28b63d6c2bf5e1` |

Before/after diagnostics are valid, error-free, clean, and identical for project,
legacy source and all six SDK checkouts. Project tree is
`e214ec13950b282c1846575b3b600a832cdec4a9`; its **1,881-file** inventory digest is
`ba4bb63b86a2437f81acfa0efc532d9baab35490f35d6d0ab8effc1acbd22dd3`.
I independently matched every entry's Git object, mode, byte length and SHA-256
against that exact committed tree, rather than the changing working directory.
All recorded inventory digests and the after-to-before snapshot hash also match.

Every retained command record reports completion and zero command/wrapper exit
codes; its raw log length and hash were recomputed. Actual native build commands,
toolchain comparison, module inventories and subsequent tests provide the build
binding that packaging metadata alone expressly does not establish. The runner
records Ubuntu 26 image `20261122.9.1`, GNU **15.2.0**, CMake **4.5.1**, and Python
**3.11.18**, using Release/Unix Makefiles. This is not a minimum-distro guarantee.

## Executed verification

JUnit records **371 distinct VST3 cases**, all run and passed, zero CTest failures,
disabled cases or skips. This workflow selected `^vst3\.`; it is not a fresh core
test result. The complete LastTest log records **47 passes per SDK validator**,
all three module-info validators, **13** native photo lifecycle cases, including
the repaired reopen case, and starter-preset loading with **18 files × two sample
formats, 36 cases, 324 rejections, 2,520 callbacks and 608,256 compared samples**.
Three **internal comma-decimal locale subchecks were skipped** because no candidate
locale was installed; the zero CTest-skip count does not hide that qualification.

The retained legacy run compares against fixed source
`6c91dab00855b67a559e92edb79ae49e567be469`: **72 fixtures, 216 valid captures,
144 exact baseline/current pairs, 36 dense partition groups, and 608,256 paired
stereo frames**. All **649** raw-manifest entries were rehashed. I also directly
compared the recorded sample-byte payloads for every one of the 144 pairs; the
manifest, report copies, capture/source identities and recorded outcomes agree.

## Install archive and preservation

The TAR contains **73 unique safe members**: **72 payload entries** plus the
embedded manifest. All payload types, modes, lengths and **54 file hashes** match;
the embedded and external manifests are identical. No links, special files,
unsafe paths, missing parents or extra entries were found. All three x86_64 ELF
modules match current CI module inventories. Every bundle file also matches the
legacy-comparison recorder's current-module inventory; photo/UI resources and
notices separately match project or SDK input hashes. Frozen processor/controller
identities and metadata categories are correct.

The package includes **18 presets**, the current quickstart and preset guides,
rights document, **812-byte original MIDI demo**, and its guide. Every packaged
source document and preset matches the exact commit. Independent preset-container
parsing checked class IDs, chunk bounds, XML and exact RHST state bytes.

The permanent [diagnostic archive](../../validation/prealpha-20261201/ci-8ca56c4/linux-diagnostics-full-8ca56c4.tar.xz)
preserves all **1,053** original payloads (**22,032,390 bytes; 588 empty**) plus
`RETENTION.json`. It is **999,096 bytes**, SHA-256
`77fd5df54f3080c6eeaa22df20a7c674ab6ad79e5a1f45890fe9123b6fc2489a`.
Every retained payload was reread and byte-compared with the ZIP. Container-level
ZIP metadata is described, not recreated. The [inspection summary](../../validation/prealpha-20261201/ci-8ca56c4/linux-delivery-inspection-8ca56c4.json)
and retained install manifest/checksum preserve the remaining exact identities.

## Method and limits

Read operating/state/roadmap instructions and prior package/retention reviews;
project validation and generated-state checks passed. The retained
`linux-delivery-inspection.py` exited zero after exhaustive inspection and
create-only retention. An initial audit-script lookup used the wrong SDK location
for RapidJSON's notice; correcting it to the observed VSTGUI path resolved that
inspection error without changing any artifact. No build, CTest, module execution,
installation, DAW session, listening, audio-device timing, Git mutation or canonical
state update was performed by this worker. Physical fidelity and release rights
remain unvalidated. The integrator may register these source-bound results and
deliver this exact Linux artifact with its stated platform limits.
