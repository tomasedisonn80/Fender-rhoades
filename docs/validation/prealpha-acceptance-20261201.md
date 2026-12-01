# HOST-005 — Usable development pre-alpha acceptance

## Decision and frozen contract

**Accept the synthetic VST3 development pre-alpha for Windows x64 and Linux
x86_64.** The runtime/build candidate is
`25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`, tree
`79f31030bd50cec98dc53d7b3ba9d5b2e15b5b3f`. Intel macOS remains blocked before
tests and packaging; current ARM execution is not established. This review
does not declare an all-platform workflow pass.

The frozen HOST-005 definition SHA-256 is
`a46125f37600ff56ec023905a4291c60cff161ac86b50525476ae40df12d2841`.
Dependencies **HOST-001** and **HOST-004** are done; required evidence kinds are
`documentary` and `numerical`. The target remains **One documented 73-key Mark I
Stage specimen at its specified loaded electrical output; identity and
measurements pending.** The acceptance text, order, dependencies and target were
not changed in response to native failures.

The coordinator's [frozen input snapshot](prealpha-20261201/final-input-snapshot.json)
contains that exact contract, evaluator version, actual working document text,
input/model/asset hashes, and the comparison to the tested candidate. It confirms
that production, build, tests, package tools, presets and demo bytes remain the
tested inputs. Late changes add the delivery guide, immutable evidence, task
completion and a complete-campaign CI guard. They are not described as compiled
into the existing packages.

## Criterion-by-criterion review

| Criterion and exact text | Supporting evidence | Observed coverage and source | Remaining limitation | Decision |
| --- | --- | --- | --- | --- |
| **HOST-005/C01:** Provide current first-play, installation, starter-preset and troubleshooting instructions describing the actual 24-parameter synthetic instrument and tested platform scope. | [083 first-play review](../agents/prealpha-20261201/083-firstplay-acceptance-review.md), [097 delivery documentation](../agents/prealpha-20261201/097-delivery-documentation.md), [100 independent final review](../agents/prealpha-20261201/100-final-acceptance-review.md), frozen document snapshot. | Implementation review covers all 24 parameters, installation, first note, matching presets, recall, recovery and the original MIDI clip. Final README/PREALPHA/status documents identify the actual accepted 25f0f8a Windows/Linux downloads, required Windows runtime and current Mac blocker. | Named-host scanning/import, device setup and listening remain explicitly unrun manual procedures. Packaged guides are the candidate copies; the later status page reports acceptance. | Pass. |
| **HOST-005/C02:** Generate model-specific standard VST3 starter presets without changing existing plug-in identities, parameter positions, default audio or RHST state compatibility; verify preset loading through the actual modules. | [079 preset acceptance](../agents/prealpha-20261201/079-preset-acceptance-review.md), [096 Linux](../agents/prealpha-20261201/096-final-linux-delivery.md), [098 Windows](../agents/prealpha-20261201/098-final-windows-delivery.md), source/trace inventories. | Each accepted native run loads 18 model-specific standard VST3 files through actual modules: 36 format cases, 324 rejection checks, 2,520 callbacks and 608,256 compared samples. Init retains exact 16-byte RHST v1; shaped presets use the existing v3 format. Identities, positions, defaults and model tags remain unchanged. On each platform 144 legacy/current trace pairs preserve 608,256 paired stereo frames exactly. | Synthetic fixtures do not establish measured Rhodes fidelity, arbitrary DAW preset import, or a universal headroom guarantee. Bright Bell's lower default gain is supported by the separately bounded development check. | Pass. |
| **HOST-005/C03:** Provide reproducible complete-bundle packaging with source provenance, per-file integrity, dependency notices, installation guide and starter presets; verify produced archives against their built inputs. | [080 package acceptance](../agents/prealpha-20261201/080-package-acceptance-review.md), [096](../agents/prealpha-20261201/096-final-linux-delivery.md), [098](../agents/prealpha-20261201/098-final-windows-delivery.md), retained package manifests and inspection scripts. | Fresh accepted Linux and Windows archives contain all three complete bundles, 18 presets, demo, guides, resources and notices. Every payload type, mode, length and hash, embedded/external manifest and module/source input matches. The seven-stage build/test/package helper retains failures and source snapshots. Actual native command outputs establish compilation and execution separately from package provenance. | Reproducibility provides the retained recipe and exact inventory; cross-toolchain byte identity, fresh-machine installation, signing and universal OS support are not established. No current Mac package is accepted. | Pass for Windows/Linux. |
| **HOST-005/C04:** Build and execute current core and loaded VST3/editor verification on Linux; retain exact source-bound results, evaluate available native CI results separately, and state unexecuted platform/DAW/listening checks. | [Foundation evidence](prealpha-20261201/ci-25f0f8a/foundation/README.md), [096](../agents/prealpha-20261201/096-final-linux-delivery.md), [098](../agents/prealpha-20261201/098-final-windows-delivery.md), [099 Mac failure](../agents/prealpha-20261201/099-final-macos-delivery.md), raw archives and terminal job mapping. | At clean 25f0f8a, Linux passes 207 core, 207 sanitizer and 371 loaded VST3 CTests; Windows passes 204 core and 313 VST3 CTests, including 873 attached-window checks. Three SDK validators each pass 47 checks and all three module-info validators pass on each accepted platform. All 1,940 source files match the recorded commit. Current Mac compilation failure and unexecuted ARM/runtime/DAW checks are separately evaluated. | Python suites have 51 Linux/72 Windows skips. Internal locale, read-only-directory and 18 Windows host-arithmetic-injection omissions remain explicit. No device, DAW, listening or non-unit-DPI qualification. The exact frozen clause requires current Linux execution and separate native evaluation, not universal native success. | Pass within the frozen clause. |
| **HOST-005/C05:** Run the requested 100 actual scoped agents with immutable reports and integrate reviewed fixes; preserve all physical-measurement, fidelity and public-release prerequisites. | [100 independent final review](../agents/prealpha-20261201/100-final-acceptance-review.md), [complete campaign ledger](../../project/prealpha-campaign-20261201.json), [invocation attestation](prealpha-20261201/final-invocation-attestation.json), [100-report validation](prealpha-20261201/final-campaign-validation.json), frozen input snapshot. | The coordinator observed 100 distinct successful worker invocations in batches of at most three. All 100 immutable reports exist and rehash; the complete-campaign validator exits zero. Reviewed implementation and follow-up fixes are integrated. All 17 pre-existing task records, the target, unvalidated fidelity status and RIGHTS remain unchanged from the starting commit. | Report validation checks declared records and bytes, not authenticity of invocations or experiments. The coordinator's tool observations and source-bound raw records supply those separate claims. Physical data and public-release prerequisites remain unsatisfied. | Pass after coordinator integration. |

## Current native execution and packages

All counts below describe completed executions at the candidate. Archive audits
read retained results and did not rerun the product.

| Platform | Actual result | Accepted package |
| --- | --- | --- |
| Linux x86_64 | 371/371 VST3 cases, including 13 photo lifecycle cases; 207/207 core and 207/207 ASan/UBSan cases. | [Artifact 15536204107](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/artifacts/15536204107), inner TAR.GZ 7,982,134 bytes, SHA-256 `f2553b52994182d47cf077bd4bb370ffd010953805a0fa00193f9574f585f2f8`. |
| Windows x64 | 313/313 VST3 cases and 204/204 core cases. Native smoke reports 873 checks, 12 attachments, 12 removals and 135 HWND-less timer messages across Direct, Filtered and Quadrature. | [Artifact 15537026353](https://github.com/tomasedisonn80/Fender-rhoades/actions/runs/46736783778/artifacts/15537026353), inner TAR.GZ 9,857,673 bytes, SHA-256 `313bfbe32ab7c7f2c50b74e7bcc21f16a9436c76e99ede6fe8f51b8c9e3945e7`. |
| Intel macOS | Three current modules and `rhodes_vst3_checks` compiled. The subsequent all-target build failed in floating `std::from_chars` calls requiring macOS 26.0 with the selected SDK, on macOS 15.7.9 with target 11.0. | None. CTest, SDK/module-info validators, actual preset loading, legacy comparisons and packaging did not run. |
| ARM macOS | The final observed Foundation and VST3 jobs were cancelled without a retained executed current qualification. | None accepted; no ARM or universal-binary claim. |

The [terminal status snapshot](prealpha-20261201/ci-25f0f8a/platform-status-final.json)
records the observed jobs. VST3 run **46736783778** has successful Linux job
**142962696533** and Windows job **142962696959**. Foundation run **46736783761**
has five successful evaluated Linux/Windows jobs. Intel run **46736783856**, job
**142962695108**, failed before tests. No reason is inferred for unexecuted ARM
jobs. The accepted artifact metadata gives **1 March 2027** expiry after 90-day
retention. Preserve each archive, sidecars and revision; the recipe and retained
diagnostics remain available after artifact expiration.

Linux's Python suite reports **1,065 cases: 1,014 successful and 51 skipped**;
Windows reports **1,065: 993 successful and 72 skipped**. Optional NumPy/SciPy,
Pillow and platform/filesystem capabilities account for the recorded skips.
There are zero CTest-level skips in accepted native suites, but internal
comma-locale/read-only subchecks and Windows host-arithmetic-injection coverage
are explicitly limited. These distinctions are retained in the raw logs.

Windows JUnit truncates native-window output at 1,024 bytes. The full smoke counts
come from `LastTest.log`, with matching JUnit prefix. Eleven ordinary 20 ms
observation deadlines occurred with queued messages; assertions continued and
all strict teardown barriers passed. No `WM_QUIT` or wait-error failure appears.
The observed default display context is 96 DPI. Linux and Windows baseline replay
each preserve 72 fixtures, 216 captures, 144 exact pairs and 36 dense partition
groups; every one of the 649 raw-manifest files and all paired trace bytes was
independently checked.

## Source, inputs and raw retention

The clean candidate has **1,940 inventoried source files** and common inventory
SHA-256 `34b338b5fc899ddbab6855dae7dde83aa5d083096d6e720625750e5607025da8`.
Every file matches its Git object, mode, size and SHA-256; before/after source,
legacy and six pinned SDK inventories are unchanged. Native build/test command
records bind these observations to actual compilers and modules. Legacy source
`6c91dab00855b67a559e92edb79ae49e567be469` uses the same native compiler/generator
as its current comparison. The source snapshot also retains hashes for model,
photo, preset, demo, generator and checker inputs. The 812-byte original MIDI
demo has SHA-256 `bbd42b227c4ab0267b8e762a491bd6a2b3c45c9d8795bdf014781581b9db0199`.

| Retained raw archive | Payloads / decoded bytes | Archive SHA-256 |
| --- | ---: | --- |
| [Linux native](prealpha-20261201/ci-25f0f8a/linux-native/linux-diagnostics-full.tar.xz) | 1,053 / 22,075,565 | `c802f390f6fd4d398d4b0b6113250de78f376adc0be162085c2addf6b069d5e5` |
| [Windows native](prealpha-20261201/ci-25f0f8a/windows-native/windows-diagnostics-full-25f0f8a.tar.xz) | 996 / 21,289,393 | `61e9927d1810ee7c88cb219e8064e586c59dcef238490d07061d26f112abc892` |
| [Foundation](prealpha-20261201/ci-25f0f8a/foundation/foundation-diagnostics-full.tar.xz) | 765 / 8,990,449 | `673da5bb75f79ef00b9ef0951743dd4d32053dd37816a77e0b5311bfcc96e7f8` |
| [Intel macOS failure](prealpha-20261201/ci-25f0f8a/macos-native/macos-diagnostics-full-25f0f8a.tar.xz) | 29 / 5,322,199 | `d759aab97c8359c2c6e2a58c46d5f43c3250344cadcc26782917123cc4a90653` |

Each archive additionally contains a retention manifest. Each decoded payload was
reread and compared with original downloaded bytes; ZIP container metadata is
described without pretending it was reconstructed. Public artifact API hashes
are retained; signed download URLs are not. Independent agent 100 rechecked the
final source/applicability and retained native evidence.

## Retained failures and observation limits

The historical successful local **577/577** helper run used a modified
`36512d6` working tree with 283 exact file hashes. It remains labeled that way.
Its original **576/577** Linux paint-observation failure is retained. The
subsequent synchronization repair preserves image thresholds and assertions.

The Windows core C1001 failure and one unchanged successful retry remain retained;
the cause is undiagnosed. The native smoke's earlier compiler warning and
**312/313** resize-pump failure remain retained. The reviewed repair distinguishes
ordinary observation deadlines from all five strict 50 ms teardown drains; it
preserves all assertions. The old Boolean failure cannot establish a more precise
cause. Earlier Mac configuration and overloaded-virtual failures remain alongside
later successful module compilation; the separate CLI availability failure is
still blocking. Agent 099 identifies all six parser sites and the required strict
grammar, range and finite-value follow-up. No deployment target was raised and no
test gate removed to manufacture a pass.

The earlier 077 demo probe records 9,000 actual Linux callbacks. Following an
executor loss, its report and harness were recovered with original hashes. Other
fully captured text was restored, but two compiler start timestamps were lost
and are explicitly null. The [recovery note](prealpha-20261201/077-recovery-note.md)
and [087 independent review](../agents/prealpha-20261201/087-recovered-probe-integrity.md)
qualify it. It is supplementary evidence; the current intact native archives
provide the primary candidate qualification.

The Foundation inspector initially mishandled an intentionally interleaved
Windows worker traceback and compared absolute Linux/Windows checkout roots.
Its corrected read-only accounting preserves original test outputs and compares
all source fields other than those recorded platform roots. Neither correction
reran tests or changed artifacts.

## Completion boundary

All five frozen HOST-005 clauses pass within the scope stated above. The
coordinator's final campaign gate runs after report 100 exists, freezes all report
hashes and registers the numerical/native records plus this documentary review.
The failed Mac record is separately registered and referenced by the review; it
is not passed off as passing completion evidence. The canonical CLI completes
**HOST-005 only**, and the final state/document checks verify that transition.

Fidelity remains **unvalidated**. HOST-003, PHY-002, RT-001, specimen/data work and
all other pre-existing task records retain their prior status and acceptance.
Named DAWs, real-device timing, listening, non-unit DPI, Mac runtime/window
operation, fresh-machine installation, signing/notarization and public-release
prerequisites remain unqualified. The delivered result is a usable synthetic
development pre-alpha for the two accepted platforms.
