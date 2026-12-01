# Agent 075 — independent Intel workflow review

Date: 2026-12-01. Scope: static review of agent 072's isolated workflow.
**Verdict: no static blocker to one bounded native Intel attempt.** No macOS
configure, build, test, package, or GitHub execution occurred in this review.

Reviewed [macos-intel-prealpha.yml](../../../.github/workflows/macos-intel-prealpha.yml)
at SHA-256 `4d0f33e9c292779bff4f72d85cfe9e783413755169f8350cc8cd121132695266`,
against [vst3.yml](../../../.github/workflows/vst3.yml) at
`aaf147aacc05d564e78a3132a3ec53a0e41ab3ad11091950425b4f2fa828d23f`.

## Findings

- Nineteen retained original step objects match exactly. The original CTest
  step changes its name and removes only `-R '^vst3\.'`; Linux package setup is
  omitted. Checkout, Python setup and artifact action commits remain pinned.
  Candidate metadata verifies `github.sha`; the fixed legacy source remains
  `6c91dab00855b67a559e92edb79ae49e567be469`, and the SDK remains
  `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`, with required submodule checks.
- The headless legacy Release build, three explicit legacy targets, baseline
  manifest, and identical-toolchain gate remain intact. Candidate configuration
  enables testing and the editor. The retained `rhodes_vst3_checks` build covers
  dependencies outside the default SDK build; the added default build covers
  core, application and test targets.
- The unrestricted CTest command retains `--no-tests=error` and
  `--output-on-failure`. Inspection of
  [capture_ci_diagnostics.py](../../../tools/capture_ci_diagnostics.py) confirms
  inventory and execution derive from the same command, retaining JSON inventory,
  command outcomes, output log and JUnit. Existing platform-dependent registration
  and skip rules remain; actual counts and skips require native evidence.
- Job-wide `DEVELOPER_DIR` explicitly selects
  `/Applications/Xcode_26.3.app/Contents/Developer`. The official
  [macOS 15 inventory][1], independently opened today, lists that installation
  and default Xcode 16.4. This satisfies the documented selection requirement in
  [DEVELOPMENT.md](../../DEVELOPMENT.md). Wrapped Xcode/compiler/SDK probes fail
  on unavailable tools and retain output; actual runner availability is unproven.
- Failure gates remain effective: no `continue-on-error`, success-dependent
  packaging/upload, and always-run final metadata/raw diagnostics. Source trees,
  SDKs, toolchain settings, native module hashes, workflow/run/attempt/image
  identifiers, legacy captures and build logs retain provenance. Artifact names
  include architecture, source SHA, run and attempt; retention remains 90 days.
- Trigger scope is manual dispatch or a main push touching only the new workflow
  file. Its concurrency prefix is distinct; dispatch/retry isolation is preserved.
  Shared-tree original workflow diffs contain additive demo/campaign checks,
  not removed gates. The Intel addition changes no original threshold.

## Verification and handoff

A read-only `python3 -B`/PyYAML structural comparison passed. All **15** diagnostics
CLI invocations parsed successfully using the actual parser with handlers replaced
by no-op captures; all command labels were unique. No child commands ran.
Only this report was written; no Git, CI or canonical state was mutated.

The integrator must review the actual Intel inventory/results, legacy comparison,
metadata and packages before claiming qualification. This does not establish
arm64, minimum-OS, named-DAW or Foundation Python-contract results.

[1]: https://github.com/actions/runner-images/blob/main/images/macos/macos-15-Readme.md
