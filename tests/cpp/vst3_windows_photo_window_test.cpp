#ifndef NOMINMAX
#define NOMINMAX
#endif
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>
#include <ole2.h>

#include "pluginterfaces/gui/iplugview.h"
#include "pluginterfaces/vst/ivstaudioprocessor.h"
#include "pluginterfaces/vst/ivsteditcontroller.h"
#include "public.sdk/source/vst/hosting/hostclasses.h"
#include "public.sdk/source/vst/hosting/module.h"

#include <algorithm>
#include <array>
#include <chrono>
#include <cstddef>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>

// SDK-only host: the editor and VSTGUI are reached through the loaded bundles,
// never linked into this executable. Native lifecycle observations below do not
// establish photograph pixels, display scaling, audio behavior or DAW support.
namespace {
namespace sdk = Steinberg;
namespace vst = Steinberg::Vst;
using Module = VST3::Hosting::Module;
using Clock = std::chrono::steady_clock;
using namespace std::chrono_literals;

struct Identity {
    const char* name;
    const char* processor;
    const char* controller;
};

constexpr std::array<Identity, 3> identities{{
    {"direct", "BDDA70F46F9244C1A5639EE371A0B804", "EA801E8B97864ED9B3A0E6572D81CE61"},
    {"filtered", "4C0E773A24FC4BE9B804BC71B8B98B33", "0569EDDBD21D4568A9ED52C3D8545B6D"},
    {"quadrature", "D73B886A72E04FC892435F1DC5F0B6A9", "A45F23E1B68A4D79AF31472C8E909D52"},
}};
constexpr wchar_t window_class[] = L"RhodesVst3WindowsPhotoSmoke";
constexpr DWORD window_style = WS_OVERLAPPEDWINDOW | WS_CLIPCHILDREN;
constexpr DWORD window_ex_style = 0;
const sdk::ViewRect default_size{0, 0, 1024, 768};
std::string context;
std::size_t checks = 0;
std::size_t attachments = 0;
std::size_t removals = 0;
std::size_t timer_messages = 0;
std::size_t observation_deadlines = 0;

void require(bool condition, std::string_view message) {
    ++checks;
    if (!condition) { throw std::runtime_error(context + ": " + std::string{message}); }
}

bool same_rect(const sdk::ViewRect& a, const sdk::ViewRect& b) noexcept {
    return a.left == b.left && a.top == b.top && a.right == b.right && a.bottom == b.bottom;
}

bool valid_size(const sdk::ViewRect& size) noexcept {
    return size.left == 0 && size.top == 0 && size.right > 0 && size.bottom > 0 &&
           size.right <= 8192 && size.bottom <= 8192;
}

// A null HWND filter also retrieves the VSTGUI HWND-less WM_TIMER callbacks.
// Check the deadline within the drain as well as between waits: an active queue
// must not turn a bounded smoke test into an unbounded message loop.
enum class DrainResult { idle, deadline, quit };

DrainResult drain_messages(Clock::time_point deadline) noexcept {
    MSG message{};
    while (PeekMessageW(&message, nullptr, 0, 0, PM_REMOVE) != FALSE) {
        if (message.message == WM_QUIT) {
            std::cerr << "FAIL Windows message pump: " << context << ": WM_QUIT received\n";
            return DrainResult::quit;
        }
        if (message.message == WM_TIMER && message.hwnd == nullptr) { ++timer_messages; }
        (void)TranslateMessage(&message);
        (void)DispatchMessageW(&message);
        if (Clock::now() >= deadline) {
            return PeekMessageW(&message, nullptr, 0, 0, PM_NOREMOVE) == FALSE
                ? DrainResult::idle : DrainResult::deadline;
        }
    }
    return DrainResult::idle;
}

bool pump_for(std::chrono::milliseconds duration, bool require_quiescence = false) noexcept {
    const auto deadline = Clock::now() + duration;
    for (;;) {
        const auto drained = drain_messages(deadline);
        if (drained == DrainResult::quit) { return false; }
        if (drained == DrainResult::deadline) {
            if (require_quiescence) {
                std::cerr << "FAIL Windows message pump: " << context << ": teardown exceeded "
                          << duration.count() << " ms with pending messages\n";
                return false;
            }
            // An observation interval is not a repaint completion deadline.
            // The explicit size/focus/lifecycle assertions still run afterward.
            ++observation_deadlines;
            std::cout << context << ": observation reached " << duration.count()
                      << " ms with queued messages; continuing native assertions\n";
            return true;
        }
        const auto now = Clock::now();
        if (now >= deadline) { return true; }
        const auto remaining = std::chrono::duration_cast<std::chrono::milliseconds>(deadline - now);
        const auto wait = static_cast<DWORD>(std::clamp(remaining.count(),
            std::chrono::milliseconds::rep{1}, std::chrono::milliseconds::rep{10}));
        if (MsgWaitForMultipleObjectsEx(0, nullptr, wait, QS_ALLINPUT, MWMO_INPUTAVAILABLE) ==
            WAIT_FAILED) {
            const auto error = GetLastError();
            std::cerr << "FAIL Windows message pump: " << context
                      << ": WAIT_FAILED, GetLastError=" << error << '\n';
            return false;
        }
    }
}

class OleApartment {
public:
    OleApartment() {
        // Module initialization itself creates the WIC decoder. Establish STA
        // before Module::create, not merely before the first HWND attachment.
        const auto result = OleInitialize(nullptr);
        require(result == S_OK || result == S_FALSE,
                "OleInitialize failed; the main thread must support an OLE STA");
    }
    ~OleApartment() { OleUninitialize(); }
    OleApartment(const OleApartment&) = delete;
    OleApartment& operator=(const OleApartment&) = delete;
};

LRESULT CALLBACK parent_window_proc(HWND window, UINT message, WPARAM wparam, LPARAM lparam) {
    if (message == WM_GETMINMAXINFO && lparam != 0) {
        // The largest editor may exceed the CI desktop. Permit an oversized
        // host window without relaxing the exact client/view size assertions.
        auto* limits = reinterpret_cast<MINMAXINFO*>(lparam);
        limits->ptMaxTrackSize = POINT{16384, 16384};
        return 0;
    }
    // Resizing is driven explicitly through onSize; WM_SIZE is not a second
    // resize path. No WM_QUIT is posted while moving between bundle fixtures.
    return DefWindowProcW(window, message, wparam, lparam);
}

bool resize_parent(HWND parent, const sdk::ViewRect& size) noexcept {
    if (!valid_size(size) || IsWindow(parent) == FALSE) { return false; }
    RECT outer{0, 0, size.right, size.bottom};
    if (AdjustWindowRectEx(&outer, window_style, FALSE, window_ex_style) == FALSE) { return false; }
    return SetWindowPos(parent, nullptr, 0, 0, outer.right - outer.left, outer.bottom - outer.top,
                        SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE) != FALSE;
}

class ParentWindow {
public:
    ParentWindow() = default;
    ~ParentWindow() { (void)close(); }
    ParentWindow(const ParentWindow&) = delete;
    ParentWindow& operator=(const ParentWindow&) = delete;

    void open() {
        instance_ = GetModuleHandleW(nullptr);
        require(instance_ != nullptr, "get executable module handle");
        WNDCLASSW definition{};
        definition.lpfnWndProc = parent_window_proc;
        definition.hInstance = instance_;
        definition.lpszClassName = window_class;
        registered_ = RegisterClassW(&definition) != 0;
        require(registered_, "register native parent class");
        RECT outer{0, 0, default_size.right, default_size.bottom};
        require(AdjustWindowRectEx(&outer, window_style, FALSE, window_ex_style) != FALSE,
                "calculate native parent client size");
        handle_ = CreateWindowExW(window_ex_style, window_class, L"Rhodes VST3 editor smoke",
            window_style, CW_USEDEFAULT, CW_USEDEFAULT, outer.right - outer.left,
            outer.bottom - outer.top, nullptr, nullptr, instance_, nullptr);
        require(handle_ != nullptr, "create native parent HWND; an available Windows desktop is required");
        (void)ShowWindow(handle_, SW_SHOWNOACTIVATE);
        require(IsWindowVisible(handle_) != FALSE, "show native parent HWND");
        std::cout << context << ": parent DPI=" << GetDpiForWindow(handle_)
                  << " (default process DPI context; no scaling qualification)\n";
    }

    bool close() noexcept {
        if (handle_ != nullptr) {
            if (IsWindow(handle_) != FALSE && DestroyWindow(handle_) == FALSE) { return false; }
            handle_ = nullptr;
        }
        if (registered_) {
            if (UnregisterClassW(window_class, instance_) == FALSE) { return false; }
            registered_ = false;
        }
        return true;
    }

    HWND get() const noexcept { return handle_; }

private:
    HINSTANCE instance_ = nullptr;
    HWND handle_ = nullptr;
    bool registered_ = false;
};

class HostFrame final : public sdk::IPlugFrame {
public:
    HostFrame(HWND parent, sdk::IPlugView* view) : parent_(parent), view_(view) {}

    sdk::tresult PLUGIN_API queryInterface(const sdk::TUID requested_iid, void** object) override {
        if (object == nullptr) { return sdk::kInvalidArgument; }
        *object = nullptr;
        if (sdk::FUnknownPrivate::iidEqual(requested_iid, sdk::IPlugFrame::iid) ||
            sdk::FUnknownPrivate::iidEqual(requested_iid, sdk::FUnknown::iid)) {
            *object = static_cast<sdk::IPlugFrame*>(this);
            addRef();
            return sdk::kResultOk;
        }
        return sdk::kNoInterface;
    }
    sdk::uint32 PLUGIN_API addRef() override { return ++references_; }
    sdk::uint32 PLUGIN_API release() override {
        const auto remaining = --references_;
        if (remaining == 0) { delete this; }
        return remaining;
    }
    sdk::tresult PLUGIN_API resizeView(sdk::IPlugView* view, sdk::ViewRect* size) override {
        // Do not throw an assertion through a plug-in callback boundary.
        if (view == nullptr || view != view_ || size == nullptr || !valid_size(*size) || resizing_) {
            failed = true;
            return sdk::kInvalidArgument;
        }
        resizing_ = true;
        const auto result = resize_parent(parent_, *size) ? view->onSize(size) : sdk::kResultFalse;
        resizing_ = false;
        failed = failed || result != sdk::kResultOk;
        return result;
    }
    sdk::uint32 references() const noexcept { return references_; }
    bool failed = false;

private:
    ~HostFrame() = default;
    HWND parent_;
    sdk::IPlugView* view_; // Non-owning: the fixture clears setFrame before releasing its view.
    sdk::uint32 references_ = 1;
    bool resizing_ = false;
};

class Fixture {
public:
    Fixture() = default;
    Fixture(const Fixture&) = delete;
    Fixture& operator=(const Fixture&) = delete;
    ~Fixture() {
        if (view_) {
            (void)view_->removed();
            (void)view_->setFrame(nullptr);
            view_ = nullptr;
        }
        frame_ = nullptr;
        if (controller_) {
            (void)controller_->setComponentHandler(nullptr);
            if (initialized_) { (void)controller_->terminate(); }
            controller_ = nullptr;
        }
        if (module_) { module_->getFactory().setHostContext(nullptr); }
        // Keep the DLL resident while releasing native resources and dispatching
        // queued timer procedures, including on an assertion failure.
        const bool drained_before = pump_for(50ms, true);
        const bool closed = parent_.close();
        const bool drained_after = pump_for(50ms, true);
        if (!closed || !drained_before || !drained_after) {
            std::cerr << "FAIL Windows photo window: cleanup could not safely precede module unload\n";
            std::_Exit(EXIT_FAILURE);
        }
        module_.reset();
    }

    void open(const char* bundle, const Identity& identity) {
        parent_.open();
        std::string error;
        module_ = Module::create(bundle, error);
        require(module_ != nullptr, "load real bundle: " + error);
        auto& factory = module_->getFactory();
        factory.setHostContext(static_cast<vst::IHostApplication*>(&host_));
        require(factory.classCount() == 2, "exactly two exported factory classes");
        bool processor_found = false;
        for (const auto& info : factory.classInfos()) {
            if (info.category() == kVstAudioEffectClass) {
                require(!processor_found && info.ID().toString() == identity.processor,
                        "frozen processor class identity");
                processor_found = true;
            } else if (info.category() == kVstComponentControllerClass) {
                require(!controller_ && info.ID().toString() == identity.controller,
                        "frozen controller class identity");
                controller_ = factory.createInstance<vst::IEditController>(info.ID());
            } else {
                require(false, "unexpected factory class category");
            }
        }
        require(processor_found && controller_ != nullptr, "discover both real factory classes");
        require(controller_->initialize(static_cast<vst::IHostApplication*>(&host_)) == sdk::kResultOk,
                "initialize loaded controller");
        initialized_ = true;
        create_view();
    }

    void create_view() {
        require(!view_ && !frame_, "release previous public view before replacement");
        view_ = sdk::owned(controller_->createView(vst::ViewType::kEditor));
        require(view_ != nullptr, "create loaded photo editor");
        require(view_->isPlatformTypeSupported(sdk::kPlatformTypeHWND) == sdk::kResultTrue,
                "public view supports HWND attachment");
        require(same_rect(size(), default_size), "new view defaults to 1024 by 768");
        frame_ = sdk::owned(new HostFrame(parent_.get(), view_.get()));
        require(view_->setFrame(frame_.get()) == sdk::kResultOk, "provide reference-counted IPlugFrame");
    }

    void release_view() {
        require(!attached_, "remove public view before releasing it");
        require(view_->setFrame(nullptr) == sdk::kResultOk, "clear public host frame");
        view_ = nullptr;
        require(frame_->references() == 1, "editor releases its host-frame ownership");
        frame_ = nullptr;
    }

    void exercise() {
        require(GetWindow(parent_.get(), GW_CHILD) == nullptr, "parent starts without a native child");
        require(resize_parent(parent_.get(), size()), "size parent before attachment");
        require(view_->attached(parent_.get(), sdk::kPlatformTypeHWND) == sdk::kResultOk,
                "attach loaded photo editor to real HWND");
        attached_ = true;
        ++attachments;
        child_ = GetWindow(parent_.get(), GW_CHILD);
        require(child_ != nullptr && IsWindow(child_) != FALSE, "attachment creates usable native child");
        require(GetWindow(child_, GW_HWNDNEXT) == nullptr && GetParent(child_) == parent_.get(),
                "exactly one direct native child belongs to the supplied parent");
        require(GetWindowThreadProcessId(child_, nullptr) == GetCurrentThreadId(),
                "native child belongs to the host STA thread");
        require(IsWindowVisible(child_) != FALSE, "native editor child is visible");
        require_geometry(size());
        require(RedrawWindow(child_, nullptr, nullptr, RDW_INVALIDATE | RDW_ALLCHILDREN) != FALSE,
                "request native editor repaint");
        // The loaded SDK editor intentionally starts its 100 ms idle timer on
        // attachment. Subsequent resize/focus pumps extend this observation
        // beyond one interval; the final timer assertion is not an ambient wait.
        require(pump_for(100ms), "dispatch repaint and whole-thread timer messages");

        require(view_->canResize() == sdk::kResultTrue, "attached editor permits host resizing");
        for (const auto& requested : std::array<sdk::ViewRect, 3>{{
                 {0, 0, 768, 576}, {0, 0, 1024, 768}, {0, 0, 1536, 1152}}}) {
            resize(requested);
        }
        (void)SetFocus(child_);
        require(GetFocus() == child_, "assign native focus within the host thread");
        require(view_->onFocus(true) == sdk::kResultOk, "notify public editor of focus gain");
        require(pump_for(20ms), "pump focused editor");
        (void)SetFocus(parent_.get());
        require(GetFocus() == parent_.get(), "return native focus to the owned parent");
        require(view_->onFocus(false) == sdk::kResultOk, "notify public editor of focus loss");
        require(pump_for(20ms), "pump unfocused editor");
        resize(default_size);
        require(!frame_->failed, "all plug-in host-frame resize requests succeeded");

        // This is ordinary removal outside callbacks. Destruction is synchronous
        // and must be observed before a subsequent pump or new HWND allocation.
        require(view_->removed() == sdk::kResultOk, "remove attached public editor");
        attached_ = false;
        ++removals;
        require(IsWindow(child_) == FALSE, "ordinary removal destroys the native child");
        child_ = nullptr;
        require(IsWindow(parent_.get()) != FALSE && GetWindow(parent_.get(), GW_CHILD) == nullptr,
                "removal preserves an empty usable parent");
        require(pump_for(50ms, true), "drain retired native callbacks while the module is loaded");
    }

    void finish() {
        release_view();
        require(controller_->setComponentHandler(nullptr) == sdk::kResultOk, "clear component handler");
        require(controller_->terminate() == sdk::kResultOk, "terminate controller after all views");
        initialized_ = false;
        controller_ = nullptr;
        module_->getFactory().setHostContext(nullptr);
        require(pump_for(50ms, true), "drain callbacks after controller and factory context release");
        require(parent_.close(), "destroy native parent and unregister host window class");
        require(pump_for(50ms, true), "drain final native messages before unloading bundle");
        module_.reset();
    }

private:
    sdk::ViewRect size() const {
        sdk::ViewRect result{};
        require(view_->getSize(&result) == sdk::kResultOk && valid_size(result), "read public editor size");
        return result;
    }
    void require_geometry(const sdk::ViewRect& expected) const {
        require(same_rect(size(), expected), "public editor rectangle matches host size");
        for (const auto window : std::array<HWND, 2>{{parent_.get(), child_}}) {
            RECT client{};
            require(IsWindow(window) != FALSE && GetClientRect(window, &client) != FALSE &&
                    client.left == 0 && client.top == 0 && client.right == expected.right &&
                    client.bottom == expected.bottom, "native parent and child client sizes match the view");
        }
        require(GetParent(child_) == parent_.get(), "resizing preserves native child parentage");
    }
    void resize(const sdk::ViewRect& requested) {
        auto constrained = requested;
        require(view_->checkSizeConstraint(&constrained) == sdk::kResultOk &&
                same_rect(constrained, requested), "accept exact 4:3 host resize constraint");
        require(resize_parent(parent_.get(), constrained), "resize native parent client area");
        require(view_->onSize(&constrained) == sdk::kResultOk, "deliver host resize through public onSize");
        require(pump_for(20ms), "pump native resize");
        require_geometry(requested);
    }

    // Destruction order keeps host context, module and native parent alive until
    // all view/controller interfaces have been explicitly released.
    vst::HostApplication host_;
    Module::Ptr module_;
    ParentWindow parent_;
    sdk::IPtr<vst::IEditController> controller_;
    sdk::IPtr<sdk::IPlugView> view_;
    sdk::IPtr<HostFrame> frame_;
    HWND child_ = nullptr;
    bool initialized_ = false;
    bool attached_ = false;
};
} // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 4, "usage: vst3_windows_photo_window_test DIRECT FILTERED QUADRATURE");
        const OleApartment apartment;
        for (std::size_t index = 0; index < identities.size(); ++index) {
            context = identities[index].name;
            Fixture fixture;
            fixture.open(argv[index + 1], identities[index]);
            // Initial attachment plus two reattachments of the same IPlugView.
            for (unsigned cycle = 0; cycle < 3; ++cycle) { fixture.exercise(); }
            fixture.release_view();
            fixture.create_view();
            fixture.exercise();
            fixture.finish();
            std::cout << "PASS " << context << " native attach/resize/focus/remove/reopen\n";
        }
        require(timer_messages > 0, "whole-thread pump dispatched HWND-less native timer messages");
        std::cout << "PASS Windows photo window: " << checks << " checks, " << attachments
                  << " attachments, " << removals << " removals, " << timer_messages
                  << " HWND-less timer messages, " << observation_deadlines
                  << " observation deadlines with queued messages; native lifecycle only\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "FAIL Windows photo window: " << error.what() << '\n';
        return 1;
    }
}
