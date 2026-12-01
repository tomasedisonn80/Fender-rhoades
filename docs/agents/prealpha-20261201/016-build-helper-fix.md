# Agent 016 — Build-helper output and generator guards

Date: 2026-12-01. Bounded implementation under the integrator's HOST-005
assignment. Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`,
`docs/ROADMAP.md`, canonical state revision 53, the helper/tests and agent 013's
independent delivery-pipeline report. No Git command, task/state mutation,
project-state CLI command or nested agent was used.

## Changes

`tools/build_prealpha.py` now rejects any nonempty cached
`SMTG_CUSTOM_BINARY_LOCATION` before creating run evidence or executing stages.
Its error identifies the fixed `build/VST3/Release` packaging contract and asks
for a new `--build-dir` without a custom binary location. An explicitly empty
cached value remains acceptable. The helper does not modify the existing cache
or delete retained bundles.

Generator selection retains the CLI, environment, cache and platform-default
precedence. After cache compatibility checks, the supported combinations are:

| Platform | Accepted generator selection |
| --- | --- |
| Linux and macOS | Unix Makefiles (default) or single-configuration Ninja |
| Windows native x86_64 | Visual Studio (default, with `-A x64`) or Ninja |
| Windows native ARM64 | Visual Studio (default, with `-A ARM64`) |

Ninja Multi-Config, Xcode, other unsupported generator names and Windows ARM64
Ninja now fail before execution. The error names supported choices and asks for
a new build directory. Windows Ninja continues to omit `-A`; accepted Visual
Studio selections retain the explicit native architecture. The CLI help
describes the restricted support.

`tests/python/test_build_prealpha.py` adds focused regression coverage for:

- Rejection of nine unsupported platform/generator combinations through each
  of CLI, environment and cache selection, for both execution and dry-run
  requests: 54 rejection subcases. They require zero subprocess launches, no
  run evidence or package output, unchanged existing file bytes and no newly
  created build directory for uncached selections.
- Six custom-location rejection subcases, including absolute, relative and
  whitespace-only nonempty cache values. Each retains a synthetic stale default
  bundle and requires no subprocess launch, evidence, package output or changed
  file bytes.
- Accepted explicit generator/architecture combinations, CLI override of an
  environment choice with cache matching, and reuse of an explicitly empty
  custom-output value.

Existing tests still cover native defaults, side-effect-free dry runs, cache
mismatch rejection, full command order, stopping after stage failures, source
changes blocking packaging and preservation of prior output/evidence.

## Verification

Final focused command, executed from the repository root:

```sh
python3 -m unittest discover -s tests/python -p test_build_prealpha.py -v
```

Result: exit code 0; **20 tests passed**, final run reported 0.901 seconds.
The suite had also passed before the last filesystem-preservation assertion was
added; the final run includes that assertion. Pipeline subprocesses are mocked.
The suite's one real subprocess executes the standard-library-only helper dry
run from outside the repository; it does not configure or build a module.

No native CMake configure/build, CTest run, module loading, platform qualification,
archive publication or external state update was performed by this agent.
These guards address the custom-cache and unsupported-generator findings in
agent 013's report; they do not replace actual native verification or its
separately assigned macOS plist correction.

## Tested source hashes

| File | SHA-256 |
| --- | --- |
| `tools/build_prealpha.py` | `dad7a34dc26e6e0fc8ebb1631883c051d500273799538f6f21f7857d48aaf07e` |
| `tests/python/test_build_prealpha.py` | `83e8179a4daa02fd73bf7b48dd97eccf9f550cb3e61e4cb8177cece23eff1ef2` |

Changed paths are those two files and this new immutable report. Next action:
the integrator should review and register this correction evidence, integrate
the separately assigned plist fix, and evaluate the current native build and
package results before accepting HOST-005 delivery criteria.
