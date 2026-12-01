# Agent 064 — Linux native reopen failure diagnosis

## Scope and disposition

Actual scoped worker: `/root/a064_linux_reopen_failure`, assigned by the
pre-alpha integrator on 2026-12-01. This was a read-only source/log diagnosis
with permission to run only the existing
`vst3.photo_lifecycle.reopen_cycles` test against the existing Linux build.
No production source, test source, CMake configuration, canonical project
state, Git state, or SDK source was changed by this worker. No nested workers
were launched. The sole repository deliverable is this report; the focused
execution log is under ignored `build/prealpha-review064/`.

**Finding:** the native paint-observation harness has a missing ordering
barrier between two X11 connections. This is a concrete harness defect
consistent with the recorded black-baseline failure. The original failure
does not establish that the editor failed to paint, reopen, or tear down.
The failing run remains failed. Thirty subsequent focused passes do not
resolve or replace it.

**Recommended repair:** perform an event-only `host.pump(false)` immediately
before establishing the black baseline in `Fixture::await_photo()`. In the
actual pinned backend, this dispatches the native handler, whose final
`xcb_aux_sync()` waits for prior drawing requests on the producer connection,
without starting another redraw timer. Keep the exact black assertion,
explicit Expose, later redraw-tick requirement, and all photograph patch
comparisons unchanged. The integrator assigned separate implementation and
verification to agent 066; this report does not claim that repair was made
or passed.

## Preserved failure evidence

The original helper run is
`build/prealpha-vst3/prealpha-runs/20261201T191300790033Z-cc10bb18/`.

- `06-ctest.log`, lines 26–27, records test 567,
  `vst3.photo_lifecycle.reopen_cycles`, failing after 0.55 seconds with
  `FAIL native photo lifecycle: native paint-observation surface was not unpainted`.
- The same log records 576 passes and one failure out of 577 tests. Its
  recorded total CTest duration is 35.13 seconds.
- `06-ctest.json` records return code 8 for the CTest stage. The command used
  `--parallel 4` with all configured tests.
- `summary.json` records overall status `failed` and
  `source_unchanged: true`; this worker did not alter these artifacts.
- The `source-before.json` fingerprints for the lifecycle test,
  `tools/run_xvfb_test.py`, and `cmake/VstguiX11Lifetime.cmake` matched the
  files inspected during this diagnosis.

The failure output does not contain the reopen-cycle index or the observed
patch values. No claim is made that this worker directly observed the
specific late X11 request responsible for that occurrence.

## Source-bound explanation

The following anchors refer to the source inspected before agent 066's
repair. Generated overlay paths are included because they are the actual
translation units selected by `build/prealpha-vst3/build.ninja`.

| Evidence | Relevant behavior |
| --- | --- |
| `tests/cpp/vst3_photo_lifecycle_test.cpp`, `Host::pump()`, lines 129–150 | Event handlers run first. Due timers run afterward. A redraw timer can therefore submit new drawing after the event handler's last native synchronization. |
| Same file, `Host::until()`, lines 152–159 | The viewability loop calls the full pump and a 2 ms poll. Time passing does not create a cross-connection completion guarantee. |
| Same file, `Fixture::await_photo()`, lines 452–495 | Viewability, geometry, visual checks, GC creation, the black fill, and patch reads use the fixture's own XCB connection. None synchronizes prior drawing on VSTGUI's separate connection. The reported failure is the black-baseline assertion at line 495. |
| Same file, lines 496–503 | Only after that assertion does the harness send its explicit Expose and require both a later native redraw tick and photograph pixels. The recorded failure happened before this phase. |
| `build/prealpha-vst3/rhodes-vstgui-overlay/x11frame-lifetime.cpp`, `DrawHandler::draw()`, lines 198–205 | Painting targets the native window through VSTGUI's RunLoop XCB connection. Cairo's window surface is flushed, and `draw()` calls `xcb_flush()`. It does not wait for a server reply after the draw. |
| `build/prealpha-vst3/rhodes-vstgui-overlay/x11platform-lifetime.cpp`, `onEvent()`, lines 290–392 | The native event handler drains events, then calls `xcb_aux_sync(xcbConnection)` at line 391 and `xcb_flush()` at line 392. This is the available producer-connection round trip. |
| External pinned SDK `vstgui4/vstgui/plugin-bindings/vst3editor.cpp`, `RunLoop::EventHandler::onFDIsSet()`, lines 1107–1110 | The public host event-handler call directly invokes the VSTGUI native handler's `onEvent()`. |
| `tools/run_xvfb_test.py`, lines 54–113 | Each test receives its own temporary authority file, cookie, dynamically allocated TCP display, Xvfb process, and child environment. Concurrent tests do not intentionally share a display. |

The underlying race is between already submitted requests, not between two
C++ threads executing the fixture. A successful host-side
`xcb_request_check()` establishes ordering for the host's XCB connection.
It does not drain another client's pending paint requests. The editor can
legitimately submit a photo paint during the final timer phase of the
viewability wait; the server can service the host's black clear before the
remaining editor drawing. Reading the patch then finds nonzero pixels and
fails the harness setup assertion.

System load can change this scheduling opportunity. The concurrently run
Python suite reported by the integrator is therefore relevant context, but
this worker did not identify a Python action that touched the native test's
private display and does not attribute the failure to a shared-display
collision.

The observed synchronization behavior is bound to the configured backend,
not assumed for every VSTGUI version. `cmake/VstguiX11Lifetime.cmake` verifies
the full generated overlay hashes before writing them:

| Compiled overlay | SHA-256 observed |
| --- | --- |
| `x11platform-lifetime.cpp` | `e0c889e4efa8bf0b2f76feb5592084b64987ba2ae012de3a7afd889b131b87f2` |
| `x11frame-lifetime.cpp` | `66fa490278825250966aad9f4a054942f3105ab131ff0cf45ba861c1b42dfd7c` |

## Focused baseline execution

Working directory:
`/workspace/scratch/65a43d553c6e/Fender-rhoades`.

Actual command:

```sh
source /workspace/scratch/65a43d553c6e/.tools/build-env.sh
mkdir -p build/prealpha-review064
ctest --test-dir build/prealpha-vst3 -C Release \
  -R '^vst3\.photo_lifecycle\.reopen_cycles$' \
  --output-on-failure --no-tests=error --repeat until-fail:30 \
  --output-log /workspace/scratch/65a43d553c6e/Fender-rhoades/build/prealpha-review064/reopen-baseline.log
```

Observed outcome: exit code 0; all 30 focused repetitions passed; total time
37.70 seconds. CTest's final summary reports one selected test because
`--repeat` repeats that single selection. Each invocation retained the
existing ten reopen cycles. No target was rebuilt, and no other test was
run by this worker.

The repeated baseline was bounded to investigate the already recorded
intermittent failure. It did not reproduce the failure and is not presented
as proof that the ordering gap is harmless or that a repair works.

| Inspected baseline artifact | SHA-256 |
| --- | --- |
| `tests/cpp/vst3_photo_lifecycle_test.cpp` | `b650178fa148db07faee9dfae14ac5e7fdb4215b9240d71c03a9c9011e883830` |
| `build/prealpha-vst3/rhodes_vst3_photo_lifecycle_tests` | `72b53a662dd281d23f038e851783593a9d00218a7368cafdbe141ee3dd3f3236` |
| `build/prealpha-vst3/VST3/Release/RhodesResearch.vst3/Contents/x86_64-linux/RhodesResearch.so` | `f1a4c21b92c2091cfa4e2bdd750c987e7aef0bff9b212a3893de177b8538573b` |
| `build/prealpha-review064/reopen-baseline.log` | `0b1a80aad9d6af7696334fc8092eb6aee21bb9e318066eae8989ead92e17b941` |

## Repair boundary and handoff

The proposed event-only pump is needed because the preceding full pump's
timer phase can be the producer of the outstanding work. Repeating a full
pump would permit another draw after its synchronization. Another
host-connection round trip or a fixed delay would not establish the
required producer-connection ordering.

Do not remove the zero-pixel assertion, accept either a photo or black
baseline, retry until the assertion happens to pass, enlarge photograph
tolerances, or count the baseline reruns as gate recovery. A server grab
was considered and not recommended: it can prevent interleaving during
the clear/read while leaving old producer paint pending after ungrab,
which would obscure the intended fresh-repaint evidence.

The next actionable step is the separately assigned minimal harness
repair, focused lifecycle-target rebuild, and bounded replay with retained
logs. The integrator still needs its intended full source-bound gate
before publishing the next CI outcome. There is no product-code change
justified by the evidence gathered here.
