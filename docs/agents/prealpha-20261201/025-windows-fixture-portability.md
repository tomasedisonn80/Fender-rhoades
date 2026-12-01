# Agent 025 — Windows packaging fixture portability

Date: 2026-12-01. Assignment: bounded test correction within HOST-005 for the
Windows filesystem-mode blocker in [agent 023's review](023-ci-review.md).

## Result

The general packaging tests now select synthetic PE modules on Windows and
synthetic ELF modules on POSIX systems. Their success, metadata, archive,
publication and rejection assertions therefore no longer depend on Windows
assigning POSIX execute bits to `.so` files. Actual POSIX mode preservation and
non-executable-module rejection remain separately exercised on POSIX systems.
The production packager and its executable-mode gate were not edited.

Only these repository paths were created or edited:

- `tests/python/test_package_prealpha.py`
- `docs/agents/prealpha-20261201/025-windows-fixture-portability.md`

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, the
canonical HOST-005 task at state revision 53, the review and relevant test/tool
implementation. No repository Git operation, canonical-state mutation, workflow
dispatch, production change or nested agent was performed. The existing tests
still create and commit their own isolated temporary Git fixture repositories.

## Changes and coverage boundary

1. Both fixture and package helpers share `FIXTURE_PLATFORM`: Windows when
   `os.name == "nt"`, otherwise Linux. Windows fixture files do not receive an
   irrelevant `chmod(0o755)` call. The fixture helper returns the created module
   paths, and the archive test verifies those paths in the package manifest.
2. The invalid architecture/format case changes the selected fixture's actual
   module and expects the matching PE or ELF diagnostic. It no longer hardcodes
   a Linux module path or header on Windows.
3. The general archive test still compares every archived mode with the manifest
   and verifies payload hashes, sizes, source metadata, starter presets and
   checksum output. Its unconditional POSIX execute-bit assertion moved into a
   separate POSIX-only test. That test verifies exact `0751` module, `0750`
   resource-directory and `0640` notice modes against both manifest and tar.
4. A second POSIX-only test removes all executable bits from a Linux fixture and
   then a Darwin fixture. Both must raise `Native module is not executable`
   before creating the output directory. This exercises the unchanged production
   gate with real local filesystem permissions.
5. Explicit Linux/Darwin bundle fixtures call `skipTest` on non-POSIX hosts with
   a target-specific explanation about executable permission bits. On Windows
   this scopes out the Linux ARM64 success case and four Darwin bundle cases,
   in addition to the two explicitly decorated POSIX permission tests. General
   packaging tests and all seven JSON parser tests remain active. The existing
   Windows-invalid-filename skip and capability-dependent symlink skip remain.
   There is no blanket class or suite skip.

The seven `ModuleMetadataJsonTests` methods were not changed; AST comparison
against the original file confirms the parser test class is identical. The
existing Windows ARM64/CRLF-notice test remains active on every supported host.

## Verification actually performed

Runtime: Python **3.12.14**, **Linux x86_64**.

```sh
python3 -m unittest discover -s tests/python -p test_package_prealpha.py -v
```

Result: **36 tests passed, zero skips**, 2.066 seconds. This includes the previous
34 tests and the two added POSIX permission boundary tests.

To exercise the changed PE module paths and format expectations on the available
host, the packaging test class was also run with its general fixture selector
overridden to Windows:

```sh
python3 - <<'PY'
import sys
import unittest
sys.path.insert(0, 'tests/python')
import test_package_prealpha as tests

tests.FIXTURE_PLATFORM = 'Windows'
print('Linux run with Windows-format default fixtures; this is not native Windows execution.', flush=True)
suite = unittest.defaultTestLoader.loadTestsFromTestCase(tests.PrealphaPackageTests)
result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
PY
```

Result: **29 packaging tests passed, zero skips**, 2.203 seconds. This is a Linux
run with PE defaults, not Windows OS/filesystem emulation. Explicit ELF/Mach-O and
POSIX-only tests in that run still execute on the actual Linux filesystem. It
does not establish native Windows behavior, native module loading, or Windows
CI acceptance. Native Windows execution remains the integrator's next step.

## Source binding

| File | SHA-256 |
| --- | --- |
| Original `tests/python/test_package_prealpha.py` | `726b5488fcb97cafb419d4695ee8d192205d5f72ace079f2cfee53ab434b2654` |
| Tested `tests/python/test_package_prealpha.py` | `b2aec72bd6cea31a3bab66e5e1505e5fa6b12c9fa9bac6524d10ef253e2703df` |
| Unchanged `tools/package_prealpha.py` before and after the correction | `78bf4a210fa69997fad93251bff747476cf53220ff2ce91ebf0313aa1bd1ac05` |

The parser test class AST hash was identical before and after:
`c3e27035e3a7ec73d05c4d2ce78e7e4d306cf9f0501c1a72afec2438d094185d`.

Next action: run the focused suite and Foundation workflow on native Windows for
the integrated source, retain actual skip reasons and results, and evaluate VST3
native build/package evidence separately.
