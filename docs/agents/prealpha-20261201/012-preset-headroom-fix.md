# Agent 012 — Bright Bell headroom correction

Date: 2026-12-01. Actual worker 012/100, assigned a bounded preset change under
the integrator's HOST-005 claim. The integrator retains canonical task/evidence
state and Git ownership.

## Result and exact change

Bright Bell's normalized Monitoring Gain is now **0.21875 (7x)** instead of
**0.28125 (9x)** in all three generated variants. Its bass, treble, expression,
sustain and modulation controls are unchanged. The generator's only code change
is that gain value; the preset README table now says 7x. Regeneration changed
only the three Bright Bell containers and the matching manifest entries.

**All other 15 preset containers have identical before/after SHA-256 hashes.**
This includes all three Init presets, which retain exact 16-byte legacy state
and the 16x default. The existing legacy-golden test passes. Each Bright Bell
container has the same size, header, metadata and component state outside its
binary32 gain word at container byte offsets 56–59. The three gain words decode
as 0.28125 before and 0.21875 after. No DSP, state codec, identity, parameter,
CMake or test implementation was changed.

The previous [agent 011 observation](011-preset-levels.md) and its
[raw record](../../validation/prealpha-20261201/011-preset-levels.json) remain
unchanged. That 9x Bright Bell bank exceeded amplitude 1 under the simultaneous
ten-note full-velocity fixture. This report records a new run of the corrected
7x bank; it does not relabel or replace the previous observation.

## Bounded measurement

A copy of agent 011's exact probe was restricted to Bright Bell, ten notes,
and ordinary release. It ran once for each of Direct, Filtered and Quadrature
using the same Release core archive as 011. The actual on-disk preset `Comp`
chunk was decoded by the production codec and applied through the existing
front-panel effects. All three cases produced finite, nonzero stereo audio,
with **zero frames above magnitude 1** over 144,000 frames per engine.

The fixture uses 48,000 Hz; physical key indices 24, 28, 32, 36, 40, 44, 48, 52,
56, 60; and normalized impulse intensity 1.0, which corresponds to full host
note velocity but is not measured hammer speed. All keys are struck before
frame 0 and released before frame 48,000. Capture ends at frame 144,000.
Sustain stays off and Expression is 1. Effects start from the preset state.
The signal order is core volts, then 7x monitoring multiplication, then the
existing stereo panel effects. Causal 48-frame latency in Filtered and
Quadrature is retained. No alignment, float32 conversion or limiting is added.

The following values are normalized digital sample magnitudes after effects,
not physical voltages or acoustic levels. Peak is the maximum absolute sample
across both channels over the complete three-second trace; the maximum is in
the first held second for every row. Margin is `-20*log10(new_peak)` relative
to a digital amplitude of 1. Old and corrected results use the same fixture.

| Engine | Previous 9x peak | Corrected 7x peak | Corrected margin, dB | Previous frames > 1 | Corrected frames > 1 |
|---|---:|---:|---:|---:|---:|
| Direct | 1.117400801759 | 0.869089512480 | 1.218710 | 2 | 0 |
| Filtered | 1.163358058322 | 0.904834045362 | 0.868621 | 1 | 0 |
| Quadrature | 1.171727127222 | 0.911343321173 | 0.806360 | 1 | 0 |

The gain reduction supplies approximately 2.183 dB of attenuation. The worst
corrected observed peak, Quadrature at 0.911343321173, leaves about 0.806 dB
for this fixture. A post-run check verified that every measured new peak agrees
with the corresponding old peak times 7/9 within relative tolerance 1e-13.
These are measured rerendered peaks; the scaling check is a secondary sanity
check. The three traces total 432,000 core frames and 432,000 stereo effect
frames.

| Engine | Held-second stereo RMS | Complete-trace stereo RMS | Final 100 ms stereo RMS |
|---|---:|---:|---:|
| Direct | 0.087925728798 | 0.050952113160 | 3.942777761e-27 |
| Filtered | 0.087878003332 | 0.050935907159 | 4.011836682e-27 |
| Quadrature | 0.087871353141 | 0.050932082384 | 4.011833546e-27 |

## Executed verification

The required repository context was read before editing: `AGENTS.md`,
`README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, `project/state.json`,
the generator, preset README, existing starter-preset Python test and the 011
probe. The following checks ran successfully from the repository root:

```sh
python3 tools/project.py validate
python3 tools/project.py sync --check
python3 tools/project.py next --json
python3 tools/generate_starter_presets.py
python3 tools/generate_starter_presets.py --check
python3 -m unittest discover -s tests/python -p 'test_starter_presets.py' -v
c++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror -Iinclude   build/prealpha-review012/bright_bell_levels.cpp   build/prealpha-core/librhodes_core.a   -o build/prealpha-review012/bright_bell_levels
build/prealpha-review012/bright_bell_levels presets/starter   > build/prealpha-review012/results.ndjson   2> build/prealpha-review012/run-stderr.txt
```

State validation reported 18 tasks and 35 evidence records, fidelity
`unvalidated`; generated state was current. The existing Python preset suite
passed **10/10 tests** in 0.778 s, including exact legacy Init bytes, generated
bank/manifest equality, independent container parsing, variant IDs, state
validation, compatibility, reproducibility and filesystem protection. The
compiler emitted no diagnostics and exited 0. The probe exited 0; stderr
reported completion for each of the three engines.

An explicit Python readback compared all 21 owned source/bank input files
before and after, asserted the exact six changed paths, asserted the remaining
15 preset hashes equal, and compared bytes outside each Bright Bell gain word.
Post-run readback asserted exactly three expected engines, the correct preset,
10-note ordinary release, 7x gain, finite/nonzero outputs, 144,000 frames per
trace, zero above-one frames and all three peaks below 1. It also checked the
7/9 scaling relationship. No whole-suite numerical rerun was performed. The
integrator requested that the loaded-module starter CTest be left for its
complete native suite; this worker did not run it or rebuild the core.

## Reproduction and source provenance

The existing 011 JSON embeds the full original C++ probe source. The local copy
used here differs only by reducing its preset list and associated arrays to
one entry, limiting the note-count loop to ten, and limiting the pedal loop to
ordinary release. Recreate the source before the compile command above:

```python
import json
from pathlib import Path

old = json.loads(Path(
    "docs/validation/prealpha-20261201/011-preset-levels.json").read_text())
source = old["probe"]["source"]
source = source.replace(
    'constexpr std::array<const char*, 6> files{\n'
    '    "01-Init", "02-Warm-Comp", "03-Bright-Bell", "04-Mellow", '
    '"05-Slow-Pan", "06-Gentle-Pulse"};',
    'constexpr std::array<const char*, 1> files{"03-Bright-Bell"};')
for previous, replacement in (
    ("std::array<rhodes::PluginState, 6>", "std::array<rhodes::PluginState, 1>"),
    ("std::array<rhodes::FrontPanelEffects, 6>", "std::array<rhodes::FrontPanelEffects, 1>"),
    ("std::array<std::array<Stats, 4>, 6>", "std::array<std::array<Stats, 4>, 1>"),
    ("std::array<Stats, 6>", "std::array<Stats, 1>"),
    ("for (const auto note_count : {1U, 10U})", "for (const auto note_count : {10U})"),
    ("for (const bool pedal : {false, true})", "for (const bool pedal : {false})"),
):
    source = source.replace(previous, replacement)
output = Path("build/prealpha-review012/bright_bell_levels.cpp")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(source)
```

Environment: `Linux-6.18.57-x86_64-with-glibc2.41`; `c++ (Debian 14.2.0-19) 14.2.0`; Python 3.12.14.
The Release core archive was supplied by the integrator and was not rebuilt
by this worker. Key source/input hashes are recorded below; transitive probe
header provenance remains in the unchanged 011 raw record.

| Input | SHA-256 |
|---|---|
| `build/prealpha-review012/bright_bell_levels.cpp` | `764ab5e9a5ef873fe1254f3bb58b05dc0bf79a7f9fff1d028e4c58839bcdf3c9` |
| `build/prealpha-core/librhodes_core.a` | `b21d7e3e1a4e22ec4555b6cb5bb249b0dc78df16b6766a99dff9f621ddcc3418` |
| `include/rhodes/audio_engine.hpp` | `10efac8150c07e69ef41eed415a6e7403b4339179af902f91cd17ef498da7b97` |
| `include/rhodes/front_panel_effects.hpp` | `e8998a71f848a14b617317f88447a8655dde60fefb7981762fb15ad0de3fa7d0` |
| `include/rhodes/plugin_state.hpp` | `973576bb1db6fe6830b60193065a3acd4d0522f45eb0e33ca8a26524726dab15` |
| `include/rhodes/quadrature_engine.hpp` | `c625a82b61eb3e721061177654c12ffa6aac0049e026b9633ae53ea2abaa773d` |
| `src/research_engine.cpp` | `01c2a9f7f9f7cfa4f759be56770178f32a71a28667d4ac6ab390e03ff7a95814` |
| `docs/agents/prealpha-20261201/011-preset-levels.md` | `6b0efaff62135822bdae0444d5e2ffb10cb72e92532d301bd17b59650ae84e6c` |
| `docs/validation/prealpha-20261201/011-preset-levels.json` | `575f4aea0bdcc2fd9b98384a9a671b41c78ff26a23cd8fbc446ae52c6f82d6ea` |
| `build/prealpha-review012/results.ndjson` | `f2f7bdbd042dae34c159d7c1d229dd8eaf94c8dd3afb8cc97734b2f34178a420` |

## Before/after file integrity

All hashes below are SHA-256. The generator/README lengths and all preset
container lengths are unchanged. `manifest.json` changed only to reflect the
three Bright Bell gain values, state encodings and container hashes.

| Changed path | Before | After |
|---|---|---|
| `tools/generate_starter_presets.py` | `cfd7487d4e93e377646aecf0ebbcc4551e77abc196c0676248b78b5da0767147` | `1fab56c8c6bad087b183cc66d47488e910a9626f4404df71223a716f8a50917c` |
| `presets/README.md` | `f4ae9bafc5fd8624fc20a056681b9eec62359188bfa5440fb276a76f479c7617` | `4a643e14fb2114af170a33382e0498a629739ebf52b33b82bff320b118cd11ae` |
| `presets/starter/Direct/03-Bright-Bell.vstpreset` | `3912bba87903a30a5f082a8cfbc39b936b3df242f4c19a047dc0b36fdf91a628` | `b7d28106187f6a7e3afa0a82fcd8b0c27f93285f6d613d7faf5440336bf2cd7f` |
| `presets/starter/Filtered/03-Bright-Bell.vstpreset` | `7e1fd38b552691aecf50289486d5800bd5d6e28e787380fb3c70f61ffa3c9ca2` | `e894de3a6bf939c31f17cd9c58668fd19b709dd7569bcc1fb7592bbe9e4c96a4` |
| `presets/starter/Quadrature/03-Bright-Bell.vstpreset` | `304909452564ccad6a5a07a075bfa735492f34d344e567f944f592ff2c1065d7` | `b3ad33edf7739c283d7c20f5c4256e50d1d7de5f7dad50ddda3adecf61f2a514` |
| `presets/starter/manifest.json` | `4157dda90c95710657cb1ea6ded038dad29ac6f429417fcef9e29b5663fbdf68` | `32db2c65ca11cfc8f377939cb90590355213f477bda9cd38475cb11ad807b090` |

The following identical values are both the before and after hashes:

| Unchanged preset path | Before = after SHA-256 |
|---|---|
| `presets/starter/Direct/01-Init.vstpreset` | `a79f231e2fc9fdce61a42eaef46c566908e5e861e26ffde65680ae93e1ecce70` |
| `presets/starter/Direct/02-Warm-Comp.vstpreset` | `4df61c00b572b1b6ff2e50ce86b390456888086a88aaca5c1395f7994e2af72c` |
| `presets/starter/Direct/04-Mellow.vstpreset` | `7ac88907a83e2eebcfe3d6a2e1d33036d88fc00302dfc02852c03d5e7fa2385c` |
| `presets/starter/Direct/05-Slow-Pan.vstpreset` | `1768185573b5ce9718ecca9c1aff1c9b4f36db40b7b50ba9fbf11b5cddb3865e` |
| `presets/starter/Direct/06-Gentle-Pulse.vstpreset` | `477f6d83e1c759407235267c99b77f2938e6c7974ec7093937b2adcd76d0ceb5` |
| `presets/starter/Filtered/01-Init.vstpreset` | `fe765e93c79901f94087d81eb65d41a6d8da5297880cf1935f557cda740203a1` |
| `presets/starter/Filtered/02-Warm-Comp.vstpreset` | `940c4b622dc1681938730002d6cc48726f5b9984e18a4fbdd900606df6047a74` |
| `presets/starter/Filtered/04-Mellow.vstpreset` | `a2b595e49d1188cffc9bb5f7641fb70430735c84271a72dea973fadfa1743a28` |
| `presets/starter/Filtered/05-Slow-Pan.vstpreset` | `7d070f5bcba6247370352823e0542958c2f86f2472d27ad3981cd57574439acb` |
| `presets/starter/Filtered/06-Gentle-Pulse.vstpreset` | `2db31fad144699a14527798d1af076128fb9eb388441eda4eebe98e322d573fa` |
| `presets/starter/Quadrature/01-Init.vstpreset` | `ecf2e6374f55ca88d281a935fbd8b3b7b16ac0e8adc4e9740edd0f5fdb4c993d` |
| `presets/starter/Quadrature/02-Warm-Comp.vstpreset` | `5d2b6d4b6719c9cc619e94fe635c3a5e5d42fbe9c416bcc59582f1a20584aff5` |
| `presets/starter/Quadrature/04-Mellow.vstpreset` | `f45d1354441c804782cec520210855514b4ec1f00b9ffe84fdb787e5b3dacb75` |
| `presets/starter/Quadrature/05-Slow-Pan.vstpreset` | `adff16ac0975058eb9ac216a822cc8bcfdcfc26cecd067d180e2d6f26a3a8356` |
| `presets/starter/Quadrature/06-Gentle-Pulse.vstpreset` | `caf224d2443eeda469ffa96be037e8d533b9d8c727846ab794584f34952343c7` |

## Retained corrected observations

These are the exact three NDJSON rows from the successful corrected probe run,
retained here because the temporary build directory is ignored:

```jsonl
{"variant":"Direct","model":1,"preset":"03-Bright-Bell","notes":10,"scenario":"ordinary_release","gain_multiplier":7,"finite":true,"held":{"frames":48000,"peak_abs":0.86908951247952493,"rms_stereo":0.087925728797545322,"peak_channels":[0.86908951247952493,0.86908951247952493],"rms_channels":[0.087925728797545322,0.087925728797545322],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"after_noteoff":{"frames":48000,"peak_abs":0.15210598795729752,"rms_stereo":0.0075775802016203515,"peak_channels":[0.15210598795729752,0.15210598795729752],"rms_channels":[0.0075775802016203515,0.0075775802016203515],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"final_second":{"frames":48000,"peak_abs":1.2758986064036945e-14,"rms_stereo":6.9969291262726477e-16,"peak_channels":[1.2758986064036945e-14,1.2758986064036945e-14],"rms_channels":[6.9969291262726477e-16,6.9969291262726477e-16],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"final_100ms":{"frames":4800,"peak_abs":1.8359149439548826e-26,"rms_stereo":3.9427777606091395e-27,"peak_channels":[1.8359149439548826e-26,1.8359149439548826e-26],"rms_channels":[3.9427777606091395e-27,3.9427777606091395e-27],"nonzero_samples":[4800,4800],"above_one_samples":[0,0],"above_one_frames":0},"all":{"frames":144000,"peak_abs":0.86908951247952493,"rms_stereo":0.050952113159617758,"peak_channels":[0.86908951247952493,0.86908951247952493],"rms_channels":[0.050952113159617758,0.050952113159617758],"nonzero_samples":[144000,144000],"above_one_samples":[0,0],"above_one_frames":0}}
{"variant":"Filtered","model":2,"preset":"03-Bright-Bell","notes":10,"scenario":"ordinary_release","gain_multiplier":7,"finite":true,"held":{"frames":48000,"peak_abs":0.9048340453617274,"rms_stereo":0.087878003332067577,"peak_channels":[0.9048340453617274,0.9048340453617274],"rms_channels":[0.087878003332067577,0.087878003332067577],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"after_noteoff":{"frames":48000,"peak_abs":0.15210537589839396,"rms_stereo":0.0078010540679538776,"peak_channels":[0.15210537589839396,0.15210537589839396],"rms_channels":[0.0078010540679538776,0.0078010540679538776],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"final_second":{"frames":48000,"peak_abs":1.2758945126265436e-14,"rms_stereo":7.2419150155302066e-16,"peak_channels":[1.2758945126265436e-14,1.2758945126265436e-14],"rms_channels":[7.2419150155302066e-16,7.2419150155302066e-16],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"final_100ms":{"frames":4800,"peak_abs":1.8359075552111263e-26,"rms_stereo":4.011836681502903e-27,"peak_channels":[1.8359075552111263e-26,1.8359075552111263e-26],"rms_channels":[4.011836681502903e-27,4.011836681502903e-27],"nonzero_samples":[4800,4800],"above_one_samples":[0,0],"above_one_frames":0},"all":{"frames":144000,"peak_abs":0.9048340453617274,"rms_stereo":0.050935907158578612,"peak_channels":[0.9048340453617274,0.9048340453617274],"rms_channels":[0.050935907158578612,0.050935907158578612],"nonzero_samples":[144000,144000],"above_one_samples":[0,0],"above_one_frames":0}}
{"variant":"Quadrature","model":3,"preset":"03-Bright-Bell","notes":10,"scenario":"ordinary_release","gain_multiplier":7,"finite":true,"held":{"frames":48000,"peak_abs":0.91134332117268879,"rms_stereo":0.087871353141468746,"peak_channels":[0.91134332117268879,0.91134332117268879],"rms_channels":[0.087871353141468746,0.087871353141468746],"nonzero_samples":[47999,47999],"above_one_samples":[0,0],"above_one_frames":0},"after_noteoff":{"frames":48000,"peak_abs":0.15210524865005409,"rms_stereo":0.0078010476762520107,"peak_channels":[0.15210524865005409,0.15210524865005409],"rms_channels":[0.0078010476762520107,0.0078010476762520107],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"final_second":{"frames":48000,"peak_abs":1.2758936510714518e-14,"rms_stereo":7.2419092788752994e-16,"peak_channels":[1.2758936510714518e-14,1.2758936510714518e-14],"rms_channels":[7.2419092788752994e-16,7.2419092788752994e-16],"nonzero_samples":[48000,48000],"above_one_samples":[0,0],"above_one_frames":0},"final_100ms":{"frames":4800,"peak_abs":1.8359059989476062e-26,"rms_stereo":4.0118335463881978e-27,"peak_channels":[1.8359059989476062e-26,1.8359059989476062e-26],"rms_channels":[4.0118335463881978e-27,4.0118335463881978e-27],"nonzero_samples":[4800,4800],"above_one_samples":[0,0],"above_one_frames":0},"all":{"frames":144000,"peak_abs":0.91134332117268879,"rms_stereo":0.050932082383503184,"peak_channels":[0.91134332117268879,0.91134332117268879],"rms_channels":[0.050932082383503184,0.050932082383503184],"nonzero_samples":[143999,143999],"above_one_samples":[0,0],"above_one_frames":0}}
```

## Limits and handoff

The 7x gain adds practical margin for the measured fixture. **This is not a
universal headroom or clipping-free guarantee.** Other voicings, retriggers,
host processing, automation, sample rates, output conversions and more extreme
performances are outside this run. Init remains at 16x for exact compatibility;
its pre-existing over-range ten-note observations remain documented by 011.
The existing advice to watch host meters and adjust Volume still applies.

No listening session was performed and no listening approval, historical
fidelity, specimen calibration, named-DAW operation or audio-device deadline
claim is made. This numerical probe calls the core and effects directly, using
the production state decoder; it is not an independent codec oracle or a
loaded-module host test.

Changed repository paths are the six items in the changed-path table plus this
report. Temporary backups, hashes, source, executable and raw output are under
`build/prealpha-review012`. No other product files, registered reports,
canonical state or Git were changed. Next step: the integrator should use the
settled regenerated bank in its pending loaded-module suite and packaging run,
then retain those independent integration results separately.
