# Agent 061 — First-play installation guide review

## Scope and decision

Actual worker 061 reviewed the current `docs/PREALPHA.md`, `demos/README.md`
and `presets/README.md` on 2026-12-01, after reading repository operating
instructions and canonical task context. **Scoped acceptance of the source
documentation:** no contradictory first-play instruction was found. Acceptance
does not extend to a newly produced package or actual host operation.

## Walkthrough

The quickstart directs a new user to a successful platform package, explicitly
distinguishes diagnostics from installable bundles, and requires matching OS/CPU.
The workflow's artifact name includes operating system, runner architecture,
source SHA, run and attempt. Its uploaded directory contains the inner
`.tar.gz`, sidecar manifest and checksum, consistent with the documented outer
GitHub ZIP and two extraction steps. Complete bundles have the exact documented
names; installation keeps their `Contents/Resources` trees together and avoids
duplicate revisions in scanned locations.

The first inserted instrument is unambiguously **Rhodes Research Prototype**
from `RhodesResearch.vst3`. Routing, monitoring, MIDI pitch 64, nonzero gain and
Expression provide a coherent first-note path. The quieter manual starting
gain of 8x and Warm Comp's subsequent 10x are explicit choices, not conflicting
defaults; Init's 16x behavior is separately disclosed.

All three `presets/starter/*/02-Warm-Comp.vstpreset` files and
`demos/prealpha-demo.mid` exist. The demo README uses the correct model-specific
paths, addresses hosts that import a separate MIDI track, specifies channel 1,
120 BPM and CC64 preservation, and distinguishes file verification from untested
DAW playback. The manual preset fallback supplies all settings, including
otherwise inactive modulation values. Packaged relative links resolve within
the documented tree; repository-only references use absolute URLs.

Saved-project guidance preserves the previous build/project and links to the
actual rollback section. That section explains v1/v2/v3 limits, separate exports
and host-owned automation/routing; neither guide promises resumed ringing
state. Troubleshooting leads to a useful package/source, host, device and input
record for issue reporting.

## Concrete delivery caveat and handoff

Read-only archive inspection found that the existing
`build/prealpha-packages/rhodes-prealpha-linux-x86_64-20261201T181941693945Z-9ff8a852.tar.gz`
contains the three bundles and Warm Comp files but **no `demos/`**. Its
`QUICKSTART.md` and preset README also differ from current source. This older
snapshot cannot deliver the finished documented audition path. The current
packer explicitly includes `demo_payloads`; the integrator's fresh package gate
must supply the updated archive before treating that path as delivered.

Only this report was written. Inspection used file reads, searches, source
comparison and tar inventory; no tests, builds, extraction, DAW/browser/install
actions, Git operations or canonical state writes were performed. Native scan,
listening, download availability and named-host playback remain unobserved.
