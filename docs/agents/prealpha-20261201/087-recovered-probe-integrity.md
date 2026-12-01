# Agent 087 — Recovered demo-probe integrity

## Scope and decision

This bounded HOST-005 review audits recovery of agent 077's Linux loaded-demo
record after executor loss. **The recovered record is internally consistent,
with explicitly incomplete compiler metadata and unavailable original binaries.**
It is supplementary historical evidence, not a new execution or a replacement
for retained native build and test artifacts.

Read the operating and acceptance contracts, README, roadmap, generated dashboard,
canonical HOST-005 definition, original report, all eight retained evidence files
and the relevant harness implementation. Only this report and the separate
[recovery note](../../validation/prealpha-20261201/077-recovery-note.md) are assigned
writes. No product tests, native execution, Git operations or state mutation were
performed.

## Byte integrity and recovery boundary

Python SHA-256 checks reproduce the two hashes recorded before the loss:

- Original report: `3c5994a2288ac87b66a5d6127cfa3a0c973ef21734006da7a70bea3b302f63cf`.
- Executed harness source: `adfaf9c8ccd355ca4546e4449699ffba999158d814ba538a439d97399a6544fe`.

The manifest's eleven before/after hashes agree. Six surviving inputs match their
recorded hashes: MIDI, reused starter-preset host source, three Warm Comp presets,
and the retained harness copy. The original executable, loader archive and three
loaded module binaries are absent from their recorded paths; those five inputs
cannot be rehashed in this restored checkout. The later CMake repair is not an
input listed in this probe manifest and does not constitute a replay.

Agent 077 reports restoring results, manifest and logs from complete captured
tool text. No separately retained pre-loss file hashes were available for these
files, so this review cannot independently certify their original byte identity.
The recovery note freezes their current hashes without presenting those hashes
as historical confirmation. All eight original report links resolve.

Both compiler-command files retain arguments and exit codes, set `started_utc`
to null, and explicitly describe partial recovery. Their identical argument lists
are consistent with the reported source-only include repair between attempts.
The separate note qualifies the original report's statement that every compiler
timestamp is retained; the original report remains unchanged.

## Numeric and source consistency

The three recorded cases each contain 3,000 callbacks at 256 frames and 48 kHz:
768,000 frames and 1,536,000 finite channel samples per variant. Totals reconcile
to 9,000 callbacks, 2,304,000 stereo frames and 4,608,000 finite channel samples.
Reported over-unity counts are zero; nonzero counts, per-variant peaks and final
sustain values agree with the run log and report.

Source inspection confirms actual SDK module loading, matching preset import,
public CC64 mapping, bounded independent SMF parsing, paired note ownership and
sample-offset delivery. Each output buffer starts with NaNs; successful processing
must overwrite both channels with finite samples before accumulation. Processor
sustain comes from exported component state; controller sustain is host mirrored.
The JSON's passed status is emitted after all three render procedures complete.

## Limits and handoff

These checks assess restored documents and source logic, not the authenticity of
a new performance. Original compile-start times and binaries remain unavailable.
No general clipping, internal voice cleanup, DAW, listening, device deadline,
other-platform or physical-fidelity claim follows. Preserve the original report,
carry the recovery note alongside any citation, and rely on separately retained
native artifacts for current build qualification.
