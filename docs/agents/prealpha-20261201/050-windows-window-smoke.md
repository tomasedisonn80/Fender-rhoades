# Agent 050 — Windows attached photo-editor smoke

## Delivered scope

Added [the Windows native test](../../../tests/cpp/vst3_windows_photo_window_test.cpp)
and a bounded `WIN32` registration inside the existing editor-test block in
[Vst3.cmake](../../../cmake/Vst3.cmake). The executable links only SDK loader
support, `user32` and `ole32`; no production editor, VSTGUI implementation or DSP
source is linked into the host. It loads the three actual bundles sequentially
and checks their frozen processor and controller factory identities.

The single CTest is `vst3.windows_photo_window`, with labels
`editor;windows-native`, `RUN_SERIAL TRUE` and `TIMEOUT 60`. Its executable,
`rhodes_vst3_windows_photo_window_tests`, depends on all three bundles and is
included in `rhodes_vst3_checks`. Existing tests and CI files are unchanged.

## Native observations implemented

- Initialize OLE on the main thread before any module load; accept `S_OK` and
  `S_FALSE`, and balance the call after every loaded module has been torn down.
- Register and show a real top-level parent HWND. Report its observed DPI under
  the default process context. An explicit `WM_GETMINMAXINFO` maximum tracking
  size of 16384×16384 permits the largest editor even on a smaller CI desktop;
  exact client-size assertions remain in force.
- Initialize the real controller with SDK `HostApplication`, create its public
  `kEditor`, and supply a heap-allocated, reference-counted `IPlugFrame`. The
  callback validates its arguments, resizes the native parent, synchronously
  delivers `onSize`, and reports failures without throwing across the callback.
- Attach using `kPlatformTypeHWND`. Require exactly one usable direct native
  child, expected parentage, ownership by the main thread and visible state.
  Compare public `getSize` with both parent and child client rectangles.
- Exercise constrained 768×576, 1024×768 and 1536×1152 sizes through public
  `checkSizeConstraint`/`onSize`, followed by restoration to 1024×768. Transfer
  native focus between the child and owned parent and call public
  `onFocus(true/false)`. No foreground-desktop ownership is required.
- Request repaint and pump the entire thread queue, including HWND-less timer
  procedures. Both queue-draining and waiting honor a monotonic deadline.
  Each attachment has 220 ms of active pumping before removal. The pinned
  `VSTGUIEditor` intentionally starts its default 100 ms idle timer in
  `attached()` and stops it in `removed()`; the final positive timer-dispatch
  assertion has an intentional active source.
- Remove outside callbacks, immediately require child destruction and parent
  survival, and drain retired messages while the DLL remains loaded. Perform
  an initial attachment and two reattachments of the same public view, then
  repeat with a fresh view: four cycles per bundle, twelve total.

Normal and assertion-failure cleanup remove/release the view, clear and release
its host frame, clear the component handler, terminate/release the controller,
clear factory context, drain callbacks, destroy the parent/unregister its class,
drain final messages and unload the module. OLE outlives this sequence. If native
cleanup cannot complete or the queue cannot be drained, the test exits with
failure before unloading a DLL beneath surviving callbacks.

## Source review

The implementation follows [agent 048's design](048-windows-window-test-design.md),
the loaded factory patterns in
[the existing editor contract](../../../tests/cpp/vst3_photo_editor_test.cpp)
and the frozen identities in
[the triple-module test](../../../tests/cpp/vst3_triple_module_test.cpp).
Relevant pinned SDK sources inspected were `public.sdk/source/vst/vstguieditor.cpp`,
`pluginterfaces/gui/iplugview.h`, `vstgui4/vstgui/lib/cvstguitimer.{h,cpp}` and
`vstgui4/vstgui/lib/platform/win32/{win32frame,wintimer}.cpp`.
The existing [Win32 timer overlay](../../../cmake/VstguiWin32Timer.cmake) is used
unchanged. No SDK files were edited.

## Actual verification and remaining gate

Native Windows compilation and execution were **not performed locally**. This
worker is on Linux; the root integrator owns the actual Windows CI run.

Performed one fresh Linux editor configuration, with retries only to resolve
the local tool environment. Plain `cmake` was initially absent from `PATH`.
Calling the binary identified by the existing cache then failed because the
separate X11 development environment had not been loaded. After sourcing the
existing environment, the following configuration succeeded:

```sh
source /workspace/scratch/65a43d553c6e/.tools/build-env.sh
cmake -S . -B build/prealpha-window050 \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON \
  -DRHODES_BUILD_VST3=ON -DRHODES_BUILD_VST3_EDITOR=ON \
  -DRHODES_VST3_SDK_ROOT=/workspace/scratch/65a43d553c6e/vst3sdk
```

A Python assertion over the generated `CTestTestfile.cmake` and
`CMakeFiles/TargetDirectories.txt` confirmed that the existing
`vst3.photo_editor_contract` and its target remain registered while the Windows
test and target are absent on Linux. No full rebuild or CTest execution was run.
These checks establish Linux configuration/exclusion only, not Windows source
compilation or runtime success.

The next required check is the existing native Windows CI build of
`rhodes_vst3_checks` and execution of `vst3.windows_photo_window`. A successful
result will establish the bounded native lifecycle exercised by this test.
It will not establish photograph pixel fidelity, non-unit display scaling,
mouse/keyboard gestures, callback-triggered removal, sibling-window behavior,
audio output, acoustic fidelity or named-DAW operation.

**Changed paths:** the new test, its registration in `cmake/Vst3.cmake`, and this
report. No Git operations, canonical-state edits, CI edits, DSP/UI production
edits, SDK edits or nested workers were used.
