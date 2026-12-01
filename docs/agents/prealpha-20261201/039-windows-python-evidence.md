# Agent 039 — Windows Python CI evidence

## Finding

The retained Windows contracts archive supports an actual successful Python contract-test run for commit `36512d6e846c679173dc825648ae6a5ab729acb2`. Its SHA-256 matches the assigned value. This was a bounded inspection of ZIP members in memory using Python standard-library `zipfile`, `json`, `hashlib`, and line counting; no archive extraction, test rerun, Git command, or canonical state operation was performed.

Both `metadata-before.json` and `metadata-after.json` report valid snapshots without errors, the same expected and actual commit, tree `11ae9404c30d936feeda0175fbb98434fe3f978c`, and clean tracked source. Their complete source objects, including all 1,808 file records, are identical. Recomputing the canonical JSON file-list digest reproduces the recorded source digest. The after snapshot's `before_snapshot_sha256` also matches the actual before-member bytes. Both snapshots identify GitHub run `46717637329`, job key `contracts`, Windows/X64, and Python 3.11.9; the after snapshot records `CI_JOB_STATUS=success`.

`python-tests.command.json` records `python -m unittest discover -s tests/python -v`, completed with command and wrapper return codes zero. Its recorded byte count and SHA-256 match `python-tests.log`. The log concludes “Ran 1022 tests in 113.906s” and “OK (skipped=69)”: 953 successful tests and 69 skips. All 1,022 test-start entries are present. One robustness test emits a subprocess-reader UnicodeDecodeError traceback before its separate `ok` line; a parser requiring each outcome on the test-start line would undercount success by one. No suite failure is reported.

The targeted tests genuinely appear as executed results: package tests include SDK-format metadata preservation, source-generator nonexecution, Windows ARM64/CRLF handling, and preset/manifest tampering rejection; helper tests include generator/cache validation and source-change prevention; preset tests include committed-bank matching, legacy golden compatibility, and symlink protection. Their exact module counts are below. Across the full suite, 50 skips concern optional NumPy/SciPy, one concerns Pillow, and 18 concern platform/filesystem capabilities. These skips remain unverified coverage on this job. This archive establishes Python contract behavior, not a Windows plug-in build, DAW load, or physical-fidelity result; both metadata build/bundle arrays are empty.

## Compact facts

| Evidence | Value |
|---|---|
| Archive | `docs/validation/prealpha-20261201/ci-36512d6/foundation-contracts-Windows-X64.zip` |
| Assigned artifact / numeric job IDs | `15524244656` / `142894006546` (supplied task references; not embedded ZIP metadata) |
| Archive SHA-256 | `3f5bf42bd9356f4532df737ef8d27043fec34c9cfec358252c86b4ff0d404088` |
| Source-list SHA-256 | `84ffe14b318f154b43c0ad0db488d7e6d2e89a5cd05bad7e5fc306e6b2bdb6a3` |
| Before-member SHA-256 | `79fb54ac77e30b5023e1c006e208241d9770593fe4ddf47ec06a82abf5e1080b` |
| Python log bytes / SHA-256 | `181086` / `082c3c33c19a9e8ad00b38fa55760a759724008a4312fc281c4133e6a84a6d2a` |
| `test_package_prealpha` | 36 total: 28 `ok`, 8 skipped; log lines 818–853 |
| `test_build_prealpha` | 20 total: 20 `ok`, zero skipped; log lines 42–61 |
| `test_starter_presets` | 13 total: 12 `ok`, 1 FIFO skip; log lines 951–963 |

Next action: integrator may cite this retained run for Windows Python contracts while preserving the stated skips and scope.
