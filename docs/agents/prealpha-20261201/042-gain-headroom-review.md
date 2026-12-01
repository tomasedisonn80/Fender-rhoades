# Agent 042 — monitoring gain and headroom guidance review

Date: 2026-12-01. Actual worker 042/100; bounded read-only review under the
integrator's HOST-005 claim. Only this report was written.

## Result

**No concrete unsupported monitoring/headroom claim was found in the reviewed
user-facing guidance.** The quickstart recommends an initial 8x setting while
explicitly preserving the original 16x default and warning that it has no
guaranteed headroom. This is operational advice, not a measured universal limit
(`docs/PREALPHA.md:99–105`).

The preset table agrees with the generator: Init 16x; Warm Comp, Mellow and Slow
Pan 10x; Bright Bell 7x; Gentle Pulse 9x (`presets/README.md:22–29`;
`tools/generate_starter_presets.py:40–58`). A read-only Python parser inspected
the actual 18 containers, located their `Comp` chunks, checked current manifest
hashes/state bytes, and decoded gain and Expression. All 18 matched; Expression
is 1 throughout. All three Init payloads remain 16 bytes and exactly match the
retained agent-011 payloads. This confirms state preservation; it does not claim
whole-container identity across subsequent metadata changes. Source defaults
remain gain 0.5 and Expression 1 (`include/rhodes/instrument_state.hpp:19–22`).

The retained 011 data still records the earlier 9x Bright Bell peak of
1.171727127222 and Init peaks reaching 1.598787884001. Agent 012's separately
retained corrected rows show 7x Bright Bell peaks of 0.869089512480,
0.904834045362 and 0.911343321173, with zero above-one frames in that fixture
(`012-preset-headroom-fix.md:53–64,195–204`). Its explicit limits reject a
universal clipping guarantee (`012-preset-headroom-fix.md:206–219`). The current
preset guidance likewise tells users to inspect meters and adjust Volume
(`presets/README.md:40–43`; `docs/PREALPHA.md:161–166,196`).

Expression is correctly described as global, independent digital attenuation,
with continuing synthesis at zero (`docs/VST3.md:507–533`). Every accepted MIDI
channel maps CC11 to the same ID (`plugins/vst3/controller.cpp:521–526`). The
processor advances the engine, applies monitoring gain, panel effects, mono
folding and then Expression before output conversion; it checks finiteness
without clamping valid samples to amplitude 1
(`plugins/vst3/processor.cpp:729–763`). The documentation's absence of a musical
output limiter and rejection of calibration claims therefore agree with source
(`docs/PREALPHA.md:103–105,135–138`; `docs/VST3.md:515–517`).

## Verification and handoff

Read repository operating essentials, relevant source and guidance, retained
011 JSON and 012 JSONL rows. Used `rg`, numbered file reads and an inline
read-only Python container/record comparison; that comparison exited 0.
The 011 JSON SHA-256 still matches its reported
`575f4aea0bdcc2fd9b98384a9a671b41c78ff26a23cd8fbc446ae52c6f82d6ea`.
No audio matrix, build, listening session or host test was rerun. No product,
Git or canonical state changes were made. No wording fix is requested within
this scope; preserve the existing fixture limits when summarizing headroom.
