# Agent 056 — Complete MIDI demo packaging

Date: 2026-12-01. Assignment: bounded HOST-005 packaging integration for agent
055's original MIDI audition asset, with the existing package integrity and
native-header checks preserved.

## Result

`tools/package_prealpha.py` now requires the complete `demos/` tree in every
successful pre-alpha archive. Both `demos/README.md` and
`demos/prealpha-demo.mid` must be nonempty regular files; an absent tree or either
missing asset fails before publication. The MIDI must exactly match
`generated_midi()` from the trusted `generate_prealpha_demo.py` adjacent to the
packager. A missing trusted generator also fails instead of reducing the
verification scope. Python files supplied through `--source-root` are never
executed.

The packager walks the entire demo tree using the existing safe payload walker,
so additional safe documentation and subdirectories are included. Symlinks and
special files outside plug-in bundles remain prohibited. Demo files and
directories retain their modes; every file is recorded with its byte size and
SHA-256 in the same inventory as the starter presets. Required asset presence
is checked again against that inventory. The manifest adds `demos_included:
true`, and its verification scope names the generated MIDI check. The existing
source revision, dirty-status and build-input records remain unchanged; these
describe the packaging checkout and do not attest compilation of the modules.

An output directory inside `demos/` is refused. The archive verification,
normalized ownership/timestamps, byte-preserving payload writes, external
manifest/checksum, atomic no-clobber publication, archive-last ordering and
rollback behavior retain their existing implementation. Native module paths,
ELF/PE/Mach-O architecture checks, POSIX executable checks, class identities,
resource matching, pinned notices and required starter presets were not relaxed.

## Changed paths

- `tools/package_prealpha.py`
- `tests/python/test_package_prealpha.py`
- `docs/agents/prealpha-20261201/056-demo-packaging.md`

Agent 055 owns the demo, its guide, generator and independent MIDI tests. This
worker read the operating contract, project overview/state/roadmap and relevant
implementation, including agent 025's Windows fixture portability report. No
repository Git operation, canonical-state mutation or nested worker was used.
The existing packaging tests still initialize and commit isolated temporary Git
fixture repositories as part of testing source metadata.

## Verification actually performed

Runtime: **Python 3.12.14, Linux x86_64**. Once agent 055 confirmed the asset and
generator API were stable, ran exactly one focused package suite:

```sh
python3 -m unittest discover -s tests/python -p test_package_prealpha.py -v
```

Result: **44 tests passed, 0 failures, 0 skips**, in **2.553 seconds**. The suite
contains seven metadata-parser tests and 37 package tests, including eight new
demo regression methods. Existing checks for module identities/headers, preset
bytes, licenses, source provenance, modes, safe bundle links, content mutation,
existing-output preservation and publication rollback also passed in that run.

The general fixture now copies the real demo tree alongside the real generated
preset bank; native modules remain deliberately synthetic and non-loadable.
The archive test adds nested synthetic demo documentation and compares every
demo file with its source bytes, while its existing whole-archive loop verifies
manifest sizes, hashes and modes. New rejection cases cover a missing demo
directory; either required asset missing or empty; changed, truncated or invalid
MIDI; symlink required files, extra links and a symlink root; case-colliding demo
paths; output inside demos; and MIDI mutation during archive construction. The
source-root generator non-execution test now covers both generators.

Agent 025's host-dependent `FIXTURE_PLATFORM` selection and explicit POSIX-mode
guards are preserved. The new symlink tests skip only when symlink creation is
unavailable; the case-collision test skips when the filesystem cannot represent
both names. Neither limitation occurred on this Linux run. No native Windows
or macOS execution, plug-in loading, real bundle packaging, DAW import, audio
playback or listening evaluation was performed by this worker.

## Source binding

These bytes were present during the focused run:

| Input | SHA-256 |
| --- | --- |
| `tools/package_prealpha.py` | `6ad6c7b3038df5ea83347f950badcb569a73d2044e8edee166c2b86f77f4744c` |
| `tests/python/test_package_prealpha.py` | `fb98eaa8b8db032a2e4f91a6c2d1dfa3a530d49d76b4f044224dc61fa1a98a6c` |
| `tools/generate_prealpha_demo.py` | `d3c4cd4939f0801d8577b354219935f31e3468fce1f2d7794e72d75efabdd451` |
| `demos/prealpha-demo.mid` (812 bytes) | `bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199` |

The guide is copied as source content rather than compared with a frozen prose
hash. After the run, agent 055 replaced its repository-relative
`../docs/PREALPHA.md` link with an absolute repository link and noted the
archive's root `QUICKSTART.md`. The preset and rights guide links resolve in
both layouts. This documentation-only correction did not change the tested
generator, MIDI, packager or tests; no optional test rerun was performed. The
final guide SHA-256 reported by its owner is
`929e173e75a43893cbe5614a9d5685d2ed04db4ff0e5b9471a15aea326cdc0bc`.

## Integration handoff

The integrator/agent 057 should add `demos` to the build helper's protected source
directories and source snapshot, add the generator's `--check` stage before
configure, update the helper's stage/argument expectations and output-path test,
and add generator/demo path triggers plus generator checks to the Foundation
and VST3 workflows. No new source input outside `demos/` and the existing
`tools/` tree is introduced. The quickstart should list the new package contents
and point to the demo's import instructions. Helper, CI, CMake, user-facing
quickstart and canonical project state were left to their assigned owners.

After integration, produce and verify fresh complete packages from the intended
source and retain actual native-platform results. Historical install archives
without demos do not become complete under this new requirement merely because
the source packager has changed.
