# Synthetic starter presets

The [starter bank](starter/manifest.json) contains six settings for each of the
three VST3 instruments. These are starting points for the existing digital tone
shelves and stereo amplitude modulation. They do not change the physical model,
contain recorded notes, or represent a measured historical instrument.

## Load a preset

Insert the desired instrument on a MIDI/instrument track, then use your host's
**Import/Load VST3 preset** command and select a `.vstpreset` from the matching
`starter/Direct`, `starter/Filtered`, or `starter/Quadrature` directory. Host menus
and preset discovery differ; a host must support loading external VST3 presets.
The editor itself has no preset browser. A Direct preset cannot be loaded into
Filtered or Quadrature: each variant deliberately keeps its own processor ID.

Release held keys and the sustain pedal before loading. These are complete
configuration recalls: they restore Expression to `1x`, release Sustain, replace
the panel settings, and reset active notes through the existing state-recall
path. Save your own sound in the host before replacing it.

| Preset | Monitoring gain | Bass | Treble | Modulation |
|---|---:|---:|---:|---|
| Init | 16x | 0 dB | 0 dB | Off; exact plug-in defaults |
| Warm Comp | 10x | +2 dB | −3 dB | Off |
| Bright Bell | 7x | −2 dB | +3 dB | Off |
| Mellow | 10x | +1 dB | −6 dB | Off |
| Slow Pan | 10x | 0 dB | −2 dB | On, 0.25 intensity, 2.5 Hz |
| Gentle Pulse | 9x | −1 dB | +1 dB | On, 0.375 intensity, 5 Hz |

When entering these settings by hand, set **Expression to `1x`** and **Sustain
Off** for every preset. For an **Off** modulation row, set **Vibrato Off**,
**Intensity to `0x`** and **Speed to `6.25 Hz`**. Turning Vibrato off alone leaves
any prior intensity and speed values in place, so set all three to recreate the
full preset configuration.

The control labeled **Vibrato** enables opposed left/right amplitude modulation;
it is not pitch vibrato. Use a stereo output to hear its movement. The two
modulation presets use the same mono collapse behavior as the existing panel.
Gain is a digital monitoring multiplier, not a calibrated instrument level. The
lower gains in the shaped presets allow more room for EQ changes; clipping-free
output is not guaranteed for every chord, retrigger or host chain. Check your
host's meters and adjust Volume as needed.

## Regenerate or verify

From the repository root with Python 3.11 or later:

```sh
python3 tools/generate_starter_presets.py --check
python3 tools/generate_starter_presets.py
```

Use `--output-dir PATH` to generate a separate bank. That directory is dedicated
to generated files: regeneration refuses symlinks and unexpected files rather
than deleting or following them. Keep user-created presets elsewhere.

The manifest lists exact SHA-256 hashes, canonical normalized binary32 controls,
processor IDs, RHST state version and state bytes. Init retains the exact
16-byte version-1 default state. The other five settings use version 3; the
generator also preserves the version-2 expression encoding when requested by
its state encoder. No plug-in parameter IDs or serialization formats change.

The container follows the official pinned SDK's
[preset format definition](https://github.com/steinbergmedia/vst3_public_sdk/blob/586dc5e6c8012c3e4b01c79389375cbe96bdb1da/source/vst/vstpresetfile.h):
a `VST3` header, ASCII processor class ID, `Comp` state, optional `Info` metadata,
and a final `List` chunk table. The Python generator is an original standard
library implementation; it does not copy or vendor SDK source. Project and
third-party rights remain described in [RIGHTS.md](../RIGHTS.md) and the
[dependency inventory](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/DEPENDENCIES.md).
File-format checks do not by themselves establish named-DAW compatibility or
listening approval.
