# Agent 047 — Windows CI package review

**Date:** 2026-12-01. **Assignment:** bounded HOST-005 independent inspection of
the actual Windows CI artifact. **Result:** package integrity, complete bundle
structure, native headers, preset structure and diagnostics module identity pass.
The installed guides retain the known pre-agent-035 wording; see the limitation
below. This review does not establish Windows execution, installation or DAW use.

## Exact inputs

Both ZIPs were read from `build/prealpha-ci-36512d6/`. The experimental ZIP is
9,880,420 bytes. Its three entries are the external manifest, compressed tar and
tar checksum, sharing the stem
`experimental-vst3-Windows-X64-36512d6e846c679173dc825648ae6a5ab729acb2-46717637325-1`.

| Object | SHA-256 |
| --- | --- |
| `experimental-vst3-Windows-X64.zip` | `0c71b35c8aa99c7835ff0e3269d00f7b67ed55c2a29ccd46205bc982ee03925b` |
| Inner `.tar.gz` (9,853,999 bytes) | `73f15b32e65bfd90a61af31d9bd8126cdc52adc2712511eb17e876d9abf583b9` |
| External manifest and internal `MANIFEST.json` (25,391 bytes each) | `d1ba8a602a4c51f9126f1b624b13382648514808c44ef4536909c622a026cffe` |
| `vst3-diagnostics-Windows-X64.zip` (6,100,001 bytes) | `31ca65344388e5085ab7e3b10120ecc0a3e9dc727021070cad85ad340b8f25a8` |
| Diagnostics `ci-evidence/metadata-after.json` | `1d9f5f8da36d5e4f2c2b80b27b36a85b023c84d3e2946461fc35e68604be147b` |

The outer ZIP hash equals the assignment's expected value. The checksum file
names the actual inner tar and contains its recomputed hash. ZIP CRC verification
passes. Internal and external manifests are byte-identical.

## Exhaustive payload inspection

The tar has **76 entries: 59 regular files and 17 directories**. Its manifest
inventories **75 payload entries: 58 files and 17 directories**, totaling
**20,738,881 file bytes**; the remaining regular file is the manifest itself.
Every payload entry matches its recorded path, type, mode and size, and every
payload file matches its SHA-256. There are no missing or additional entries,
duplicate or case-colliding paths, absolute paths, traversal components,
backslashes, drive separators, control characters, links, special files or PAX
overrides. No archive contents were extracted onto the filesystem.

The package records clean source revision
`36512d6e846c679173dc825648ae6a5ab729acb2`, Windows/x86_64 and creation at
`2026-12-01T18:50:00+00:00`. All **44 recorded build-input hashes and sizes** match
the same revision's source inventory in Windows `metadata-after.json`. That
metadata reports `valid: true`, no errors, a clean tracked source and CI run
**46717637325, attempt 1**. These are retained metadata observations, not a new
execution result from this worker.

## Complete bundles and module identity

Each module is at `<bundle>/Contents/x86_64-win/<bundle>`. Each has an `MZ` header,
`PE\0\0` signature, machine **0x8664**, PE32+ optional-header magic **0x20b**, and
the DLL characteristic. All three recomputed hashes and byte counts exactly
match the diagnostics' current `build/vst3/VST3/Release` module records; its
separate `legacy-build` records were not substituted.

| Bundle | Module bytes | Actual module SHA-256 |
| --- | ---: | --- |
| `RhodesResearch.vst3` | 5,182,976 | `00c6eadc3eda5e3e4cec1ed9611b1ccc98c7b8d58a5ea72ff3e72d651d2ac454` |
| `RhodesResearchFiltered.vst3` | 5,192,704 | `28bfb1773938005df81ba0c1a1a0c259039289c6d9ee9ac19dbbef2bbc8cc266` |
| `RhodesResearchQuadrature.vst3` | 5,192,192 | `d4911632f739953459761201b6cd69e7fbf4171622af9bb605da2f4d90a06eb6` |

Each bundle also contains `PlugIn.ico`, `desktop.ini` and all nine expected
resource files: photo PNG, UI description, `moduleinfo.json`, third-party notices,
and the SDK, VSTGUI, RapidJSON, miniz and Expat licenses. The five license texts
match the pinned hashes after CRLF normalization. Notices, PNG and UI-description
bytes match the diagnostics source inventory. Module metadata contains each
variant's frozen processor/controller IDs. Parsing accommodated the pinned SDK's
documented trailing commas without altering the archived bytes.

## Presets and installed documentation

Exactly **18 `.vstpreset` files** are present: six each for Direct, Filtered and
Quadrature. Every size and hash matches the starter manifest, whose SHA-256 is
`fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd`.
Independent byte parsing verified each VST3 header/version, processor class ID,
chunk-table bounds, `Comp`/`Info` chunks, RHST model/version and component-state
bytes against that manifest. There are **3 version-1 and 15 version-3 states**;
all manifest controls specify Expression 1 and Sustain Off.

| Installed guide | SHA-256 |
| --- | --- |
| `QUICKSTART.md` | `352dcc494cc547371ea17bee0186f4c75b418ebe8310efe4c9e455a594c32f1c` |
| `RIGHTS.md` | `b9ceeec2a73487a305be1c0fb579a52ec3b25efd81301983f53d08b3f16562af` |
| `presets/README.md` | `79590e9d8ba7b4a034498687c406477d50f2cbd515ae8ab142f7bcbc9207e345` |

All three guide hashes match their original source inventory, with quickstart
mapped to `docs/PREALPHA.md`. Windows scan paths, the x64 redistributable guidance,
whole-bundle installation and rights restrictions are present.

**Known documentation limitation:** this archive predates
[agent 035's precision correction](035-firstplay-precision-fix.md). The quickstart
still says to lower Expression for immediate silence, rather than setting it to
`0x`; the manual preset instructions omit the later explicit Expression/Sustain
and inactive Intensity/Speed reset values. This is the already identified prose
limitation, not an archive corruption or preset-byte defect. Include the corrected
guides in the next verified package; do not describe this frozen archive as
containing them.

## Method and boundaries

Two final read-only inline `python3 - <<'PY'` inspections, using Python's
`zipfile`, `tarfile`, `hashlib`, `json` and `struct`, exited **0**: one checked
archive integrity/source binding, the other module/resources/notices/preset
structure. Earlier exploratory parser and inline syntax errors were corrected
before these successful checks. No plug-in or archive-supplied code was run; no
installation, safe or unsafe filesystem extraction, CTest, audio-device test,
editor interaction or named-DAW session was performed. No Git, canonical state,
artifact, source or guide was changed. This report is the sole written file.

**Handoff:** retain these exact artifact/module identities with the Windows CI
evidence and preserve the separate execution, guide-refresh and release gates.
