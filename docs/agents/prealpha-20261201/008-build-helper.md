# Agent 008 — Native pre-alpha build helper

Date: 2026-12-01. Parent assignment: bounded implementation under the root-owned
HOST-005 claim. No task-state, Git, CMake, workflow or other contributors' files
were changed by this worker. No nested agents were launched.

## Changed paths

- `tools/build_prealpha.py`
- `tests/python/test_build_prealpha.py`
- `docs/agents/prealpha-20261201/008-build-helper.md` (this report)

## Delivered behavior

The dependency-free Python helper accepts the required `--sdk-root`, defaults to
the repository's `build/prealpha` and `build/prealpha-packages`, bounds `--jobs`
to 1–64 (default 2), and accepts Release only. Explicit relative paths are relative
to the invoking directory. It configures the native editor-enabled VST3 build with
testing enabled, builds the default/all targets and `rhodes_vst3_checks`, runs
unfiltered CTest with `--no-tests=error`, unique JUnit and log paths, then invokes
the existing packaging CLI for all three bundles. The all-target build is needed
for core tests independently of the VST3 aggregate target.

Linux/macOS default to Unix Makefiles. Windows delegates default generator
selection to CMake and supplies the native Visual Studio platform. An explicit
generator, `CMAKE_GENERATOR`, or existing compatible cache takes precedence;
Ninja, Ninja Multi-Config and NMake never receive `-A`. macOS uses the documented
11.0 deployment setting and the native architecture; this is a configuration
choice, not an observed deployment-platform result.

Every actual stage uses an argument array and `shell=False`. A command failure,
missing executable, interruption, or source change detected after tests prevents
packaging from starting. Unique `prealpha-runs/<run-id>` evidence directories hold
the planned argv arrays, each executed command's result/log, source inventories
before and after the run, a source inventory after tests, and the final summary.
The inventories hash project build/test/helper and packaged input bytes; they
exclude Python caches and the external SDK. Existing CMake pin/content checks
remain responsible for SDK verification.

The helper does not clean build directories, overwrite old evidence/package
names, install into a plug-in directory, fetch the SDK, or install prerequisites.
It refuses symlink write destinations, source/SDK overlaps, incompatible build
caches and nonempty directories without a recognized cache or solely prior run
evidence. Existing matching builds may be reused. `--dry-run` executes no commands,
creates no files and labels its JSON as a plan, without claiming test results or
source evidence.

## Actual checks

Repository guidance was read: `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`,
`docs/ROADMAP.md`, `project/state.json`, and relevant CMake, packaging, preset,
workflow and build-guide implementation.

| Command/check | Observed result |
|---|---|
| `python3 tools/project.py validate` | Exit 0; 18 tasks, 35 evidence records, fidelity unvalidated |
| `python3 tools/project.py sync --check` | Exit 0; generated state current |
| `python3 tools/project.py next --json` | Exit 0; root HOST-005 ownership preserved |
| `python3 -m unittest discover -s tests/python -p test_build_prealpha.py -v` | Final run: 17 tests passed, 0.229 seconds |
| `python3 -S tools/build_prealpha.py --sdk-root /path/to/pinned/vst3sdk --build-dir /tmp/rhodes-a008-preview-build --output-dir /tmp/rhodes-a008-preview-packages --dry-run` | Exit 0; six exact planned argv arrays, `dry_run: true`, `execution: planned-only` |
| Read-only `source_snapshot` against the real checkout | Completed; 274 selected input files at this observation |
| Preview destination existence checks | Both requested preview directories absent |

The unit tests mock native subprocess boundaries. They cover ordered success;
failure at each of the six commands; missing executables; interruption;
source-change gating; retained previous files/logs; exact space-containing paths;
generator/architecture selection; compatible cache reuse; rejected incompatible
caches, symlinks and protected destinations; argument bounds; and a real helper
dry run under Python `-S` from outside the repository. Mocked results are synthetic
test fixtures, not evidence of native compilation or plug-in execution.

## Tested source hashes

| File | SHA-256 |
|---|---|
| `tools/build_prealpha.py` | `d34d493c969f1187dd279debfa3564f150606c3724981eba2e20f5110fb56137` |
| `tests/python/test_build_prealpha.py` | `b0bc2249fed9d461ac936d6728c8bee993b0d949533487e15e5bbe3314bc2d2c` |

## Scope and next action

No native configure/build, CTest suite, SDK validator, real archive generation or
Windows/macOS process was executed by this worker. The tests establish helper
orchestration only. The parent integrator should link the helper from the build
guide and run it against the supplied pinned SDK and native prerequisites after
concurrent changes to its selected source inputs settle. A complete recorded
native run remains separate from named-DAW use, listening, physical fidelity and
public-release authorization.
