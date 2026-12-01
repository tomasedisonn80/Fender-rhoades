# Agent 055 — Original pre-alpha MIDI audition asset

Date: 2026-12-01. Actual scoped worker 055/100, assigned by the pre-alpha
integrator. Scope: an original deterministic MIDI audition, its generator,
independent tests and playback guidance. Packaging belongs to agent 056 and
build/helper/CI integration belongs to agent 057. No Git operation, canonical
state mutation, claim operation or nested agent was used.

## Result

Added [`demos/prealpha-demo.mid`](../../../demos/prealpha-demo.mid) and its
[playback guide](../../../demos/README.md). A user can import the file onto a
track hosting one of the existing instruments and select that variant's
**Warm Comp** starter preset, without a hardware MIDI controller. The guide
describes generic host routing, tempo/meter, CC64 preservation, full-clip
playback and the limits of stopping or seeking mid-phrase. It does not claim
a DAW import, listening session or physical-instrument comparison was run.

The 812-byte asset is an original synthetic composition created for this task,
using a conventional chord progression and a short repeated rhythm. It contains
no external song transcription, samples or audio. No third-party code or new
dependency was introduced; no licensing or public-release decision was made.

| Property | Delivered value |
| --- | --- |
| Container | Standard MIDI File format 0; one `MTrk` after one six-byte `MThd` payload |
| Clock | 480 ticks per quarter note; 500000 microseconds per quarter note / 120 BPM |
| Meter and duration | 4/4; eight bars; end-of-track at tick 15360 / 16 seconds |
| Input channel | MIDI channel 1, encoded as channel nibble 0 |
| Channel events | Explicit note-on, explicit note-off, sustain CC64 values 0/127 |
| Meta events | One track name, one tempo, one time signature, one final end-of-track |
| Phrase | Cmaj7–Am7–Dm7–G7–Fmaj7–Am7–Dm7/G–Cmaj7 |
| Notes and dynamics | 80 notes; pitches 41–74, within supported 28–100; velocities 55–76 |
| Ownership bound | At most five simultaneous note owners; no overlapping owner on one pitch |
| Pedal bound | At most six distinct held or pedal-sustained pitches; eight pedal cycles |
| End cleanup | Every note-on matched by a later note-off; no held owners; sustain released at tick 14880; final 480 ticks allow 0.5 seconds of tail |

The held/pedal count does not bound the model's decaying physical tails. The
end-of-track event does not erase mechanical state. A host playing at another
tempo changes elapsed time, and pedal behavior depends on its delivery of CC64
through the plug-in's mapped control. Program changes, pitch bend, pressure,
expression changes, other controllers and SysEx are absent.

## Generator contract and safe destinations

[`tools/generate_prealpha_demo.py`](../../../tools/generate_prealpha_demo.py)
uses only the Python standard library. Its stable integration API is
`generated_midi() -> bytes`; `DEFAULT_OUTPUT` names `demos/prealpha-demo.mid`.
`check_file(output: Path, expected: bytes) -> list[str]` returns read-only
verification errors, including invalid destination kinds. Import does not
require module registration in `sys.modules` and performs no file writes.

The CLI accepts `--check` and optional `--output PATH`. Default generation
creates a missing asset, leaves an identical existing file untouched and refuses
to overwrite different bytes. `--check` never generates directories or modifies
files. Existing ancestors and the leaf are inspected without resolving away
symlinks, including dangling links and paths containing `..`; symlinks and
nonregular destinations are refused before data reads or writes. It does not
inspect, delete or replace unrelated neighboring files.

New-file publication writes a temporary file in the destination directory and
uses an atomic hard link that refuses an existing destination, including one
created between validation and publication. This requires local hard-link
support. These are ordinary local path guards consistent with the preset
generator's ancestor checks, not a claim about hostile concurrent replacement
of parent directories. There is no forced-overwrite option; use a new output
path to review a changed composition.

## Independent validation executed

Environment: Linux x86_64, Python 3.12.14. These commands ran from the repository
root:

```sh
python3 tools/generate_prealpha_demo.py
python3 -m unittest discover -s tests/python -p test_prealpha_demo.py -v
python3 tools/generate_prealpha_demo.py --check
```

Generation and exact-byte verification returned status 0. The focused suite
passed **8/8 tests with no skips**. The tests in
[`tests/python/test_prealpha_demo.py`](../../../tests/python/test_prealpha_demo.py)
independently decode the asset's header, track length, event payloads and
variable-length quantities. Their musical checks walk the decoded events and
track note ownership, positive note duration, sustain state, pitch/velocity
bounds, bar coverage, maximum held/pedal sets and final cleanup. Those checks
are not an equality-only comparison with the generator.

Hand-authored malformed examples establish that the decoder rejects invalid
headers/chunks, trailing bytes, truncated channel/meta events, noncanonical or
overlong VLQs, invalid channel data, absent end-of-track and data following
end-of-track. A hand-authored delta of 128 exercises multi-byte VLQ decoding.
The decoder deliberately requires this asset's explicit status bytes, rather
than claiming to implement every valid SMF running-status or system-event form.

CLI checks generate identical bytes in two fresh destinations from another
working directory under `python -S`, verify the committed asset, and preserve
bytes/mtime on identical reruns. Missing/stale checks, attempted overwrite,
symlink leaf/ancestors/dangling links/`..`, directory destination, regular-file
ancestor and FIFO cases return failure without modifying the fixtures. The
FIFO case completed without opening the pipe. Local relative guide links to
the preset guide and rights document were checked for existence; the quickstart
link uses the repository URL and names the packaged `QUICKSTART.md` location.

No C++ build, loaded-module playback, DAW import, listening, audio-device timing,
cross-platform generator run or physical-fidelity test was performed here.
Agent 056 owns its separately reported package tests; they are not included in
this worker's eight-test count.

## Source binding

SHA-256 after the final guide-link correction; generator, test and MIDI bytes
are unchanged from the successful focused suite:

| File | SHA-256 |
| --- | --- |
| `demos/prealpha-demo.mid` | `bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199` |
| `demos/README.md` | `929e173e75a43893cbe5614a9d5685d2ed04db4ff0e5b9471a15aea326cdc0bc` |
| `tools/generate_prealpha_demo.py` | `d3c4cd4939f0801d8577b354219935f31e3468fce1f2d7794e72d75efabdd451` |
| `tests/python/test_prealpha_demo.py` | `3961aab0274f2582a6df58bd320162305a1640c4e1c971abd4feb13b885ee79c` |

Changed paths are the four files above and this report. The integrator and
agents 056/057 received the exact paths and stable generator contract before
integration. The next distinct observation is to import this exact asset into
a named host with a source-bound pre-alpha package, confirm MIDI/CC64 routing
and final release, and record the host version and actual playback result.
