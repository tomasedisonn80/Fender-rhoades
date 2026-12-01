# Agent 062 — Build failure and source-change review

## Scope and outcome

Reviewed the current MIDI-integrated orchestration in
`tools/build_prealpha.py`, its Python tests, package publication, and local-build
wording in `docs/PREALPHA.md` and `docs/VST3.md`. This is an independent bounded
review; no production inputs, Git state, or task state changed.

The seven-stage order is correct: starter presets, MIDI demo, configuration,
ordinary build, VST3 checks, full CTest, package. Before packaging, the second
source snapshot must match the initial snapshot, including `demos/`. A retained
post-package mismatch changes the overall result to failed/exit 1. A final
snapshot `OSError` likewise changes an otherwise successful run to
failed/exit 1. Neither path prints the overall success message.

## Confirmed gap: final-snapshot interruption loses the verdict

`execute()` handles `KeyboardInterrupt` during the command loop, but the separate
final snapshot block catches only `BuildError` and `OSError`. Interrupting that
snapshot escapes before `summary.json` is written. The already published package
and `07-package.json` with `status: passed` remain. This is a missing overall
verdict, **not a demonstrated false successful process exit**; the package-stage
record accurately describes that command alone.

A tiny `python3 -B` heredoc probe imported the current helper, used isolated
temporary source fixtures, mocked every subprocess, and created an explicitly
fake package marker. Actual observations were:

| Injected condition | Outcome | Final summary | Marker retained |
| --- | --- | --- | --- |
| Source changed during mocked package | Exit 1 | Failed, `source-consistency` | Yes |
| Third snapshot raises `OSError` | Exit 1 | Failed, `source-snapshot` | Yes |
| Third snapshot raises `KeyboardInterrupt` | Exception escapes | Absent | Yes |

All three omitted the overall success message. No native build, package archive,
or existing test suite was executed. Temporary probe files were removed.

## Publication, documentation, and next action

The packager verifies payloads and publishes its archive last, before the
wrapper's final snapshot. Its manifest explicitly disclaims plug-in execution
and proof that modules came from that checkout. Retaining outputs from a failed
wrapper run therefore does not itself constitute a false test claim.

The quickstart says packages follow preceding checks, which matches execution,
but does not explain this final qualification boundary. Require a completed run
with `summary.status == "passed"` and `source_unchanged == true` when accepting a
local package; archive existence or the package-stage record alone is insufficient.

Existing tests cover every command failure, first-command interruption, and
source/demo mutation during CTest. They lack post-package mutation, failed final
snapshot, and final-snapshot interruption cases. Recommended follow-up: preserve
an interrupted final verdict with exit 130, add those focused mocked regressions,
and document how to identify a qualified local run.

Reviewed helper SHA-256:
`3b11ace102cf9209be19a9ee9bc720d4536c25c8140536aee7e9cbf49fd48897`.
