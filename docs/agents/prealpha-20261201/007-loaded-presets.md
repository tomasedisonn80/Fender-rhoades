# Agent 007 — SDK-loaded starter preset harness

Date: 2026-12-01. Task: bounded implementation within HOST-005, assigned by the
integrator. This is an actual worker report. No task status, evidence registry,
Git staging, commit, or push was performed by this worker.

## Delivered scope

- Added `tests/cpp/vst3_starter_presets_test.cpp`, an external host that loads the
  three production VST3 bundles with the pinned SDK module loader. Its only
  linked project target is `rhodes_vst3_loader_support`; it does not link the
  core, processor, controller, production state codec, or direct-component test
  fixtures. The SDK's existing `sdk_common` transitively supplies `PresetFile`
  and `FileStream`, so no additional dependency or vendored source is needed.
- Registered target `rhodes_vst3_starter_presets_tests` in
  `rhodes_vst3_checks`, and CTest `vst3.starter_presets` with all three bundle
  paths and the source `presets/starter` path. The target follows existing
  Windows/Linux/macOS loader gates and macOS universal/codesign setup.

The harness is written to exercise all 18 on-disk presets in both sample32 and
sample64, for 36 cases. Each case first changes all eight persistent controls
and produces a released-but-sustained note. It then uses the SDK's
`PresetFile::loadPreset` with `FileStream` to recall the real file. A separately
implemented, bounded little-endian reader extracts the `Comp` bytes and their
binary32 controls without using the production codec or manifest values as an
oracle. The reader bounds files to 16 KiB, validates both chunk extents and their
nonoverlap, checks class/model identity, and verifies exact versioned state size.

Assertions cover byte-exact component and controller state, exact normalized
controller values, sustain-off/unity-expression restoration, zero audio after
recall of the preexisting sustained note, finite nonzero stereo note output,
and SDK preset save/reload into fresh loaded instances. Note/release audio from
the original and saved/reloaded preset must be bit-identical within each sample
format. The fixtures use 48 kHz, 256-frame blocks, MIDI note 68 on channel 5,
velocity 0.75, and an 8192-frame note/release trace.

Each case also attempts the equivalent preset from both foreign variants and
seven corrupt in-memory containers: corrupt header magic, corrupt list magic,
missing `Comp`, one-byte-short `Comp`, one-byte-overlong `Comp` reaching metadata,
foreign RHST model under the correct container ID, and an incomplete first table
entry. The written harness therefore expects 324 rejections. Both state exports
and controller values must remain unchanged, and the next running audio block
must match the untouched reopened instance. These are named bounded regression
fixtures, not a claim that the SDK parser rejects every malformed container.

## Actual verification performed

All commands below ran from the repository root and exited zero:

```sh
python3 tools/project.py validate
python3 tools/project.py sync --check
python3 tools/project.py next --json
python3 tools/generate_starter_presets.py --check
git diff --check -- cmake/Vst3.cmake tests/cpp/vst3_starter_presets_test.cpp
/usr/bin/g++ -O3 -DNDEBUG -std=gnu++20 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror -DRELEASE=1 -isystem /workspace/scratch/65a43d553c6e/vst3sdk -fsyntax-only tests/cpp/vst3_starter_presets_test.cpp
```

The state validator reported 18 tasks, 35 evidence records and
`fidelity=unvalidated`; the generated state was current. The preset generator
reported all 18 presets and the manifest current. The syntax-only compilation
used GCC 14.2.0 with the same warning/standard/SDK include flags as the configured
external loaded-module target and emitted no diagnostics.

**The new target has not been linked or executed by this worker.** The
integrator's aggregate build was still running. At the integrator's instruction,
this worker did not start a competing CMake/Ninja build and returned the
implementation for subsequent integration execution. Counts above describe the
implemented coverage and expected assertions, not observed runtime passes.

## Source binding at handoff

| Path | SHA-256 |
|---|---|
| `tests/cpp/vst3_starter_presets_test.cpp` | `f5e0c13bff2bd90ab05219f13502ef748dd85f801ba6b2f41626b7a5d9baf878` |
| `cmake/Vst3.cmake` | `aacdbd2d4c2230065937ca9026ed1e0e500df8e9f1c9446f2ff5376b3dd6e978` |
| `tools/generate_starter_presets.py` | `cfd7487d4e93e377646aecf0ebbcc4551e77abc196c0676248b78b5da0767147` |
| `presets/starter/manifest.json` | `4157dda90c95710657cb1ea6ded038dad29ac6f429417fcef9e29b5663fbdf68` |

## Integration handoff and limitations

After the current aggregate build exits, use the configured environment and
build only the new target, then run its exact CTest selection:

```sh
source /workspace/scratch/65a43d553c6e/.tools/build-env.sh
cmake --build build/prealpha-vst3 --target rhodes_vst3_starter_presets_tests --parallel 2
ctest --test-dir build/prealpha-vst3 -C Release -R '^vst3\.starter_presets$' --output-on-failure --no-tests=error
```

CMake's build-system regeneration should discover the added target. Register a
new immutable execution result or correction instead of editing this report.
Runtime behavior, final target linking, and native Windows/macOS execution remain
unverified by this worker. The synthetic note checks do not establish listening
approval, named-DAW compatibility, device deadlines, measured specimen fidelity,
or clipping-free performance for arbitrary performances.
