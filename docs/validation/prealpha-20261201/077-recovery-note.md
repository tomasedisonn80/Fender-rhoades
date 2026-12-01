# Agent 077 demo-probe evidence recovery note

Date: 2026-12-01. Prepared by `/root/a087_recovered_probe_integrity` after the
original executor became unavailable and the integrator restored the repository.
This note supplements the unchanged
[original agent 077 report](../../agents/prealpha-20261201/077-loaded-demo-probe.md).
It records recovery limits; it does not report a new compile, render or test run.

## What was recovered

Agent 077 recovered the report, executed harness, numerical output, run manifest,
logs and compiler arguments from its original tool-call context. Agent 087 then
read the recovered files, checked hashes and links, compared available inputs
with the recorded manifest, reconciled the numerical totals and inspected the
harness source. These are document and source inspections only.

Two files have independently recorded pre-loss hashes that match their restored
bytes exactly:

| File | Historical SHA-256 confirmed after recovery |
| --- | --- |
| Original report | `3c5994a2288ac87b66a5d6127cfa3a0c973ef21734006da7a70bea3b302f63cf` |
| [Executed harness source](077-loaded-demo-probe/loaded_demo_probe.cpp) | `adfaf9c8ccd355ca4546e4449699ffba999158d814ba538a439d97399a6544fe` |

Agent 077 reports recovery of `results.json`, `run_manifest.json`, `run.log`,
`compile.log` and `compile_attempt1.log` from complete captured text. No separate
pre-loss file hashes were available to this review for those five files. Their
current hashes below identify the retained copies; they do not independently
prove that every original byte was recovered.

The two compiler-command JSON files are explicitly **partial recoveries**.
Their compiler argument lists and observed exit codes were recovered, but their
original `started_utc` values were never printed and could not be recovered.
Each now records null for that field and includes a recovery explanation.
No replacement timestamp was invented. These two JSON files do not reproduce
all original bytes.

**Qualification of the original report:** its statement that the successful
compiler-command file records a timestamp described the original pre-loss record.
That compiler-start timestamp, and the first-attempt compiler-start timestamp,
are no longer available in the recovered records. The report is preserved
unchanged because its historical hash is part of the evidence chain. The run's
own start/end timestamps remain present in the recovered run manifest; those
are distinct fields, not substitutes for the lost compiler times.

## Inputs and unavailable binaries

The manifest contains eleven inputs with identical before/after hashes. This
review independently matched six available inputs: the MIDI file, the reused
starter-preset host source, the three Warm Comp preset files and the retained
copy of the executed harness. All eight local links in the original report
resolve to retained files.

The following original binary inputs are unavailable at their recorded paths:
the probe executable, `librhodes_vst3_loader_support.a`, and the Direct, Filtered
and Quadrature module binaries. Their historical hashes remain in the
[run manifest](077-loaded-demo-probe/run_manifest.json), but the files were not
recreated, replaced with later CI binaries or rehashed during this review.
Other linked SDK static libraries are named in the recovered command; this
recovery does not supply their original binary files or add missing historical
hashes. The manifest is not a complete build-dependency inventory.

## Consistency of the retained observation

The [numerical record](077-loaded-demo-probe/results.json) describes one
16-second MIDI performance per variant, at 48,000 Hz, 256-frame callbacks,
stereo float32 and each variant's Warm Comp preset. Its totals reconcile to
9,000 accepted callbacks, 2,304,000 stereo frames and 4,608,000 finite channel
samples. All reported samples-over-unity counts are zero. These are retained
observations for that input, not a universal output-level guarantee.

The source initializes both output channels to NaNs and requires finite output
after each successful callback before accumulation. It dynamically loads actual
modules, imports presets through the SDK, independently parses the MIDI, maps
CC64 through the controller interface, and checks final processor sustain via
component state. The recorded final tails remain nonzero; neither the source
nor this note establishes silent internal voices at clip end.

The original missing-include compiler failure and successful empty compiler log
are retained separately. No production defect is inferred from that initial
harness compilation error. The executed source is the final successful harness,
not a retained copy of the initial failing translation unit.

## Current retained-copy inventory

These hashes were calculated during recovery review. Only the first two files
in the preceding historical-hash table have the stated independent pre-loss
hash confirmation.

| Retained file | Bytes | Current SHA-256 |
| --- | ---: | --- |
| [results.json](077-loaded-demo-probe/results.json) | 2,712 | `aee3eecd1c824153ec95f83cf90f27b7ac7256b946ac3b3a041d46ff9b478d07` |
| [run_manifest.json](077-loaded-demo-probe/run_manifest.json) | 4,056 | `236e809da25b44a690ac6f9924e3192c5c6424870970dcffd48396d6208aaa92` |
| [run.log](077-loaded-demo-probe/run.log) | 249 | `c1f019c95b37caf6a6ce16d92ce6a9ded952731e723aa992a6f2bff01537da5c` |
| [compile.log](077-loaded-demo-probe/compile.log) | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| [compile_attempt1.log](077-loaded-demo-probe/compile_attempt1.log) | 721 | `d5d60230e40481c15a5ee1e6c165cdc8bbd0bfda6e5f0bafe2b3d53ead5b7f1d` |
| [compile_command.json](077-loaded-demo-probe/compile_command.json) | 1,547 | `2794d01165ed59668475530dae0d5c8be55afdffcd739fc332402a5d177ebb57` |
| [compile_attempt1_command.json](077-loaded-demo-probe/compile_attempt1_command.json) | 1,547 | `037abe4e7a2a659bdcef5a116c8ae7aa1796042862697a51605d3df83ee50cc7` |

## Use in acceptance

Carry this note with any use of agent 077's report. The recovered probe can
supplement separately retained Linux build and loaded-module evidence. It is
not a fresh execution, a complete preservation of every original artifact, or
proof that the later source revision was compiled into these unavailable
binaries. No native DAW, listening, device-timing, other-platform, signing or
physical-fidelity claim is added.
