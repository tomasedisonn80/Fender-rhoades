# Agent 048 — Windows attached-editor smoke design

**Recommendation:** viable as a small Windows-only, SDK-hosted smoke test. Keep the existing unattached contract intact; add one executable exercising Direct, Filtered and Quadrature sequentially through their actual bundle factories. No DSP modification is needed. This is source inspection and a proposed test, not Windows execution evidence.

## Minimal implementation

1. Add `tests/cpp/vst3_photo_window_win32_test.cpp`. Link only `rhodes_vst3_loader_support`, `user32` and `ole32`; do not link production editor/VSTGUI code into the host. Reuse the contract test's frozen controller identities, factory discovery, assertions and module-before-interface lifetime ownership. Build under `RHODES_BUILD_VST3_EDITOR AND SMTG_WIN`; add the target to `rhodes_vst3_checks` and register `vst3.photo_window_smoke` with all three bundle paths, `TIMEOUT 60`, `RUN_SERIAL TRUE`, and Windows/editor labels.

2. Run all operations on the main thread. Call `OleInitialize(nullptr)` **before `Module::create`**, accept `S_OK`/`S_FALSE`, and balance that successful call only after complete module teardown. Reject `RPC_E_CHANGED_MODE`. The module initializer constructs VSTGUI's Win32 factory, whose WIC decoder uses `CoCreateInstance`; waiting until attachment is too late. No separate host-side VSTGUI initialization is needed.

3. Register a private window class and create an ordinary top-level HWND with a 1024×768 client area, using `AdjustWindowRectEx`. Show it and retain it throughout view removal. Keep its window procedure simple; avoid a second, competing resize path through `WM_SIZE`. Use a fresh process's default DPI context and report observed DPI; this first test does not qualify non-unit scaling.

4. Load each bundle, set factory host context, initialize its real controller, create `kEditor`, and supply a reference-counted `IPlugFrame` before `attached(parent, kPlatformTypeHWND)`. Frame `resizeView` validates its arguments, adjusts the parent client size, synchronously calls `view->onSize`, and returns that result. Require successful attachment, one usable direct child HWND, correct parentage, and matching native client/view dimensions. Attachment already requires successfully decoded photograph resources in `PhotoEditor::open`.

5. Request repaint and pump the **whole thread queue**, including HWND-less timers: bounded `PeekMessageW`/`TranslateMessage`/`DispatchMessageW` plus `MsgWaitForMultipleObjectsEx`, with a monotonic deadline checked inside draining loops. Resize through constrained 768×576, 1024×768 and 1536×1152 rectangles, checking both `getSize` and child `GetClientRect`. Exercise `SetFocus` between the owned child/parent and `onFocus(true/false)` without requiring global foreground ownership or synthetic input.

6. Call ordinary `removed()` outside callbacks; require child destruction while the parent survives. Reattach the same view twice, then release it and repeat with a fresh view. Use exception-safe cleanup: remove any attached view, clear its frame, release queried/view interfaces, clear component handler, terminate/release controller, clear factory host context, drain queued callbacks while the DLL remains loaded, destroy parent/unregister class, unload module, then uninitialize OLE. Never unload beneath live HWNDs, interfaces or queued DLL callbacks.

## CI boundary

The current workflow already builds the checks target and selects `^vst3\.`. Actual desktop availability remains an empirical runner prerequisite; report window/graphics initialization failures explicitly, with no silent pass. Software Direct2D fallback makes a physical GPU unnecessary in principle, but does not establish runner rendering availability. Paint dispatch proves neither visible photograph pixels nor DAW interaction. Keep visual fidelity, DPI, gestures, callback-triggered removal and sibling windows separate. The pinned timer's false-success defect is already corrected by the repository's hash-checked build overlay; this review proposes no SDK patch.

## Source anchors

- [Contract](../../../tests/cpp/vst3_photo_editor_test.cpp): `ControllerInstance`, `RecordingFrame`, `main`.
- [Linux lifecycle](../../../tests/cpp/vst3_photo_lifecycle_test.cpp): `Fixture::attach_editor`, `cleanup`, `require_child_destroyed`.
- [Editor](../../../plugins/vst3/photo_editor.cpp): `PhotoEditor::open`, `onSize`, `removed`, `defer_close`.
- [Registration](../../../cmake/Vst3.cmake): loader support and photo-editor test block; [timer overlay](../../../cmake/VstguiWin32Timer.cmake).
- [Workflow](../../../.github/workflows/vst3.yml): native matrix, `rhodes_vst3_checks`, selected CTest command.
- Pinned SDK root `3cdf9ca5d1f5b1b21e0a86832aa4abe55607bd96`; `public.sdk` `586dc5e6c8012c3e4b01c79389375cbe96bdb1da`, `source/vst/vstguieditor.cpp::InitVSTGUI`, `samples/vst-hosting/editorhost/source/platform/win32/platform.cpp::wWinMain`.
- Pinned VSTGUI `5db272256172557818b6158cf0bb2c4410bddb25`, `vstgui/lib/platform/win32/{win32factory,win32frame,wintimer,win32directcomposition}.cpp`: WIC construction, native child/OLE lifetime, thread timers, graphics fallback.

**Changed path:** this report only. **Verification:** source reads; no new executable, CI change, native run, Git operation or canonical-state mutation.
