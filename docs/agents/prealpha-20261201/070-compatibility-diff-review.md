# Agent 070 — Final compatibility diff review

**2026-12-01; result: no compatibility-changing runtime implementation found.**
Compared starting commit `fe5d935521368567e3bb26ca786da43c9da12245` with
observed HEAD `36512d6e846c679173dc825648ae6a5ab729acb2` plus current working-tree
changes and untracked implementation files. Read the operating essentials,
changed-path inventory, production/CMake diff, relevant delivery sources and
[044](044-ci-linux-host-evidence.md)/[045](045-windows-host-evidence.md).

Read-only `git diff`, `git ls-tree`, `git show`, source inspection and independent
Python byte comparisons covered **47 baseline files** under `include`, `src`,
`apps`, `plugins` and `assets`. All match baseline bytes except `factory.cpp`:
its sole change replaces the factory website URL. DSP, processor, controller,
editor, state codecs, mechanical parameters and filter coefficients are unchanged.

The unchanged identity header preserves these processor/controller pairs and
saved-state models:

| Variant/model | Processor | Controller |
| --- | --- | --- |
| Direct/1 | `BDDA70F46F9244C1A5639EE371A0B804` | `EA801E8B97864ED9B3A0E6572D81CE61` |
| Filtered/2 | `4C0E773A24FC4BE9B804BC71B8B98B33` | `0569EDDBD21D4568A9ED52C3D8545B6D` |
| Quadrature/3 | `D73B886A72E04FC892435F1DC5F0B6A9` | `A45F23E1B68A4D79AF31472C8E909D52` |

All **24 parameter positions/defaults** remain: indices 0–2 gain/sustain/expression
(`0.5/0/1` normalized); 3–18 channel commands (zero); 19–23
bass/treble/intensity/speed/vibrato (`0.5/0.5/0/0.5/0`). IDs and order are unchanged.
Independently decoded each new Init preset's chunk table: its `Comp` payload is
exactly the legacy 16-byte `RHST` v1 state:

| Model | Exact component bytes |
| --- | --- |
| 1 | `52485354010001000000003f00000000` |
| 2 | `52485354010002000000003f00000000` |
| 3 | `52485354010003000000003f00000000` |

The reference WebP, lossless PNG and UI description are byte-identical to
baseline, including their original 257,616/1,434,362/651-byte sizes.

The macOS plist/CMake addition supplies `BNDL` metadata and existing bundle
identifiers across generators; it can affect host discovery, but changes no
DSP or state identity. Other CMake changes register separate test executables.
The lifecycle paint synchronization change is confined to the test host.
Starter presets select existing controls, with reduced gains in non-Init sounds;
they do not replace initialization defaults. The MIDI demo supplies note/pedal
input only. Generation, packaging, CI, provenance and failure-reporting changes
operate outside the plug-in runtime; packaging copies and verifies input bytes.

Reports 044/045 retain actual Linux/Windows module and exact legacy comparisons
for committed `36512d6`, against their documented older `6c91dab` baseline.
They are not a new execution of this dirty tree. **No builds or tests were
rerun**, and no macOS/DAW/listening qualification is inferred. Acceptance may
use this source-invariance review with those separately bounded observations;
final package/source binding remains the integrator's gate.

## Exact changed production and delivery paths

Runtime metadata/build integration:

```text
plugins/vst3/factory.cpp
plugins/vst3/resources/Info.plist.in
cmake/Vst3.cmake
```

Build, package, generation and CI tooling (outside runtime):

```text
.github/workflows/ci.yml
.github/workflows/vst3.yml
tools/build_prealpha.py
tools/package_prealpha.py
tools/generate_starter_presets.py
tools/generate_prealpha_demo.py
tools/validate_prealpha_campaign.py
```

Delivered preset/demo inputs and accompanying guides:

```text
docs/PREALPHA.md
presets/README.md
presets/starter/manifest.json
presets/starter/Direct/01-Init.vstpreset
presets/starter/Direct/02-Warm-Comp.vstpreset
presets/starter/Direct/03-Bright-Bell.vstpreset
presets/starter/Direct/04-Mellow.vstpreset
presets/starter/Direct/05-Slow-Pan.vstpreset
presets/starter/Direct/06-Gentle-Pulse.vstpreset
presets/starter/Filtered/01-Init.vstpreset
presets/starter/Filtered/02-Warm-Comp.vstpreset
presets/starter/Filtered/03-Bright-Bell.vstpreset
presets/starter/Filtered/04-Mellow.vstpreset
presets/starter/Filtered/05-Slow-Pan.vstpreset
presets/starter/Filtered/06-Gentle-Pulse.vstpreset
presets/starter/Quadrature/01-Init.vstpreset
presets/starter/Quadrature/02-Warm-Comp.vstpreset
presets/starter/Quadrature/03-Bright-Bell.vstpreset
presets/starter/Quadrature/04-Mellow.vstpreset
presets/starter/Quadrature/05-Slow-Pan.vstpreset
presets/starter/Quadrature/06-Gentle-Pulse.vstpreset
demos/README.md
demos/prealpha-demo.mid
```

**Worker write:** this report only. No product, Git or canonical-state edits.
