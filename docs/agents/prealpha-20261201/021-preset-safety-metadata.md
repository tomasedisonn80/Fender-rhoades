# Agent 021 — Preset path safety and category metadata

## Scope and result

Completed the assigned HOST-005 repair in `tools/generate_starter_presets.py`,
`tests/python/test_starter_presets.py`, and the 18 generated containers plus
`presets/starter/manifest.json`. Root retains task/state and Git ownership.

The generator and its read-only check now inspect every existing output-path
ancestor with `lstat`, from the root toward the requested bank. They reject
symlinks, including dangling links, before accessing bank contents. The supplied
path retains `..` components during this inspection, so normalization cannot hide
a link. Existing nondirectory ancestors are also rejected.

Both modes now classify bank entries with `lstat` and reject special files,
including unexpected FIFOs at the bank root or in a variant directory. Generation
performs these checks before replacing any owned file. Existing symlink and
unexpected regular-file refusals remain in place.

`MusicalInstrument` is now `Keyboard|E. Piano`, matching
`MusicalInstrument::kKeyboardEPiano` in the inspected pinned SDK's
`pluginterfaces/vst/vstpresetkeys.h`. The pinned pluginterfaces revision is
`4f547e8e102b47de4a8b8aaf343c73b700786372`, documented in
`docs/DEPENDENCIES.md` and checked by `cmake/Vst3.cmake`.

## Validation performed

| Command or comparison | Observed result |
| --- | --- |
| New regression tests against the previous generator and bank: `python3 -m unittest discover -s tests/python -p test_starter_presets.py -v` | Expected failure: 13 tests, 32 failing subtests covering the old category, ancestor-link handling, dangling-link diagnostics and unexpected FIFOs. |
| `python3 tools/generate_starter_presets.py` | Passed; regenerated all 18 containers and the manifest. |
| `python3 -m unittest discover -s tests/python -p test_starter_presets.py -v` after repair | Passed: 13 tests in 2.593 seconds; no skips on this Linux run. |
| `python3 tools/generate_starter_presets.py --check` | Passed; all 18 containers and the manifest are current. |
| Independent `python3` before/after container parser and manifest comparison | Passed: all 18 processor class IDs and all 18 `Comp` byte strings are identical. |

The added preservation tests cover absolute and relative symlink ancestors,
a new bank below a symlink, a path containing a symlink followed by `..`, and a
dangling symlink ancestor. They exercise both generation and `--check`, preserving
external targets and recording exact directory entries, file kinds, modification
timestamps and regular-file bytes. FIFO cases cover the bank root, a variant
subdirectory and an expected preset destination; both modes preserve the complete
bank and the FIFO. CLI tests have a ten-second subprocess timeout to expose any
accidental blocking read. Temporary fixture roots are canonicalized before
introducing the deliberate test symlinks, accommodating platforms whose default
temporary-directory prefix itself is a link.

## State-byte preservation evidence

Before editing or regeneration, all 19 original bank files were snapshotted.
An independent parser read each container's chunk table from the saved bytes and
from the regenerated file. It asserted exact processor-ID and `Comp` equality,
and asserted that the new `Info` bytes equal the old `Info` bytes with only
`Piano|E. Piano` replaced by `Keyboard|E. Piano`.

Every container grew by three bytes. Its container offsets and total size reflect
the longer metadata. The manifest differs only in each preset's `bytes` and
`sha256`; all other manifest content, including names, models, identities,
descriptions, state versions, state lengths, state hex and normalized control
values, compares equal. All preset gains and synthesis settings are unchanged.

The following `Comp` hashes match before and after regeneration:

| Preset path | State bytes | SHA-256 before = after |
| --- | ---: | --- |
| `Direct/01-Init.vstpreset` | 16 | `8d8acba0bbc9726a429fe85dbe022ab8c18d36b40263be65de7ebef7c1557bfe` |
| `Direct/02-Warm-Comp.vstpreset` | 40 | `a61d29c3e815d62ffbb6652b58c6e4baad2220936acfacc060d1a5032f5227e3` |
| `Direct/03-Bright-Bell.vstpreset` | 40 | `fe8c376b1e418c387bfe03d88a9931133a52842f9c10ded915f0af736cad8df5` |
| `Direct/04-Mellow.vstpreset` | 40 | `636d3d22428394cd5f300803f1a5a081cfc86b6f87be4c5f49dd3d00134a585e` |
| `Direct/05-Slow-Pan.vstpreset` | 40 | `ba708c353ff42388c11479ee7ed6e6cca4ab2046771e9e408f767f78f70b2384` |
| `Direct/06-Gentle-Pulse.vstpreset` | 40 | `5d0ec824d4e7c1450aea5a6b66bbc39adcc47a004b8d190fb8a0ddffcda3f68d` |
| `Filtered/01-Init.vstpreset` | 16 | `1edea1709d8f5dea1a0747d4fdd8b1ff9cc4a19f7fa20787bd383ed0082fd904` |
| `Filtered/02-Warm-Comp.vstpreset` | 40 | `442db6cb750f5e7d90d15e9a1673f4e7904cc2a52459a25e5ae4fe4ed9279095` |
| `Filtered/03-Bright-Bell.vstpreset` | 40 | `903a653be61b28f9bbca2a2d8b41c513048f629925193238696c74bfbe2c04dd` |
| `Filtered/04-Mellow.vstpreset` | 40 | `c5c1afc4f64c51c22265f097d7fe31e23a7a309e9e391a5892a3477b2c62ac75` |
| `Filtered/05-Slow-Pan.vstpreset` | 40 | `1f4188b7526fe64fdc4d05fb97a054914d7b9d935860ca1bf2762f069bc751b1` |
| `Filtered/06-Gentle-Pulse.vstpreset` | 40 | `1e659890f8d86f45c11895d256e9a85f689f1ba6395c92d02d8644918a78802b` |
| `Quadrature/01-Init.vstpreset` | 16 | `ab9e0cdc91c0cb3b4abbb188a3562e2e3633b5ba183804afe2a894161c2b236f` |
| `Quadrature/02-Warm-Comp.vstpreset` | 40 | `fca219ba1e8695dc9b521bbf4cd734d7daf1f858949f8d34e811514558e2cae4` |
| `Quadrature/03-Bright-Bell.vstpreset` | 40 | `162ec7d289280854ed8fa2e86caa33fcb916c00f65ab4746d86e3b69308dffb6` |
| `Quadrature/04-Mellow.vstpreset` | 40 | `f9338f9652123e3562efb426f94b8ee29de03a7e9119ceb91d182db4957c9ff5` |
| `Quadrature/05-Slow-Pan.vstpreset` | 40 | `77a40627f58e407b0863a3fbaeb45429cb2cfac27ac78a1402b1a8750fc9ef1b` |
| `Quadrature/06-Gentle-Pulse.vstpreset` | 40 | `8e3b1ca881585273a3c9ffca78992c059cd8f34eba425de8c638e1720ed9b1cc` |

## Source binding and handoff

| File | SHA-256 at this result |
| --- | --- |
| `tools/generate_starter_presets.py` | `2de6c8597f65ff21d349ceb3acb08aaf6e5f5e42b42053bbe0a93393d3c70ad6` |
| `tests/python/test_starter_presets.py` | `1441f3e38ef7c44c5671dd18644785b74f656b00ae6b95624f97179339d1da0c` |
| `presets/starter/manifest.json` | `fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd` |

No native suite, full build, DAW test or listening assessment was rerun. The
filesystem checks are preflight checks of existing paths; concurrent replacement
of directory ancestors was not tested. No canonical state or Git operations were
performed. Root can integrate the repair and use the regenerated bank for the
next package; packages created before this change need refreshed preset files
and integrity metadata.
