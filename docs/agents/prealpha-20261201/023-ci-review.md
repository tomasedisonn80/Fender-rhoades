# Agent 023 — CI and pre-alpha integration review

Date: 2026-12-01. Assignment: bounded read-only review within HOST-005. The only
created or edited repository path is this report. No Git command, task claim,
canonical-state update, workflow dispatch/rerun, build, test-suite execution, or
nested agent was performed.

## Result

**One source-derived blocker: the new packaging tests assume POSIX executable
permission bits when Foundation CI runs them on Windows.** The workflow YAML,
preset target wiring, SDK pins, macOS plist selection, success-gated bundle
upload and failure-diagnostic upload have no additional concrete blocker
identified by this review. Native CI has not been observed for this source.

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md` and the
canonical state, including the current HOST-005 assignment at revision 53.
Reviewed the two workflows, relevant CMake registration, new package/build/preset
and plist tests, generator/packager, diagnostics wrapper, and prior delivery
review. The integrator's reported 577 local Linux passes are context supplied to
this worker, not a result independently executed or certified here.

## Blocker

### P1 — Windows Foundation CI discovers POSIX-only package fixtures without a guard

`.github/workflows/ci.yml:24,31–33,123–126` includes Windows with Python 3.11 and
unconditionally discovers all `tests/python` tests.
`tests/python/test_package_prealpha.py:98–123` defaults every fixture to a Linux
bundle and calls `module.chmod(0o755)`. Its corresponding package helper also
defaults to Linux (`:125–127`). A normal successful-package case immediately
uses that fixture (`:133–136`) and later asserts all three executable bits in
the archive (`:155–156`). The packager requires a nonzero executable bit for
every non-Windows target (`tools/package_prealpha.py:289–290`). The Darwin
fixtures create extensionless module files and have the same dependency.

Python's [3.11 `os.chmod` documentation](https://docs.python.org/3.11/library/os.html#os.chmod)
states that Windows only changes the read-only flag and ignores other mode
bits. Consequently the fixture's `.so` and extensionless files cannot acquire
the requested POSIX execute bits through this call. **Inferred CI consequence:**
Windows package-success tests fail at `Native module is not executable`, before
their intended archive assertions. The existing symlink skips and unsafe-name
skip (`tests/python/test_package_prealpha.py:167–173,398–401`) do not guard this
normal fixture path. This is a static portability finding; no Windows job or
Windows Python execution was performed.

**Action:** use a Windows-format fixture on Windows for format-independent
packaging tests, adapting fixture-specific archive paths accordingly. Keep
POSIX permission-preservation and non-executable rejection cases on a filesystem
that provides those semantics, with explicit platform guards where necessary.
Linux/macOS fixtures used on Windows need an explicit test-only filesystem-mode
model or a clearly reported skip. Preserve the production executable-mode gate
for real POSIX packages. Verify the focused package suite on native Windows
before treating the Foundation matrix as ready.

## Accepted integration and coverage

| Area | Source inspection and implication |
| --- | --- |
| Trigger coverage | Foundation runs on main pushes, pull requests and manual dispatch without path filtering (`ci.yml:3–7`). The VST3 main-push filter includes `CMakeLists.txt`, `cmake/**`, core/plugin sources, resources, `tests/cpp/**`, packaging/generator scripts, `presets/**` and packaged first-play/rights inputs (`vst3.yml:3–29`). The new plist is covered through `plugins/vst3/**`; Python and plist-template tests are discovered by Foundation. The generator resolves its default bank relative to its own source file, so the VST3 workflow's `source/` checkout layout is supported (`tools/generate_starter_presets.py:22–23`). |
| SDK fetch and validation | The workflow checks out SDK commit `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`, then initializes exactly `base`, `cmake`, `pluginterfaces`, `public.sdk` and `vstgui4` (`vst3.yml:76–88`). The CMake checks require those actual revisions and clean tracked contents (`cmake/Vst3.cmake:10–42`); diagnostic snapshots also bind VSTGUI when present (`tools/capture_ci_diagnostics.py:22–29,137–146`). No floating SDK branch or dependency installation is introduced by the new preset work. |
| Compiler/platform defaults | VST3 uses Unix Makefiles on Linux/macOS, Windows x64, Release, the native macOS architecture and deployment target 11.0 (`vst3.yml:44–59,107–143`). Baseline and candidate use the same matrix arguments, then compare captured toolchains (`:144–147`). This retains the non-Xcode route described in the development guide. Foundation builds the default core targets on all three platforms, with an additional Linux sanitizer preset (`ci.yml:143–247`); its SDK option defaults off (`CMakeLists.txt:7`). |
| Complete VST3 test target | `rhodes_vst3_checks` depends on the three modules/benchmarks, retained harness targets, validators and metadata tool (`cmake/Vst3.cmake:221–226,308–327,624–626,831–837`). The new loaded starter target depends on all three modules, is included in that aggregate target, and registers `vst3.starter_presets` with the actual preset directory (`:716–729`). CI builds the aggregate target and selects all registered `vst3.` tests (`vst3.yml:148–157`). The legacy comparison is explicitly configured and therefore registered (`:138`; `cmake/Vst3.cmake:795–811`). |
| macOS plist correction | All three macOS plug-in targets now select the project template and variant-specific name, identifier and version properties (`cmake/Vst3.cmake:129–140`). The template declares `BNDL` and CMake's executable-name variable (`plugins/vst3/resources/Info.plist.in:7–24`), matching the packager gate. The Python test configures the actual template for all three identities, but expressly limits its claim to substitution (`tests/python/test_macos_bundle_metadata.py:1–4,26–57`). |
| Artifact ordering and retention | Native build/test failure propagates through the wrapper (`tools/capture_ci_diagnostics.py:270–315,322–337`). Packaging and bundle upload have normal success gating and follow CTest plus final metadata (`vst3.yml:153–190`). Both the bundle and raw diagnostic artifact requests specify 90 days. All Foundation and VST3 raw-diagnostic uploads use `always()` and 90-day retention (`ci.yml:134–141,182–195,234–247`; `vst3.yml:191–210`). No release publication or plug-in installation is added. |

## Actionable caveats, separate from the blocker

1. **The two workflows have separate success gates.** VST3 artifacts wait for
   their native host checks, not for Foundation's core, Python or sanitizer
   jobs. A green VST3 upload can coexist with the Windows Foundation failure
   above. Evaluate both workflows for the same source before making an overall
   CI claim. If artifact publication must require the complete matrix, add an
   explicit shared dependency/gate; current source does not express one.
2. **VST3 is not a pull-request workflow.** Its triggers are main pushes filtered
   by the listed paths plus manual dispatch (`vst3.yml:3–29`). Python-test-only,
   helper-only or `CMakePresets.json`-only edits still run Foundation but do
   not automatically execute native VST3 tests. Add pull-request/native trigger
   coverage if pre-merge native qualification is required. This is an existing
   scope choice, not a missing trigger for the new plist or starter bank.
3. **Optional Python coverage remains optional.** Both workflows select Python
   3.11 without installing numerical/image packages. New preset, package and
   helper tests use the standard library; the plist test skips if CMake is not
   found (`test_macos_bundle_metadata.py:18,26`). Existing NumPy/SciPy cases
   explicitly skip when unavailable, for example
   `test_audio_filter_generation.py:30–31,169`,
   `test_quadrature_filter_generation.py:30–31,194` and
   `test_filtered_audio_reference.py:33–34,135,372`. CI's asset command does not
   use `--decode`; Pillow is required only for that additional mode
   (`tools/verify_editor_assets.py:86–90`). Report actual skip reasons rather
   than inferring optional numerical or decoded-pixel coverage from a green job.
4. **Native execution still owns platform claims.** Runner images/compiler
   versions are not frozen by the `*-latest` labels; the macOS C++ library must
   satisfy the documented concurrency requirements. The configured deployment
   target and template test establish neither minimum-OS behavior nor native
   module loading/signing. The registered Linux X11 interaction/lifecycle and
   linker-wrap fault fixtures do not exist on every platform
   (`cmake/Vst3.cmake:227,591–623,742–768`). Preserve per-platform counts and
   scope when native runs become available.
5. **Diagnostic retention is best effort, with one new gap.** `always()` allows
   upload after command failures; it cannot manufacture logs if checkout or
   Python setup fails before the diagnostic tool can run. Preset generation,
   asset checking and packaging currently run outside `capture_ci_diagnostics`
   (`vst3.yml:98–101,173–182`; `ci.yml:50–51`). Their failure text remains in the
   Actions step log but is not captured as a dedicated raw command/log record
   in the uploaded evidence. Wrap those commands if the downloadable diagnostic
   artifact must independently explain these failures.

## Verification actually performed

Source reads/searches, existing generated Ninja dependency inspection, SHA-256
calculation, and read-only parsing with the already installed PyYAML reader.
Using `yaml.BaseLoader` preserved the `on` key: both workflows parsed with the
expected events/jobs, and the upload conditions/retention values matched the
table above. This is YAML parsing and structure inspection, not GitHub's remote
Actions schema/evaluation or a successful workflow run. A standard-library
`plistlib` read confirmed the template's package type is `BNDL`.

An attempted `ctest --show-only=json-v1` inventory could not start because
`ctest` was absent from this worker's default PATH. No tests ran, and no test
count is inferred from that attempt. The authoritative coverage conclusion here
comes from CMake registration and aggregate-target source inspection. Full
suites were not repeated. The Python documentation lookup above was the only
external fact check used for the blocker.

## Reviewed source hashes

| File | SHA-256 |
| --- | --- |
| `.github/workflows/ci.yml` | `057b5e5cc5f9132b23f7793992a5bc6a69f24e2971bf668972d689f10f1e6445` |
| `.github/workflows/vst3.yml` | `4f213800002f077a21a388db134317283534475858561ec2dca4b3211164d845` |
| `cmake/Vst3.cmake` | `b89e14e36bb67a23ebb3f5032ac2801c8cbeab5191c47338f910b79c4a12b0e0` |
| `plugins/vst3/resources/Info.plist.in` | `49de2bac0025faf0f2d133e700920a7aa7719c698cc2f8fc15d3f1a353a4d375` |
| `tests/python/test_package_prealpha.py` | `726b5488fcb97cafb419d4695ee8d192205d5f72ace079f2cfee53ab434b2654` |
| `tools/package_prealpha.py` | `78bf4a210fa69997fad93251bff747476cf53220ff2ce91ebf0313aa1bd1ac05` |
| `tests/python/test_macos_bundle_metadata.py` | `2f783a8b1c89c3d8086272603d021289850daa9c69a517eba3a4b66ac9b95732` |
| `tools/generate_starter_presets.py` | `2de6c8597f65ff21d349ceb3acb08aaf6e5f5e42b42053bbe0a93393d3c70ad6` |
| `tools/capture_ci_diagnostics.py` | `6d802a59191f006a525b7223ee84fcedeb122b802e11528bce866beb233d9bee` |

Next action: correct the Windows fixture boundary, retain focused correction
evidence, then assess native Foundation and VST3 results for the integrated
source. Do not promote the configured workflow or prior Linux results into
current Windows/macOS acceptance.
