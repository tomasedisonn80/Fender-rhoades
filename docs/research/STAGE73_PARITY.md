# Stage-73 V parity plan

Reference: [Arturia Stage-73 V overview](https://www.arturia.com/products/software-instruments/stage-73-v/overview), inspected 2026-12-08. The page is evidence of the advertised features, not of the engine internals, measured sound, or interactive behavior. Marketing mixes Stage-73 V and V2 naming. Record the exact installed reference version before any comparison.

## What to compare

| Reference feature | Local starting point | First evidence to collect |
| --- | --- | --- |
| Sample-free Stage and Suitcase variants, including earlier Tone and later Bass Boost Stage circuits | Mark I engine and standalone with 16 factory presets, alongside separate research targets | Dry same-MIDI renders by model, with amp, pedals and noise bypassed where supported |
| Pickup distance/alignment, damper duration, mechanical/electrical noise, and editable velocity response | Inspect Mark I parameters and observable ranges before assigning equivalents | Sweep one control at a time, with controls at default, midpoint and extremes |
| Four pedal slots, 13 effects, amp/cabinet and stereo tremolo | Inventory existing effects, routing and persisted controls | Isolated impulse, short notes and chords, then wet/dry, routing and state-recall passes |
| Advanced panel, preset search/filter/favorites and over 50 curated presets | Compare the native standalone and VST3 workflows separately | Record actions, feedback and restored state for equivalent tasks at two window sizes |

Use original graphics, labels where appropriate, preset names and voicings. The goal is the same quality and functional workflow, not reuse of Arturia assets or recordings in the product.

## Reproducible A/B

1. Freeze patch names, reference version, host settings and exact MIDI. Render both at 48 kHz with the same events. Include bass, middle and treble at six velocities, repeated notes at short and long gaps, pedal down/up, polyphonic chords and silence. Keep dry and rig passes separate.
2. Retain raw renders and report latency, onset, pitch, attack peak and crest factor, normalized early harmonic levels, partial decay over time, release attenuation, retrigger behavior and stereo movement. Analyze gain-matched copies for timbre without discarding the raw velocity-to-level curves.
3. Certify perceptual similarity only with level-matched, randomized blind comparisons across the matched patches and performance cases. Set numeric tolerances before tuning, using reference repeatability and a separate holdout set. Public demos may guide taste but cannot substitute for controlled captures, as they mix performances, patches and processing.
4. Verify UI separately through preset discovery, sound loading, velocity editing, rig editing, switching models, resize, keyboard/MIDI use and save/reopen. Record which tasks succeed and where controls and interaction feedback diverge. Verify parameter automation and state compatibility in a Linux VST3 host.
5. Track callback budget at common buffer sizes and polyphony, including worst observed callback and deadline misses. Compare with the current Linux build after each DSP batch.

## Execution order

- Establish the repeatable Mark I stimulus and capture path, then capture the Linux baseline before tuning.
- Improve the dry instrument and playing response first. Use effects and presets after the dry comparisons, not to conceal mismatches.
- Build and test original workflows for the instrument, advanced controls, rig and sound browser. Keep state migration and host recall in the loop.
- Commit and push independently verified increments to main. Defer Windows and macOS workflow changes until the Linux acceptance pass. Verify artifacts and then update download links.

Controlled Arturia renders, exact reference patch settings and interactive reference access are not yet available. A matched export from a licensed reference host is sufficient for the audio comparison. The product page is sufficient to begin feature mapping and baseline instrumentation, but not to claim 1:1 parity or physical accuracy against a particular vintage specimen.
