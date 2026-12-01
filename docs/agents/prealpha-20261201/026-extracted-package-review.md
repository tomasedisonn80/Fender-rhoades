# Agent 026 — Extracted Linux pre-alpha package review

## Scope and result

Bounded independent HOST-005 review, performed on 2026-12-01. Read the operating
contract, current README, roadmap, generated project dashboard and canonical
state (revision 53), then inspected the produced package and retained helper
run. No Git command, canonical state operation, nested agent, source edit,
native test rerun, plug-in installation or user-host execution was performed.

**Result:** archive identity, complete payload inventory, safe extraction,
bundle/build correspondence and the eighteen current presets pass the checks
below. One minor packaged-document defect remains: the preset README's relative
link to the dependency inventory is absent from this archive. No contradiction
was found in the packaged quickstart's first-play or preset-loading steps.

## Frozen inputs and identities

Package under `build/prealpha-packages/`:

`rhodes-prealpha-linux-x86_64-20261201T181941693945Z-9ff8a852.tar.gz`

| Item | Observation |
| --- | --- |
| Archive size | 7,588,111 bytes |
| Archive SHA-256 | `105d64bf70f9f912769dac43d4704e1f55cfa4daa532fed43f7c0b011a5147ec` |
| External and internal manifest SHA-256 | `3e4e90807505f6c1cab41ec008a58e59ba3820187c1df92b50b3f8da8a09c62d` |
| Archive checksum sidecar SHA-256 | `a83a5ecd1f9ae3112a113948b8d3c098724823f51dc07cde63ab2fcb5a7b5010` |
| Manifest source revision | `fe5d935521368567e3bb26ca786da43c9da12245`, explicitly dirty |
| Retained helper run | `build/prealpha-vst3/prealpha-runs/20261201T181941693945Z-9ff8a852/` |
| Helper summary SHA-256 | `f38aad1aa9f747e0231af7b61c98834ace97afe9ae95c335fa0ad9a5988e3bfe` |
| Retained CTest XML SHA-256 | `3d269a59b6459154465a47b37b6a45f9e7b3200c4693aeb3796b47f0309c64d3` |

The checksum sidecar names the exact archive and contains the independently
calculated archive digest. `MANIFEST.json` inside the archive is byte-for-byte
identical to the external `.manifest.json`; both are 27,787 bytes. The manifest
correctly excludes itself from its payload hash inventory.

## Executed extraction and integrity review

Used `python3 - <<'PY'` with standard-library `tarfile`, `hashlib`, `pathlib`,
`stat`, `struct`, `json` and XML parsing. This was an independent inspection,
not another invocation of the packager or native test suite. Created the new
review directory exclusively and refused to reuse an existing directory.
Extraction was only to `build/prealpha-review026/extracted/`, using
`TarFile.extractall(..., filter="data")` after a stricter preflight that permitted
only regular files and directories.

The preflight required unique exact and case-folded names; relative canonical
POSIX paths; no parent traversal, absolute path, backslash or colon; no link
name; and no special file, set-ID/sticky or group/other-write mode. All archive
entries have UID/GID zero and timestamp zero. No path escapes the extraction
root after extraction; no symbolic or hard links occur.

| Inventory | Count |
| --- | ---: |
| Archive entries | 70 |
| Manifest payload entries | 69 |
| Regular files, including internal manifest | 53 |
| Directories | 17 |
| Complete VST3 bundles | 3 |
| Regular files per bundle | 10 |
| Starter presets | 18, six per variant |
| Symbolic links / hard links / special files | 0 / 0 / 0 |

Archive names equal the manifest entry set plus `MANIFEST.json`, with no missing
or extra payload. Every payload type, size and mode matches its manifest entry;
every regular payload SHA-256 matches both the archived and extracted bytes.
All extracted file and directory modes match the archive.

Modes are 23 entries at `0755` (17 directories, three modules and three inherited
`miniz-LICENSE.txt` files), 28 at `0644`, and 19 at `0600` (eighteen presets and
the bank manifest). Preset permissions are preserved from their source files;
the extracting user can read them, while shared-user use would require an
explicit permission adjustment. There are no unexpected writable or privileged
modes. The executable bit on the miniz notice is inherited from the build tree,
not evidence that it is a native binary.

## Complete bundles and tested-build binding

Each bundle contains its native module plus all nine resource files:
`Expat-LICENSE.txt`, `LICENSE.txt`, `RapidJSON-LICENSE.txt`,
`THIRD_PARTY_NOTICES.md`, `VSTGUI-LICENSE.txt`, `miniz-LICENSE.txt`,
`moduleinfo.json`, `rhodes-suitcase.png`, and `rhodes-suitcase.uidesc`.
The PNG header identifies 1536 by 1152 pixels; each parsed UI description's
bitmap reference resolves inside its own resources directory. The six packaged
processor/controller name and CID pairs agree with `plugins/vst3/plugin_ids.hpp`.
The SDK-generated metadata contains trailing commas, as expected for its format;
this was accommodated for the inspection rather than treated as strict JSON.

All thirty bundle files, their relative inventory and their modes match the
actual `build/prealpha-vst3/VST3/Release/` trees. Native header inspection finds
ELF64, little-endian, `ET_DYN`, `EM_X86_64` for all three modules.

| Module | Bytes | SHA-256, identical in archive, extraction and build |
| --- | ---: | --- |
| `RhodesResearch.so` | 3,204,856 | `f1a4c21b92c2091cfa4e2bdd750c987e7aef0bff9b212a3893de177b8538573b` |
| `RhodesResearchFiltered.so` | 3,217,144 | `9e643b72510f3e6e7c052ea73021a0fd315fc71ad9fb9a945de0c23baa808d37` |
| `RhodesResearchQuadrature.so` | 3,208,952 | `9bd66d2d1ea7202346d9ef1dfa30bbeca57d06e3d1f0bda960793c55424ab268` |

The retained helper summary reports all six stages passed with return code zero,
including CTest followed by packaging from that exact `VST3/Release` directory.
Independent XML inspection finds **577 run test cases, zero failures, errors,
skips or disabled tests**. The three retained SDK-validator outputs name the
same absolute bundle paths compared above. The module-info validator cases and
`vst3.starter_presets` case are present and passed. These are retained results,
not tests performed again by this reviewer; the JUnit starter-preset output is
truncated and is not represented here as a complete per-preset transcript.

The helper's before, after-tests and after-run snapshots contain the same 276
file entries and inventory digest
`2a28e7edbd8ab379479643c8a96f896a045b7479626838d7e7d2f698c05f1795`.
All 44 package source-input entries agree with the after-tests snapshot. The
packaged quickstart, rights, preset README, bank manifest and all eighteen preset
files also match their recorded after-tests source hashes and sizes.

This establishes local package/build-file correspondence and links it to the
recorded run. The packaging manifest correctly states that a checkout revision
alone is not proof of binary build provenance; no independent rebuild or
cryptographic build attestation is claimed.

## Current starter bank and guide checks

Independently parsed each `.vstpreset` header and final `List` table, checked
chunk bounds and uniqueness, and required `Comp` and `Info` chunks. Each processor
class ID, total size, whole-file SHA-256 and `Comp` state bytes match the packaged
bank manifest. Every entire preset file and the bank manifest is also identical
to the current repository bank at review time, so all eighteen component-state
payloads match directly as well. Three Init files retain the 16-byte version-1
state; the fifteen shaped settings have 40-byte version-3 state.

Decoded controls agree with the preset guide to binary32 rounding: Init 16x,
Warm Comp 10x, Bright Bell 7x, Mellow 10x, Slow Pan 10x and Gentle Pulse 9x.
All restore Expression 1x and Sustain off. Slow Pan and Gentle Pulse contain the
documented intensity and speed settings. The packaged quickstart's 8x starting
gain is an explicit audition adjustment; its discussion of the 16x default and
10x Warm Comp preset is consistent with the actual bank.

| Packaged document/input | SHA-256 |
| --- | --- |
| `QUICKSTART.md` | `24c3cbfec22c6f0552d8c04309cae10bdb30ffced74a3ceaf90b45e8bb1c793e` |
| `RIGHTS.md` | `b9ceeec2a73487a305be1c0fb579a52ec3b25efd81301983f53d08b3f16562af` |
| `presets/README.md` | `4a643e14fb2114af170a33382e0498a629739ebf52b33b82bff320b118cd11ae` |
| `presets/starter/manifest.json` | `fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd` |

The quickstart clearly specifies a complete bundle, a matching Linux/CPU build,
MIDI/instrument track routing and monitoring, pitch numbers, gain/Expression,
variant-specific external preset import, reset-on-recall behavior and the lack
of an internal preset browser. The named files required for those steps are
present. Commands that require source tools are explicitly introduced as
source-checkout/repository-root commands. Its direct versus delayed-variant
latency description agrees with the inspected frozen plugin identities.

**Minor finding:** `presets/README.md` links its “dependency inventory” to
`../docs/DEPENDENCIES.md`, which resolves to an absent archive member. Its
`starter/manifest.json` and `../RIGHTS.md` links resolve correctly. The
quickstart itself has no missing package-relative Markdown link; its additional
build/state/DAW material uses explicit repository URLs. External URLs were not
fetched, so this report makes no live remote-link availability claim.

Suggested integration fix: use an explicit repository URL for that dependency
link or include the referenced dependency document in future packages. Preserve
this package and report; if packaging inputs change, produce a newly named
package rather than overwriting the reviewed artifact.

## Limits and handoff

This review verifies the actual archive and an isolated extraction, not a DAW
session, audible assessment, dynamic loading of the extracted copy, dependency
availability on another machine, Windows/macOS behavior, signing/notarization,
physical fidelity or permission to distribute. The included rights notice keeps
the owner's software-license and distribution decisions open. Preserving
third-party notices does not independently establish those permissions.

Only this new immutable report and `build/prealpha-review026/` were written.
The latter retains the extracted package and `observations.json` with exact
inventory checks, module hashes and all eighteen whole-file/Comp hashes.
The integrator should address the minor documentation link and retain the
source-bound native/host qualification limits when presenting this package.
