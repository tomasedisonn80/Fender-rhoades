# Agent 017 — Independent loaded-preset review

Date: 2026-12-01. Assignment: bounded, read-only review of the new starter-preset
harness and its generator/bank interoperability within HOST-005. The sole written
path is this report. No implementation, Git, canonical state, or evidence-registry
changes were made. No nested agents were started.

## Decision

**Scoped source-review acceptance; no blocking defect found.** The harness
actually exercises independently loaded production modules through the pinned
SDK preset-file path. Its assertions support the stated eighteen-file,
two-sample-format recall and round-trip scope. This review is not an execution
result: the integrator owns the aggregate build and runtime evidence.

## Findings

| Area | Review conclusion |
| --- | --- |
| Production boundary | `cmake/Vst3.cmake` links the new executable only to `rhodes_vst3_loader_support`, which links SDK hosting support. Production plug-ins are build dependencies, not linked test substitutes. `Module::create` opens each passed bundle; its factory creates the component and controller, and processing uses the queried `IAudioProcessor`. Frozen class IDs and the controller advertised by the component are checked. |
| Real file loading | Each original preset and both foreign-model rejection fixtures use `FileStream::open` and `PresetFile::loadPreset`. SDK source confirms that this calls the actual component's `setState`, then the controller's `setComponentState`, using separately bounded `ReadOnlyBStream` sections. SDK save/reload additionally exercises the saved controller chunk. |
| Independent oracle | The C++ fixture reader does not include the production codec or read generated manifest expectations. It independently bounds file size, header and table, checks contiguous nonoverlapping `Comp`/`Info` payloads, decodes little-endian RHST values, validates model/version/extent, and uses neutral defaults for omitted legacy fields. Exact component/controller exports and binary32-derived controller values are then compared. Init has a frozen legacy/default expectation. |
| State reset and formats | Before recall the harness changes all eight persistent controls, delivers note-on/off under sustain, and confirms real nonzero output and sustain-on state. Recall must restore exact configuration and produce zero samples on both channels with silence mask 3. The same scenario is instantiated independently for sample32 and sample64. The subsequent original-versus-fresh trace comparison also detects retained modulation/history from the dirty instance. |
| Round trip and rejection | SDK-exported state is loaded into fresh objects. Both stereo traces must be finite, nonzero and bit-identical for the full 8192-frame note/release sequence within each format. Two foreign IDs and seven explicit corruptions must fail, with both component/controller configuration preserved. The next original audio block is compared with the identically advanced, untouched fresh instance, so reset-on-rejection errors can be observed. The current released-note damping preserves a useful tail at this point. |
| Ownership and cleanup | `Instance` owns a module reference declared before all plug-in interfaces, keeping module code resident until those interfaces are destroyed. Its destructor stops processing, deactivates, terminates successfully initialized objects and releases all interfaces. Stack unwinding covers partial setup and assertion failures. SDK `owned` takes the returned interface/stream references; external-buffer `MemoryStream` does not free the vector storage, which outlives the synchronous load. The host outlives every instance. |
| Portable identities and bytes | Generator output stores canonical 32-character FUID text, not Windows GUID memory bytes. SDK `FUID::fromString` and `VST3::UID::toString` apply their platform-specific COM layout consistently. The independent parser constructs integer values explicitly from little-endian bytes before binary32 bit-casting. No native structure serialization or host-endian reinterpretation is used. |

The current generator's 48-byte header, two 20-byte table entries, little-endian
sizes, and `Comp`/`Info` ordering agree with the inspected SDK format. The Python
tests separately check generated-bank integrity, XML metadata, source identities,
Init golden bytes, state versions, and the canonical Windows text transformation.

## Limits and next step

The rejection fixtures intentionally fail before a valid component state is
committed. SDK `loadPreset` is sequential and does not itself promise rollback
after a later controller-state failure; this harness must not be cited as proof
of arbitrary malformed-container atomicity. Its byte/control oracle verifies
recall and its audio oracle verifies reset and repeatability; it does not prove
the musical meaning or analytic response of every panel setting. Sample32 and
sample64 are tested separately, not compared to each other.

The post-rejection continuation currently has no explicit nonzero assertion of
its own. This is a nonblocking future hardening opportunity if note duration or
release damping changes; the present source retains a release tail. Native
Windows/macOS execution, Unicode checkout paths, named DAWs, listening quality,
and arbitrary-performance headroom remain outside this review.

The next action belongs to the integrator: retain the aggregate build and exact
`vst3.starter_presets` execution result, including its source binding. No new
build or test rerun is requested by this report.

## Actual work and source binding

Read `AGENTS.md`, `README.md`, `docs/PROJECT_STATE.md`, `docs/ROADMAP.md`, and
canonical state, then inspected the harness, CMake registration, generator,
Python tests, plug-in IDs/state entry points, and the local SDK's preset,
stream, UID and lifetime implementations. Commands were read-only `cat`, `sed`,
`rg`, a JSON inspection, and `sha256sum`; no compile, build, test or platform run
was performed. Some initial lookup commands used nonexistent candidate paths;
the relevant actual files were subsequently inspected directly.

| Reviewed path | SHA-256 |
| --- | --- |
| `tests/cpp/vst3_starter_presets_test.cpp` | `f5e0c13bff2bd90ab05219f13502ef748dd85f801ba6b2f41626b7a5d9baf878` |
| `cmake/Vst3.cmake` | `aacdbd2d4c2230065937ca9026ed1e0e500df8e9f1c9446f2ff5376b3dd6e978` |
| `tools/generate_starter_presets.py` | `1fab56c8c6bad087b183cc66d47488e910a9626f4404df71223a716f8a50917c` |
| `tests/python/test_starter_presets.py` | `2401e0847731fb97de192c688da8ca7e100d643a74540d3b6e9b06a20a634cf1` |
| `presets/starter/manifest.json` | `32db2c65ca11cfc8f377939cb90590355213f477bda9cd38475cb11ad807b090` |
