# Agent 066 — Linux paint-observation synchronization fix

## Scope and result

Actual scoped worker: `/root/a066_linux_paint_sync_fix`, assigned by the
pre-alpha integrator on 2026-12-01. Owned repository paths were
`tests/cpp/vst3_photo_lifecycle_test.cpp` and this report. The worker read
the repository operating contract and current project context, inspected
the compiled backend and public host bridge, and coordinated with agent
064's [failure diagnosis](064-linux-reopen-failure.md).

**Implemented:** one event-only `host.pump(false)` in
`Fixture::await_photo()`, immediately before the black baseline setup,
plus a four-line comment explaining its ordering requirement. There are
no production-code, SDK, CMake, assertion, timeout, or tolerance changes.
The executable was rebuilt through its single named target.

**Observed verification:** all 30 focused `reopen_cycles` repetitions
passed, followed by all 12 other configured native lifecycle selectors
once. Each repeated invocation retained its existing ten reopen cycles.
The retained production module and compiled overlay hashes were unchanged.
The full 577-test suite was not run by this worker; that gate remains the
integrator's next step. No Git operation, canonical-state mutation, or
nested worker was performed.

## Preserved failure and explanation

The original helper run remains failed:
`build/prealpha-vst3/prealpha-runs/20261201T191300790033Z-cc10bb18/06-ctest.log`
records 576 passes and one failure out of 577, with
`vst3.photo_lifecycle.reopen_cycles` reporting
`native paint-observation surface was not unpainted` after 0.55 seconds.
Its SHA-256 is
`f867b2ef9ff6bfa9e8dab1079f77e69171ad794f6ed457f7dcb64873ea1e91b6`.
Agent 064's preceding 30 passing baseline repetitions did not erase that
failure or show that the ordering defect was harmless.

The following implementation chain was inspected directly, including the
generated sources selected by `build/prealpha-vst3/build.ninja`:

| Source anchor | Relevant behavior |
| --- | --- |
| `tests/cpp/vst3_photo_lifecycle_test.cpp`, `Host::pump()` | Dispatches registered native event handlers first, then due timers. With `allow_timers == false`, it returns before the timer phase. |
| External pinned SDK `vstgui4/vstgui/plugin-bindings/vst3editor.cpp`, `RunLoop::EventHandler::onFDIsSet()` | Directly invokes the native VSTGUI handler's `onEvent()`. |
| `build/prealpha-vst3/rhodes-vstgui-overlay/x11platform-lifetime.cpp`, `onEvent()`, lines 290–392 | Drains events and ends with `xcb_aux_sync(xcbConnection)` followed by `xcb_flush(xcbConnection)`. |
| `build/prealpha-vst3/rhodes-vstgui-overlay/x11frame-lifetime.cpp`, `DrawHandler::draw()`, lines 198–205 | Draws through VSTGUI's separate XCB connection and flushes without a subsequent server round trip. |
| `tests/cpp/vst3_photo_lifecycle_test.cpp`, `Fixture::await_photo()` | Clears and reads the native drawable using the fixture's own XCB connection. Its preceding full pump can finish by submitting another native redraw after the event handler's synchronization. |

The added event-only pump completes the producer connection's previously
submitted drawing before the fixture submits its black clear. Any native
events dispatched by this extra pump also precede that handler's final
synchronization. Excluding the timer phase prevents the pump from queuing
another redraw after the barrier. There is no further host pump between
this barrier and the strict baseline read.

This is a concrete missing ordering guarantee consistent with the
recorded failure. Neither the original failure log nor these passing
focused runs directly identifies the specific late request responsible
for the original occurrence; its cycle index and pixel values were not
captured. The repair is justified by the inspected request ordering,
with the passing runs providing bounded regression evidence.

## Assertions preserved

The change leaves the true-color RGB visual requirement, 1024×768
24-bit geometry check, exact all-zero baseline patch assertion, explicit
Expose event, strictly later redraw-tick requirement, and all four
independent 8×8 photograph patch comparisons unchanged. Existing RGB
tolerances and lifecycle/gesture/ownership assertions are unchanged.
No sleep, retry, extra full pump, alternate acceptable baseline, or
production adjustment was added. The five added lines are retained in
`build/prealpha-review066/source.patch`; removing exactly those lines
reconstructs the observed pre-change source SHA-256.

## Actual build and verification commands

Working directory:
`/workspace/scratch/65a43d553c6e/Fender-rhoades`.
The existing configured Release build and the integrator's existing
dependency environment were used. The environment script was sourced
before each build/test command.

```sh
source /workspace/scratch/65a43d553c6e/.tools/build-env.sh
set -o pipefail
cmake --build build/prealpha-vst3 --config Release \
  --target rhodes_vst3_photo_lifecycle_tests --parallel 2 \
  2>&1 | tee build/prealpha-review066/build.log

ctest --test-dir build/prealpha-vst3 -C Release \
  -R '^vst3\.photo_lifecycle\.reopen_cycles$' \
  --output-on-failure --no-tests=error --repeat until-fail:30 \
  --output-log /workspace/scratch/65a43d553c6e/Fender-rhoades/build/prealpha-review066/reopen-fixed.log

ctest --test-dir build/prealpha-vst3 -C Release \
  -R '^vst3\.photo_lifecycle\.' \
  -E '^vst3\.photo_lifecycle\.reopen_cycles$' \
  --output-on-failure --no-tests=error \
  --output-log /workspace/scratch/65a43d553c6e/Fender-rhoades/build/prealpha-review066/related-lifecycle.log
```

| Check | Actual outcome |
| --- | --- |
| Named lifecycle target build | Exit 0; exactly two build steps: compile the lifecycle test object and link its executable. |
| Exact `reopen_cycles` selection | Exit 0; 30/30 repetitions passed; 37.79 seconds total. The retained log contains exactly 30 passed results for test 567. CTest's final selection count is one because one test is repeated. |
| Other lifecycle selectors | Exit 0; 12/12 passed once; 4.74 seconds total. |
| Final source/binary/overlay hash check | All entries in `after.sha256` still matched after testing. The production module and both compiled overlays matched their pre-build hashes. |
| Diff reconstruction | Removing exactly the four comment lines and `host.pump(false)` reproduced the pre-change source hash. |

The one-pass related selection was warranted because all selectors call
the same `await_photo()` helper. It covered `normal_close`, `remove_begin`,
`remove_perform`, `remove_end`, `nested_pump`, `timer_refused`,
`repeated_remove`, `reopen`, `parent_destroy_after_remove`,
`release_host_reference_after_remove`, `focus_remove`, and
`sibling_survives`. In particular, the sibling case also checks repaint
after the primary editor is removed. No unrelated test or full suite was
run.

## Source and execution hashes

All hashes below are SHA-256. Before/after snapshots are also retained at
`build/prealpha-review066/before.sha256` and
`build/prealpha-review066/after.sha256`.

| Artifact | Hash |
| --- | --- |
| Lifecycle source before | `b650178fa148db07faee9dfae14ac5e7fdb4215b9240d71c03a9c9011e883830` |
| Lifecycle source after | `e372043edbf3c5ff8f0f460d1087a0f95cbd56a1723c2fe4dc6566c05f46e32a` |
| Lifecycle executable before | `72b53a662dd281d23f038e851783593a9d00218a7368cafdbe141ee3dd3f3236` |
| Lifecycle executable after | `3578374d8e71e2500197f4a811f05e09ee8bd5b3c6065a961d9faa20ad5d36a9` |
| Unchanged `RhodesResearch.so` | `f1a4c21b92c2091cfa4e2bdd750c987e7aef0bff9b212a3893de177b8538573b` |
| Unchanged `x11platform-lifetime.cpp` overlay | `e0c889e4efa8bf0b2f76feb5592084b64987ba2ae012de3a7afd889b131b87f2` |
| Unchanged `x11frame-lifetime.cpp` overlay | `66fa490278825250966aad9f4a054942f3105ab131ff0cf45ba861c1b42dfd7c` |
| `build/prealpha-review066/build.log` | `1184bfe2fc4f9f160685f2dd9dc67e3e6396402fee6abcda6853802bee8038e5` |
| `build/prealpha-review066/reopen-fixed.log` | `9db90a920c83a151413c483ab9e427f08eaca21a5ab050e944e5259045316473` |
| `build/prealpha-review066/related-lifecycle.log` | `638ed83901132c68e949e6b9a3c27fadd44cb7a1fd8a3f3fd15ed792c948c321` |
| `build/prealpha-review066/source.patch` | `fd0fdb9f9e75af0b7364fc6b3dab192223740cb7a8445fcacc39bed2c2d6cbbd` |
| Agent 064 diagnosis report read for this work | `c394bfa8b0f41cd570df4d9749988b8b23d86d1c4029b9662b2384ddc663de0a` |

The executable is
`build/prealpha-vst3/rhodes_vst3_photo_lifecycle_tests`; the module is
`build/prealpha-vst3/VST3/Release/RhodesResearch.vst3/Contents/x86_64-linux/RhodesResearch.so`.
The current CTest lifecycle entries use that direct model bundle. These
results do not constitute separate filtered/quadrature module testing.

## Residual limits and handoff

The synchronization guarantee depends on the inspected, hash-guarded
VSTGUI X11 backend's event handler. A future backend change must retain
or re-establish that guarantee. The focused repetitions were serial and
bounded; they do not replace the original concurrently executed full
suite or establish the absence of every scheduling defect.

Next action: the integrator should run the full source-bound helper gate
with this test source and preserve its new result separately from the
original failed run. This report makes no Windows, macOS, native DAW,
device timing, listening, or physical-model fidelity claim.
