# Agent 091 — Windows native gate and delivery review

## Decision

**Native gate failed; no current Windows install package is accepted.** This
review is frozen to commit `3c7613540a67f7b569b5331179dd533a8e332d9d`,
[run 46732361385, job 142946902143](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46732361385/job/142946902143).
The identifier repair compiled successfully with the existing warning policy.
The subsequent native suite failed one test. Package creation and upload were
correctly skipped; the observed artifact collection contains no Windows install
archive for this run. Artifact integrity is not a native-gate pass.

## Exact observed failure

JUnit and the full retained CTest log agree: **313 tests ran, 312 passed, one
failed, zero disabled or skipped cases**, in approximately 106 seconds. The only
failure is `vst3.windows_photo_window`, lasting **0.384375 seconds**:

```text
direct: parent DPI=96 (default process DPI context; no scaling qualification)
FAIL Windows photo window: direct: pump native resize
```

This records partial Direct-variant attachment/resize progress. It does not
establish completion of the intended twelve attachments/removals, any Filtered
or Quadrature native-window cycle, photograph pixels or display scaling. The
assertion does not print which requested size was active.

Source inspection identifies three reasons the Boolean pump can fail: a
`WM_QUIT`, a failed wait API call, or reaching its deadline with another message
pending. The generic diagnostic cannot distinguish them. A busy resize/repaint
queue is therefore a plausible harness explanation, **not an established cause**.
The same helper serves ordinary 20 ms observation and 50 ms teardown drains.
A repair should distinguish observation completion from bounded teardown
quiescence, preserve window/geometry assertions and report failure reasons;
silently accepting queued callbacks before unloading would weaken the evidence.

## Other observations and source binding

All three SDK validator cases report **47 passes each**, and all three module-info
validators pass. The actual-module starter test reports **18 files, 36 format
cases, 324 rejections, 2,520 callbacks, 608,256 compared scalar samples and
657,095 checks**. Eighteen passing Expression cases explicitly report unavailable
host-arithmetic injection; no `SKIP` line appears in the full log.

The legacy report records 72 fixtures, 216 captures, 36 dense partition groups
and 608,256 paired stereo frames. This review checked its result/source identity
and retained its complete raw evidence; it did not repeat all sample-pair
comparisons after the blocking window failure was established.

Before/after metadata are valid, error-free, clean and unchanged for source,
baseline and SDK. All **1,888 source Git objects, modes, sizes and byte hashes**
were independently checked against the exact commit. Eight command/log records
rehash correctly: seven return zero; CTest and its wrapper return **8**. The
baseline/current toolchain comparison passes. This is Windows X64 with MSVC
19.52.37029.0, CMake 4.5.0 and Visual Studio 18 2026, not a local Windows run.

## Retention and handoff

The [inspection result](../../validation/prealpha-20261201/ci-3c76135/windows-native/inspection-result.json)
and [reproduction script](../../validation/prealpha-20261201/ci-3c76135/windows-native/inspect_windows_failure.py)
record the audit. Diagnostic artifact **15535140756**, 6,114,742 bytes, matches
its published SHA-256 `950eb5cdc6bf5aceb3e300948054a1a165b17f2ae660307a91f532e0b118cf78`.
ZIP CRC and safe unique-path checks pass.

The [retained raw archive](../../validation/prealpha-20261201/ci-3c76135/windows-native/windows-native-failure-raw.tar.xz)
preserves all **996 diagnostic payloads plus the decoded GitHub job log**, with
a retention inventory: **998 members**, **1,006,612 bytes**, SHA-256
`1c39ad3700ea07507d74487001c3400c045aab9eb6b8a2633bc6269158ba951d`.
Every payload was reread and compared byte-for-byte. No signed URLs were saved.

Only assigned evidence and this report were written. No production change,
test rerun, installation, Git operation or canonical-state mutation occurred.
A separately reviewed repair and new native execution are required. DAW use,
listening, audio-device timing, signing and physical fidelity remain unverified.
