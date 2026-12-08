# Fender Rhodes Mark I — Standalone & VST3 Flagship Instrument

`RhodesMarkI.vst3` and `rhodes_mark_i_standalone` provide a playable, sample-free, zero-allocation physical modeling 73-key Fender Rhodes Mark I Stage & Suitcase instrument alongside the existing research prototypes.

## Synthesis & Signal Chain Architecture

- **73-Key Physical Core (`include/rhodes/mark_i_engine.hpp`, `src/mark_i_engine.cpp`)**
  - Full E1–E7 range (MIDI 28–100) with zero voice stealing, Railsback electric-piano stretch tuning, and subtle deterministic per-key hand-voiced variation.
  - **5 Neoprene Hammer-Tip Construction Zones** (30A soft bass through 90A/wood treble) with finite-duration raised-cosine Hertzian strike excitation so soft playing yields warm fundamental bell tones and hard playing excites upper tine overtones and bark.
  - **6 Coupled Modes per Key**: fundamental, tonebar sympathetic 2nd partial, clamped-free cantilever tine bell overtone, secondary flexural overtone, crystalline attack transient, and mechanical keybed thump.
  - **2x Oversampled Asymmetric Magnetic Pickup**: Lorentzian flux-derivative nonlinearity producing velocity-dependent odd/even harmonic "bark", followed by a 73-pickup harp RLC resonance filter (~2.85 kHz).
  - **Continuous Damper & Key-Off Thump**: progressive register-dependent felt damping, continuous sustain pedal (CC64), phase-preserving retriggering, and mechanical damper release thump.
- **Vintage Studio Effects Rack (`include/rhodes/mark_i_effects.hpp`)**
  - Asymmetric JFET/tube Preamp Drive with DC blocker
  - TPT Bass & Treble tone stack (-12 to +12 dB)
  - 3-way Cabinet Voicing: `Direct DI`, `Suitcase 4x12`, `Twin Tube Amp`
  - Suitcase Optical Stereo Vibrato (auto-pan tremolo with Speed, Depth, Stereo Width)
  - Analog BBD Stereo Chorus (dual-LFO modulated delay with 6.2 kHz BBD tone)
  - Vintage 4-Stage Optical Phaser (Rate, Depth, Feedback)
  - Studio 8-Line Householder FDN Stereo Reverb (Decay, Damping, Mix)
  - Transparent Output Soft-Limiter
- **16 Factory Presets (`include/rhodes/mark_i_presets.hpp`)**: *1973 Mark I Suitcase*, *Classic Stage 73 DI*, *Warm Neo-Soul Bark*, *Crystalline Bell Ballad*, *70s Funk Phaser*, *Herbie Suitcase Pan*, *Dyno-My-Piano 80s*, *Dirty Twin Amp*, *Soft Felt Intimate*, *Gospel Warmth*, *Lo-Fi Dusty Suitcase*, *Jazz Fusion Lead*, *R&B Slow Jam*, *Vintage Mono Tremolo*, *Psychedelic Swirl*, and *Studio Clean Mastering*.

## Building & Running

### Standalone Application (`rhodes_mark_i_standalone`)

```sh
cmake -G Ninja -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target rhodes_mark_i_standalone rhodes_mark_i_engine_tests
ctest --test-dir build -R "^mark_i\." --output-on-failure
```

Launch the interactive desktop app (Linux ALSA audio/MIDI + X11/Cairo studio console):
```sh
./build/rhodes_mark_i_standalone
```

CLI options:
- `--list-presets` — list all 16 factory presets
- `--preset <0..15>` — select initial preset
- `--render-demo <out.wav>` — render an 11-second 48 kHz stereo WAV showcase
- `--headless-test` — run non-interactive verification across all 16 presets
- `--gui-smoke-test` — open the X11/Cairo window for 5 frames and exit cleanly

QWERTY controls in the Standalone GUI:
- `Z–M` / `Q–I`: 2-octave playable keyboard
- `-` / `=`: octave down / up
- `Space`: sustain pedal
- `F2` or **Browse**: search factory presets by name, style, or description.
  Use Up/Down and Enter, or click a result to load it. Escape closes the browser.
  Click a row's star or press `F3` to toggle the selected favorite.
  Click **Favorites** or press `F4` to filter the results.
  Favorites stay on this machine in `$XDG_CONFIG_HOME/fender-rhoades/favorites-v1`
  (default `~/.config/fender-rhoades/favorites-v1`).

Resize the Linux standalone window to scale the whole panel, including the
preset browser and piano keys. The panel keeps its aspect ratio.

Changing octaves affects new presses only. Held computer keys release their
original notes, and losing window focus releases the on-screen audition inputs.

Use Left and Right to step through presets. Drag a knob vertically to adjust
it, click cabinet or vibrato switches, or click the keyboard to audition notes.
The vertical position on a key controls strike velocity.

### VST3 Plugin (`RhodesMarkI.vst3`)

Click **Browse** in the editor to search the factory bank by name, style, or
description. Click a result, or use Up/Down and Enter to load it. Escape
closes the search without changing the preset. The standalone favorites
list is not exposed in the plug-in. In a host that supports drag-resizing plug-in windows,
the Mark I editor preserves its 13:7 proportions and scales its hit targets with the panel.
The logical size range is 780×420 to 1560×840.

Click **Velocity** to see incoming MIDI velocity mapped to internal strike
strength. Drag the graph's midpoint up for an easier touch or down for a
firmer touch, or choose **Soft Touch**, **Natural**, or **Firm Touch**.
Up and Down adjust the setting and Home restores Natural. You can audition
the on-screen piano while the graph is open. The graph edits the existing
automatable Velocity Curve parameter and does not change the preset format.

The **Chorus**, **Phaser**, and **Reverb** switches in the Studio Effects
Rack set the corresponding mix to zero and restore its previous wet level
on the next click. If that effect has not been used in the current preset,
the switch uses the preset's wet level or an initial audition level.
The mix is part of saved state. The remembered wet level while bypassed
belongs to the current plug-in instance, survives closing the editor, and
clears on preset recall.

With the pinned Steinberg VST3 SDK (`3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`):
```sh
cmake -G Ninja -S . -B build-vst3 -DCMAKE_BUILD_TYPE=Release \
  -DRHODES_BUILD_VST3=ON -DRHODES_BUILD_VST3_EDITOR=ON \
  -DRHODES_VST3_SDK_ROOT=/path/to/vst3sdk
cmake --build build-vst3 --target rhodes_mark_i_vst3 validator
./build-vst3/bin/Release/validator ./build-vst3/VST3/Release/RhodesMarkI.vst3
```

## Calibration Scope

The Mark I engine is a synthetic physical model designed for musical playability and studio production. It does not claim physical measurement calibration against a specific historical specimen; specimen-calibrated milestones remain tracked separately in `docs/PROJECT_STATE.md`.

## VST3 automation timing

Rhodes Mark I applies host automation points at their sample offsets, before
note events with the same offset. Values are held between supplied points.
The instrument's own smoothing still applies to controls such as volume and
expression, so a target change is timed to the host point without forcing an
instantaneous audio amplitude change. This contract is for Rhodes Mark I, not
the separate Rhodes Research plug-ins' interpolation behavior.

## Saved state

Rhodes Mark I keeps its v1 component record with the factory preset slot
and 22 normalized sound controls, including Velocity Curve. Both the
processor and editor validate the complete record before replacing their
settings. A truncated record, unknown version, or nonfinite control value
leaves the current sound and displayed controls unchanged.
