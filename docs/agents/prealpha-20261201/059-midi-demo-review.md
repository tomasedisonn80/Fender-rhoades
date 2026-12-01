# Agent 059 — Independent MIDI audition review

Date: 2026-12-01. Actual scoped worker 059/100. Reviewed the delivered MIDI,
generator and playback wording for the integrator's existing HOST-005 task.
Only this report was written; no product, Git, canonical-state or nested-worker
action was taken.

## Result

**No defect found in the reviewed file or its stated musical/event bounds.**
An independent Python standard-library parser read `demos/prealpha-demo.mid`
directly. It did not import the generator or the repository's test decoder.
It checked chunk boundaries, canonical one-to-four-byte VLQs, explicit event
status/data bytes, monotonic absolute ticks, equal-time control/off/on ordering,
meta lengths, unique terminal end-of-track and full consumption of the file.
A second walk tracked owners and pedal-latched pitches through every event.
Both walks completed with all assertions satisfied (process exit 0).

| Independently decoded property | Observed result |
| --- | --- |
| File/chunks | 812 bytes; six-byte `MThd` payload; one 790-byte `MTrk` payload; no trailing bytes |
| Header | Format 0; one track; 480 ticks per quarter note |
| Events | 181 total: 80 note-ons, 80 explicit note-offs, 17 CC64 events, four meta events |
| VLQs | 185 decoded values: 153 one-byte and 32 two-byte values, including four meta-length values; no malformed/noncanonical encoding |
| Meta events | Exactly one each: track name, tempo (`500000` microseconds/quarter), meter (`4,2,24,8`, meaning 4/4), end-of-track |
| Channel/status | MIDI channel 1 only; `0x90`, `0x80`, `0xB0`; CC64 values only 0/127 |
| Notes | 80 positive-duration notes, ten per bar; pitch 41–74; note-on velocity 55–76; note-off velocity zero |
| Durations | 64 notes of 360 ticks, eight of 1320 ticks, eight of 180 ticks |
| Ownership | Maximum five simultaneous owners; no overlapping owner of one pitch; every note-on has a later matching note-off |
| Pedal | Initial off at tick 0; eight on/off cycles; maximum six distinct held or pedal-latched pitches |
| Final cleanup | Last note-off at tick 14820; last pedal-off at tick 14880; no owners or pedal-latched pitches remain |
| End | Tick 15360: eight 4/4 bars, 16 seconds at the encoded 120 BPM; 480 ticks / 0.5 seconds after final pedal-off |

The generator source describes the same deterministic notes, explicit status
bytes and ordering. The read-only command
`python3 tools/generate_prealpha_demo.py --check` also returned exit 0; that
equality check supplements the independent decode above. No focused or full
unit suite was repeated.

## Guide and supported-input review

`demos/README.md` and the audition paragraph in `docs/PREALPHA.md` agree with
the actual duration, channel, tempo, meter, pitch/velocity and cleanup results.
The named progression matches the generator's bass/chord voicings, with the
documented short upper notes. The file contains no program change, pitch bend,
pressure, expression, SysEx, audio or embedded preset.

Source inspection of `plugins/vst3/processor.cpp` confirms typed note-on/off
support; `plugins/vst3/controller.cpp` maps CC64 to Sustain on channel 1.
The file's pitches fit the documented synthetic MIDI 28–100 range. The guide
correctly requires the host to preserve and translate CC64, route the imported
track, and apply the matching variant's Warm Comp preset separately.

The five-owner/six-pitch statements describe this input sequence; they do not
establish a CPU bound or exclude continuing mechanical tails. The guide makes
that distinction, warns that host tempo changes elapsed time, and describes
mid-clip seeking/stopping as host-dependent. Its 0.5-second release interval is
not represented as guaranteed silence. The wording identifies an original
synthetic audition and explicitly withholds stress-benchmark, measured-Rhodes,
listening-approval and DAW-playback claims.

No DAW import, plug-in playback, audio rendering, listening, timing benchmark,
cross-platform run or physical-fidelity observation was performed. The next
useful separate check is a named-host import/playback observation with CC64
routing and final release recorded against the exact asset hash.

## Source binding

| Reviewed file | SHA-256 |
| --- | --- |
| `demos/prealpha-demo.mid` | `bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199` |
| `demos/README.md` | `929e173e75a43893cbe5614a9d5685d2ed04db4ff0e5b9471a15aea326cdc0bc` |
| `tools/generate_prealpha_demo.py` | `d3c4cd4939f0801d8577b354219935f31e3468fce1f2d7794e72d75efabdd451` |
| `docs/PREALPHA.md` | `1ed55c5a60bce79dea95dd96dac0eb83a43fa5bea2a47356e993818d6ccb776b` |
