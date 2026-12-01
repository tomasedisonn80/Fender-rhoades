# Agent 004 — synthetic starter preset implementation

## Assignment and boundaries

Implemented an external VST3 starter bank in the 1 December 2026 pre-alpha
campaign. The assigned implementation paths were `tools/generate_starter_presets.py`,
`presets/`, and `tests/python/test_starter_presets.py`. No existing plug-in source,
parameter identities, saved-state format, physical-model coefficients, canonical
state, Git staging, commits, releases, or workflow files were changed by this worker.

The required repository operating instructions, README, roadmap, task graph and
project state were inspected. The integrator owns the campaign task claim and
acceptance decision. Historical research and physical-calibration gates remain
unchanged.

## Delivered behavior

- Eighteen external `.vstpreset` files: Init, Warm Comp, Bright Bell, Mellow,
  Slow Pan and Gentle Pulse, separately bound to Direct, Filtered and Quadrature.
- Init has the exact existing neutral version-1 RHST state, including normalized
  monitoring gain `0.5`, unity Expression and released Sustain. The other settings
  use the existing version-3 panel state and lower gain values.
- All presets restore Expression to unity and Sustain to off. Modulation uses the
  existing synthetic opposed stereo amplitude modulation; no pitch-vibrato or
  calibrated-circuit claim is made.
- `presets/starter/manifest.json` records each container hash, byte count, processor
  ID, immutable model identity, state bytes and normalized binary32 controls.
- `presets/README.md` explains same-variant import, complete configuration recall,
  control settings, host-dependent import support and the lack of a built-in browser.
- The standard-library generator has `--check` and `--output-dir`. Check mode is
  read-only; regeneration refuses symlinks and unexpected bank files and replaces
  each generated file atomically. It does not delete user-created presets.

## Format authority inspected

The separately supplied pinned SDK's `public.sdk/source/vst/vstpresetfile.h`
and `.cpp` define the 48-byte header, little-endian sizes, ASCII processor FUID,
`Comp` and optional `Info` chunks, and final `List` table. The inspected
`public.sdk` pin is `586dc5e6c8012c3e4b01c79389375cbe96bdb1da`.
`pluginterfaces/base/funknown.cpp` shows canonical FUID text generation despite
the different Windows in-memory GUID byte order. The project source authorities
are `plugins/vst3/plugin_ids.hpp`, `include/rhodes/plugin_state.hpp`,
`include/rhodes/instrument_state.hpp` and `include/rhodes/front_panel_state.hpp`.
No third-party implementation was copied or vendored; no project license was selected.

## Actual verification

Commands executed in the shared Linux checkout:

```sh
python3 tools/project.py validate
python3 tools/project.py sync --check
python3 tools/project.py next --json
python3 tools/generate_starter_presets.py
python3 -m unittest discover -s tests/python -p test_starter_presets.py -v
python3 tools/generate_starter_presets.py --check
git diff --check
```

The state check passed with 18 tasks and 35 evidence records at execution time;
the generated project state was current. The task query succeeded. Generation
and exact-byte bank verification passed. All **10 Python tests passed** in the
observed run, covering an independent container reader, manifest hashes and XML,
current processor identities, Windows/POSIX canonical ID ordering, exact v1 and
v2 goldens, v3 control domains, malformed values and offsets, invocation from a
different working directory with Python site packages disabled, read-only stale
checks, unexpected-file preservation and symlink refusal. Whitespace validation
passed. Tests used the working-tree files, not a separately committed snapshot.

## Remaining verification and handoff

This worker did **not** execute the SDK `PresetFile::loadPreset` path, instantiate
the actual modules, import presets into a named DAW, or listen to their sound.
Those are distinct integration and musical acceptance checks. An independent
integration worker should load every matching preset into its real module via
the SDK, compare `getState` with the recorded RHST bytes, verify controller
synchronization and render note events. Packaging should retain the complete
`presets/` directory, and CI should invoke the read-only generator check.

The settings are synthetic starting points. Lower shaped-preset gain is not a
universal peak or clipping guarantee, and the bank does not satisfy specimen
measurement, physical fidelity or named-DAW acceptance gates.
