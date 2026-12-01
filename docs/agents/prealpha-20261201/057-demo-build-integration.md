# Agent 057 — Original MIDI demo build and CI integration

Date: 2026-12-01. Actual scoped agent 057 of the requested 100-agent HOST-005
campaign. Assignment: integrate agent 055's deterministic original MIDI demo
with the repeatable build helper and both existing CI workflows, preserving
all previous gates and platform policies.

## Result

`tools/build_prealpha.py` now includes `demos/` in its protected source input
directories. The existing source snapshot records every regular demo file's
size and SHA-256, and demo changes during build/tests prevent packaging. The
same directory list refuses build or package output inside `demos/`.

The helper now has seven ordered stages:

1. Check generated starter presets.
2. Check the original MIDI demo with `tools/generate_prealpha_demo.py --check`.
3. Configure the native Release build.
4. Build the default/all target.
5. Build `rhodes_vst3_checks`.
6. Run the complete CTest suite with the existing failure and evidence options.
7. Package only after the earlier stages and source-consistency check pass.

The demo command uses the running Python interpreter and an explicit argument
array, like the existing preset check. Failure stops before CMake configuration.
The additional stage retains the existing per-command logs, JSON results,
immutable run names, summary and source snapshots. A dry run prints the new
stage without executing any command or creating evidence/output files.

Both Foundation and VST3 CI check the same generator with `--check`, through
`capture_ci_diagnostics.py run` using the `prealpha-demo` label. Foundation
performs this check in its existing three-platform contracts job. VST3 performs
it before either the legacy or current CMake configuration. VST3 push path
filters now include `demos/**` and `tools/generate_prealpha_demo.py`.

The new pre-alpha campaign-integrity step added by the integrator is retained.
All original workflow content is unchanged apart from the intended inserted
demo steps and two VST3 paths: action/SDK/legacy-source pins, gates, timeout and
platform policies, concurrency expressions, and artifact retention/upload rules
remain intact. No CMake, generator, packager, demo asset, quickstart or canonical
state file was edited by this worker.

## Changed paths

- `tools/build_prealpha.py`
- `tests/python/test_build_prealpha.py`
- `.github/workflows/ci.yml`
- `.github/workflows/vst3.yml`
- `docs/agents/prealpha-20261201/057-demo-build-integration.md`

Agent 055 confirmed the stable CLI and the `demos/prealpha-demo.mid` and
`demos/README.md` inputs. Agent 056 confirmed that packaging adds no source
input outside `demos/` and the already-covered `tools/` directory. The operating
contract, README, roadmap, generated project state and canonical HOST-005 state
were inspected. No Git write, project-state mutation or nested worker was used.

## Verification actually performed

Runtime: **Python 3.12.14, Linux x86_64**. Ran exactly one focused helper suite:

```sh
python3 -m unittest discover -s tests/python -p test_build_prealpha.py -v
```

Result: **20 tests passed, 0 failures, 0 skips**, in **0.558 seconds**. Existing
tests now check the exact seven-stage sequence and argument arrays, every stage's
failure, demo failure before CMake, updated command/log/result counts, and all
previous generator/cache/platform/output policies. The successful mock run
checks hashes for both demo assets. Source-mutation cases separately cover core
source, demo MIDI and demo instructions; all prevent packaging. Destination
tests cover both build and package paths inside `demos/`.

The suite mocks actual generation, configure, build, CTest and package commands.
Its only real subprocess is the existing stdlib-only helper dry run from outside
the repository. This is orchestration verification, not a native build or MIDI
playback observation. Agent 055 owns the generator's independent MIDI checks;
agent 056 owns package payload and integrity checks.

An inline Python/PyYAML `BaseLoader` readback parsed both workflow files and
asserted exactly one demo check in each, diagnostic capture and label presence,
the retained pre-alpha campaign check, both VST3 push paths and demo checking
before all VST3 configuration steps. These assertions passed. After removing
only the intended inserted demo step/path text from the edited workflows, each
file exactly matched its captured pre-edit text. PyYAML was available in this
verification environment; no project dependency was added.

Also ran:

```sh
git diff --check -- tools/build_prealpha.py tests/python/test_build_prealpha.py .github/workflows/ci.yml .github/workflows/vst3.yml
```

Result: exit 0, no whitespace diagnostics. No full Python suite, native build,
CTest run, remote CI execution, real archive generation, named-DAW import or
listening evaluation was performed by this worker.

## Source binding

The integrated helper/tests and inspected workflows had these hashes at the
focused verification checkpoint. The generator and MIDI hashes identify the
stable neighboring inputs; their behavior was not executed by this worker.

| Input | SHA-256 |
| --- | --- |
| `tools/build_prealpha.py` | `3b11ace102cf9209be19a9ee9bc720d4536c25c8140536aee7e9cbf49fd48897` |
| `tests/python/test_build_prealpha.py` | `95a8eed0b05561c33e3bf6f2162b17542449296ce7e5305bfa40f4546cdd161c` |
| `.github/workflows/ci.yml` | `7816027fe9a3e8b25bc74c088045347156416661fd2f8220915f7a2da10fad09` |
| `.github/workflows/vst3.yml` | `aaf147aacc05d564e78a3132a3ec53a0e41ab3ad11091950425b4f2fa828d23f` |
| `tools/generate_prealpha_demo.py` | `d3c4cd4939f0801d8577b354219935f31e3468fce1f2d7794e72d75efabdd451` |
| `demos/prealpha-demo.mid` | `bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199` |

## Integration handoff

The assigned integration is complete. The integrator can include these files
with agents 055/056's demo and package changes, retain actual current native CI
results, and produce fresh complete packages that include the verified demo.
Passing static workflow checks does not establish a successful native-platform
run, and historical archives without demos do not satisfy the new package
contents merely because the workflow source has changed.
