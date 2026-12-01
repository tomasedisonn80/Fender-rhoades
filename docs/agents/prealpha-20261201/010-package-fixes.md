# Agent 010 — Pre-alpha package completeness fixes

Date: 2026-12-01. Assignment: bounded implementation within HOST-005, following
the three findings in the immutable `009-package-review.md`. Read `AGENTS.md`,
`README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, and HOST-005 in canonical
state revision 53 before editing. No task claim, state/evidence update, Git
operation against the shared checkout, or nested agent was performed.

## Changes

- `tools/package_prealpha.py` now requires `presets/README.md` and the complete
  generated starter bank: eighteen model-specific `.vstpreset` files and
  `presets/starter/manifest.json`. Missing, empty, incomplete, changed, or
  unexpected generated payloads fail before publication. Expected bytes come
  from this packager's explicitly located neighboring generator; a Python file
  supplied through `--source-root` is never imported. The generated sizes and
  hashes are compared with the actual payload inventory, which remains bound
  to the final archive by the existing archive verification step.
- Module metadata requires the exact frozen name/CID pairs from
  `plugins/vst3/plugin_ids.hpp` for both classes in all three variants. Hex case
  and class ordering remain immaterial; unrelated, swapped, and duplicate IDs
  fail with valid names retained.
- Darwin bundles require a regular, parseable `Contents/Info.plist` dictionary.
  `CFBundleExecutable` must equal the bundle stem and therefore select the same
  module whose header is checked. `CFBundlePackageType` must be `BNDL`, as used
  by the pinned SDK's `public.sdk/samples/vst/again/mac/Info.plist`. The SDK's
  `cmake/modules/SMTG_Bundle.cmake` applies the configured bundle identifier only
  under Xcode, while this repository's native workflow uses Unix Makefiles;
  this change therefore does not invent a non-Xcode identifier guarantee.
- `tests/python/test_package_prealpha.py` uses the actual starter bank shape,
  independent frozen class-ID fixture values, and valid Darwin plist metadata.
  The executable payloads remain deliberately synthetic and non-loadable.

The CLI, license hashes, resource checks, archive inventory, ownership/time
normalization, executable modes, safe internal bundle links, archive-last atomic
publication, no-overwrite behavior, and rollback implementation are preserved.
The manifest continues to state that packaging does not execute a plug-in or
establish binary/build correspondence or release authorization.

## Executed verification

```sh
python3 -m unittest discover -s tests/python -p test_package_prealpha.py -v
```

Observed exit status **0**; **26 tests passed**, no skips, in **1.810 seconds**.
This was the only test command executed for this assignment. Focused regression
subcases cover deletion of each of the eighteen presets, the bank manifest and
README; absent and empty bank directories; changed preset bytes even with a
matching altered manifest hash; changed/extra manifest payloads; wrong, swapped
and duplicate IDs in every variant; lowercase/reordered valid identities; and
missing, malformed, non-dictionary, symlinked, wrong-executable and wrong-type
Darwin plists. A source-root generator that raises if executed does not affect
successful packaging. Existing safety, rollback, input-mutation, native-header,
notice, mode and symlink tests also passed.

The test harness uses its existing private temporary Git repositories for
source-provenance fixtures. No shared repository Git command ran. No real
plug-in execution, native macOS/Windows run, DAW test, listening approval, or
release publication is claimed by these Linux-hosted synthetic tests.

## Source binding

SHA-256 values after the successful test run:

| File | SHA-256 |
| --- | --- |
| `tools/package_prealpha.py` | `8f4696fd14019f31b8b6a4e11e3247b4903595bc8019c92dd27a84f757503880` |
| `tests/python/test_package_prealpha.py` | `768dbbb0c3ba25aff6e5802bf8392849bde83921ac035e9a2f11555b42e629bb` |
| `tools/generate_starter_presets.py` | `cfd7487d4e93e377646aecf0ebbcc4551e77abc196c0676248b78b5da0767147` |
| `plugins/vst3/plugin_ids.hpp` | `558491751250799eadce1eb95ad1cf59cde728c8bf9490a2962aafeaa8ca128d` |
| `cmake/Vst3.cmake` | `aacdbd2d4c2230065937ca9026ed1e0e500df8e9f1c9446f2ff5376b3dd6e978` |
| Unmodified `docs/agents/prealpha-20261201/009-package-review.md` | `2ce4b4c0663a3bcaab5391eeb7e49d80e643d719ba0495ce6b9d31f58858b172` |

Changed paths are limited to the packager, its focused test file, and this new
report. Next action: the integrator should review these corrections and verify
real built package inputs under the existing HOST-005 acceptance process;
canonical task acceptance and native-platform evidence remain separate.
