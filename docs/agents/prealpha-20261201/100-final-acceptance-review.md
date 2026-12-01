# Agent 100 — independent final pre-alpha acceptance review

Date: 2026-12-01. Scope: HOST-005, documentary review of source, retained
execution evidence, packages, documentation and campaign metadata. This worker
writes only this report. It does not run product tests, edit product/state/Git,
register evidence or make the integrator's completion decision.

**Disposition:** C01–C04 are supported within the frozen synthetic development
scope. The accepted deliverables are the recorded Windows x64 and Linux x86_64
packages. Intel macOS remains blocked, and ARM remains unqualified. C05 requires
the integrator's post-report recording and actual-invocation attestation below;
this report does not prematurely declare 100 completed reports or HOST-005 done.

## Frozen definition and source

The task's dependencies are `HOST-001` and `HOST-004`, both observed done. Required
evidence kinds are `documentary` and `numerical`. The target is exactly:

> One documented 73-key Mark I Stage specimen at its specified loaded electrical output; identity and measurements pending.

The complete definition projection specified by
[the acceptance contract](../ACCEPTANCE_REVIEW.md), independently recomputed from
`project/state.json`, has SHA-256
`a46125f37600ff56ec023905a4291c60cff161ac86b50525476ae40df12d2841`.
The following table preserves all five criteria without narrowing their text.

Current native evidence is bound to commit
`25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`, tree
`79f31030bd50cec98dc53d7b3ba9d5b2e15b5b3f`, and the 1,940-file inventory
`34b338b5fc899ddbab6855dae7dde83aa5d083096d6e720625750e5607025da8`.
I inspected retained source snapshots and current Git differences: product,
build, test, preset and demo paths still match that candidate. Later status and
acceptance documentation are separate from the compiled inputs.

## Criterion review

| Criterion and exact text | Supporting evidence/report | Observed coverage and source | Remaining limitation | Decision |
| --- | --- | --- | --- | --- |
| `HOST-005/C01`: Provide current first-play, installation, starter-preset and troubleshooting instructions describing the actual 24-parameter synthetic instrument and tested platform scope. | [083](083-firstplay-acceptance-review.md), [quickstart](../../PREALPHA.md), [final status](../../PREALPHA_STATUS.md), [preset guide](../../../presets/README.md), [demo guide](../../../demos/README.md). | Current instructions describe eight persistent controls and sixteen channel commands, whole-bundle installation, runtime prerequisites, first-note routing, matched preset import/manual fallback, MIDI audition and troubleshooting. Final downloads and platform rows agree with 096/098/099 and retained artifact metadata. | Instructions and harness results do not establish actual named-DAW use, device playback or listening approval. | Pass. |
| `HOST-005/C02`: Generate model-specific standard VST3 starter presets without changing existing plug-in identities, parameter positions, default audio or RHST state compatibility; verify preset loading through the actual modules. | [079](079-preset-acceptance-review.md), [095 source review](095-macos-overload-review.md), [096 Linux](096-final-linux-delivery.md), [098 Windows](098-final-windows-delivery.md), current preset manifest and loaded-module tests. | Eighteen standard, model-specific presets; both current native runs record 36 preset cases and 324 rejection cases. Processor/controller identities, parameter positions/defaults, DSP and RHST codecs are preserved. Current legacy checks record 144 exact sample pairs per platform over 608,256 paired stereo frames. Later editor name-lookup repair preserves method bodies and interface layout. | These are synthetic correctness and compatibility checks; named-DAW preset import and physical fidelity remain untested. Historical 077 is supplemental only, with the recovery limits below. | Pass. |
| `HOST-005/C03`: Provide reproducible complete-bundle packaging with source provenance, per-file integrity, dependency notices, installation guide and starter presets; verify produced archives against their built inputs. | [080](080-package-acceptance-review.md), [096](096-final-linux-delivery.md), [098](098-final-windows-delivery.md), their retained inspectors/manifests, `tools/package_prealpha.py` and `tools/build_prealpha.py`. | Current Linux and Windows audits verify complete three-variant archives, every payload's type/mode/size/hash, module correspondence to built inputs, source provenance, notices, 18 presets, guides and the original MIDI clip. Archive identifiers, sizes and inner hashes match the final download page. | Reproducibility means the executable recipe and verified input/output correspondence, not byte-identical rebuilds. No accepted macOS package exists. GitHub artifact expiry and two extraction layers are stated. | Pass for the accepted Linux/Windows packages. |
| `HOST-005/C04`: Build and execute current core and loaded VST3/editor verification on Linux; retain exact source-bound results, evaluate available native CI results separately, and state unexecuted platform/DAW/listening checks. | [096](096-final-linux-delivery.md), [098](098-final-windows-delivery.md), [099](099-final-macos-delivery.md), [same-commit Foundation record](../../validation/prealpha-20261201/ci-25f0f8a/foundation/README.md), [final platform observation](../../validation/prealpha-20261201/ci-25f0f8a/platform-status-final.json). | Linux: 371 native CTests, 207 core and 207 ASan/UBSan CTests passed. Windows: 313 native and 204 core CTests passed, with 873 native-window checks and twelve attachment/removal cycles. Each accepted platform ran all three SDK validators and module-info checks. Intel failure and cancelled ARM jobs are evaluated separately below. | Internal/optional subcheck skips remain explicit. macOS has no current CTest/package qualification. Named DAWs, non-unit scaling, device deadlines and listening remain unexecuted. The criterion requires current Linux plus evaluation of available native results, not an all-platform-green claim. | Pass within that exact scope. |
| `HOST-005/C05`: Run the requested 100 actual scoped agents with immutable reports and integrate reviewed fixes; preserve all physical-measurement, fidelity and public-release prerequisites. | [campaign ledger](../../../project/prealpha-campaign-20261201.json), [071 finding closure](071-finding-closure-review.md), late repair/review pairs 081/084, 092/093 and 094/095, this report, and root's actual collaboration-tool record. | At this review, 100 distinct ledger rows exist; 99 completed reports have matching hashes, and this worker is the sole running row. Reviewed late repairs match their recorded source hashes and were evaluated by current native jobs. All 17 pre-existing task records, target, fidelity status and RIGHTS.md remain identical to the starting commit. | Metadata cannot establish actual spawning/execution. Root must attest its invocation record, record this delivered report and hash, validate 100 completed immutable reports, and register final criterion/evidence records before completion. | Incomplete at this report's freeze solely for those root postconditions; no further product change requested by this review. |

## Independent checks and accepted package identities

I ran the read-only project validation, generated-state check, next-task query and
campaign validator; they passed for the observed in-progress state. A separate
Python 3.12.16 inspection recomputed the definition digest and all 99 completed
report hashes, checked unique agent names, compared the 17 older task records and
rights/target/fidelity fields against starting commit
`fe5d935521368567e3bb26ca786da43c9da12245`, checked final status/report relative
links, and compared current source with the tested candidate. These are metadata
and source reviews, not reenactments of the recorded experiments.

I independently rehashed the four retained raw archives and read their source
snapshots. I also parsed the retained Linux/Windows/Foundation JUnit results.
Exhaustive original ZIP/payload and legacy-trace comparisons are the actual
procedures recorded by 096, 098, 099 and the Foundation inspector; I did not
claim to repeat those full audits.

| Retained raw archive under `docs/validation/prealpha-20261201/ci-25f0f8a/` | SHA-256 |
| --- | --- |
| `linux-native/linux-diagnostics-full.tar.xz` | `c802f390f6fd4d398d4b0b6113250de78f376adc0be162085c2addf6b069d5e5` |
| `windows-native/windows-diagnostics-full-25f0f8a.tar.xz` | `61e9927d1810ee7c88cb219e8064e586c59dcef238490d07061d26f112abc892` |
| `foundation/foundation-diagnostics-full.tar.xz` | `673da5bb75f79ef00b9ef0951743dd4d32053dd37816a77e0b5311bfcc96e7f8` |
| `macos-native/macos-diagnostics-full-25f0f8a.tar.xz` | `d759aab97c8359c2c6e2a58c46d5f43c3250344cadcc26782917123cc4a90653` |

The final status page reviewed here hashes to
`66077bc3d0154861f1b9d2796570bc903db8cace612ceb43d8332df5927e960f`.
Its links identify run `46736783778`, Linux install artifact `15536204107` and
Windows install artifact `15537026353`; their metadata records expiry on
2027-03-01. Their **inner** installation archives are respectively 7,982,134 bytes,
SHA-256 `f2553b52994182d47cf077bd4bb370ffd010953805a0fa00193f9574f585f2f8`,
and 9,857,673 bytes, SHA-256
`313bfbe32ab7c7f2c50b74e7bcc21f16a9436c76e99ede6fe8f51b8c9e3945e7`.
Outer ZIP identities are distinct and retained in the artifact mappings.

The preset manifest still hashes to
`fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd`.
The repaired Windows smoke host and photo-editor source respectively match
093/095's reviewed hashes
`8208c1ae95314a5c24e46cea7611c4e5b0a64ae6d6246be3f91291a23ef9da9d` and
`c539e5cea64ef6620f1b1e6a3931221bae5cead61d4e03051f93e2ea109483a8`.

## Preserved failures and qualification limits

The final platform observation at 20:48:23 UTC records successful current Linux
and Windows native jobs, successful Linux/Windows Foundation jobs, failed Intel
macOS job `142962695108`, and cancelled macos-latest jobs. It does not declare a
whole cross-platform workflow successful. I read the Intel job log: the actual
errors are floating `std::from_chars` availability in `contact_reference.cpp`
and `render.cpp`. The three plug-ins and host-check target compiled, but the
all-target build failed; CTest, SDK execution and packaging did not run. Review
099 retains the exact macOS 15.7.9/Xcode 26.3 environment, deployment target 11.0,
diagnostics and six-site portable-parser follow-up. No compiled target is counted
as an executed test or accepted Mac package.

Foundation Python results are 1,065 total per platform: Linux has 1,014 successful
tests and 51 skips; Windows has 993 successful tests and 72 skips. Optional
dependencies and platform/filesystem capabilities remain excluded. The deliberate
undecodable-worker traceback precedes that case's `ok`; the root inspector's
initial parsing and cross-platform absolute-root comparison corrections are
preserved. Locale, read-only-directory and host-arithmetic-injection subcheck
limits are distinct from zero CTest-level skips. Windows native-window totals
come from the full LastTest log because JUnit truncates that case's output.

Earlier Linux reopening/paint, Windows compile and resize-pump, and Intel
configuration/overload failures remain failures of their recorded revisions.
The Windows pump review preserves all 58 `require(` occurrences (including the
helper definition) and all five strict
50 ms teardown/quiescence barriers; the new run's success does not retroactively
prove the original generic resize failure's cause. The earlier Windows C1001
compiler failure passed one unchanged retry, with its cause still undiagnosed.

The local 577-test seven-stage helper run was a hashed dirty working tree, not a
clean-commit build. Its retained raw record and 073's original package comparison
remain historical evidence; the current clean-source CI packages are the primary
deliverables. The [077 recovery note](../../validation/prealpha-20261201/077-recovery-note.md)
explicitly limits that supplementary demo probe: the report/harness hashes were
recovered, several text artifacts have no independent pre-loss hash, two command
start timestamps are unavailable, and the original executable/SDK archive/module
binaries were lost. Its recorded finite sample counts do not prove silent tails,
all-preset headroom, fidelity or a newly repeated experiment.

Physical calibration and specimen measurements remain pending. Neither the
accepted packages nor these checks establish a named-DAW matrix, listening
approval, fresh-machine/minimum-OS compatibility, non-unit display scaling,
audio-device deadlines, ARM/universal execution, signing/notarization or public
distribution rights. The existing physical, fidelity and release prerequisites
are preserved rather than completed by HOST-005.

## Required integrator handoff

Root should now retain this report unchanged, bind its actual agent invocation
and report digest to ledger row 100, freeze the final campaign/tool-attestation
records, and require the complete-ledger validator to pass with 100 completed
reports. Root must save its own complete five-criterion acceptance review and
register the documentary/numerical evidence before completing only HOST-005.
This worker does not attest unseen tool invocations or pre-approve those future
state transitions. No additional implementation blocker was found for the
frozen Linux/Windows pre-alpha scope; the Intel parser repair remains an explicit
subsequent task.
