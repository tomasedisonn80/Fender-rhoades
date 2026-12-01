# Agent 069 — macOS CI availability

Observed 2026-12-01, approximately 19:25 UTC. Scope: read-only investigation of
Foundation run **46717637329** and VST3 run **46717637325**, source
`36512d6e846c679173dc825648ae6a5ab729acb2`.

## Evidence

The complete job lists, including both attempts, establish the following:

| Check | Initial job | Retry job | Created-to-completed, initial / retry |
|---|---|---|---|
| Foundation contracts | 142894006669 | 142907539845 | 15:01 / 15:02 |
| Foundation C++20 | 142894006702 | 142907540127 | 15:03 / 15:02 |
| VST3 | 142894006573 | 142907481757 | 15:01 / 15:01 |

Every listed macOS job is `completed/cancelled`, requests `macos-latest`, has
`steps: []`, `runner_id: 0`, and empty runner and runner-group names. Its
`started_at` equals `created_at`; that timestamp does not establish execution.
No runner setup, checkout, build, or test is recorded. Both workflow summaries
conclude `failure`; Linux and Windows jobs retain successful results. The retry
records for successful platforms retain their original execution timestamps, so
they should not be described as newly executed platform passes. Sources:
[Foundation jobs][1], [VST3 jobs][2].

The exact-source [Foundation workflow][3] and [VST3 workflow][4] set
`fail-fast: false`. Their execution timeouts are respectively 10 minutes for
contracts, 15 for C++20, and 45 for VST3. Retry attempts have
`cancel-in-progress: false` and a run-specific concurrency group. Thus the common
15-minute cancellation delay does not by itself demonstrate a configured job
timeout or matrix fail-fast cancellation.

The connector rejected both the retry VST3 check-run endpoint and its annotations
endpoint with HTTP 400, reporting an endpoint allowlist restriction. The dedicated
job-log read returned HTTP 404 `BlobNotFound`. Annotations were **not accessible**;
this is not evidence that annotations were empty.

## Finding and bounded next step

**Current macOS verification remains unexecuted. Root cause is unknown.** These
records support failure before recorded runner assignment. They do not establish
a GitHub outage, exhausted capacity, account restriction, explicit cancellation,
or a source-code defect. No settings were inspected.

**One isolated Intel fallback attempt is reasonable**, if the integrator chooses
to pursue current native evidence. GitHub's [current runner reference][5] lists
`macos-15-intel` and `macos-26-intel` as standard Intel labels, while
`macos-latest` is arm64. Prefer one manually dispatched `macos-15-intel` job:
pin the tested source, record the workflow revision separately, capture image,
OS, architecture and compiler metadata, run the existing Foundation/VST3 checks,
and retain diagnostics/packages. This is a different runner-selection probe,
not a demonstrated remedy. Intel success would verify x86_64 only; arm64 would
remain unverified. If that attempt also receives no runner, retain the blocker
and stop repeating retries.

No workflows were rerun or cancelled; no YAML, Git, or canonical state was
changed. Verification consisted of the API reads, exact-source workflow reads,
and current official runner documentation. No native tests ran in this review.

[1]: https://api.github.com/repos/tomasedisonn80/Fender-rhoades/actions/runs/46717637329/jobs?filter=all&per_page=100
[2]: https://api.github.com/repos/tomasedisonn80/Fender-rhoades/actions/runs/46717637325/jobs?filter=all&per_page=100
[3]: https://github.com/tomasedisonn80/Fender-rhoades/blob/36512d6e846c679173dc825648ae6a5ab729acb2/.github/workflows/ci.yml
[4]: https://github.com/tomasedisonn80/Fender-rhoades/blob/36512d6e846c679173dc825648ae6a5ab729acb2/.github/workflows/vst3.yml
[5]: https://docs.github.com/en/actions/reference/runners/github-hosted-runners
