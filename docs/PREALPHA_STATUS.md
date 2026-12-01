# Pre-alpha downloads and verification

**Verified Windows x64 and Linux x86_64 development packages are available below.**
Both were built and tested from `25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`.
Intel macOS remains unqualified because its complete build failed in command-line
numeric parsing. This page keeps each platform's observed boundary explicit.

This is the **Rhodes Research synthetic VST3 instrument**: three variants with a
photo editor, 18 starter presets and an original eight-bar MIDI audition clip.
It remains a development pre-alpha with no measured-instrument calibration.

## Downloads and platform status

Checkpoint: **1 December 2026**. These are development artifacts from the
[VST3 verification run](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778).
They are retained for 90 days by CI and expire on **1 March 2027** according to the
artifact metadata. Save a copy with its manifest and source revision.

| Platform | Download and observed qualification | Evidence |
| --- | --- | --- |
| Windows x64 | [Download the verified development package](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/artifacts/15537026353). **313/313 VST3 tests passed**, including **873 native window checks** with twelve attach/remove cycles across all three variants. Complete package contents were independently checked. | [Windows delivery review](agents/prealpha-20261201/098-final-windows-delivery.md) |
| Linux x86_64 | [Download the verified development package](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/artifacts/15536204107). **371/371 VST3 tests passed**, including thirteen native photo lifecycle cases. Complete package contents were independently checked. | [Linux delivery review](agents/prealpha-20261201/096-final-linux-delivery.md) |
| macOS Intel x86_64 | **No qualified current package.** All three plug-ins and host-check targets compiled. The full build then failed because floating-point `std::from_chars` calls in CLI tools require macOS 26.0 with this SDK; the runner is macOS 15 and the deployment target is 11.0. Current CTest and packaging did not run. | [Intel macOS audit and parser handoff](agents/prealpha-20261201/099-final-macos-delivery.md) |
| macOS Apple Silicon / ARM | **Not qualified by this checkpoint.** No executed current ARM qualification is recorded here. Intel observations are separate from ARM results. | [VST3 workflow jobs](https://github.com/tomasedisonn80/Fender-rhoades/actions/workflows/vst3.yml) |

Choose the linked `experimental-vst3-*` install artifact. GitHub supplies an
outer ZIP containing an inner `.tar.gz` installation archive and its
checksum/manifest sidecars. **Extract both layers and keep each complete `.vst3`
directory intact.** Use the [installation and scan instructions](PREALPHA.md#2-install-and-scan)
for your host's scan location and runtime prerequisites. The Windows build needs
the X64 Microsoft Visual C++ Redistributable identified in that guide.

Each package contains all three instrument variants, **18 starter presets**, the
original MIDI demo, installation/preset/demo guides and dependency notices.
The independently verified SHA-256 values below identify the **inner TAR.GZ**:

| Package | Bytes | SHA-256 |
| --- | ---: | --- |
| Windows x64 | 9,857,673 | `313bfbe32ab7c7f2c50b74e7bcc21f16a9436c76e99ede6fe8f51b8c9e3945e7` |
| Linux x86_64 | 7,982,134 | `f2553b52994182d47cf077bd4bb370ffd010953805a0fa00193f9574f585f2f8` |

Archive identity does not establish compatibility with every operating-system
version, audio device or DAW. Retain the package and its source revision when
reporting a problem. If a listed artifact has expired, build that source revision
using the helper below; a newly built package needs its own completed validation
result. Mac CLI portability needs a separate repair before that platform's full
build/test/package gate can pass.

## Make the first sound

1. Install the complete bundles, rescan your VST3 host and insert **Rhodes
   Research Prototype** from `RhodesResearch.vst3` on an instrument track.
2. Select a working audio device, route the track to the master output, and
   enable monitoring or record-arm. Play MIDI pitch **64**, or follow the
   [first-note settings](PREALPHA.md#3-make-the-first-sound).
3. To audition without a MIDI keyboard, import **Warm Comp** from the matching
   `presets/starter/Direct/` folder using the host's VST3 preset command. The
   [preset guide](../presets/README.md) supplies the settings if your host cannot
   import an external preset.
4. Put `demos/prealpha-demo.mid` on the instrument's MIDI track. Start at the
   beginning with **120 BPM, 4/4**, channel 1 and the clip's sustain/CC64 events
   preserved. The phrase lasts **eight bars / 16 seconds** at that tempo. See
   the [demo guide](../demos/README.md) for routing and pedal details.

Start at a modest monitoring level and watch the track/master meters. Lower
Monitoring Gain if peaks approach clipping. DAW import, real-device playback and
listening approval have not been established by these test-harness results.

## Build a package from source

With the pinned SDK and the native prerequisites described in the
[VST3 build guide](VST3.md#build-the-optional-adapter), run from the repository root:

```sh
python3 tools/build_prealpha.py --sdk-root /absolute/path/to/vst3sdk
```

The helper verifies the preset/demo assets, builds the instruments, runs tests
and packages the complete bundles. Accept its result only when the final
`summary.json` reports both `"status": "passed"` and
`"source_unchanged": true`. See the [quickstart](PREALPHA.md#1-get-a-build-for-your-computer)
for generator choices, evidence locations and interrupted-run handling.

## What the evidence establishes

The platform delivery reviews cover actual modules, preset loading, legacy
sample comparisons and archive contents at the recorded revision. Each variant in the accepted Linux and Windows runs
passed **47 SDK validator checks** plus its module-info validation. Windows adds
attached native-window lifecycle coverage; Linux retains its photo interaction
and lifecycle checks. Neither is a named-DAW or audio-device test.

The [same-commit Foundation evidence](validation/prealpha-20261201/ci-25f0f8a/foundation/README.md)
records **207 Linux core tests**, **207 Linux sanitizer tests** and **204 Windows
core tests**, all passed. Linux's Python suite has **1,014 successful tests and
51 skips**; Windows has **993 successful tests and 72 skips**. These optional
dependency/platform skips, internal locale/read-only subchecks and native
host-arithmetic-injection limits remain explicit in the retained reports.

Earlier native failures remain preserved: the Windows smoke host initially failed
compilation and then resize pumping; the reviewed repairs retain its lifecycle
assertions and strict teardown drains. Intel macOS configuration and overload
compilation were repaired, while the separate CLI availability failure still
blocks qualification. The earlier Windows core C1001 failure passed one unchanged
retry; its cause remains undiagnosed.

These observations do not declare the full cross-platform workflow green.
Earlier native-platform records remain historical and retain their original
source scope. Named-DAW behavior, non-unit display scaling, audio-device
deadlines, listening, signing/notarization and physical fidelity remain outside
this qualification. The [rights record](../RIGHTS.md) and
[physical-model roadmap](ROADMAP.md) retain their existing prerequisites.
