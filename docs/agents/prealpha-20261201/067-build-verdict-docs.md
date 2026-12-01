# Agent 067 — Local build acceptance and offline demo guide

Date: 2026-12-01. Actual scoped worker 067/100 under the integrator's existing
HOST-005 assignment. Changes are limited to `docs/PREALPHA.md`, `docs/VST3.md`
and this report.

## Changes

Both source-build entry points now require the completed run's `summary.json`
to contain `"status": "passed"` and `"source_unchanged": true` before accepting
the local package. They explain that final source verification can fail or be
interrupted after archive creation: the helper returns nonzero, retains a
failed summary and can leave the archive. Archive existence alone is therefore
insufficient; the VST3 guide also distinguishes a successful package-stage
record from the overall verdict.

This wording follows inspection of the current `execute()` implementation,
including agent 065's final-snapshot interruption repair, and closes the
documentation follow-up from agent 062. It does not change feature, platform,
DAW or fidelity claims.

The first-play demo paragraph now identifies packaged `demos/README.md` beside
the online demo guide. This makes the existing offline instructions visible and
closes agent 060's documentation portability caveat without changing the link.

## Verification actually performed

A read-only inline `python3 -B` documentation check passed:

- All three edited sections have balanced fenced-code delimiters and no trailing
  whitespace.
- Both local-build sections name the completed overall summary, the two exact
  acceptance values and the retained failed-summary/nonzero-exit behavior.
- Both Markdown link targets in those sections resolve to existing repository
  files, and `demos/README.md` exists at the documented package-relative path.

Source inspection with `rg -n -A 18 '^def demo_payloads' tools/package_prealpha.py`
confirmed that the packager requires `demos/README.md` and preserves its path in
the demo payload tree. The link check was local; no remote-page availability or
fresh archive extraction was tested.

| Inspected or edited path | SHA-256 |
| --- | --- |
| `docs/PREALPHA.md` | `e7e655952be26818e3e87611f5099b3092fb9fce3dfd6f54a1ba5d9218ef8a21` |
| `docs/VST3.md` | `59e3ac0f06a3fa9ee41d7e85635acb90672745b9fe3476714badb96e3ae93454` |
| `tools/build_prealpha.py` | `08cdc7d6f25914adec438dd5f85a6bd5d457205af700900a7afef99594becdff` |

## Handoff

No code, CI, Git or canonical task/evidence state was changed. No native build,
Python test suite, package generation, DAW or audio check was run, and no nested
worker was created. The documentation is ready for the integrator's planned
full native helper run and source-bound package verification.
