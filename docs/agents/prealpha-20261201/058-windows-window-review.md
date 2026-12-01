# Agent 058 — Independent Windows window-test review

## Decision

**Accept for native Windows CI.** The bounded source review found no blocking
SDK-signature, factory-identity, target-linkage or ordinary-lifecycle ownership
issue. This is a source acceptance, not a Windows compilation or runtime pass.

The new target is nested under the existing testing, supported-host and editor
guards, then `WIN32`. It links SDK loader support, `user32` and `ole32`, depends
on all three real bundles and joins `rhodes_vst3_checks`. The existing native
workflow builds that aggregate and selects this `vst3.` CTest. Its serial setting,
60-second timeout and bundle arguments are appropriate.

The six identifiers match production `plugin_ids.hpp` and factory registration.
The SDK's Windows COM-format `UID::toString()` preserves the expected displayed
identities. `Module::create`, const factory access, controller creation,
`IPlugView` calls and the `IPlugFrame` overrides match the checked-out SDK.

OLE is initialized before module creation, which precedes the VSTGUI WIC factory's
`CoCreateInstance`. Accepting both successful HRESULTs and balancing them after
fixtures finish follows Microsoft's [OLE contract](https://learn.microsoft.com/en-us/windows/win32/api/ole2/nf-ole2-oleinitialize).
The heap frame retains one host reference; clearing `setFrame` releases editor
ownership before the frame is discarded. Normal and assertion-failure paths
retain the module while removing/releasing views, terminating/releasing the
controller, clearing factory context and draining native messages. Parent cleanup
also covers partially completed `open()`. Cleanup failures exit before module
unload. The pinned editor's ordinary `removed()` stops its timer and closes the
native child synchronously; the immediate destruction assertion is appropriate.

The null-HWND message filter includes thread timers and the SDK's message-only
task window. Dispatch, deadline checks inside draining, and bounded waits are
present. The pinned idle timer starts at attachment with a 100 ms period; each
cycle pumps beyond that interval. The final timer count is process-wide evidence,
not attribution to every individual bundle or timer.

Exact parent/child/public size checks cover all three 4:3 sizes and restoration.
The maximum tracking size permits the oversized CI window. Focus assertions use
owned, same-thread HWNDs and agree with Microsoft's [SetFocus contract](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setfocus).
Direct `GetDpiForWindow` use makes this test executable require Windows 10 1607 /
Server 2016 or newer, per [Microsoft's requirements](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getdpiforwindow).
The observed default-context DPI does not qualify display scaling.

## Verification boundary

Performed source reads and SHA-256 capture only; no build, CTest, broad suite,
production edit, Git/state mutation or nested worker. Native CI must establish
MSVC compilation, desktop/graphics availability and all twelve lifecycle cycles.
Pixels, gestures, callback-triggered removal, sibling windows, audio and named
DAWs remain outside this smoke test. Agent 050's Linux exclusion result was read,
not rerun.

## Anchors and source binding

- [Test](../../../tests/cpp/vst3_windows_photo_window_test.cpp): `OleApartment`, `HostFrame`, `Fixture`, `drain_messages`, `main`.
- [CMake](../../../cmake/Vst3.cmake): Windows block inside `RHODES_BUILD_VST3_EDITOR`; [workflow](../../../.github/workflows/vst3.yml): checks build and selected CTest.
- [Production](../../../plugins/vst3/photo_editor.cpp): `PhotoEditor::removed`, `onFocus`, `onSize`; [identities](../../../plugins/vst3/plugin_ids.hpp); [timer overlay](../../../cmake/VstguiWin32Timer.cmake).
- Local SDK: `pluginterfaces/gui/iplugview.h`; `public.sdk/source/vst/{hosting/module.h,hosting/module_win32.cpp,utility/uid.h,vstguieditor.cpp}`; `public.sdk/source/common/pluginview.h`; `vstgui4/vstgui/lib/cvstguitimer.h`; `vstgui4/vstgui/lib/platform/win32/{win32factory,win32frame,wintimer,win32taskexecutor}.cpp`.
- Test SHA-256: `1ec7b6cb69b0f688a42793e59aad738afa3c56faeebbfb6ebc38f9b35c1a1827`.
- `cmake/Vst3.cmake` SHA-256: `92d58f4c4568305506f97d08b4db74625a57ae855e5dfbc19282ae51bd2c486d`.

**Changed path:** this report only.
