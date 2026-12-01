# Agent 053 — dense-input recovery and Linux ABI citations

Actual scoped worker 053/100, 2026-12-01, under the integrator's HOST-005
assignment. Changed only [PREALPHA.md](../../PREALPHA.md) and this report.
Read AGENTS.md, README.md, PROJECT_STATE.md, ROADMAP.md, the relevant canonical
task entry, and the cited implementation and reviews. No Git operations,
canonical-state changes, nested workers, source edits or preset changes occurred.

## Documentation changes

Integrated [agent 043's recovery refinement](043-event-capacity-review.md) as one
troubleshooting row. It distinguishes fixed input-capacity rejection from CPU
dropouts and advises muting the track, stopping or thinning the offending input,
then retrying a supported note or matching-variant preset. It states that recall
requires an accepted audio callback and that larger buffers do not increase
input capacity; they may accumulate more events. The existing
[detailed input contract](../../VST3.md#automation-and-bounded-input) supplies the
numerical limits. The dropout row now confines larger-buffer advice to suspected
CPU/audio-device dropouts. Existing CC123 sustain/decay and lifecycle guidance
remains intact.

The Linux note separately cites [agent 018's local binaries](018-linux-runtime-audit.md)
and [agent 051's independently inspected CI package](051-linux-ci-abi-review.md),
identifying CI revision `36512d6`, run `46717637325`, attempt 1. Both reports
record the same maximum required versions: `GLIBC_2.38`, `GLIBCXX_3.4.32`, and
`CXXABI_1.3.15`. The note explicitly limits the findings to inspected bytes and
does not transfer local dependency-resolution evidence to the CI package or
claim distribution/DAW certification.

## Source rationale and verification

Inspected `RhodesProcessor::collect_parameters`, `collect_notes`, and `process`
in [processor.cpp](../../../plugins/vst3/processor.cpp). Raw input counts have
fixed bounds; syntax and ownership/dispatch checks precede `install_recall`.
Rejection preserves pending recall and live state. The fixed arrays in
[processor.hpp](../../../plugins/vst3/processor.hpp) and constants in
[plugin_ids.hpp](../../../plugins/vst3/plugin_ids.hpp) and
[event_processor.hpp](../../../include/rhodes/event_processor.hpp) support the
buffer-size distinction. No new runtime claim was inferred.

Targeted `python3 -B` checks use `tools.check_docs.check_document`: PREALPHA
returns zero issues. A local resolver also verified all six repository GitHub
file links and requested heading anchors, the three unchanged ABI values,
CI identity, and retained CC123 wording. The new report receives the same
Markdown/local-target check. External web availability was not tested. No build,
test suite, host, loader, or listening session ran. The integrator can include
these bounded documentation changes in HOST-005 without promoting platform gates.
