# Agent 040 — Campaign validator independent review

Actual worker: `/root/a040_campaign_validator_review`. Date: 2026-12-01.
Scope: independent review of `tools/validate_prealpha_campaign.py` and
`tests/python/test_prealpha_campaign.py` for the coordinator's HOST-005 work.

## Findings

**No blocking correctness defects found within the documented local-file,
metadata-only contract.** The validator counts the actual `agents` array rather
than the requested count or report-directory contents. Its exact integer checks
reject JSON booleans and numeric coercion in the schema, count, concurrency and
agent-number fields. The JSON object hook rejects duplicate keys at every nesting
level; nonfinite constants and overflowing floating-point literals also fail.

Rows must be contiguous, uniquely named and bound to number-specific report
paths. Canonical POSIX spelling, traversal rejection, symlink-component checks,
regular-file requirements and bounded reads protect ordinary path handling.
Completed rows require a syntactically valid SHA-256 and matching report bytes;
missing or changed reports cannot be silently repaired. Running rows require a
null hash and may lack a report, so partial campaigns remain representable
without placeholders. The completion gate is exact: at most 100 rows are
accepted, and all 100 must be completed and hash-verified. Current running rows
cannot exceed three.

**Known concurrency limitation, not an acceptance blocker:** `read_regular`
checks size and modification time on the opened descriptor and rechecks path
safety, but does not compare the descriptor's inode with the final path. An
atomic regular-file replacement during validation could therefore leave the
result describing the previously opened bytes. This is a static-review
observation, not a reproduced experiment. The implementation report already
limits concurrent-replacement guarantees. Completed reports should remain
immutable while the coordinator performs final validation; this tool is not a
transactional filesystem snapshot or an execution attestation.

## Verification and limits

Read the operating contract, README, roadmap, current project state, both complete
review targets and agent 036's implementation report. Inspected all 24 focused
tests, including temporary-tree snapshots on CLI success and failure, malformed
JSON, boolean rejection, duplicate identities, report tampering, symlinks, FIFOs,
size limits, partial/complete gates and unrelated-working-directory invocation.
No mutation calls appear in the validator. No full or focused suite was rerun,
and no new test result is claimed.

Actual `sha256sum tools/validate_prealpha_campaign.py tests/python/test_prealpha_campaign.py`
output matched the implementation report:

- Validator: `cd6ec12ab37c84ee8db4cb3cc04fd30871eda3039446ed8ef537002b264e0e95`.
- Tests: `c4a0bd8314f8bb431e72438364756591acdaac1ed50ffad27e9938830161e6bb`.

Changed only this report. No ledger, Git or project-state changes; no nested
workers. Next action: the coordinator reconciles rows with successful actual
spawns, validates the partial ledger, then uses `--require-complete` after all
100 immutable reports are present. Metadata success cannot establish historical
concurrency, truthful execution, product acceptance or measured fidelity.
