# Agent 036 — Pre-alpha campaign integrity validator

## Assignment and scope

- Actual agent: `/root/a036_campaign_integrity_tool`.
- Task: bounded implementation within `HOST-005`, assigned by the coordinator.
- Date: 2026-12-01.
- Owned changes: `tools/validate_prealpha_campaign.py`,
  `tests/python/test_prealpha_campaign.py`, and this report.

Implemented a read-only validator for the coordinator-owned
`project/prealpha-campaign-20261201.json` ledger. The coordinator owns creating
that canonical ledger and reconciling its rows with actual successful agent
spawns. This worker did not create or edit a canonical ledger, project state,
evidence records, CI configuration, or Git state, and did not spawn other workers.

## Behavior

The validator requires the agreed exact top-level fields, schema version 1,
campaign `prealpha-20261201`, task `HOST-005`, requested count 100, concurrency
limit 3, and a 40-character lowercase hexadecimal starting commit. It accepts
only exact agent row fields, contiguous ascending integer numbers beginning at
1, number-specific canonical `/root/aNNN_` names, nonempty scopes, and the
`running` or `completed` statuses. Names and report paths must be unique.

Report paths must use
`docs/agents/prealpha-20261201/NNN-lowercase-hyphenated-slug.md`. The existing
report naming convention is accepted. Running rows require a null report hash;
their report may be absent. Completed rows require an existing regular report
and its matching lowercase SHA-256. At most three rows may be running.
An empty array is an honest zero-worker partial ledger. `--require-complete`
requires exactly 100 completed rows and verified report hashes.

The implementation follows the existing development-wave validator's strict
JSON parsing and bounded regular-file read patterns. Duplicate object keys,
nonfinite JSON values, invalid UTF-8, unexpected fields, coerced integer values,
unsafe or normalized paths, symlink components, special files, oversized input,
and changed report hashes fail validation. The read limits are 1 MiB for the
ledger and 4 MiB for each completed report. No rows, reports, or hashes are
generated or repaired. Validation summaries are available as text or JSON.

CLI entry points:

```sh
python3 tools/validate_prealpha_campaign.py --json
python3 tools/validate_prealpha_campaign.py --require-complete --json
python3 tools/validate_prealpha_campaign.py --root /path/to/repository \
  --ledger project/prealpha-campaign-20261201.json
```

## Actual verification

| Command | Observed result |
| --- | --- |
| `python3 -m unittest discover -s tests/python -p test_prealpha_campaign.py -v` | 24 tests passed in 0.462 seconds; no skips |
| `python3 tools/project.py validate` | Exit 0: 18 tasks, 35 evidence records; fidelity remains `unvalidated` |
| `python3 tools/project.py sync --check` | Exit 0: generated state is current |
| `python3 tools/project.py next --json` | Exit 0: revision 53; coordinator's `HOST-005` claim remains outside available work |

Tests use explicitly synthetic temporary ledgers and report files. They cover
partial and complete gates, concurrency, strict schemas and JSON, duplicate or
gapped identifiers, malformed names and paths, missing and tampered reports,
symlinked files and directories, dangling running-report links, FIFOs, size
limits, custom ledger paths, invalid roots, and actual CLI invocation from an
unrelated working directory. CLI success and failure checks compare file bytes,
modification times, directories, and symlinks before and after validation to
detect writes. These fixture rows do not represent actual spawned agents.

Source hashes for the tested implementation:

| File | SHA-256 |
| --- | --- |
| `tools/validate_prealpha_campaign.py` | `cd6ec12ab37c84ee8db4cb3cc04fd30871eda3039446ed8ef537002b264e0e95` |
| `tests/python/test_prealpha_campaign.py` | `c4a0bd8314f8bb431e72438364756591acdaac1ed50ffad27e9938830161e6bb` |

## Limits and next action

**Integrity cannot attest actual agent spawning or execution.** The coordinator
must verify the agent tool record before adding a row or claiming 100 actual
workers. Matching hashes establish consistency with recorded report bytes;
they do not establish truthful execution, scientific acceptance, product
readiness, or physical fidelity. The validator does not establish historical
concurrency beyond the current running-row count and does not independently
verify the commit's presence in Git. Its path checks and bounded reads follow
the repository's existing local-file validation pattern; it is not a sandbox
against a process concurrently replacing directory components.

The canonical campaign ledger was intentionally left to the coordinator, so
this report claims fixture verification rather than a completed-campaign check.
No full Python suite, C++ build, native platform run, or DAW evaluation was
performed by this worker.

Next action: the coordinator should create and update the canonical ledger from
the actual tool record, register this immutable report and its hash, and run the
validator first in partial mode and finally with `--require-complete` after all
100 actual workers have completed their assigned reports.
