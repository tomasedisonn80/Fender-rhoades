# 100-agent pre-alpha campaign — 1 December 2026

**100 actual scoped workers completed this campaign.** They were invoked in
batches of at most three workers alongside the coordinator, within the session's
four concurrent-agent slots. Reviews, implementation, failures and follow-up
observations remain in the immutable reports below. Follow-up turns and failed
spawn attempts are not counted as new workers.

The result is a **Windows x64 and Linux x86_64 synthetic VST3 development
pre-alpha**, with three variants, a native photo editor, 18 presets, an original
eight-bar MIDI demo and complete verified installation archives. Use the
[downloads and platform guide](../../PREALPHA_STATUS.md) and
[first-play instructions](../../PREALPHA.md).

## Acceptance and retained limits

The [criterion review](../../validation/prealpha-acceptance-20261201.md) accepts
the frozen HOST-005 scope at runtime/build source
`25f0f8a025f1d2e132f3d0d1688381b4f4e3271c`. The final integration adds documentation,
evidence, canonical completion and a complete-campaign CI check; its production,
test, preset, demo and packaging inputs match that tested source.

The [machine-readable ledger](../../../project/prealpha-campaign-20261201.json)
contains every report's SHA-256. The [coordinator attestation](../../validation/prealpha-20261201/final-invocation-attestation.json)
binds the actual invocation record. The
[complete-campaign validation](../../validation/prealpha-20261201/final-campaign-validation.json)
checks all 100 reports; hash validation alone does not prove that workers or
experiments executed.

Intel macOS compiled the three plug-ins but failed the subsequent all-target
build in floating-point CLI parsing; its tests and packaging did not run.
Current ARM execution, named DAWs, listening, audio-device deadlines, non-unit
DPI, signing and physical fidelity remain unqualified. Earlier failures and
the qualified recovery of the historical demo probe remain preserved. All
17 pre-existing task definitions/statuses and public-release prerequisites are
unchanged. Completion of this usability task does not promote those other gates.

## Worker reports

| Worker | Assignment | Immutable report |
| ---: | --- | --- |
| 001 | product audit | [001-product-audit.md](001-product-audit.md) |
| 002 | audio audit | [002-audio-audit.md](002-audio-audit.md) |
| 003 | delivery audit | [003-delivery-audit.md](003-delivery-audit.md) |
| 004 | preset implementation | [004-preset-implementation.md](004-preset-implementation.md) |
| 005 | packaging implementation | [005-packaging-implementation.md](005-packaging-implementation.md) |
| 006 | first play docs | [006-first-play-docs.md](006-first-play-docs.md) |
| 007 | loaded presets | [007-loaded-presets.md](007-loaded-presets.md) |
| 008 | build helper | [008-build-helper.md](008-build-helper.md) |
| 009 | package review | [009-package-review.md](009-package-review.md) |
| 010 | package fixes | [010-package-fixes.md](010-package-fixes.md) |
| 011 | preset levels | [011-preset-levels.md](011-preset-levels.md) |
| 012 | preset headroom fix | [012-preset-headroom-fix.md](012-preset-headroom-fix.md) |
| 013 | delivery pipeline review | [013-delivery-pipeline-review.md](013-delivery-pipeline-review.md) |
| 014 | playback issue template | [014-playback-issue-template.md](014-playback-issue-template.md) |
| 015 | macos bundle fix | [015-macos-bundle-fix.md](015-macos-bundle-fix.md) |
| 016 | build helper fix | [016-build-helper-fix.md](016-build-helper-fix.md) |
| 017 | loaded preset review | [017-loaded-preset-review.md](017-loaded-preset-review.md) |
| 018 | linux runtime audit | [018-linux-runtime-audit.md](018-linux-runtime-audit.md) |
| 019 | preset generator review | [019-preset-generator-review.md](019-preset-generator-review.md) |
| 020 | midi boundary review | [020-midi-boundary-review.md](020-midi-boundary-review.md) |
| 021 | preset safety metadata | [021-preset-safety-metadata.md](021-preset-safety-metadata.md) |
| 022 | sdk metadata parser | [022-sdk-metadata-parser.md](022-sdk-metadata-parser.md) |
| 023 | ci review | [023-ci-review.md](023-ci-review.md) |
| 024 | metadata parser review | [024-metadata-parser-review.md](024-metadata-parser-review.md) |
| 025 | windows fixture portability | [025-windows-fixture-portability.md](025-windows-fixture-portability.md) |
| 026 | extracted package review | [026-extracted-package-review.md](026-extracted-package-review.md) |
| 027 | packaged docs fix | [027-packaged-docs-fix.md](027-packaged-docs-fix.md) |
| 028 | windows runtime review | [028-windows-runtime-review.md](028-windows-runtime-review.md) |
| 029 | windows quickstart fix | [029-windows-quickstart-fix.md](029-windows-quickstart-fix.md) |
| 030 | windows generator guard | [030-windows-generator-guard.md](030-windows-generator-guard.md) |
| 031 | state recall audit | [031-state-recall-audit.md](031-state-recall-audit.md) |
| 032 | parameter contract audit | [032-parameter-contract-audit.md](032-parameter-contract-audit.md) |
| 033 | editor firstplay audit | [033-editor-firstplay-audit.md](033-editor-firstplay-audit.md) |
| 034 | output bus audit | [034-output-bus-audit.md](034-output-bus-audit.md) |
| 035 | firstplay precision fix | [035-firstplay-precision-fix.md](035-firstplay-precision-fix.md) |
| 036 | campaign integrity tool | [036-campaign-integrity-tool.md](036-campaign-integrity-tool.md) |
| 037 | windows core evidence | [037-windows-core-evidence.md](037-windows-core-evidence.md) |
| 038 | linux sanitizer evidence | [038-linux-sanitizer-evidence.md](038-linux-sanitizer-evidence.md) |
| 039 | windows python evidence | [039-windows-python-evidence.md](039-windows-python-evidence.md) |
| 040 | campaign validator review | [040-campaign-validator-review.md](040-campaign-validator-review.md) |
| 041 | sustain ownership review | [041-sustain-ownership-review.md](041-sustain-ownership-review.md) |
| 042 | gain headroom review | [042-gain-headroom-review.md](042-gain-headroom-review.md) |
| 043 | event capacity review | [043-event-capacity-review.md](043-event-capacity-review.md) |
| 044 | ci linux host evidence | [044-ci-linux-host-evidence.md](044-ci-linux-host-evidence.md) |
| 045 | windows host evidence | [045-windows-host-evidence.md](045-windows-host-evidence.md) |
| 046 | linux ci package review | [046-linux-ci-package-review.md](046-linux-ci-package-review.md) |
| 047 | windows ci package review | [047-windows-ci-package-review.md](047-windows-ci-package-review.md) |
| 048 | windows window test design | [048-windows-window-test-design.md](048-windows-window-test-design.md) |
| 049 | native evidence retention | [049-native-evidence-retention.md](049-native-evidence-retention.md) |
| 050 | windows window smoke | [050-windows-window-smoke.md](050-windows-window-smoke.md) |
| 051 | linux ci abi review | [051-linux-ci-abi-review.md](051-linux-ci-abi-review.md) |
| 052 | windows runtime imports | [052-windows-runtime-imports.md](052-windows-runtime-imports.md) |
| 053 | dense input docs fix | [053-dense-input-docs-fix.md](053-dense-input-docs-fix.md) |
| 054 | macos metadata review | [054-macos-metadata-review.md](054-macos-metadata-review.md) |
| 055 | midi demo asset | [055-midi-demo-asset.md](055-midi-demo-asset.md) |
| 056 | demo packaging | [056-demo-packaging.md](056-demo-packaging.md) |
| 057 | demo build integration | [057-demo-build-integration.md](057-demo-build-integration.md) |
| 058 | windows window review | [058-windows-window-review.md](058-windows-window-review.md) |
| 059 | midi demo review | [059-midi-demo-review.md](059-midi-demo-review.md) |
| 060 | demo delivery review | [060-demo-delivery-review.md](060-demo-delivery-review.md) |
| 061 | host install guide review | [061-host-install-guide-review.md](061-host-install-guide-review.md) |
| 062 | build failure review | [062-build-failure-review.md](062-build-failure-review.md) |
| 063 | playback feedback review | [063-playback-feedback-review.md](063-playback-feedback-review.md) |
| 064 | linux reopen failure | [064-linux-reopen-failure.md](064-linux-reopen-failure.md) |
| 065 | build summary interrupt fix | [065-build-summary-interrupt-fix.md](065-build-summary-interrupt-fix.md) |
| 066 | linux paint sync fix | [066-linux-paint-sync-fix.md](066-linux-paint-sync-fix.md) |
| 067 | build verdict docs | [067-build-verdict-docs.md](067-build-verdict-docs.md) |
| 068 | paint sync independent review | [068-paint-sync-independent-review.md](068-paint-sync-independent-review.md) |
| 069 | macos ci availability | [069-macos-ci-availability.md](069-macos-ci-availability.md) |
| 070 | compatibility diff review | [070-compatibility-diff-review.md](070-compatibility-diff-review.md) |
| 071 | finding closure review | [071-finding-closure-review.md](071-finding-closure-review.md) |
| 072 | macos intel probe workflow | [072-macos-intel-probe-workflow.md](072-macos-intel-probe-workflow.md) |
| 073 | fresh package acceptance | [073-fresh-package-acceptance.md](073-fresh-package-acceptance.md) |
| 074 | final helper review | [074-final-helper-review.md](074-final-helper-review.md) |
| 075 | intel workflow review | [075-intel-workflow-review.md](075-intel-workflow-review.md) |
| 076 | scope rights review | [076-scope-rights-review.md](076-scope-rights-review.md) |
| 077 | loaded demo probe | [077-loaded-demo-probe.md](077-loaded-demo-probe.md) |
| 078 | windows compiler failure | [078-windows-compiler-failure.md](078-windows-compiler-failure.md) |
| 079 | preset acceptance review | [079-preset-acceptance-review.md](079-preset-acceptance-review.md) |
| 080 | package acceptance review | [080-package-acceptance-review.md](080-package-acceptance-review.md) |
| 081 | windows shadow fix | [081-windows-shadow-fix.md](081-windows-shadow-fix.md) |
| 082 | macos language fix | [082-macos-language-fix.md](082-macos-language-fix.md) |
| 083 | firstplay acceptance review | [083-firstplay-acceptance-review.md](083-firstplay-acceptance-review.md) |
| 084 | native fixes review | [084-native-fixes-review.md](084-native-fixes-review.md) |
| 085 | current linux delivery review | [085-current-linux-delivery-review.md](085-current-linux-delivery-review.md) |
| 086 | windows core followthrough | [086-windows-core-followthrough.md](086-windows-core-followthrough.md) |
| 087 | recovered probe integrity | [087-recovered-probe-integrity.md](087-recovered-probe-integrity.md) |
| 088 | macos native followthrough | [088-macos-native-followthrough.md](088-macos-native-followthrough.md) |
| 089 | linux foundation evidence | [089-linux-foundation-evidence.md](089-linux-foundation-evidence.md) |
| 090 | current source bridge | [090-current-source-bridge.md](090-current-source-bridge.md) |
| 091 | windows native delivery | [091-windows-native-delivery.md](091-windows-native-delivery.md) |
| 092 | windows pump repair | [092-windows-pump-repair.md](092-windows-pump-repair.md) |
| 093 | windows pump review | [093-windows-pump-review.md](093-windows-pump-review.md) |
| 094 | macos overload repair | [094-macos-overload-repair.md](094-macos-overload-repair.md) |
| 095 | macos overload review | [095-macos-overload-review.md](095-macos-overload-review.md) |
| 096 | final linux delivery | [096-final-linux-delivery.md](096-final-linux-delivery.md) |
| 097 | delivery documentation | [097-delivery-documentation.md](097-delivery-documentation.md) |
| 098 | final windows delivery | [098-final-windows-delivery.md](098-final-windows-delivery.md) |
| 099 | final macos delivery | [099-final-macos-delivery.md](099-final-macos-delivery.md) |
| 100 | final acceptance review | [100-final-acceptance-review.md](100-final-acceptance-review.md) |
