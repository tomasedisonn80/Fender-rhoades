# Agent 014 — Pre-alpha playback issue form

## Assignment and context

Actual worker `/root/a014_playback_issue_template`, assigned by `prealpha-root`
under HOST-005 on 1 December 2026. Read `AGENTS.md`, `README.md`,
`docs/PROJECT_STATE.md`, `docs/ROADMAP.md` and the canonical task graph at state
revision 53. Inspected the existing issue templates, pre-alpha quickstart and
package manifest source fields. This report records the authored template bytes
in the concurrent working tree; it does not identify a committed integration.

## Changes

Added `.github/ISSUE_TEMPLATE/prealpha-playback.yml`, following the existing
issue forms' compact metadata and required-field style. It captures the exact
source revision/dirty status and archive/run identity; OS and CPU; host version,
architecture and translation mode; selected instrument variant; sample rate,
buffer/block size, audio device/driver and output layout; MIDI/editor source;
expected/actual behavior; and reproduction steps.

Scan/crash logs, attachments and prior-build comparisons are explicitly optional.
Unknown or inapplicable values are allowed so scan/load failures can be reported.
The form requests observations, makes no host/platform compatibility claim, and
does not require physical-instrument measurements. No dependency, generic test,
existing template, Git state or canonical project state was changed. No issue or
external message was sent.

## Executed verification

| Command/check | Actual result |
| --- | --- |
| `python3 tools/project.py validate` | Passed: 18 tasks, 35 evidence records; fidelity remains `unvalidated`. |
| `python3 tools/project.py sync --check` | Passed: generated state current. |
| `python3 tools/project.py next --json` | Succeeded; inspected assigned work context without a claim or state mutation. |
| `python3 -` inline validation using installed PyYAML 6.0.3 | Parsed the template; asserted metadata shape, ten unique field IDs matching `[a-z][a-z0-9_]*`, allowed field types, labels, eight required fields, exactly two optional fields (`logs`, `prior_build`), four distinct variant choices, multiple selection, final newline and no trailing whitespace. Passed. |
| Manual field review | Matched current variant names and package manifest `source.revision` / `source.dirty`; checked all assigned playback context and optionality requirements. |

Authored template SHA-256:
`4e5860bc66f34c89350fe0913685cf33fcbafd57f5972333ca496eecba40be90`.

GitHub form rendering/submission was not exercised. No plug-in build, native
host session or playback test is implied by this documentation-only change.

## Integration handoff

Review and integrate the new form alongside the quickstart. The optional-field
flags must remain false; a prior-build investigation or measurement acquisition
is not a prerequisite for reporting a playback problem. GitHub-side rendering can
be checked once the source is integrated without submitting a test issue.
