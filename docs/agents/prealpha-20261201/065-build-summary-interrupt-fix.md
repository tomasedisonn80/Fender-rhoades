# Agent 065 — Retain the final build verdict on snapshot interruption

## Scope and result

Fixed the final-source-snapshot interruption gap identified in
`062-build-failure-review.md`. Changes are limited to
`tools/build_prealpha.py`, `tests/python/test_build_prealpha.py`, and this report.
This is bounded HOST-005 work under the integrator's existing claim; no Git or
canonical task/evidence state was changed.

The final verification block now catches `KeyboardInterrupt` as well as its
existing `BuildError` and `OSError` cases. If all seven commands already passed,
an interrupted final snapshot writes a completed `summary.json` with
`status: failed`, `failed_stage: source-snapshot`, `source_unchanged: null`, and an
explicit interruption/source-verification-unavailable error. The helper returns
130 and omits its overall success message.

All unavailable final-snapshot cases now explicitly record
`source_unchanged: null`. This distinguishes missing verification from an observed
source mismatch (`false`) and a successful unchanged-source check (`true`).
Existing command/stage records remain historical observations: a successful
package command can retain `status: passed` while the overall run is failed.
Neither historical outputs nor newly published outputs are deleted or rewritten.

If an earlier command already failed, its primary `failed_stage` and `error`
remain intact. A final verification error is retained separately in
`source_snapshot_error`; a final user interruption returns 130. Ordinary final
snapshot errors still return 1 after an otherwise successful run. A post-package
source mismatch still returns 1 with `failed_stage: source-consistency`.

## Verification actually run

From the repository root:

```sh
python3 -B -m unittest discover -s tests/python -p test_build_prealpha.py -v
```

Observed result: **23 tests passed**, zero failures or errors, reported test
duration **0.602 seconds**. This was the only executed test suite for this
assignment. It includes the existing seven-stage demo ordering, every command
failure, earlier command interruption, pre-package source/demo changes,
destination and generator validation, and prior-output preservation checks.

Three new regression methods add these isolated synthetic cases:

| Injected condition | Required and observed result |
| --- | --- |
| Final snapshot raises `BuildError` after seven successful mocked commands | Failed summary, unavailable source verification, exit 1; previous and newly written output markers retained |
| Final snapshot raises `OSError` after seven successful mocked commands | Failed summary, unavailable source verification, exit 1; previous and newly written output markers retained |
| Final snapshot raises `KeyboardInterrupt` after seven successful mocked commands | Failed summary, unavailable source verification, exit 130; previous and newly written output markers retained |
| First command returns 29, then final snapshot raises `OSError` | Original command failure retained; snapshot error recorded separately; exit 1 |
| First command returns 29, then final snapshot raises `KeyboardInterrupt` | Original command failure retained; interruption recorded separately; exit 130 |
| MIDI demo source changes during mocked packaging | Failed source-consistency verdict, `source_unchanged: false`, exit 1; new output marker retained |

The tests use temporary source fixtures and mock build/package subprocesses.
Output markers explicitly identify themselves as synthetic; they are not native
packages. The pre-existing suite's stdlib-only dry-run test invokes the helper as
a real Python subprocess, but performs no build or packaging.

## Tested source hashes

| Path | SHA-256 |
| --- | --- |
| `tools/build_prealpha.py` | `08cdc7d6f25914adec438dd5f85a6bd5d457205af700900a7afef99594becdff` |
| `tests/python/test_build_prealpha.py` | `fb46794b1ffab68708fd6f165886e01b82567606cbe87c7b6243dda90802dc82` |

## Limits and handoff

No native compile, CTest, archive construction, external CI, DAW, or audio test
was executed. The integrator explicitly limited this worker to the focused
helper suite after completing the broader gates. This change preserves a verdict
when the final snapshot is interrupted; it does not guarantee evidence writes
against an additional interruption or an unavailable evidence filesystem during
the subsequent summary write.

Next action: the integrator should review these changes and include this report
in the campaign/evidence handoff. Accept a qualified local run only when its
completed overall summary reports `status: passed` and `source_unchanged: true`;
an archive or successful package-stage record alone does not establish that
verdict. Documentation changes remain outside this worker's assignment.
