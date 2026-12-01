# Agent 054 — macOS bundle metadata review

Date: 2026-12-01. Independent bounded source review for HOST-005. Read the
repository operating contract, project context and current HOST-005 record,
agent 015's report, the four assigned implementation/test files, plug-in
identities, workflow generator selection and the local SDK bundle helpers.

## Outcome

**Source-level acceptance: no inconsistent executable, identifier, required
version or package-type assignment found. Native correctness remains open.**

The shared `rhodes_add_plugin` function sets the project plist after
`smtg_target_set_bundle`, inside `SMTG_MAC` but outside any Xcode condition.
The SDK helper's identity/version-property population is Xcode-only; the
project's explicit assignments therefore address the non-Xcode gap used by
the workflow's Unix Makefiles generator. The SDK package helper sets
`OUTPUT_NAME` to the package argument and enables `BUNDLE` with the `vst3`
extension for non-Xcode builds. This agrees with the template's
`MACOSX_BUNDLE_EXECUTABLE_NAME` substitution and the packager's
`Contents/MacOS/<bundle stem>` lookup.

| Executable / bundle name | Identifier | Both required versions |
| --- | --- | --- |
| RhodesResearch | org.rhodesresearch.experimental | 0.1.0 |
| RhodesResearchFiltered | org.rhodesresearch.filtered | 0.2.0 |
| RhodesResearchQuadrature | org.rhodesresearch.quadrature | 0.3.0 |

These mappings agree with the template test; versions also agree with
`plugin_ids.hpp`. Function-local overrides preserve the original variant's
top-level `0.1.0`. The literal `BNDL` matches the pinned SDK's example plist and
the packaging requirement. Optional copyright, information and long-version
strings remain SDK-populated under Xcode and empty under non-Xcode; the
required short/bundle versions are explicitly supplied in both cases.

## Verification limits

The packager requires a regular, parseable dictionary plist, the exact
executable stem and `BNDL`, then checks the module header and executable bit.
It does **not** validate `CFBundleIdentifier`, `CFBundleName`, or either version
field. Likewise, `test_macos_bundle_metadata.py` supplies metadata directly to
`cmake -P`; it checks the actual template but cannot detect broken target-property
wiring. These are coverage limits, not an observed contradictory assignment.

Only source reads and SHA-256 calculation were performed; no passing suite was
repeated, and no configure/build, Git/state write or nested worker was used.
The integrator reports initial macOS jobs cancelled before execution and retries
requested; those cancellations provide no native result. Next, retain generated
and archived plists for all three variants from the actual macOS retry, verify
every table field and `BNDL`, and retain native module/package results separately.

Reviewed SHA-256: `Vst3.cmake`
`92d58f4c4568305506f97d08b4db74625a57ae855e5dfbc19282ae51bd2c486d`;
template `49de2bac0025faf0f2d133e700920a7aa7719c698cc2f8fc15d3f1a353a4d375`;
packager `78bf4a210fa69997fad93251bff747476cf53220ff2ce91ebf0313aa1bd1ac05`;
template test `2f783a8b1c89c3d8086272603d021289850daa9c69a517eba3a4b66ac9b95732`.
