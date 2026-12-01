# Play the development pre-alpha

This guide gets the **Rhodes Research** synthetic instrument into a VST3 host
for a first audition. It is a development build with three separate sound paths,
a photographic editor and saved settings. The model has no measured instrument
calibration, and this guide does not certify a named DAW or a public release.

Check the [verified downloads and platform status](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/PREALPHA_STATUS.md)
for evaluated package revisions and the remaining platform checks.

## 1. Get a build for your computer

Use a complete package built for your operating system and CPU architecture.
For CI builds, open this repository's
[Experimental VST3 CI](https://github.com/tomasedisonn80/Fender-rhoades/actions/workflows/vst3.yml),
choose the source revision you want to evaluate, and check the **platform job's
test and package steps** before downloading its bundle artifact. Diagnostics
alone are not an installable package. If that run has no successful bundle
artifact, use the
[source-build instructions](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/VST3.md#build-the-optional-adapter).
The default core build produces research tools; enable the optional VST3 adapter
to build these instruments.

With the pinned SDK and native prerequisites in place, run this from the source
checkout to configure, build, test and package the pre-alpha:

```sh
python3 tools/build_prealpha.py --sdk-root /absolute/path/to/vst3sdk
```

Use `--dry-run` to inspect the exact commands first. On Linux or macOS, use
`--generator Ninja` with a matching compiler environment; Windows uses a Visual
Studio generator. The helper retains build/test evidence and creates a new
package only after the preceding checks pass. Its default package location is
`build/prealpha-packages/`.

Accept a local package only when the completed run's `summary.json` in the
printed evidence directory has `"status": "passed"` and
`"source_unchanged": true`. An archive can remain after failed or interrupted
final source verification, when the helper returns nonzero and retains a failed
summary; its existence alone is not a success verdict.

GitHub downloads an outer ZIP containing an inner `.tar.gz` package. Extract
both layers. A pre-alpha package contains these complete directories:

```text
RhodesResearch.vst3
RhodesResearchFiltered.vst3
RhodesResearchQuadrature.vst3
```

Keep their `Contents` and `Resources` intact. A single `.so`, `.dll` or inner
module file is insufficient. Packages produced by the pre-alpha packer also
include `QUICKSTART.md`, `RIGHTS.md`, `MANIFEST.json`, `presets/` and `demos/`; its sidecar
manifest and archive SHA-256 identify the packaged files. A checksum confirms
file identity, not DAW compatibility. Retain the source revision and the original
package so you can reproduce or report a problem.

## 2. Install and scan

Close the DAW before replacing an installed build. Keep any previous package
outside the scanned plug-in folders as a rollback copy, and avoid installing
multiple revisions of the same variant in different scanned locations.

For the documented **Windows x64 MSVC build**, install the **X64 Microsoft Visual
C++ v14 Redistributable** from [Microsoft's supported downloads page](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
before scanning. Its architecture must match the plug-in (x64), and its version
must be the same as or newer than the MSVC build tools used to create the package.

Copy the complete `.vst3` directories into a location your host scans:

| System | Conventional location | Notes |
| --- | --- | --- |
| Windows | `%CommonProgramFiles%\VST3` | Commonly `C:\Program Files\Common Files\VST3`; writing here may require administrator permission. Some hosts also scan the per-user `%LOCALAPPDATA%\Programs\Common\VST3` location. |
| macOS | `~/Library/Audio/Plug-Ins/VST3` | The Library folder is in your user home. In Finder, use **Go → Go to Folder** and paste the path. |
| Linux | `~/.vst3` | Create the directory if absent. The editor uses X11; native Wayland editor operation is not qualified. |

These locations follow the pinned SDK's platform discovery code. Your host may
have additional scanning requirements. Start the DAW and use its plug-in scan
or rescan command. Insert an **instrument** on a MIDI/instrument track, not an
audio effect. This project supplies VST3; it does not supply AU, AAX, VST2 or a
standalone application. A host that accepts only another format cannot load it.

The [1 December local Linux runtime audit](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/agents/prealpha-20261201/018-linux-runtime-audit.md#dynamic-dependencies-and-abi-floor)
records the inspected x86-64 build's unbundled system and GUI dependencies. A
[separate Linux CI package inspection](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/agents/prealpha-20261201/051-linux-ci-abi-review.md#method-and-exact-findings)
covers revision `36512d6` from run `46717637325`, attempt 1. Both inspections
found maximum required ABI versions of `GLIBC_2.38`, `GLIBCXX_3.4.32` and
`CXXABI_1.3.15`. The destination must supply compatible libraries. These findings
apply only to the inspected binaries; the CI inspection did not test dependency
resolution or a DAW, and neither report certifies a minimum distribution or
every build.

Unsigned macOS builds have no established signing/notarization or minimum-OS
deployment claim. If the system refuses a bundle, retain the exact message and
use the host/platform's supported loading procedure or build from source; do
not assume that copying the folder establishes compatibility.

## 3. Make the first sound

1. Insert **Rhodes Research Prototype** from `RhodesResearch.vst3`. This direct
   path has no reported plug-in latency and is the simpler first audition. That
   choice is not a sound-quality ranking or an audio-device performance guarantee.
2. Select the DAW's working audio device and route the instrument track to the
   master output. Start at **48 kHz** and, if offered, a **256-frame buffer**.
   These are starting settings, not a measured latency or dropout guarantee.
3. Enable track monitoring or record-arm as your host requires. Select the MIDI
   keyboard's input, or draw a short MIDI note at **pitch 64** with moderate
   velocity. The playable range is **MIDI 28–100 inclusive**. Octave labels vary
   between hosts, so use pitch numbers when troubleshooting.
4. In the host's generic controls, set **Monitoring Gain to 8x**, **Expression
   to 1x**, **Sustain Off**, **Bass/Treble 0 dB** and **Vibrato Off**. The original
   gain default is 16x and remains unchanged. Use a modest speaker/headphone
   level, play a single note, then a chord, and watch the track/master meters.
5. Lower Monitoring Gain if peaks approach clipping, especially with dense
   chords, hard strikes or boosted EQ. The engine emits floating-point audio
   without a musical output limiter; 16x is not a guaranteed headroom setting.

For an audition without a MIDI keyboard, load the matching **Warm Comp** preset
as described below, import `demos/prealpha-demo.mid` onto this instrument track,
and press Play. The included original note-and-pedal clip lasts eight bars,
or 16 seconds at 120 BPM; your host's tempo can change its duration. The packaged
`demos/README.md` and
[online demo guide](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/demos/README.md)
explain import, pedal routing and the file's verification limits.

The other two instruments are **Rhodes Research Filtered** and **Rhodes Research
Quadrature**. Both report **48 frames** of plug-in latency, equal to **1 ms at
48 kHz**. The host's audio-device and routing latency are additional. Each
variant has its own sound path and saved-state identity; their outputs are not
expected to cancel against each other.

## 4. Use the editor and controls

The pictured controls are interactive. Drag Volume, Intensity or Speed
vertically; drag Bass/Treble horizontally. Hold **Shift** for finer changes.
Double-click a continuous control to restore its default. Click the pedal or
Vibrato switch to toggle it.

Click and hold a pictured key to audition it, or drag across the keys. Mouse
release releases the auditioned key; sustain and the remaining decay can keep
sound ringing. The host must connect the controller and processor for this
audition path. A connection-status message means delivery failed; try an
ordinary MIDI note to distinguish editor transport from MIDI routing.

**Tab/Shift-Tab** move focus among the pictured controls. Arrow keys edit the
focused value, with Shift for finer movement; Home/End select its limits.
Space/Enter toggle a focused switch. **Escape cancels the current editor
interaction and releases its auditioned key; it is not a global panic.** There
is no built-in letter-key piano mapping. Expression and channel release commands
are available through the host's generic control view.

| Control or MIDI message | What it does |
| --- | --- |
| Volume / Monitoring Gain | Digital monitoring multiplier, `0..32x`; it is not calibrated acoustic loudness. |
| Expression / CC11 | One global `0..1x` multiplier for the entire instrument, regardless of the sending MIDI channel. Zero mutes while synthesis and tails continue. |
| Sustain / CC64 | Shared pedal switch. Release the pedal to damp notes whose holders have been released. |
| Bass / Treble | Synthetic digital shelves, each `−12..+12 dB`. Boosting can increase peaks. |
| Intensity / Speed / Vibrato | Modulation depth, rate and enable. The photographed “Vibrato” label controls opposed stereo amplitude modulation, not pitch vibrato. |
| All Notes Off / CC123 | Releases the sending channel's note holders. Other channels, sustain and ringing tails are preserved. It is not immediate silence. |

A current build exposes **24 host parameters**: eight persistent settings and
16 channel release commands. Hosts may omit the nonautomatable channel commands
from their automation chooser. If the generic view still shows an older inventory,
check the loaded path, remove duplicate old installs, rescan and restart the host.

Stereo channels match at neutral panel settings. Active modulation can make them
different. Negotiated mono averages differing panel channels, so the opposed
stereo modulation folds to steady attenuation rather than cyclic mono tremolo.

## 5. Load a starter preset

The `presets/starter/` folders contain standard **`.vstpreset` files**, with a
separate set for each instrument variant. Open your host's **Load/Import VST3
Preset** command for the inserted plug-in and choose a file from the matching
variant's folder. The files are external presets; the plug-in has no added
internal preset browser or MIDI program-change bank. Hosts that do not expose
`.vstpreset` import can use the documented settings in `presets/README.md` and
save their own host preset.

For example, load `Direct/02-Warm-Comp.vstpreset` into the Prototype: it starts
at 10x gain with modest EQ. The variant folders are `Direct`, `Filtered` and
`Quadrature`. `01-Init.vstpreset` restores the original defaults, including 16x
monitoring gain, so check its level before a dense chord. None of these settings
guarantees clipping-free output for every performance. Presets are synthetic starting points, not
measured historical instrument voicings or a claim of listening approval.

A Direct preset belongs to Direct, Filtered to Filtered, and Quadrature to
Quadrature. Cross-variant state is rejected. Stop or release notes before
loading: a successful recall restores settings and resets ringing notes and
effect/filter history. It does not resume a saved performance mid-decay.

## 6. Check a saved project

After the first audition, save a small disposable project with a short MIDI
clip and a distinctive control change. Close and reopen it, confirm the intended
variant and control values, then replay the clip. Check sustain release and
Expression automation if you intend to use them. The host owns track routing
and mono/stereo selection; the instrument's state chunk owns its eight settings.

Keep the previous project and producing build when updating. The instrument
uses compatible v1/v2/v3 state chunks, but older builds cannot read newer panel
settings. The
[state and rollback guide](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/VST3.md#saving-and-resetting-state)
explains how to prepare separate older-format settings without overwriting your
current project.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Instrument is absent from the browser | Confirm VST3 support, matching OS/CPU, a complete bundle, the scan location and the host's scan/error log. Restart after replacing a loaded build. |
| No sound from MIDI | Check the selected MIDI input, monitoring/record-arm, track/master routing and mute, MIDI pitch 28–100, nonzero gain and Expression. Try a short recorded MIDI note separately from live input. |
| Photo keys give no sound | Check the editor's connection feedback and try MIDI. The editor audition path requires host controller/processor messaging as well as active audio processing. |
| No photo editor | An intentionally headless build offers generic controls only. In an editor build, check that the PNG and `.uidesc` resources remain in the bundle and that the host opens the custom view. |
| Distortion or excessive level | Reduce Monitoring Gain and EQ boosts; inspect both track and master meters. There is no output limiter guaranteeing full-scale protection. |
| Sound keeps ringing after note release | Check Sustain/CC64 and overlapping holders on other channels. CC123 preserves sustain and decay. For immediate audible silence, set Expression to `0x` or mute the track; those actions do not erase held notes. |
| Silence or stuck notes after dense MIDI/automation | Fixed input limits can reject a whole callback, including its note-offs, separately from CPU dropouts. Mute the track, stop or thin the offending input, then retry a short supported note or a preset for the loaded variant. A recall needs an accepted audio callback. Larger buffers do not raise input capacity and may collect more events per callback; see [bounded-input details](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/VST3.md#automation-and-bounded-input). |
| Need to clear a stuck state | First silence the track, release input keys/pedal, then use the host's supported deactivate/reactivate or reload operation. A successful own-variant preset recall also resets dynamics. CC120 has no advertised mapping; Escape only cancels editor interaction. |
| Stereo motion disappears in mono | Opposed stereo amplitude modulation folds to steady attenuation in mono by design. |
| Dropouts or scan/load failure | Keep the exact source/package ID and error text. For suspected CPU/audio-device dropouts, try a larger host buffer; processing supports 32–192 kHz and no more than 8192 frames per callback. Device timing and named-host compatibility need their own observation. |

## What is and is not verified

Automated core, SDK/module and native-editor checks are recorded separately in
the repository. Their platform, source revision and scope matter; a past pass
does not certify an arbitrary package. This quickstart records no named-DAW
session, listening evaluation, minimum-OS certification or signed/notarized
release. Those observations must be reported for the build actually used.

For a useful bug report, retain the package/source revision, OS and CPU, DAW
version, audio device/driver, sample rate and buffer setting, selected variant,
exact steps, and any scan/error message. A short disposable MIDI project helps
separate input delivery from synthesis. The
[manual DAW protocol](https://github.com/tomasedisonn80/Fender-rhoades/blob/main/docs/DAW_VALIDATION.md)
provides detailed reproducible checks. See `RIGHTS.md` for the project's remaining
public-distribution decisions.
