# Agent 046 — Downloaded Linux CI package review

**Date:** 2026-12-01. **Assignment:** independent, bounded HOST-005 review of
the actual downloaded Linux CI install artifact and its accompanying diagnostics.
**Result:** archive integrity, complete bundle inventory, preset containers and
source/module hash linkage pass. The frozen package retains the older guide
wording described below; this review does not transfer later documentation fixes
into that archive.

## Exact artifacts and provenance

The authoritative mapping for this review is
[the observed VST3 artifact inventory](../../validation/prealpha-20261201/ci-36512d6/vst3-artifacts-observed-1.json).
It identifies repository `tomasedisonn80/Fender-rhoades`, source commit
`36512d6e846c679173dc825648ae6a5ab729acb2`, workflow run **46717637325**, attempt
**1**. The downloaded install artifact is ID **15527085916**; the Linux diagnostics
artifact is ID **15526951199**. Both observed ZIP sizes and digests match the
mapping exactly.

| Object inspected | Bytes | Independently computed SHA-256 |
| --- | ---: | --- |
| `build/prealpha-ci-36512d6/experimental-vst3-Linux-X64.zip` | 8,003,698 | `81568589760113822c5e5f40c52279dd7e137ea947c0598db803773eb73513a8` |
| Inner install `.tar.gz` | 7,978,594 | `752d2fa1190d7952e22fd0c025f6c8332314212e518cfc1a09ed108d454fe718` |
| External manifest and identical inner `MANIFEST.json` | 24,088 | `3a678d7a900a11908525f31eea68adf06c359156ee9c3e6502db35da679b9c51` |
| `build/prealpha-ci-36512d6/vst3-diagnostics-Linux-X64.zip` | 6,135,086 | `89362b0c29f0c9bd6111b2b852524e3112c9e34cf1cfab5ffe9982a17b4bba52` |

The exact inner package filename is
`experimental-vst3-Linux-X64-36512d6e846c679173dc825648ae6a5ab729acb2-46717637325-1.tar.gz`.
Its `.sha256` sidecar contains that exact filename and the computed inner digest
above. The external manifest has the same stem followed by `.manifest.json`.
The outer ZIP contains exactly those three regular files, each mode `0644`.

## Archive structure, complete contents and permissions

Both ZIPs passed a full CRC scan using `zipfile.ZipFile.testzip()`; their entry
counts are **3** and **1,051**, respectively. Their member names are unique,
relative, free of traversal components, backslashes and drive separators; no
encrypted or nonregular/nondirectory entries were found.

The inner TAR contains **70 members: 17 directories and 53 regular files**.
The manifest inventories **69 payload entries**, deliberately excluding its own
`MANIFEST.json`; its stated scope explains this exclusion. There are no missing
or extra entries, duplicate names, symbolic/hard links, special files or unsafe
paths. Every nonroot parent is an explicitly present directory. Every one of the
69 entries matches its recorded type, size and permission mode, and all **52
inventoried regular-file SHA-256 values** match the actual bytes. The remaining
regular file, `MANIFEST.json`, matches the external manifest byte for byte.

Permissions are **17 directories at `0755`, 47 regular files at `0644`, and six
regular files at `0755`**. No entry has setuid/setgid/sticky bits or group/world
write permissions. The executable regular files are the three shared modules
and three `miniz-LICENSE.txt` copies; the latter are discussed below.

Each bundle has a complete `Contents/x86_64-linux/<name>.so` and these **nine
Resources files**: `moduleinfo.json`, `rhodes-suitcase.png`,
`rhodes-suitcase.uidesc`, `THIRD_PARTY_NOTICES.md`, `LICENSE.txt`,
`VSTGUI-LICENSE.txt`, `RapidJSON-LICENSE.txt`, `miniz-LICENSE.txt`, and
`Expat-LICENSE.txt`. All eight nongenerated resources in each bundle match a
corresponding source or SDK file's byte count and hash in the diagnostic snapshot.
The notices, image and UI description are therefore present and byte-bound to
the recorded inputs. This is a content/provenance check, not a new rights grant.

| Complete bundle | Module bytes | Module SHA-256 |
| --- | ---: | --- |
| `RhodesResearch.vst3` | 3,528,576 | `afb29360ef8de98d6f677dce573526e6e9541e319f92d22b28b107aaf4ace3fe` |
| `RhodesResearchFiltered.vst3` | 3,540,864 | `5de4838cd312ef9f72b66b7b41d30e547ce2d54132d3f40914674ee7eba1ba66` |
| `RhodesResearchQuadrature.vst3` | 3,536,768 | `4f2d960c01cac77d51667e60850b1e2ec5ecb7f055f64b7b0578f51c1271aa22` |

All three module headers identify **64-bit little-endian ELF, ET_DYN (3),
EM_X86_64 (62), version 1**, and their TAR mode is `0755`. Each generated
`moduleinfo.json` has the expected bundle name, instrument/synth category and
the exact two frozen processor/controller class IDs. These SDK-generated files
use trailing commas; the inspection removed only trailing commas for the
independent metadata parse, without changing archive bytes.

## Starter presets, guides and rights

The package contains exactly **18 `.vstpreset` files**, six each under `Direct`,
`Filtered` and `Quadrature`: Init, Warm Comp, Bright Bell, Mellow, Slow Pan and
Gentle Pulse. The bank manifest has exactly those paths and its declared count
is 18. Every preset's bytes and SHA-256 match both the bank manifest and the
diagnostic source snapshot; the packaged bank manifest itself also matches
that source snapshot.

Independent binary parsing verified the `VST3` magic, container version 1,
variant-specific ASCII processor ID, final `List` table, exactly `Comp` and
`Info` chunks, valid bounded nonoverlapping chunk ranges with no gaps or trailing
bytes, parseable XML metadata, and exact component-state equality to each
manifest `state_hex`. The RHST model IDs are **1/2/3** for the corresponding
variants. The three Init files contain **16-byte version-1** states, and the
other fifteen files contain **40-byte version-3** states. No presets were loaded
or regenerated during this review.

All three top-level guide/rights files are present, readable, mode `0644`, and
match the diagnostic snapshot of the packaged revision:

| Packaged file | Source snapshot path | SHA-256 |
| --- | --- | --- |
| `QUICKSTART.md` | `docs/PREALPHA.md` | `352dcc494cc547371ea17bee0186f4c75b418ebe8310efe4c9e455a594c32f1c` |
| `RIGHTS.md` | `RIGHTS.md` | `b9ceeec2a73487a305be1c0fb579a52ec3b25efd81301983f53d08b3f16562af` |
| `presets/README.md` | `presets/README.md` | `79590e9d8ba7b4a034498687c406477d50f2cbd515ae8ab142f7bcbc9207e345` |

The quickstart explains the outer ZIP/inner TAR layers, complete bundle copying,
platform scan paths, first MIDI note, controls, preset import and scope limits.
The included rights document preserves the unresolved project license and
release prerequisites. No public-release authorization is inferred here.

## Linkage to the actual CI diagnostics

The package manifest records the expected commit and a clean packaging checkout.
All **44** of its `source.build_input_files` match the diagnostic source snapshot
by path, byte count and SHA-256. The before/after diagnostic source records are
identical: **1,808** tracked entries, clean tracked status, source tree
`11ae9404c30d936feeda0175fbb98434fe3f978c`, and source-inventory digest
`84ffe14b318f154b43c0ad0db488d7e6d2e89a5cd05bad7e5fc306e6b2bdb6a3`.
The inventory digest was recomputed from the recorded entries using the
capture tool's canonical JSON encoding. The after-snapshot's
`before_snapshot_sha256` also matches the actual before-snapshot bytes.
Both snapshots report `valid: true` with empty error lists.

All three independently hashed packaged modules match the byte counts and
hashes under the **current** diagnostic bundle root ending in
`/build/vst3/VST3/Release`. The separate legacy root and
`ci-evidence/baseline-manifest.json` describe commit
`6c91dab00855b67a559e92edb79ae49e567be469`; those are not mistaken for current
module evidence. The diagnostic ZIP does not contain the current `.so` bytes,
so this comparison links the actual packaged bytes to the CI's retained module
inventory. It does not independently reproduce the CI build.

The metadata-after capture is timestamped `2026-12-01T18:50:22.387834+00:00`;
the package manifest was created at `2026-12-01T18:50:23+00:00`. These timestamps
and source hashes define this report's scope.

## Concrete findings and next action

1. **No missing-file, hash, class-identity, preset-container or architecture
   defect was found** in this downloaded Linux package.
2. **Frozen documentation issue:** the ringing-note troubleshooting row still
   says to lower Expression for immediate silence. A positive Expression value
   attenuates; the precise instruction is Expression `0x` or track mute.
   The archived preset guide also lacks the later explicit manual-entry defaults
   for Expression, Sustain and inactive Intensity/Speed. These are limitations
   of the guides actually included at `36512d6`, not a new failure of current
   working-tree documentation. [Agent 035's later report](035-firstplay-precision-fix.md)
   records the corrections and explicitly requires a new package to include
   them. Both packaged guides match their own recorded source snapshot exactly.
3. **Nonblocking permission hygiene:** all three `miniz-LICENSE.txt` files have
   executable mode `0755`. The pinned VSTGUI diagnostic inventory itself records
   `vstgui/thirdparty/miniz/LICENSE` as Git mode `100755`, and the bytes match;
   this is inherited upstream mode, not an unexplained archive mutation. A
   future packaging change could normalize copied text notices to `0644` while
   preserving their bytes, but this review makes no such change.

**Next action:** retain the exact ZIP/TAR hashes above with the current-module
CI evidence. Include the corrected first-play guides in the next package and
identify that new archive by its own source and checksum. This archive remains
an honestly source-bound package of its earlier revision.

## Work actually performed and limits

Read the agent contract, README, live state, roadmap, relevant packaging and
diagnostic code, artifact mapping, archived guides/notices and agent 035 report.
Executed read-only inline Python 3 inspection with `hashlib`, `zipfile`,
`tarfile` over `io.BytesIO`, `json`, `struct`, and `xml.etree.ElementTree`;
the final exhaustive assertion pass exited **0** and printed
`ALL_INDEPENDENT_ARCHIVE_ASSERTIONS_PASSED`. `TarFile.extractfile()` was used
only to read member streams in memory; no member was extracted to a filesystem.

No installation, module execution, build, CTest, preset regeneration, named-DAW
session, listening test, Git operation or canonical task-state update was run.
No nested workers were used. This report is the only path written by this worker:
`docs/agents/prealpha-20261201/046-linux-ci-package-review.md`.
