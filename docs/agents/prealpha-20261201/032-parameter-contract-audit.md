# Agent 032 — exposed parameter and preset contract audit

Date: 2026-12-01. Assignment: read-only audit of all 24 exposed parameters against
`docs/PREALPHA.md` and `presets/README.md`, including ranges, defaults, units,
enumeration positions, host IDs, automation conversion and MIDI controls.
Only this report was written. No product file, Git state or canonical task state
was changed; no child agents were launched.

## Result

**No incorrect parameter range, default, unit, ID or MIDI mapping was found in
the audited documentation.** The count is exactly eight persistent controls plus
sixteen transient channel release commands. The six documented starter settings
also match all eighteen manifest control records after the intended binary32
normalization. Two small documentation issues remain below; neither requires a
parameter or preset format change.

This is a source/document audit and a read-only numeric comparison of manifest
values. It does not establish current loaded-module behavior or any named DAW's
generic-control UI, automation delivery or MIDI conversion.

## Findings

### 1. Immediate-silence instruction should specify Expression 0x

`docs/PREALPHA.md:197` says: “For immediate audible silence, lower Expression or
mute the track.” Lowering the continuous multiplier to a positive value only
attenuates the output. The same document correctly states that **zero** mutes at
line 136, and the processor multiplies the continuing effect output by Expression
at `plugins/vst3/processor.cpp:740–745`.

Suggested correction for the integrator: “For immediate audible silence, set
Expression to 0x or mute the track; those actions do not erase held notes.” The
precise host delivery time remains host-dependent. This is a low-severity wording
defect, not an engine defect.

### 2. Manual preset fallback omits inactive modulation settings

`docs/PREALPHA.md:157–159` directs users without external VST3 preset import to
the documented settings in `presets/README.md`. Its table at lines 22–29 gives
only “Off” for Init, Warm Comp, Bright Bell and Mellow. The generated versions of
all four also explicitly set **Intensity to 0x and Speed to 6.25 Hz**
(`tools/generate_starter_presets.py:40–52`). Those settings persist even when
Vibrato is off (`include/rhodes/front_panel_state.hpp:44–51`).

For example, after using Slow Pan, manually entering only the Warm Comp table
row leaves the old Intensity 0.25 and Speed 2.5 Hz. It initially sounds like the
documented Off setting, but switching Vibrato on later differs from the actual
Warm Comp preset, which retained zero depth. This is an inferred, deterministic
state-reproduction gap from the supplied settings, not a performed DAW test.

Suggested correction for the integrator: add a sentence that the four Off
presets set Intensity to 0x and Speed to 6.25 Hz, and that manual copies should
also set Expression to 1x and Sustain Off as already described at
`presets/README.md:17–19`. The claim “Init … exact plug-in defaults” is correct
for the supplied file; the fallback instructions need the omitted controls for
an exact manual recall from arbitrary prior settings.

## Complete exposed inventory

Positions below are **zero-based enumeration positions**, not parameter IDs.
Every accepted numeric host value must be finite and normalized within `[0,1]`.
“Command” has no physical unit and is not a persistent setting.

| Position | Host ID | Host title | Plain range/unit | Default plain (normalized) | Automation / MIDI |
| ---: | --- | --- | --- | --- | --- |
| 0 | `0` | Monitoring Gain | 0–32x | 16x (0.5) | Continuous, automatable; no built-in CC7 mapping |
| 1 | `1` | Sustain | Off / On | Off (0) | Stepped, automatable; CC64 on any channel |
| 2 | `2` | Expression | 0–1x | 1x (1) | Continuous, automatable; CC11 on any channel |
| 3 | `0x1000` | All Notes Off Ch 1 | Command, 0–1 | 0 | Nonautomatable; channel 1 CC123 |
| 4 | `0x1001` | All Notes Off Ch 2 | Command, 0–1 | 0 | Nonautomatable; channel 2 CC123 |
| 5 | `0x1002` | All Notes Off Ch 3 | Command, 0–1 | 0 | Nonautomatable; channel 3 CC123 |
| 6 | `0x1003` | All Notes Off Ch 4 | Command, 0–1 | 0 | Nonautomatable; channel 4 CC123 |
| 7 | `0x1004` | All Notes Off Ch 5 | Command, 0–1 | 0 | Nonautomatable; channel 5 CC123 |
| 8 | `0x1005` | All Notes Off Ch 6 | Command, 0–1 | 0 | Nonautomatable; channel 6 CC123 |
| 9 | `0x1006` | All Notes Off Ch 7 | Command, 0–1 | 0 | Nonautomatable; channel 7 CC123 |
| 10 | `0x1007` | All Notes Off Ch 8 | Command, 0–1 | 0 | Nonautomatable; channel 8 CC123 |
| 11 | `0x1008` | All Notes Off Ch 9 | Command, 0–1 | 0 | Nonautomatable; channel 9 CC123 |
| 12 | `0x1009` | All Notes Off Ch 10 | Command, 0–1 | 0 | Nonautomatable; channel 10 CC123 |
| 13 | `0x100a` | All Notes Off Ch 11 | Command, 0–1 | 0 | Nonautomatable; channel 11 CC123 |
| 14 | `0x100b` | All Notes Off Ch 12 | Command, 0–1 | 0 | Nonautomatable; channel 12 CC123 |
| 15 | `0x100c` | All Notes Off Ch 13 | Command, 0–1 | 0 | Nonautomatable; channel 13 CC123 |
| 16 | `0x100d` | All Notes Off Ch 14 | Command, 0–1 | 0 | Nonautomatable; channel 14 CC123 |
| 17 | `0x100e` | All Notes Off Ch 15 | Command, 0–1 | 0 | Nonautomatable; channel 15 CC123 |
| 18 | `0x100f` | All Notes Off Ch 16 | Command, 0–1 | 0 | Nonautomatable; channel 16 CC123 |
| 19 | `3` | Bass | −12–+12 dB | 0 dB (0.5) | Continuous, automatable; no built-in CC |
| 20 | `4` | Treble | −12–+12 dB | 0 dB (0.5) | Continuous, automatable; no built-in CC |
| 21 | `5` | Intensity | 0–1x | 0x (0) | Continuous, automatable; no built-in CC |
| 22 | `6` | Speed | 0.5–12 Hz | 6.25 Hz (0.5) | Continuous, automatable; no built-in CC |
| 23 | `7` | Vibrato | Off / On | Off (0) | Stepped, automatable; no built-in CC |

Sources: `plugins/vst3/plugin_ids.hpp:48–65`;
`plugins/vst3/controller.cpp:155–172,330–364,520–537`;
`include/rhodes/instrument_state.hpp:19–23`;
`include/rhodes/front_panel_state.hpp:13–20`. Existing metadata assertions were
also inspected at `tests/cpp/vst3_panel_control_test.cpp:175–229` and
`tests/cpp/vst3_expression_control_test.cpp:334–392`; those tests were not rerun.

The five panel IDs are appended **after** the sixteen command entries to
preserve the earlier nineteen positions. Processor queue lookup independently
maps those same positions at `plugins/vst3/processor.cpp:314–325`; there is no
position/ID mix-up in the inspected implementation. Photo Volume is ID 0,
pedal is ID 1, and the five panel controls are IDs 3–7
(`plugins/vst3/photo_geometry.hpp:122–130`). Expression has no photo control.

`docs/PREALPHA.md:99–105,135–145` correctly distinguishes recommended first-play
gain **8x** from the unchanged **16x default**. It also correctly describes the
24-control count, global Expression, shared Sustain, EQ bounds and CC123 release
behavior. The quickstart omits Intensity/Speed limits and defaults rather than
giving wrong ones; `docs/VST3.md:451–458` supplies them.

## Conversion and automation review

For normalized value `u`, Monitoring Gain is `32*u`, Bass/Treble are
`24*u - 12` dB, Intensity and Expression are `u` in multiplier units, and Speed
is `0.5 + 11.5*u` Hz. Sustain and Vibrato select On at `u >= 0.5`.
These controller mappings match the processor and effect formulas:
`plugins/vst3/controller.cpp:90–132,336–364,428–439`;
`plugins/vst3/processor.cpp:356–363,708–717,729–744`;
`include/rhodes/front_panel_effects.hpp:176–184`.

Persistent continuous values are canonicalized to nearest-even binary32; the
two switches become exact 0/1. Commands preserve their normalized binary64
value and have no persistent meaning (`controller.cpp:163–170,435–439`;
`include/rhodes/control_value.hpp:68–93`). All eight saved settings are addressed
by explicit IDs in `controller.cpp:26–28,381–424`; commands are excluded.

The processor linearly interpolates Gain, Expression, Bass, Treble, Intensity and
Speed between host points, using the current value at offset −1 as the first
anchor. Duplicate offsets use the last persistent-control point. Sustain and
Vibrato switch at their event offsets. See
`plugins/vst3/processor.cpp:339–365,629–717`. The panel separately smooths tone
gain, depth and speed targets over `ceil(0.010*sample_rate)` frames
(`include/rhodes/front_panel_effects.hpp:44–50,158–169,200–214`). Neither audited
quickstart document claims that this effect smoothing is instantaneous.

Numeric text accepts physical units: optional lowercase `x` for Gain,
Expression and Intensity; exact `dB` for Bass/Treble; exact `Hz` for Speed.
Switch text must be exactly `On` or `Off`. Commands take a unitless normalized
decimal. Input is ASCII and bounded, so a typographic minus sign copied from
prose is not accepted as a numeric minus. This is the explicitly documented
strict parser contract, not a new defect (`controller.cpp:51–116,450–517`;
`docs/VST3.md:616–634`).

## MIDI and audio meaning

The only built-in controller mappings are CC11, CC64 and CC123, on event bus 0
and zero-based SDK channels 0–15 (`controller.cpp:520–537`). CC11 and CC64 each
address one global control; CC123 uses one command ID per channel. There is no
CC7 volume mapping, CC43 expression pairing, CC1 modulation mapping or CC120
panic mapping in this function. This agrees with the quickstart's advertised
controls; raw MIDI-to-normalized conversion belongs to the host.

Every delivered valid CC123 point triggers a release, including zero and
unchanged values. Commands are not edge detected or interpolated
(`processor.cpp:348–354`). They release only holders from the selected channel;
only keys losing their last holder receive physical note-off, and the shared
sustain setting is preserved (`include/rhodes/note_tracker.hpp:98–116`;
`processor.cpp:455–473`). Host omission or deduplication of repeated commands
cannot be checked by this source audit.

Vibrato is correctly described as opposed stereo amplitude modulation. Its
effective depth is zero when the switch is Off, and the settled mono average has
gain `1 - depth/2`, matching `docs/PREALPHA.md:139,147–149` and
`presets/README.md:31–33` (`front_panel_effects.hpp:38–42,124–130,183–184`).
Expression is applied after synthesis, panel processing and mono fold-down, so
zero output does not erase held notes or stop tail advancement
(`processor.cpp:729–744`).

## Checks performed and limits

- Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md` and
  canonical task context before inspecting the assigned implementation. This
  was a bounded integrator assignment; no independent task selection or claim
  was attempted.
- Used `rg --files`, `rg -n`, `nl -ba` and `sed -n` for bounded source/document
  reads. An initial `rg` invocation included guessed `front_panel.hpp` and
  `instrument.hpp/.cpp` filenames that do not exist and returned exit 2; the
  actual `front_panel_effects.hpp`, `front_panel_state.hpp` and
  `instrument_state.hpp` files were then located and read.
- Ran one inline `python3 -B` read-only check using `json` and `struct`: all
  eighteen `presets/starter/manifest.json` records exactly matched independently
  entered documented target settings after binary32 normalization. Exit 0.
  The four Off presets' latent defaults were taken from the source and are the
  documentation omission described above. No preset bytes were regenerated.
- Did not run CTest, build a module, load a plugin, run the broad Python suite,
  inspect a named DAW, modify product files or verify every preset container's
  bytes. Root owns the current execution and publication evidence.

## Source identity at audit

SHA-256 values bind the principal observations to the files read, without a Git
command or a claim about the concurrent working tree's eventual commit.

| File | SHA-256 |
| --- | --- |
| `plugins/vst3/plugin_ids.hpp` | `558491751250799eadce1eb95ad1cf59cde728c8bf9490a2962aafeaa8ca128d` |
| `plugins/vst3/controller.cpp` | `2c77542e1aeb58bceaab8e7d6dd59250d17b5e4bc8f7d489b367ea5e805a0e36` |
| `plugins/vst3/processor.cpp` | `1ef121c4afb190c45fa1ff41a2127fb7487919dc69d8856c4a05e79844f760a9` |
| `include/rhodes/front_panel_effects.hpp` | `e8998a71f848a14b617317f88447a8655dde60fefb7981762fb15ad0de3fa7d0` |
| `docs/PREALPHA.md` | `352dcc494cc547371ea17bee0186f4c75b418ebe8310efe4c9e455a594c32f1c` |
| `presets/README.md` | `79590e9d8ba7b4a034498687c406477d50f2cbd515ae8ab142f7bcbc9207e345` |
| `presets/starter/manifest.json` | `fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd` |
| `tools/generate_starter_presets.py` | `2de6c8597f65ff21d349ceb3acb08aaf6e5f5e42b42053bbe0a93393d3c70ad6` |

Next actionable step: the integrator can apply the two wording additions above;
retain existing parameter IDs, defaults, preset bytes and serialization.
