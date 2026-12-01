# Play the pre-alpha without a MIDI controller

[`prealpha-demo.mid`](prealpha-demo.mid) is a small original synthetic composition
for auditioning the instrument. It contains note and pedal instructions, with no
audio, samples, external song transcription or preset embedded in the file.

## Import and play

1. Create a MIDI/instrument track in your VST3-capable host and insert **Rhodes
   Research Prototype**, **Rhodes Research Filtered** or **Rhodes Research
   Quadrature**. Route the track to your normal audio output.
2. Release any held keys and pedal, then load **Warm Comp** from the matching
   variant's starter presets: `presets/starter/Direct/02-Warm-Comp.vstpreset`,
   `presets/starter/Filtered/02-Warm-Comp.vstpreset` or
   `presets/starter/Quadrature/02-Warm-Comp.vstpreset`. See the
   [preset guide](../presets/README.md) for manual settings and host limitations.
3. Import or drag `prealpha-demo.mid` onto that instrument track, with the clip
   starting at a bar boundary. Some hosts create a separate MIDI track; route
   that track to the instrument if needed. Import menus differ by host.
4. Set the project to **120 BPM, 4/4** if your host does not adopt the file's
   tempo and meter. Check that the clip retains its sustain/CC64 events and
   sends on **MIDI channel 1**.
5. Play from the clip's beginning through its end. Listen at a comfortable
   monitor level and check the track/master meters; lower the instrument's
   Volume/Monitoring Gain if needed. The phrase ends with its keys and pedal
   released, followed by half a second for the release tail at 120 BPM.

The file runs for **8 bars / 16 seconds at 120 BPM**. A different host tempo
changes its playback time. Start from the beginning to deliver the initial
pedal-off event; stopping early or seeking into the clip depends on your host's
note/pedal cleanup. If sound keeps ringing, follow the troubleshooting steps in
the [pre-alpha quickstart](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/PREALPHA.md)
(also `QUICKSTART.md` in an install archive). A release tail may outlast the
clip; the MIDI end is not a command to erase the instrument's mechanical state.

## What the phrase exercises

The progression is Cmaj7–Am7–Dm7–G7–Fmaj7–Am7–Dm7/G–Cmaj7, with two short chord
strikes, a bass note and a short upper note in each bar. Sustain lifts after
each bar's final note release. It uses pitches **41–74**, within the instrument's
supported MIDI **28–100** range, and note-on velocities **55–76**. At most **five
note owners** are active together, with at most **six distinct held or
pedal-sustained pitches** before pedal release. Decaying physical tails are not
included in that latter count.

The file is a **Standard MIDI File, format 0**, with one track, **480 ticks per
quarter note**, channel 1 notes, explicit note-offs and sustain **CC64** only.
Its other events describe track name, tempo, meter and end-of-track. It contains
no program changes, pitch bend, pressure, expression changes or other MIDI
controllers. Warm Comp restores Expression to `1x`; the clip does not override
that setting. The host must translate CC64 to the instrument's mapped Sustain
control for the pedal to work.

This short conventional chord/rhythm sequence was created for this project.
It demonstrates an input pattern for the current synthetic instrument; it is
not a measured Rhodes performance, a timbre reference, a stress benchmark or a
claim of listening approval. File structure and event cleanup have automated
checks. **DAW import and playback have not been tested for this demo.**

## Developer regeneration

From the source repository root with Python 3.11 or later:

```sh
python3 tools/generate_prealpha_demo.py --check
python3 tools/generate_prealpha_demo.py --output /path/to/new-demo.mid
python3 -m unittest discover -s tests/python -p test_prealpha_demo.py -v
```

The standard-library generator is deterministic and independent of the current
working directory. `--check` compares exact bytes without writing. Generation
creates a missing file, leaves an identical existing file untouched, and refuses
a different existing file, a nonregular destination or any symlink in the
output path. Use a new output path when reviewing a composition change. New-file
publication uses a temporary file and an atomic hard link on the destination
filesystem; it needs local hard-link support. Other files beside the MIDI are
left alone.

The generator and tests belong to the source repository; the audition file and
this guide can be used from a packaged build without Python. Project rights
remain described in [RIGHTS.md](../RIGHTS.md).
