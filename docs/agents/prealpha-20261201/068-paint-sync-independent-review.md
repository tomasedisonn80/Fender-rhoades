# Agent 068 — Independent paint synchronization review

## Disposition

**Accept the minimal harness repair for the pinned Linux backend.** This is a
bounded source review of agent 066's `host.pump(false)` addition in
`tests/cpp/vst3_photo_lifecycle_test.cpp:481–485`, informed by
[agent 064's diagnosis](064-linux-reopen-failure.md). No tests were run, and no
implementation, Git, canonical state, or SDK files were changed. This report is
the sole deliverable from actual worker `/root/a068_paint_sync_independent_review`.

The inspected test SHA-256 is
`e372043edbf3c5ff8f0f460d1087a0f95cbd56a1723c2fe4dc6566c05f46e32a`.
Removing only the four new comment lines and the pump call reproduces 064's
baseline SHA-256
`b650178fa148db07faee9dfae14ac5e7fdb4215b9240d71c03a9c9011e883830`.
Thus the exact black-baseline assertion, explicit Expose, later redraw-tick
requirement, photograph patches, and tolerances remain unchanged.

## Source-bound reasoning

`build/prealpha-vst3/compile_commands.json` selects the generated
`rhodes-vstgui-overlay/x11platform-lifetime.cpp` and
`x11frame-lifetime.cpp`, plus the external SDK's
`vstgui4/vstgui/plugin-bindings/vst3editor.cpp`. Both overlay hashes match 064
and the full hashes enforced by `cmake/VstguiX11Lifetime.cmake`.

The platform overlay's `RunLoop::Impl::init()` registers its own XCB connection
with the host. `Host::pump()` invokes every still-live event registration
without requiring new descriptor readiness; the SDK's
`RunLoop::EventHandler::onFDIsSet()` directly invokes native `onEvent()`.
That handler drains queued events and then unconditionally calls
`xcb_aux_sync(xcbConnection)` at line 391. Inspection with `objdump` of the
configured sysroot's `libxcb-util.so.1.0.0` confirms that synchronization sends
`xcb_get_input_focus()` and waits for its reply. This orders prior requests on
the producer connection before the subsequent host-side clear.

The frame overlay flushes Cairo's window surface and its XCB connection after
drawing. Pending Expose events only add dirty rectangles through `invalidRect()`;
they may register a redraw timer but do not dispatch it. `pump(false)` returns
before the timer loop, so it cannot append another timer-driven paint after the
producer synchronization. New events buffered during the round trip wait for a
later pump; they cannot repaint during the uninterrupted clear/read baseline.

## Timing and acceptance limits

This adds an event drain and blocking round trip, potentially deferring an
already-due timer. Current `await_photo()` call sites have no armed removal hook;
the explicit Expose and redraw counter snapshot occur afterward. The existing
generation checks and retained handler references remain intact. I found no new
reentrant removal or premature redraw path in these call sites.

Acceptance depends on this backend and harness sequencing, not an arbitrary
asynchronous painter. The review supports 064's ordering explanation without
proving the original intermittent request ordering. Agent 066's focused replay
and the integrator's full source-bound gate remain separate required evidence;
this review does not relabel the earlier failed run as passed.
