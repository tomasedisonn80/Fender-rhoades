# Agent 027 — Packaged documentation repair

## Scope and result

Actual worker 027 performed the integrator-assigned HOST-005 documentation
review on 2026-12-01. Required repository instructions, README, roadmap and
canonical/generated project state were read. Only `presets/README.md`,
`docs/PREALPHA.md` and this report were changed. No Git or task-state operations,
builds, test suites, native host sessions or nested agents were used.

The packager copies `docs/PREALPHA.md` to root-level `QUICKSTART.md` and includes
`RIGHTS.md`, `presets/`, `MANIFEST.json` and the three complete VST3 bundles.
It does not include `docs/DEPENDENCIES.md`. The preset README's former
`../docs/DEPENDENCIES.md` link therefore worked in the repository but failed in
the extracted package. It now points to the explicit current repository URL,
using the same convention as QUICKSTART's other repository-only references.

PREALPHA also now links to the
[recorded Linux runtime audit](018-linux-runtime-audit.md#dynamic-dependencies-and-abi-floor).
The added paragraph identifies the inspected x86-64 binaries' external system
and GUI dependencies and their `GLIBC_2.38`, `GLIBCXX_3.4.32` and `CXXABI_1.3.15`
requirements. It explicitly confines those observations to the inspected build
and makes no minimum-distribution, other-build or native-host compatibility
claim. The audit's historical metadata-parser observation is not presented as
a current packaging result.

## Review coverage

Both packaged documents' relative links, file mentions, preset settings, format
description and native-host caveats were reviewed against the current packager,
build helper, preset generator, manifest and agent 026's extracted package under
`build/prealpha-review026/extracted`. No further concrete defect was found.

The six README rows match the generator and all three model-specific banks:

| Preset | Gain | Bass / Treble | Modulation |
| --- | --- | --- | --- |
| Init | 16x | 0 / 0 dB | Off |
| Warm Comp | 10x | +2 / −3 dB | Off |
| Bright Bell | 7x | −2 / +3 dB | Off |
| Mellow | 10x | +1 / −6 dB | Off |
| Slow Pan | 10x | 0 / −2 dB | On; 0.25 intensity; 2.5 Hz |
| Gentle Pulse | 9x | −1 / +1 dB | On; 0.375 intensity; 5 Hz |

All settings recall Expression 1x and Sustain Off. Init's 16-byte version-1
state and the remaining presets' 40-byte version-3 state agree with the
manifest. The documented VST3 header, processor ID, Comp/Info chunks and List
table agree with the generator. Source-only `tools/` commands are explicitly
introduced as repository/source-checkout instructions; the package does not
claim to contain those scripts. Matching-variant loading, external-preset host
support, synthetic effects, mono behavior, headroom limits and the absence of
named-DAW/listening certification remain explicit.

## Verification and handoff

- A read-only Python walk used `tools.check_docs.destinations` and
  `target_error` with the updated source documents mapped to their packaged
  locations. Both remaining relative Markdown links resolve in agent 026's
  extraction: `starter/manifest.json` and `../RIGHTS.md`. The updated QUICKSTART
  has no relative Markdown destinations. External URL availability was not
  tested.
- `python3 tools/check_docs.py`: exited 0 with
  `Documentation integrity checks passed.`
- `sha256sum` recorded the updated PREALPHA as
  `efc6f3a4b26a50e5b6473629a73881495e1d4933c24c6175914226d50011931f`
  and the updated preset README as
  `79590e9d8ba7b4a034498687c406477d50f2cbd515ae8ab142f7bcbc9207e345`.

Existing archives and agent 026's extraction were left intact. The next action
is for the integrator to create a fresh package from the reviewed source so
its inventory and hashes include the corrected documents. This review changes
documentation only and does not add platform, DAW, listening or release evidence.
