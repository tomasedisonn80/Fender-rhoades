# Agent 019 — Preset generator and catalog review

Date: 2026-12-01. Actual worker 019/100, bounded read-only review under the
integrator's HOST-005 claim. The reviewed bank contains Bright Bell at **7x**.
The sole repository deliverable is this report. Reproduction files were confined
to `build/prealpha-review019`; no production files, Git or canonical state were
changed, and no additional agents were launched.

## Result

The catalog's units, binary32 state encoding, immutable model/class mapping and
Bright Bell correction are consistent with production. A new boundary probe
matched the production control quantizer and adaptive codec in **291/291 cases**.
All 21 catalog/generator/README hashes match the after-change inventory in
[agent 012's report](012-preset-headroom-fix.md), including all 15 unrelated
preset containers. The existing ten Python tests were read, not rerun.

Three gaps need integration: output-ancestor symlinks bypass the promised
filesystem protection; the Info instrument taxonomy differs from the SDK's
predefined electric-piano category; unexpected special filesystem entries are
silently accepted. The integrator was notified before report completion. This
worker implemented no fixes.

## Findings

### F01 — Medium: an ancestor symlink redirects generation

In [the generator](../../../tools/generate_starter_presets.py), lines 169–184
reject a symlink at `output` and symlinks inside the existing bank. They do not
reject symlinks among `output.parents`; the parent validation calls `is_dir()`,
which follows a directory symlink. The same omission affects `--check`, lines
144–151. This contradicts the generator comment and
[preset README](../../../presets/README.md) promise that regeneration refuses
symlinks rather than following them.

A deterministic, single-process reproduction used
`build/prealpha-review019/<temporary>/linked-parent/bank`, where `linked-parent`
pointed to a sibling `target` directory. The actual output path itself was not a
symlink. Generation returned **0**, created 19 expected files in the target bank,
and replaced a pre-existing `Direct/01-Init.vstpreset` sentinel there.
`--check` then also returned **0**, with no diagnostics. All targets were inside
the worker's scratch directory; no unrelated data was touched.

Recommendation: before traversal or any read/write, inspect the lexical output
path and its ancestors for symlinks in both modes. Preserve the existing
refusal-before-mutation guarantee, and add a regression where the output is a
new or existing child below a symlink ancestor. This observation does not claim
protection against adversarial filesystem races; that requires a separate
filesystem API design.

### F02 — Low: the Info instrument category is nonstandard

`metadata()` line 94 emits `MusicalInstrument="Piano|E. Piano"` in every file.
The local pinned SDK's `pluginterfaces/vst/vstpresetkeys.h`, line 138, defines
`MusicalInstrument::kKeyboardEPiano` as **`Keyboard|E. Piano`**. Its Piano branch
contains `Piano|A. Piano`, `Piano|E. Grand` and `Piano|Other`, not the emitted value.
The attribute key itself is correct.

This is valid XML and does not invalidate component recall. A host using the
predefined instrument taxonomy may not discover these presets under its normal
electric-piano filter; no named-DAW filtering failure was observed here.
Recommendation: use the predefined value and regenerate all 18 Info chunks and
the manifest deliberately, proving each `Comp` payload stays byte-identical.
The existing XML test checks names but not the category value against SDK keys.

### F03 — Low: unexpected special entries pass the dedicated-bank check

The enumeration predicates at lines 159 and 177 only recognize regular files
and symlinks. An unrelated named pipe is neither. After creating
`unrelated.fifo` in an otherwise valid scratch bank, generation and `--check`
both returned **0**; the pipe was preserved. The tool therefore reports a
current dedicated bank while silently accepting an unexpected filesystem entry.
No deletion or blocking read occurred.

Recommendation: classify each entry explicitly and reject unexpected
non-directory, nonregular entries before modifying any file. Add a portable
special-file test where available. Empty ordinary directories are a separate
policy choice.

## Catalog and production mapping

The generator normalizes shelf settings as `(dB + 12) / 24`, speed as
`(Hz - 0.5) / 11.5`, and monitoring gain as the already normalized value.
These agree with the actual parameter ranges and text conversions in
[controller.cpp](../../../plugins/vst3/controller.cpp), the `32 * gain` output
mapping in [processor.cpp](../../../plugins/vst3/processor.cpp), and the effect
formulas in [front_panel_effects.hpp](../../../include/rhodes/front_panel_effects.hpp).
`control_text.hpp` supplies decimal parsing/formatting; the controller owns unit
suffixes and affine conversions. Intensity is a factor, not a percent value.
Vibrato enables opposed amplitude modulation rather than pitch modulation.

| Preset | Monitoring gain | Bass | Treble | Intensity | Speed | Vibrato |
|---|---:|---:|---:|---:|---:|---|
| Init | 16x | 0 dB | 0 dB | 0 | 6.25 Hz | Off |
| Warm Comp | 10x | +2 dB | −3 dB | 0 | 6.25 Hz | Off |
| Bright Bell | 7x | −2 dB | +3 dB | 0 | 6.25 Hz | Off |
| Mellow | 10x | +1 dB | −6 dB | 0 | 6.25 Hz | Off |
| Slow Pan | 10x | 0 dB | −2 dB | 0.25 | 2.5 Hz | On |
| Gentle Pulse | 9x | −1 dB | +1 dB | 0.375 | 5 Hz | On |

All presets store Sustain off and Expression at unity. The table states intended
UI values; binary32 persistence introduces expected small errors. Across this
catalog, the largest absolute shelf error is about `4.77e-7 dB`, and the largest
speed error is about `4.47e-8 Hz`. Monitoring gains and intensities are exact.
For example, Slow Pan recalls `2.500000037252903 Hz`; this is the same normalized
binary32 result obtained through the production controller conversion.

| Directory | Model | Processor class ID |
|---|---:|---|
| Direct | 1 | `BDDA70F46F9244C1A5639EE371A0B804` |
| Filtered | 2 | `4C0E773A24FC4BE9B804BC71B8B98B33` |
| Quadrature | 3 | `D73B886A72E04FC892435F1DC5F0B6A9` |

The association, not merely the set of IDs, matches each preprocessor branch in
[plugin_ids.hpp](../../../plugins/vst3/plugin_ids.hpp). The header stores the
canonical ASCII processor FUID, not a controller ID or raw Windows GUID bytes.
The local SDK's `FUID::toString` and `PresetFile::writeHeader` support this layout.
The RHST decoder rejects a different immutable model independently of the
container's class ID.

The container uses a 48-byte VST3 version-1 header, complete nonoverlapping
`Comp` and `Info` chunks, and a final two-entry `List`. The local SDK's
`public.sdk/source/vst/vstpresetfile.h/.cpp` confirms the field widths and
metadata length handling. All 18 XML chunks parsed successfully, with the exact
four declared string attributes: PlugInName, PlugInCategory, MusicalInstrument,
and Name. Names agree with their variant and preset. `Instrument|Synth` is a
predefined plug-in category; the instrument taxonomy issue is F02 above.

## State encoding and supplemental verification

The generator validates normalized bounds and exact Boolean values, canonicalizes
signed zero, then rounds to binary32 **before** choosing the version. This agrees
with [front_panel_state.hpp](../../../include/rhodes/front_panel_state.hpp),
[instrument_state.hpp](../../../include/rhodes/instrument_state.hpp), and
[plugin_state.hpp](../../../include/rhodes/plugin_state.hpp):

- Neutral panel plus unity Expression uses 16-byte v1.
- Neutral panel plus nonunity Expression uses 20-byte v2.
- Any persisted panel difference, including inactive speed, uses 40-byte v3.

The new C++ probe used production `control::quantize`, exact Boolean validation
and `encode_plugin_state`; Python compared those bytes with `encode_state`.
It exercised all three models and all six continuous fields with signed zero,
positive underflow/tie/subnormal values, values around the 0.5 and 1.0 binary32
rounding boundaries, negative values, above-one values, infinity and NaN.
It also exercised off/on/non-Boolean values in both Boolean fields.

Observed: **291 exact matches**, comprising 78 v1 packets, 27 v2 packets,
108 v3 packets and 78 rejected inputs. This specifically checks version choice
when rounding erases a small panel difference or rounds Expression to unity.
The test ran under the normal local Python/C++ floating environment, not changed
rounding modes. It is a production-code comparison, not an independent numerical
reference or a loaded-module test. Sources and exact fixture construction are
retained below for reproduction.

Commands actually executed successfully from the repository root:

```sh
python3 tools/project.py validate
python3 tools/project.py sync --check
python3 tools/project.py next --json
python3 build/prealpha-review019/fs_probe.py
c++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror -Iinclude build/prealpha-review019/codec_probe.cpp -o build/prealpha-review019/codec_probe
python3 build/prealpha-review019/codec_probe.py
```

The state check reported 18 tasks, 35 evidence records and `unvalidated` fidelity;
the generated state was current. An additional read-only Python inspection
verified all 21 agent-012 after hashes, parsed the 18 containers/Info chunks, and
calculated the physical-unit readbacks above. No full build, existing Python
suite, audio probe, or loaded-module suite was repeated. Native suite execution
remains with the integrator; no DAW, listening, measurement or fidelity claim is
made by this review.

## Reviewed-source fingerprints

All hashes are SHA-256 and bind this observation to the inputs before any follow-up
fixes. Later regeneration is expected to change generator/metadata hashes.

| Input | SHA-256 |
|---|---|
| `tools/generate_starter_presets.py` | `1fab56c8c6bad087b183cc66d47488e910a9626f4404df71223a716f8a50917c` |
| `presets/starter/manifest.json` | `32db2c65ca11cfc8f377939cb90590355213f477bda9cd38475cb11ad807b090` |
| `plugins/vst3/controller.cpp` | `2c77542e1aeb58bceaab8e7d6dd59250d17b5e4bc8f7d489b367ea5e805a0e36` |
| `plugins/vst3/plugin_ids.hpp` | `558491751250799eadce1eb95ad1cf59cde728c8bf9490a2962aafeaa8ca128d` |
| `include/rhodes/plugin_state.hpp` | `973576bb1db6fe6830b60193065a3acd4d0522f45eb0e33ca8a26524726dab15` |
| `include/rhodes/control_value.hpp` | `d7c282afdcffaef90f7872f97b37bfb34671448da64376d3439649c052d4d48d` |
| `tests/python/test_starter_presets.py` | `2401e0847731fb97de192c688da8ca7e100d643a74540d3b6e9b06a20a634cf1` |
| Local pinned SDK `pluginterfaces/vst/vstpresetkeys.h` | `95f1ec6fb881669ac309116a7d952f49beebb11c707469873434a0643b7961e4` |

## Reproduction sources

All outputs below stay in the assigned ignored scratch directory.

### `build/prealpha-review019/fs_probe.py`

```python
from pathlib import Path
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile

root = Path.cwd()
script = root / 'tools/generate_starter_presets.py'
probe = root / 'build/prealpha-review019'
result = {'generator_sha256': hashlib.sha256(script.read_bytes()).hexdigest(), 'cases': []}
with tempfile.TemporaryDirectory(prefix='fs-', dir=probe) as temporary:
    base = Path(temporary)
    outside = base / 'target'
    bank = outside / 'bank'
    (bank / 'Direct').mkdir(parents=True)
    sentinel = bank / 'Direct/01-Init.vstpreset'
    sentinel.write_bytes(b'preexisting expected-name sentinel')
    os.chmod(sentinel, 0o644)
    before = sentinel.read_bytes()
    link = base / 'linked-parent'
    link.symlink_to(outside, target_is_directory=True)
    output = link / 'bank'
    command = [sys.executable, '-S', str(script), '--output-dir', str(output)]
    generated = subprocess.run(command, capture_output=True, text=True, timeout=10)
    checked = subprocess.run(command + ['--check'], capture_output=True, text=True, timeout=10)
    result['cases'].append({'case':'symlink_ancestor', 'generate_exit':generated.returncode,
      'check_exit':checked.returncode, 'output_is_symlink':output.is_symlink(),
      'ancestor_is_symlink':link.is_symlink(), 'target_sentinel_changed':sentinel.read_bytes()!=before,
      'files_created':len([p for p in bank.rglob('*') if p.is_file()]),
      'resulting_mode':oct(stat.S_IMODE(sentinel.stat().st_mode)),
      'generate_stderr':generated.stderr, 'check_stderr':checked.stderr})
    fifo = bank / 'unrelated.fifo'
    os.mkfifo(fifo)
    command = [sys.executable, '-S', str(script), '--output-dir', str(bank)]
    generated = subprocess.run(command, capture_output=True, text=True, timeout=10)
    checked = subprocess.run(command + ['--check'], capture_output=True, text=True, timeout=10)
    result['cases'].append({'case':'unexpected_fifo', 'generate_exit':generated.returncode,
      'check_exit':checked.returncode, 'fifo_preserved':stat.S_ISFIFO(fifo.stat().st_mode),
      'generate_stderr':generated.stderr, 'check_stderr':checked.stderr})
(probe/'fs-results.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
```

### `build/prealpha-review019/codec_probe.cpp`

```cpp
#include "rhodes/control_value.hpp"
#include "rhodes/plugin_state.hpp"
#include <array>
#include <bit>
#include <cstdint>
#include <iomanip>
#include <iostream>

int main() {
    unsigned model;
    while (std::cin >> std::dec >> model) {
        std::array<std::uint64_t, 8> bits{};
        std::array<double, 8> input{};
        std::array<float, 8> values{};
        bool valid = true;
        for (std::size_t i=0; i<bits.size(); ++i) {
            if (!(std::cin >> std::hex >> bits[i])) return 2;
            input[i] = std::bit_cast<double>(bits[i]);
            auto value = rhodes::control::quantize(input[i]);
            valid = valid && value.has_value();
            values[i] = value.value_or(0.0F);
        }
        valid = valid && rhodes::control::is_boolean(input[1]) &&
                        rhodes::control::is_boolean(input[7]);
        if (!valid) { std::cout << "invalid\n"; continue; }
        const rhodes::PluginState state{{values[0], input[1] == 1.0, values[2]},
            {values[3], values[4], values[5], values[6], input[7] == 1.0}};
        const auto encoded = rhodes::encode_plugin_state(state, static_cast<std::uint16_t>(model));
        if (!encoded) { std::cout << "invalid\n"; continue; }
        for (auto byte : encoded->view()) {
            std::cout << std::hex << std::setfill('0') << std::setw(2) << unsigned(byte);
        }
        std::cout << '\n';
    }
}
```

### `build/prealpha-review019/codec_probe.py`

```python
from pathlib import Path
import hashlib
import json
import math
import runpy
import struct
import subprocess

root=Path.cwd()
build=root/'build/prealpha-review019'
g=runpy.run_path(str(root/'tools/generate_starter_presets.py'))
fixtures=[]
values=(-0.0, 2.0**-151, 2.0**-150, math.nextafter(2.0**-150, 1.0), 2.0**-149,
        math.nextafter(0.5, 0.0), 0.5+2.0**-25, math.nextafter(0.5+2.0**-25, 1.0),
        1.0-2.0**-25, math.nextafter(1.0-2.0**-25, 0.0), 1.0,
        -1e-300, math.nextafter(1.0, math.inf), math.inf, math.nan)
for model in (1,2,3):
    fixtures.append((model, g['DEFAULT_STATE']))
    for index in (0,2,3,4,5,6):
        for value in values:
            state=list(g['DEFAULT_STATE'])
            state[index]=value
            fixtures.append((model,tuple(state)))
    for index in (1,7):
        for value in (-0.0,1.0,0.5):
            state=list(g['DEFAULT_STATE'])
            state[index]=value
            fixtures.append((model,tuple(state)))
text=''.join(str(model)+' '+' '.join(f'{struct.unpack("<Q",struct.pack("<d",v))[0]:016x}' for v in values)+'\n' for model,values in fixtures)
result=subprocess.run([str(build/'codec_probe')], input=text, text=True, capture_output=True, check=True, timeout=10)
actual=result.stdout.splitlines()
assert len(actual)==len(fixtures)
versions={}
rejected=0
for (model,values),observed in zip(fixtures,actual):
    try:
        expected=g['encode_state'](model,values).hex()
    except ValueError:
        expected='invalid'
    assert observed==expected,(model,values,observed,expected)
    if expected=='invalid': rejected+=1
    else:
        version=int.from_bytes(bytes.fromhex(expected)[4:6],'little')
        versions[version]=versions.get(version,0)+1
summary={'fixtures':len(fixtures),'matched':len(fixtures),'versions':versions,'invalid_rejected':rejected,
         'generator_sha256':hashlib.sha256((root/'tools/generate_starter_presets.py').read_bytes()).hexdigest(),
         'probe_sha256':hashlib.sha256((build/'codec_probe.cpp').read_bytes()).hexdigest()}
(build/'codec-results.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
```

## Handoff

Integrate the ancestor/special-entry preflight guards and predefined metadata
category, then run only the affected regressions and bank verification needed
for those edits. Preserve all 18 exact component payloads during the metadata
regeneration, including the three 7x Bright Bell gain words and the legacy Init
packets. The current bank's musical settings and binary codec need no change
based on this review.
