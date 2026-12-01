# Agent 031 — Starter-preset state recall and compatibility audit

Date: 2026-12-01. Assigned scope: read-only review of processor/controller recall,
parameter identities and legacy compatibility as affected by the starter bank.
Only this report was written. No implementation, Git, canonical state or evidence
registry changes were made; no nested agents were started.

## Decision

**No new state-recall or parameter-identity regression found in this scope.** The
starter files use the existing RHST schema and model identities. The generator
does not add parameters, modify defaults or introduce a new state version. This
is source review plus a small read-only binary inventory, not a fresh module,
CTest, native-host or DAW execution result.

At inspection, canonical state was revision 53, HOST-005 was `in_progress`, and
fidelity remained `unvalidated`. Read `AGENTS.md`, `README.md`, the current
project-state/roadmap documents, canonical JSON, `docs/PREALPHA.md`, and the
relevant state section of `docs/VST3.md`. Prior reports 017 and 019 were consulted
to avoid repeating their broad loaded-preset and generator reviews.

## Identity and field mapping

The public parameter ID is distinct from its enumeration position. Existing
positions remain stable, including the sixteen transient commands. The preset
payload contains eight persistent settings, not the whole 24-parameter inventory.

| Control | Parameter ID | Enumeration position | RHST v3 byte offset |
| --- | --- | --- | --- |
| Monitoring Gain | 0 | 0 | 8 |
| Sustain | 1 | 1 | 12 |
| Expression | 2 | 2 | 16 |
| Bass | 3 | 19 | 20 |
| Treble | 4 | 20 | 24 |
| Intensity | 5 | 21 | 28 |
| Speed | 6 | 22 | 32 |
| Vibrato | 7 | 23 | 36 |
| Channel release commands | `0x1000..0x100f` | 3..18 | Not persisted |

Anchors: `plugins/vst3/plugin_ids.hpp:48-65` defines IDs/counts;
`plugins/vst3/controller.cpp:330-364` establishes enumeration/defaults;
`include/rhodes/plugin_state.hpp:52-60,88-100` defines wire order. The literal
oracle in `tests/cpp/vst3_panel_control_test.cpp:23-27,175-229` checks all 24
positions, panel IDs, metadata and the default v1 export. This is stronger than
the new starter harness's count-only assertion at
`tests/cpp/vst3_starter_presets_test.cpp:230`; together they cover both inventory
size and its ordering. No missing ID gate was established.

The generator's three processor FUID strings and RHST models at
`tools/generate_starter_presets.py:30-36` agree with the corresponding branches
of `plugins/vst3/plugin_ids.hpp:17-46`. Direct uses model 1, Filtered model 2 and
Quadrature model 3. These are separate sound-path identities, not schema
versions. The read-only binary inspection confirmed all 18 shipped files use
their matching class/model pair.

## Recall path and backward compatibility

1. `tools/generate_starter_presets.py:102-113` writes only `Comp` and `Info`
   chunks. It does not provide a separately authored `Cont` controller chunk
   that could override the component-derived control values.
2. The pinned local SDK's
   `public.sdk/source/vst/vstpresetfile.cpp:122-155` loads the component, then
   calls controller component-state recall, then loads controller-only state
   if present. Consequently each starter's single RHST payload feeds both
   production objects.
3. Processor recall at `plugins/vst3/processor.cpp:136-144` validates the whole
   stream before publishing a mailbox request. `getState` reads its coherent
   snapshot, including a pending recall. The audio owner installs it after
   accepted host-input preflight at `processor.cpp:536-558`; the reset at
   `processor.cpp:181-195` clears engine/holders, queued audition prefix and
   panel history before applying settings. Thus acceptance queues recall;
   audible reset occurs at a valid processing/lifecycle boundary.
4. Controller `setComponentState` at `controller.cpp:381-399` decodes and checks
   all persistent parameter objects before updating values. Controller
   `setState` delegates to the same decoder at lines 402-403, and its export at
   lines 406-425 uses the same adaptive codec as the processor.

The generator canonicalizes to binary32 before choosing the encoding
(`generate_starter_presets.py:62-90`). Production selection and decoding at
`include/rhodes/plugin_state.hpp:104-144` agree:

| Configuration | Export | Recall behavior |
| --- | --- | --- |
| Exact panel defaults, unity Expression | v1, 16 bytes | Gain/sustain restored; omitted Expression becomes unity and panel becomes neutral |
| Exact panel defaults, nonunity Expression | v2, 20 bytes | Gain/sustain/Expression restored; omitted panel becomes neutral |
| Any nondefault panel setting | v3, 40 bytes | All eight settings restored |

The read-only inventory observed **3 v1/16-byte files and 15 v3/40-byte files**;
all 18 contained only `Comp` and `Info`. There is no shipped v2 preset because
all starters use unity Expression. This does not remove v2 support: existing
`tests/cpp/vst3_panel_control_test.cpp:492-563` exercises both controller recall
entry points, malformed late fields, v3-to-v2/v1 panel reset and preservation of
transient command values. Loaded-object v1/v2 checks are already present in
`tests/cpp/vst3_loaded_expression_test.cpp:623-679`; production codec fixtures
also check adaptive v1/v2 identity in `tests/cpp/plugin_state_test.cpp:119-142`.
These are inspected assertions, not executions attributed to this agent.

Exact neutral settings matter for rollback. Disabling Vibrato alone does not
drop nondefault Intensity/Speed: `include/rhodes/front_panel_state.hpp:44-51`
checks every saved panel value. The rollback instructions in
`docs/VST3.md:674-680` correctly specify neutral Bass/Treble, Intensity 0,
Speed 6.25 Hz and Vibrato off, plus Expression 1 for v1. Older builds cannot
read v3, so the five shaped starters per variant are not backward-readable by
v1/v2-only builds. That is an existing documented format boundary, not a new
compatibility promise made by the bank.

## Relevant execution coverage already encoded in tests

The new loaded harness uses SDK `PresetFile::loadPreset` and `savePreset`
(`tests/cpp/vst3_starter_presets_test.cpp:244-257`). It compares processor and
controller exported bytes and all eight control values with the independently
decoded file (`259-265`), first dirties all controls and creates audible sustained
history (`315-335`), then requires silence after recall (`339-344`). Each
starter is saved, loaded into fresh instances and compared for exact note/release
audio (`413-443`), in both sample formats (`466-469`). This directly targets
the actual bank's v1/v3 migration and dual-object round trip.

The negative tests at `379-410` cover foreign container IDs, a foreign embedded
RHST model, damaged container/table magic and invalid bounded component extents.
Their guarantees apply to those cases. As already identified by agent 017, they
do not establish transactional rollback of an arbitrary container whose valid
component chunk succeeds before a later controller chunk fails. No duplicate
test rerun or new broad fuzzing was performed here.

## Inherited operational limits and remaining risk

- **Host parameter delivery still matters.** Processor and controller store
  their own state. Existing loaded tests deliberately withhold host queues and
  observe a legacy component packet alongside an edited v3 controller packet,
  then preserve that distinction across reopen
  (`tests/cpp/vst3_loaded_expression_test.cpp:1021-1066`). The starter bank's
  component-only source avoids conflicting initial chunks; it cannot repair
  a host that fails to deliver later edits. No new defect is inferred from
  that intentional fixture.
- **Automation can change a recalled setting immediately.** Processing installs
  the recall before handling the same accepted callback's parameter changes;
  even a zero-frame flush applies those changes
  (`plugins/vst3/processor.cpp:558-589`). A DAW with an active automation lane
  may therefore replace preset values. The bank tests exercise recall without
  a competing automation queue; they are not named-DAW scheduling evidence.
- **Streams must be correctly bounded and sized by the host.** Readers accept
  exactly 16/20/40 remaining bytes (`plugins/vst3/state_stream.cpp:71-102`).
  Writers do not truncate an existing larger destination. The inherited
  stale-tail behavior is explicitly tested at
  `tests/cpp/vst3_panel_control_test.cpp:483-489`. The SDK preset path supplies
  bounded component sections and fresh export storage, so no bank mismatch was
  found.
- **Settings are not a saved performance.** Recall discards ringing state and
  effect history, and state does not own mono/stereo routing. The quickstart and
  `docs/VST3.md:684-691` correctly retain that boundary. Named-DAW project reopen,
  host automation priority and actual import UI remain unrun by this agent.

No implementation change is requested from this review. Retain source-bound
integrator results for the existing bank and loaded-control tests. A later DAW
observation should separately check preset import, save/reopen and an active
automation lane, without treating an intentional automated value change as a
codec failure.

## Actual work and source binding

Commands used were read-only `cat`, `sed`, `rg`, `nl`, `sha256sum`, Git diff
inspection and a `python3 -B` inline binary/header inventory. Some initial
lookups named nonexistent candidate test/configuration paths; actual paths were
subsequently located and inspected. The inline inspection successfully checked
six files in each variant directory, canonical container identity, the two chunk
tags and embedded RHST model/version/extent; it wrote no files. No compiler,
CTest, unittest suite, plug-in host or DAW was run.

At inspection, `git diff --name-only -- plugins/vst3 include/rhodes` listed only
`plugins/vst3/factory.cpp`; its inspected diff changes the repository URL. The
reviewed recall/codec/ID implementation was not modified by this work.

| Reviewed path | SHA-256 |
| --- | --- |
| `plugins/vst3/plugin_ids.hpp` | `558491751250799eadce1eb95ad1cf59cde728c8bf9490a2962aafeaa8ca128d` |
| `plugins/vst3/controller.cpp` | `2c77542e1aeb58bceaab8e7d6dd59250d17b5e4bc8f7d489b367ea5e805a0e36` |
| `plugins/vst3/processor.cpp` | `1ef121c4afb190c45fa1ff41a2127fb7487919dc69d8856c4a05e79844f760a9` |
| `plugins/vst3/state_stream.cpp` | `30b057afe520c81bb87e0298b32835ea47957ff46b452cf417244dbb51b55051` |
| `include/rhodes/plugin_state.hpp` | `973576bb1db6fe6830b60193065a3acd4d0522f45eb0e33ca8a26524726dab15` |
| `tools/generate_starter_presets.py` | `2de6c8597f65ff21d349ceb3acb08aaf6e5f5e42b42053bbe0a93393d3c70ad6` |
| `presets/starter/manifest.json` | `fb423d7b10abfce8052d64f0b6dbedd1331b660fc7737466c7ee4b28f1223bbd` |
| `tests/cpp/vst3_starter_presets_test.cpp` | `f5e0c13bff2bd90ab05219f13502ef748dd85f801ba6b2f41626b7a5d9baf878` |
| `tests/cpp/vst3_panel_control_test.cpp` | `7f9ef2fdaf412153632cbc79ed9b43d15d87b2b587e7cc7a2e21858b11cef4b3` |
| `tests/cpp/vst3_loaded_expression_test.cpp` | `c31de34334de4ec33fb3a2680520e6950956344ebe17cc5bc82cb363ccd813c5` |
