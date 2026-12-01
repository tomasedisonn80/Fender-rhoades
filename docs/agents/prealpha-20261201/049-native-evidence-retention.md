# Agent 049 — Native diagnostic evidence retention

**Result: PASS.** Independently reviewed the permanent
[archive](../../validation/prealpha-20261201/ci-36512d6/native-diagnostics-full-36512d6.tar.xz)
and its [JSON sidecar](../../validation/prealpha-20261201/ci-36512d6/native-diagnostics-full-36512d6.json)
against both original diagnostic ZIPs in `build/prealpha-ci-36512d6/`.
All records bind to source `36512d6e846c679173dc825648ae6a5ab729acb2`
and workflow run `46717637325`.

## Observed preservation

| Input | Regular files | Payload bytes | Empty files | Original ZIP bytes |
| --- | ---: | ---: | ---: | ---: |
| Linux | 1,051 | 21,980,596 | 588 | 6,135,086 |
| Windows | 992 | 20,969,476 | 529 | 6,100,001 |
| Total | 2,043 | 42,950,072 | 1,117 | 12,235,087 |

The derived archive contains exactly **2,044 regular files**: every original
payload under its platform prefix, plus the **660,175-byte `RETENTION.json`**.
There are no extra or missing payloads, duplicate paths, case-folded collisions,
unsafe paths, symlinks, hard links, or other member types. Paths have no absolute
roots, drive prefixes, backslashes, empty components, or traversal components.

For all 2,043 payloads, direct byte comparison with the original ZIP member
succeeded; manifest SHA-256, byte length, original external attributes, and entry
counts also matched. Reading every ZIP member completed its CRC verification.
Sidecar and embedded manifest source, run, scope, input filenames, and original
digests agree. The archive measures **1,981,416 bytes**, matching the sidecar,
with independently calculated SHA-256:

`c82c94e9df67db76b69f065c6fae3ef39c663d43b396398e8c055e33ca48e5e0`

Original ZIP hashes and lengths match the retained
[public artifact mapping](../../validation/prealpha-20261201/ci-36512d6/vst3-artifacts-observed-1.json):

- Linux artifact `15526951199`: `89362b0c29f0c9bd6111b2b852524e3112c9e34cf1cfab5ffe9982a17b4bba52`.
- Windows artifact `15526512565`: `31ca65344388e5085ab7e3b10120ecc0a3e9dc727021070cad85ad340b8f25a8`.

## Method and boundary

Ran an independent `python3 -` verification using `tarfile`, `zipfile`,
`hashlib`, `json`, `pathlib`, and `stat`; all assertions passed with zero
mismatches. Archive streams were read in memory; nothing was extracted to disk
and no builds or tests were rerun. The public mapping was checked from its
retained snapshot, without refetching GitHub.

Both manifests explicitly describe regular-file payload preservation and exclude
reproduction of original ZIP metadata. Recorded external attributes do not make
this a byte-for-byte copy of either ZIP container. This review establishes
retention integrity, not fresh platform execution or named-DAW behavior.
Only this report was written; no Git or canonical state changes were made.
Next: the integrator can register this review alongside the retained evidence.
