# Agent 011 — starter preset level measurements

Date: 2026-12-01. Assignment: independent bounded numerical review within
HOST-005. The integrator owns the task and shared state. This worker did not
change presets, implementation, task state, evidence registration, Git staging,
commits or publication.

## Result

**All 72 measured cases produced finite, nonzero stereo output.** The actual
18 starter files were decoded and rendered through the three core engines and
`FrontPanelEffects`, at 48,000 Hz, for two voicings and two release sequences.
Every prepare, note-on, note-off and process call succeeded. No core or panel
arithmetic fault occurred.

The simultaneous ten-note full-intensity strike exceeds digital full scale in
**Init and Bright Bell**. Bright Bell is the current **9x** preset in this
immutable observation. Its largest peak is **1.171727127** in Quadrature, or
**+1.37653 dB relative to a digital amplitude of 1**. The other four shaped
presets stay below 1 in this bounded fixture; their largest peak is
**0.820698832** (Filtered Warm Comp). This does not establish headroom for other
voicings, retriggers or host chains.

The earlier direct-core audit's Init values are reproduced: one-note peak
0.149426677/RMS 0.064390304 and ten-note peak 1.470950994/RMS 0.202776641.
Finite values above 1 are permitted by the diagnostic contract. They can clip
in a downstream chain but are not an arithmetic failure. No clipping, limiting
or preset changes were introduced by this review. The measured Bright Bell
excess was sent to the integrator before finalization.

## Sequence and units

All notes use the existing normalized impulse intensity **1.0**, corresponding
to full host note velocity in the adapter; it is not a measured hammer speed.
The one-note voicing uses physical index 24 (MIDI 52). The ten-note voicing is
physical indices **24, 28, 32, 36, 40, 44, 48, 52, 56, 60**, corresponding to
MIDI **52, 56, 60, 64, 68, 72, 76, 80, 84, 88**. These are simultaneous major-third
steps, matching the earlier audit's dense-voicing construction.

For each engine and voicing, prepare/reset starts with zero mechanics and
Sustain off. Events occur before the numbered output frame:

| Frame / time | Ordinary release | Sustain release |
|---|---|---|
| 0 / 0 s | Strike all keys, ascending index order | Same |
| 36,000 / 0.75 s | No event | Sustain down |
| 48,000 / 1 s | Release all keys, ascending index order | Same, while Sustain remains down |
| 96,000 / 2 s | No event | Sustain up |
| 144,000 / 3 s | End of capture | End of capture |

The six on-disk presets for each model are read from their actual `Comp` chunk
and decoded with the production state codec. Every decoded preset has Sustain
off and Expression exactly 1. Each effect instance is prepared and reset to its
preset controls, applying them immediately with a zero modulation phase.
The six effects consume the same core stream for a given engine/voicing/event
sequence; they retain independent tone histories and modulation phases. This
avoids six repeated identical physical renders without coupling effect state.

The measured order is the processor's stereo double path:
`engine output volts -> (32 * normalized Monitoring Gain) -> FrontPanelEffects`.
Expression is 1 and therefore does not modify the result. Monitoring gain is a
digital multiplier: **16x Init; 10x Warm Comp, Mellow and Slow Pan; 9x Bright Bell
and Gentle Pulse**. Output peak and RMS values below are **normalized digital
audio amplitudes after monitoring and effects**, not calibrated volts, dBV or
acoustic levels. A magnitude of 1 is the reference for the over-range counts.

Peak is the maximum absolute value across both channels. RMS is
`sqrt(sum(left^2 + right^2)/(2 * frame_count))`, accumulated in `long double`.
Counts identify output frames with either channel exceeding magnitude 1; the
raw record also retains per-channel peaks, RMS and sample counts. Direct has
zero engine delay; Filtered and Quadrature retain their causal 48-frame delay.
No alignment, trimming, float32 conversion or silence threshold is applied.

## Held-note levels

These values cover frames 0 through 47,999 (one second). Held-phase metrics
were exactly identical in both release scenarios, so each combination appears
once. The final column counts frames exceeding magnitude 1 in the ten-note case.

| Engine | Preset | One-note peak | One-note RMS | Ten-note peak | Ten-note RMS | Frames > 1 / 48,000 |
|---|---|---:|---:|---:|---:|---:|
| Direct | Init | 0.149426677 | 0.064390304 | 1.470950994 | 0.202776641 | 9 |
| Direct | Warm Comp | 0.105728798 | 0.046617109 | 0.813399796 | 0.132618382 | 0 |
| Direct | Bright Bell | 0.111740080 | 0.032113282 | 1.117400802 | 0.113047366 | 2 |
| Direct | Mellow | 0.097881571 | 0.043131885 | 0.767485175 | 0.127180870 | 0 |
| Direct | Slow Pan | 0.085388910 | 0.035361438 | 0.717187737 | 0.110096005 | 0 |
| Direct | Gentle Pulse | 0.075160629 | 0.027967693 | 0.741632425 | 0.092545401 | 0 |
| Filtered | Init | 0.161043907 | 0.064386313 | 1.598787884 | 0.202679675 | 8 |
| Filtered | Warm Comp | 0.105728555 | 0.046613667 | 0.820698832 | 0.132559021 | 0 |
| Filtered | Bright Bell | 0.117220449 | 0.032111206 | 1.163358058 | 0.112986004 | 1 |
| Filtered | Mellow | 0.097881343 | 0.043128982 | 0.762585796 | 0.127126556 | 0 |
| Filtered | Slow Pan | 0.085480575 | 0.035359585 | 0.744927962 | 0.110047531 | 0 |
| Filtered | Gentle Pulse | 0.080520103 | 0.027966645 | 0.799284313 | 0.092502590 | 0 |
| Quadrature | Init | 0.160704235 | 0.064385835 | 1.595391288 | 0.202665058 | 8 |
| Quadrature | Warm Comp | 0.105728503 | 0.046613328 | 0.812320352 | 0.132549724 | 0 |
| Quadrature | Bright Bell | 0.118057336 | 0.032110959 | 1.171727127 | 0.112977454 | 1 |
| Quadrature | Mellow | 0.097881295 | 0.043128668 | 0.756121292 | 0.127117717 | 0 |
| Quadrature | Slow Pan | 0.085480532 | 0.035359326 | 0.738417323 | 0.110039802 | 0 |
| Quadrature | Gentle Pulse | 0.080621124 | 0.027966440 | 0.800294615 | 0.092495995 | 0 |

All over-range samples occur in the held phase. In both scenarios, Bright Bell
has two over-range frames in Direct and one each in Filtered and Quadrature;
Init has nine, eight and eight respectively. The complete three-second peaks
are therefore the same as the held peaks. Both channels are identical in these
two nonmodulated presets. These counts describe generated floating-point values;
the probe did not send them to an audio device.

## Release and sustain observations

All 36 sustained-release second segments (frames 48,000–95,999) have greater
RMS than the matching ordinary-release segment. Each segment in every case
remains finite and contains nonzero samples. The following Init figures expose
the scale of the release behavior; all preset-specific segment values are kept
in the raw record.

| Engine | Notes | RMS after ordinary note-off, 1–2 s | RMS after sustained note-off, 1–2 s | Sustain-case RMS at 2.9–3.0 s |
|---|---:|---:|---:|---:|
| Direct | 1 | 0.005247610 | 0.028723790 | 1.43850754e-14 |
| Direct | 10 | 0.017668220 | 0.090870148 | 4.36390673e-14 |
| Filtered | 1 | 0.005274606 | 0.028718949 | 1.45703495e-14 |
| Filtered | 10 | 0.018155127 | 0.090944140 | 4.43951921e-14 |
| Quadrature | 1 | 0.005274604 | 0.028718939 | 1.45703444e-14 |
| Quadrature | 10 | 0.018155112 | 0.090944068 | 4.43951575e-14 |

Across all ordinary-release cases the last 100 ms has maximum RMS
**9.220382729e-27** and maximum absolute sample **4.103474428e-26**.
Across all sustain-release cases, one second after pedal-up, the same window
has maximum RMS **4.439519212e-14** and maximum absolute sample
**2.085999887e-13**. Tiny floating-point tails remain nonzero; this is decay, not
an assertion of bit-exact silence. In a post-run sanity check, every sustained
case's final-window RMS was less than 1e-10 times its 1–2 s sustained RMS. This
ratio is a descriptive check of this capture, not a new acceptance threshold.

## Commands, provenance and retained data

The worker read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`,
`docs/ROADMAP.md`, `project/state.json`, the starter generator/README, the earlier
[agent 002 audit](002-audio-audit.md), relevant engine/effects/state code and the
processor's monitoring/effect ordering. The assignment is a bounded review
under the integrator's existing HOST-005 claim; no competing task was selected.

Compilation and the successful probe run used these commands from the repository
root (the run was wrapped in Python `subprocess.run` to retain output and elapsed
time):

```sh
c++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror -Iinclude \
  build/prealpha-review011/preset_levels.cpp \
  build/prealpha-core/librhodes_core.a \
  -o build/prealpha-review011/preset_levels
build/prealpha-review011/preset_levels presets/starter \
  > build/prealpha-review011/results.ndjson \
  2> build/prealpha-review011/run-stderr.txt
python3 tools/generate_starter_presets.py --check
```

Compilation emitted no diagnostics and exited 0. The probe exited 0 in 5.226996
seconds of wall-clock time; that administrative duration is not an audio-device
or real-time performance measurement. Its 12 engine traces contain **1,728,000
core frames**; the six independent panels yield **10,368,000 stereo effect
frames** across 72 cases. The bank byte check exited 0 and reported all 18 files
and the manifest current. A post-run Python readback checked the record count,
phase lengths, finite/nonzero fields, identical held metrics across scenarios,
and the release comparisons described above. No full build, CTest suite,
loaded-module run or listening session was performed by this worker.

An initial attempt to use `/usr/bin/time` exited 127 because that optional
executable is absent; it did not launch the probe. Python timing was then used
for the successful run. A preliminary attempt to read a Makefile flags path
also found no file because the supplied build uses Ninja; its actual flags were
read from `build.ninja`. Neither condition affected the completed numerical run.

The environment was Linux x86-64 with GCC **14.2.0** (Debian 14.2.0-19), using
the integrator-supplied Release `librhodes_core.a`. This worker did not rebuild
the core. The temporary probe source and executable live under the ignored
`build/prealpha-review011` directory. The raw JSON embeds the **complete probe
source** and exact commands, together with SHA-256 values for the archive,
executable, transitive project headers, relevant source, generator, manifest and
all 18 input files. It therefore preserves the measured 9x Bright Bell bank even
if a later worker regenerates presets.

Raw record: [011-preset-levels.json](../../validation/prealpha-20261201/011-preset-levels.json).

Raw record SHA-256: `575f4aea0bdcc2fd9b98384a9a671b41c78ff26a23cd8fbc446ae52c6f82d6ea`.

| Input | SHA-256 |
|---|---|
| `src/research_engine.cpp` | `01c2a9f7f9f7cfa4f759be56770178f32a71a28667d4ac6ab390e03ff7a95814` |
| `include/rhodes/front_panel_effects.hpp` | `e8998a71f848a14b617317f88447a8655dde60fefb7981762fb15ad0de3fa7d0` |
| `tools/generate_starter_presets.py` | `cfd7487d4e93e377646aecf0ebbcc4551e77abc196c0676248b78b5da0767147` |
| `presets/starter/manifest.json` | `4157dda90c95710657cb1ea6ded038dad29ac6f429417fcef9e29b5663fbdf68` |
| `build/prealpha-core/librhodes_core.a` | `b21d7e3e1a4e22ec4555b6cb5bb249b0dc78df16b6766a99dff9f621ddcc3418` |
| `build/prealpha-review011/preset_levels.cpp` | `c0b3474ab10661287f6090e4bc0b03728f23c042e8e7fad349712f2c13811a87` |

## Handoff and limits

Preserve Init's legacy defaults. The integrator has the concrete Bright Bell
headroom finding and can scope a later preset attenuation with a fresh,
separately retained result; this report must remain unchanged. Lower gain can
add margin for this fixture without guaranteeing every performance is within
full scale. The existing user guidance to monitor levels and adjust Volume
remains applicable.

The core uses synthetic parameters. This direct numerical exercise does not
validate the VST3 loader, host event ownership, parameter smoothing under
automation, named-DAW behavior, arbitrary retriggers, all keyboard voicings,
other sample rates, float32 output, representative device deadlines, listening
approval or measured Rhodes fidelity. Production state decoding is used to
obtain controls, so this is not an independent state-codec correctness oracle.
The separate loaded-preset worker and integrator own that qualification.

Only this report and its raw JSON are intended repository deliverables. No
canonical acceptance or fidelity status is promoted by the finite-output result.
