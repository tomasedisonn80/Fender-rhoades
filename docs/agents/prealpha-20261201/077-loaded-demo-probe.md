# Agent 077 — loaded demo integration probe

## Assignment and outcome

Actual agent **077/100** completed the assigned optional integration probe on
2026-12-01. **Passed within the bounded SDK-loaded Linux scope.** The actual
`demos/prealpha-demo.mid` was independently parsed and rendered through each of
the three existing production `.so` modules after importing that variant's
actual `02-Warm-Comp.vstpreset` through the official SDK `PresetFile` API.

No product source, CMake file, existing test source, Git state, task state or
another agent's files were changed. The harness and executable were created
under ignored `build/prealpha-review077`; only the assigned report and retained
evidence directory are additions intended for integration. No full test suite
was run.

## Method and independence boundary

Read the agent contract, README, live project dashboard, roadmap, canonical
HOST-005 task and relevant host fixture. The integrator supplied this bounded
assignment, so the worker did not select or claim another task.

The exact executed [harness source](../../validation/prealpha-20261201/077-loaded-demo-probe/loaded_demo_probe.cpp)
adapts the SDK-only module/instance, preset inspection and audio buffer host
infrastructure from `tests/cpp/vst3_starter_presets_test.cpp`. It links the
existing SDK loader support, `sdk_hosting`, `sdk_common`, `base` and
`pluginterfaces` static libraries. It does **not** link the instrument core,
processor, controller or production state codec into the host executable.
Actual production modules are opened by the SDK dynamic module loader.

A new bounded SMF parser reads the actual MIDI file's bytes, track boundary,
variable-length deltas, channel events and tempo. It does not call or import the
MIDI generator or its Python tests. Tick positions are converted to sample
offsets using the file's tempo and PPQ. The host assigns paired note IDs to each
actual note-on/off and rejects unmatched or overlapping same-channel/same-pitch
ownership in its parsed input. CC64 is resolved through the loaded controller's
public `IMidiMapping` interface, then delivered as sample-offset parameter
points through `ParameterChanges`; the host mirrors those points into the
controller as ordinary host synchronization.

Each module receives **48,000 Hz, 256 frames per callback, stereo float32** for
exactly **768,000 frames / 16 seconds**. Every output sample is initialized to
NaN before each callback, and the probe requires both channels to be finite
after a successful `process()` return. It measures peak magnitude, nonzero
samples and samples exceeding absolute value 1. It reads final processor
sustain independently from the component's exported state; controller sustain
is reported separately as host-mirrored state.

## Executed results

The independent parser observed format 0, one track, PPQ 480, tempo 500,000
microseconds per quarter note, and end tick 15,360. It found **80 note-ons,
80 matched note-offs, 17 CC64 events and 4 metadata events**, with pitches
41–74. Maximum simultaneous input note ownership was 5, and maximum notes per
256-frame callback was 5; maximum CC64 points per callback was 1. All input note
owners were released and the final pedal event was off.

| Actual loaded variant | Accepted callbacks | Finite stereo samples | Peak absolute sample | Samples with absolute value greater than 1 | Final processor sustain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 3,000 | 1,536,000 | 0.24851396679878235 | 0 | 0 |
| Filtered | 3,000 | 1,536,000 | 0.24851281940937042 | 0 | 0 |
| Quadrature | 3,000 | 1,536,000 | 0.24851258099079132 | 0 | 0 |

All 160 note events and 17 CC64 points reached each variant's SDK input
containers, every process callback returned `kResultOk`, and each rendered
nonzero audio on both channels. The public CC64 mapping resolved to parameter
ID 1 in all three modules. Direct and Filtered had 1,536,000 nonzero channel
samples each; Quadrature had 1,535,998. The two zero channel samples in the Quadrature trace are included in its
finite-sample count.

The aggregate run accepted **9,000 callbacks**, producing **2,304,000 stereo
frames / 4,608,000 finite channel samples**. Nonzero release tails remain inside
the final half-second: peak magnitudes were approximately 0.0959613, 0.0959608
and 0.0959607 respectively. This probe does not assert that the mechanical output
is silent at clip end.

[Numeric JSON](../../validation/prealpha-20261201/077-loaded-demo-probe/results.json)
contains exact values, event counts, RMS, tail peaks and explicit limitations.
[The run log](../../validation/prealpha-20261201/077-loaded-demo-probe/run.log)
records the three completed cases. The process ran from
**2026-12-01 19:38:07.915 UTC** to **19:38:15.827 UTC** with exit code 0; this
elapsed interval is provenance, not an audio-device timing result.

## Commands and provenance

Environment setup:

```sh
source /workspace/scratch/65a43d553c6e/.tools/build-env.sh
```

The [successful compiler command](../../validation/prealpha-20261201/077-loaded-demo-probe/compile_command.json)
records every compiler argument, absolute SDK/library path, timestamp and exit
code. GCC compiled with C++20, `-O3`, `-DNDEBUG`, `-DRELEASE=1`, and the existing
strict warning set (`-Wall -Wextra -Wpedantic -Wconversion -Wshadow -Werror`).
It exited 0 with an empty [successful compiler log](../../validation/prealpha-20261201/077-loaded-demo-probe/compile.log).

The actual execution, from repository root, was:

```sh
build/prealpha-review077/loaded_demo_probe \
  build/prealpha-vst3/VST3/Release/RhodesResearch.vst3 \
  build/prealpha-vst3/VST3/Release/RhodesResearchFiltered.vst3 \
  build/prealpha-vst3/VST3/Release/RhodesResearchQuadrature.vst3 \
  presets/starter demos/prealpha-demo.mid build/prealpha-review077/results.json
```

The [run manifest](../../validation/prealpha-20261201/077-loaded-demo-probe/run_manifest.json)
retains the fully expanded command, Linux environment, start/end UTC, exit code
and before/after SHA-256 hashes. MIDI, presets, module binaries, harness source,
harness executable, reused host source and loader archive were unchanged
across the run. The executed harness source hash is
`adfaf9c8ccd355ca4546e4449699ffba999158d814ba538a439d97399a6544fe`;
the MIDI hash is
`bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199`.
The three loaded `.so` hashes are recorded in that manifest. The retained source
copy was byte-compared against the executed source and its recorded SHA-256.

One initial harness-only compile failed because the MIDI controller constants
header was not included. Adding the public SDK
`pluginterfaces/vst/ivstmidicontrollers.h` include corrected that setup error.
The [first command](../../validation/prealpha-20261201/077-loaded-demo-probe/compile_attempt1_command.json)
and [first compiler diagnostic](../../validation/prealpha-20261201/077-loaded-demo-probe/compile_attempt1.log)
are retained. No product defect or product change is inferred from this local
host compilation error. The retained harness source is the successfully
compiled and executed version.

## Limits and handoff

This is one original MIDI file, one preset per variant, one sample rate, one
block size, one sample format and one output layout on Linux. Callback success
and aggregate output do not prove that a named DAW imports the file correctly,
that every individual note has a perceptually correct envelope, or that a
listener approves the sound. No audio-device scheduling, underrun, deadline,
DAW transport/seek, editor, other-platform or listening check was performed.
Input note ownership cleanup is established by independent parsing; this probe
does not expose the modules' internal live-voice count. Final processor sustain
is read from exported state; final controller sustain reflects host mirroring.
These observations do not establish physical fidelity or release readiness.

**Next actionable step:** the integrator can register this evidence as the
bounded Linux loaded-demo integration result, while preserving the documented
unverified DAW-import and listening boundaries. A named-DAW import/playback
session remains separate work if that claim is desired.
