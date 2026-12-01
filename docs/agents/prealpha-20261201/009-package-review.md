# Agent 009 — Independent pre-alpha packaging review

Date: 2026-12-01. Assignment: bounded read-only review within HOST-005; no task
claim, Git operation, state change, implementation edit, or nested agent.

## Reviewed source and contract

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, the
current HOST-005 definition in `project/state.json` (revision 53), packaging
implementation/tests, preset identity definitions, quickstart, workflow package
step, and relevant native bundle configuration. HOST-005 requires complete
packages containing starter presets while preserving the existing identities.

Reviewed SHA-256 values:

| File | SHA-256 |
| --- | --- |
| `tools/package_prealpha.py` | `cfc18800d27a317c0c60092fcd30cb1b9e417aa34a152c4148092346424ef650` |
| `tests/python/test_package_prealpha.py` | `a114c106081bce663955a61815aa0c54655b57878c2b4a9390724e230eaabcf5` |

## Findings

### P2 — Missing or incomplete starter payload still publishes successfully

`tools/package_prealpha.py:355–358` makes the entire `presets/` tree optional.
Line 372 reports only whether that directory exists. A missing tree therefore
publishes a normal `experimental-vst3-prealpha` package without any starter
presets; an empty or partially populated tree can likewise report
`presets_included: true`. This contradicts HOST-005's packaging criterion and
the promised contents and first-preset instructions in `docs/PREALPHA.md`.

**One targeted reproduction was executed:** a Python heredoc constructed three
synthetic Linux header-only bundles with the correct frozen class identity
pairs, required resource files, and a source tree with no `presets/`. It invoked
`package(..., "Linux", "x86_64", "synthetic-missing-presets")` once, then inspected
the published archive and manifest. Pinned notice hashes and `source_metadata`
were explicitly mocked for this synthetic fixture; no Git command ran. The
normal package publication code produced all three outputs, with
`presets_included: false` and zero archive preset entries. The command exited 0.

Retained scratch observation:
`build/prealpha-review009/observation.json`, SHA-256
`345157e69436c51ffd46c69790780fbdaa5fae56fa8453534db015df532d7dd7`.
The synthetic archive SHA-256 is
`69b61dfdc9122bd84fac2bc2c10ab390681ed193529f207f81034059b60e64c4`.
These are deliberately non-loadable fixtures, not distributable instruments or
source/build provenance evidence.

**Requested correction:** require the complete expected generated starter bank
and its accompanying documentation/manifest before publication; reject missing,
empty, incomplete, or changed generated preset payloads. Add focused negative
coverage for the missing-tree and incomplete-bank cases.

### P2 — Module metadata identity validation checks syntax but not identity

`tools/package_prealpha.py:194–199` checks two class names and that each CID is
32 hexadecimal characters. It never associates each name with its frozen CID,
nor requires different processor/controller identifiers. Correct names with
swapped, duplicated, or unrelated CIDs therefore pass this gate. The current
test fixture at `tests/python/test_package_prealpha.py:93–95` uses only zero and
one digits as CIDs for every variant, so its successful-package cases do not
exercise the actual identity contract. The metadata rejection test at lines
209–219 changes names instead of testing wrong identifiers under valid names.

The expected processor/controller identities already exist in
`plugins/vst3/plugin_ids.hpp`; generated presets bind to those processor CIDs
in `tools/generate_starter_presets.py`. Incorrect packaged metadata can make
class discovery disagree with the intended module and preset identity even
when the native header and archive hashes are valid.

**Requested correction:** validate exact name/CID pairs for all three variants,
case-normalizing hexadecimal text as appropriate. Exercise wrong, swapped and
duplicate CIDs while retaining valid names. This is a static finding; no second
reproduction or loaded-module execution was performed.

### P2 — Darwin completeness check omits native bundle metadata

`tools/package_prealpha.py:211–217` checks only the presumed
`Contents/MacOS/<bundle-stem>` executable and its header/mode. Nothing requires
or parses `Contents/Info.plist`, or checks that `CFBundleExecutable` names that
same file. Thus a missing/malformed plist or a plist directing the loader to a
different or nonexistent executable passes the claimed complete-bundle check.
The Darwin synthetic fixture in `tests/python/test_package_prealpha.py:84–106`
does not create a plist, and its successful-package test at lines 146–157
therefore does not cover native bundle metadata completeness.

The repository configures a macOS bundle identity through
`cmake/Vst3.cmake:129–131`. As a primary implementation cross-check, the local
pinned SDK's `public.sdk/source/vst/hosting/module_mac.mm:92–94` loads through
`CFBundleCreate` and `CFBundleLoadExecutableAndReturnError`; checking an inferred
filesystem path does not check the executable selected by that bundle metadata.

**Requested correction:** require a regular, parseable plist and a safe
`CFBundleExecutable` matching the validated native module; verify the intended
bundle identity where the packaging contract freezes it. Add focused missing,
malformed and wrong-executable cases. This finding is static; macOS loading was
not executed and no macOS runtime result is claimed.

## Acceptance scope and handoff

Static review found explicit boundaries around source provenance: the manifest
records the packaging checkout and selected source bytes and expressly does not
prove binary/build correspondence. Separate SDK, loaded-module, host and native
platform evidence remains necessary. Header checks alone do not claim runnable
modules. Those boundaries should remain intact when the above checks are added.

The reviewed path inventory, safe internal-link traversal, mode preservation,
archive re-hashing, and last-published archive/no-overwrite scheme have no
additional concrete defect identified in this bounded review. This is not a
claim of native Windows/macOS execution or concurrency verification. The
author's 17 tests were not rerun. Only the single missing-presets reproduction
above ran; source changes are limited to this immutable report, with its
synthetic reproduction artifacts confined to `build/prealpha-review009/`.

Next action: the integrator's assigned fix owner should close these three
acceptance gaps and retain targeted correction evidence before accepting
HOST-005 package completeness.
