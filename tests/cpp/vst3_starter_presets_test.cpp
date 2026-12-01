#include "public.sdk/source/common/memorystream.h"
#include "public.sdk/source/vst/hosting/eventlist.h"
#include "public.sdk/source/vst/hosting/hostclasses.h"
#include "public.sdk/source/vst/hosting/module.h"
#include "public.sdk/source/vst/hosting/parameterchanges.h"
#include "public.sdk/source/vst/vstpresetfile.h"
#include "pluginterfaces/vst/ivstaudioprocessor.h"
#include "pluginterfaces/vst/ivstcomponent.h"
#include "pluginterfaces/vst/ivsteditcontroller.h"

#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>
#include <type_traits>
#include <utility>
#include <vector>

// Actual SDK-loaded modules only: this executable links loader support, never
// the instrument core, processor, controller or production state codec. The
// bounded little-endian parser below independently extracts each on-disk Comp
// payload; PresetFile/FileStream perform the host's actual preset recall.
namespace {
namespace sdk = Steinberg;
namespace vst = Steinberg::Vst;
using Module = VST3::Hosting::Module;
using Bytes = std::vector<std::uint8_t>;
using Controls = std::array<double, 8>; // Public persistent parameter IDs 0..7.
constexpr Controls neutral{.5, 0, 1, .5, .5, 0, .5, 0};
constexpr sdk::int32 block_frames = 256, note_frames = 8192;
constexpr std::size_t maximum_file_bytes = 16384;

struct Identity {
    const char* directory;
    const char* processor;
    const char* controller;
    std::uint16_t model;
};
constexpr std::array<Identity, 3> identities{{
    {"Direct", "BDDA70F46F9244C1A5639EE371A0B804", "EA801E8B97864ED9B3A0E6572D81CE61", 1},
    {"Filtered", "4C0E773A24FC4BE9B804BC71B8B98B33", "0569EDDBD21D4568A9ED52C3D8545B6D", 2},
    {"Quadrature", "D73B886A72E04FC892435F1DC5F0B6A9", "A45F23E1B68A4D79AF31472C8E909D52", 3},
}};
constexpr std::array<const char*, 6> filenames{
    "01-Init.vstpreset", "02-Warm-Comp.vstpreset", "03-Bright-Bell.vstpreset",
    "04-Mellow.vstpreset", "05-Slow-Pan.vstpreset", "06-Gentle-Pulse.vstpreset"};
std::string context;
std::size_t checks = 0, callbacks = 0, cases = 0, rejections = 0, compared_samples = 0;

void require(bool condition, std::string_view message) {
    ++checks;
    if (!condition) { throw std::runtime_error(context + ": " + std::string{message}); }
}

std::uint64_t little(std::span<const std::uint8_t> bytes, std::size_t offset,
                     std::size_t width) {
    require(width <= 8 && offset <= bytes.size() && width <= bytes.size() - offset,
            "bounded independent little-endian read");
    std::uint64_t value = 0;
    for (std::size_t index = 0; index < width; ++index) {
        value |= static_cast<std::uint64_t>(bytes[offset + index]) << (8 * index);
    }
    return value;
}

bool tag(std::span<const std::uint8_t> bytes, std::size_t offset, std::string_view text) {
    return offset <= bytes.size() && text.size() <= bytes.size() - offset &&
        std::equal(text.begin(), text.end(), bytes.begin() + static_cast<std::ptrdiff_t>(offset));
}

void write_little(Bytes& bytes, std::size_t offset, std::uint64_t value) {
    require(offset <= bytes.size() && 8 <= bytes.size() - offset, "bounded rejection mutation");
    for (std::size_t index = 0; index < 8; ++index) {
        bytes[offset + index] = static_cast<std::uint8_t>(value >> (8 * index));
    }
}

struct Fixture {
    std::filesystem::path path;
    Bytes container, component;
    Controls controls = neutral;
    std::size_t list_offset = 0, component_offset = 0, component_entry = 0;
};

Fixture read_fixture(const std::filesystem::path& path, const Identity& identity, bool init) {
    Fixture fixture;
    fixture.path = path;
    std::ifstream input{path, std::ios::binary | std::ios::ate};
    require(static_cast<bool>(input), "open generated preset for independent inspection");
    const std::streamoff size = input.tellg();
    require(size >= 56 && size <= static_cast<std::streamoff>(maximum_file_bytes),
            "preset fits the independent 16 KiB fixture bound");
    fixture.container.resize(static_cast<std::size_t>(size));
    input.seekg(0);
    input.read(reinterpret_cast<char*>(fixture.container.data()), size);
    require(input && input.gcount() == size, "read the complete bounded preset file");
    const auto& bytes = fixture.container;
    require(tag(bytes, 0, "VST3") && little(bytes, 4, 4) == 1,
            "VST3 version-1 container header");
    const std::string class_id{reinterpret_cast<const char*>(bytes.data() + 8), 32};
    require(class_id == identity.processor, "preset header has the matching processor class ID");
    const auto list_offset = little(bytes, 40, 8);
    require(list_offset >= 48 && list_offset <= bytes.size() - 8,
            "chunk list begins within the bounded file");
    fixture.list_offset = static_cast<std::size_t>(list_offset);
    require(tag(bytes, fixture.list_offset, "List"), "independent chunk-list tag");
    require(little(bytes, fixture.list_offset + 4, 4) == 2 &&
            bytes.size() - fixture.list_offset == 48,
            "exactly two complete starter-bank chunk entries and no trailing bytes");
    std::array<std::pair<std::size_t, std::size_t>, 2> ranges{};
    bool component_found = false, info_found = false;
    for (std::size_t index = 0; index < ranges.size(); ++index) {
        const auto entry = fixture.list_offset + 8 + 20 * index;
        const auto offset = little(bytes, entry + 4, 8);
        const auto length = little(bytes, entry + 12, 8);
        require(offset >= 48 && offset <= list_offset && length > 0 && length <= list_offset - offset,
                "chunk data stays inside the bounded data area");
        ranges[index] = {static_cast<std::size_t>(offset), static_cast<std::size_t>(offset + length)};
        if (tag(bytes, entry, "Comp")) {
            require(!component_found && (length == 16 || length == 20 || length == 40),
                    "one component chunk with a bounded RHST state size");
            component_found = true;
            fixture.component_offset = static_cast<std::size_t>(offset);
            fixture.component_entry = entry;
            fixture.component.assign(bytes.begin() + static_cast<std::ptrdiff_t>(offset),
                bytes.begin() + static_cast<std::ptrdiff_t>(offset + length));
        } else {
            require(tag(bytes, entry, "Info") && !info_found, "one metadata chunk");
            info_found = true;
        }
    }
    std::sort(ranges.begin(), ranges.end());
    require(component_found && info_found && ranges[0].first == 48 &&
            ranges[0].second == ranges[1].first && ranges[1].second == fixture.list_offset,
            "nonoverlapping chunks exactly cover the starter data area");
    const auto& state = fixture.component;
    require(tag(state, 0, "RHST") && little(state, 6, 2) == identity.model,
            "component state magic and immutable model identity");
    const auto version = little(state, 4, 2);
    require(version >= 1 && version <= 3, "supported independent state version");
    const std::size_t count = version == 1 ? 2 : (version == 2 ? 3 : 8);
    require(state.size() == 8 + count * 4, "exact component state extent for its version");
    for (std::size_t index = 0; index < count; ++index) {
        const auto word = static_cast<std::uint32_t>(little(state, 8 + index * 4, 4));
        const auto value = std::bit_cast<float>(word);
        require(std::isfinite(value) && value >= 0 && value <= 1,
                "finite independently decoded normalized control");
        fixture.controls[index] = static_cast<double>(value);
    }
    require(fixture.controls[1] == 0 && fixture.controls[2] == 1 &&
            (fixture.controls[7] == 0 || fixture.controls[7] == 1),
            "starter configuration releases sustain and restores unity expression");
    require(init ? version == 1 && fixture.controls == neutral : version == 3,
            "Init preserves legacy defaults; shaped presets carry panel state");
    return fixture;
}

Bytes stream_bytes(sdk::MemoryStream& stream, std::size_t limit) {
    require(stream.getSize() > 0 && stream.getSize() <= static_cast<sdk::TSize>(limit),
            "bounded actual SDK state/preset export");
    const auto* first = reinterpret_cast<const std::uint8_t*>(stream.getData());
    return {first, first + stream.getSize()};
}

template<class Interface>
Bytes snapshot(Interface& object) {
    sdk::MemoryStream stream;
    require(object.getState(&stream) == sdk::kResultOk, "save loaded module state");
    return stream_bytes(stream, 40);
}

class Instance {
    Module::Ptr module_;
    bool initialized_ = false, controller_initialized_ = false, active_ = false, processing_ = false;
    sdk::FUID processor_id_;
public:
    sdk::IPtr<vst::IComponent> component;
    sdk::IPtr<vst::IEditController> controller;
    sdk::IPtr<vst::IAudioProcessor> audio;
    Instance() = default;
    Instance(const Instance&) = delete;
    Instance& operator=(const Instance&) = delete;
    ~Instance() {
        if (processing_) { (void)audio->setProcessing(false); }
        if (active_) { (void)component->setActive(false); }
        if (controller_initialized_) { (void)controller->terminate(); }
        if (initialized_) { (void)component->terminate(); }
        controller = nullptr; audio = nullptr; component = nullptr;
    }
    void open(const Module::Ptr& module, const Identity& identity, vst::HostApplication& host,
              sdk::int32 format) {
        module_ = module;
        require(processor_id_.fromString(identity.processor), "parse the frozen SDK processor FUID");
        require(module_->getFactory().classCount() == 2, "two actual module factory classes");
        for (const auto& info : module_->getFactory().classInfos()) {
            if (info.category() == kVstAudioEffectClass) {
                require(!component && info.ID().toString() == identity.processor,
                        "unique frozen loaded processor identity");
                component = module_->getFactory().createInstance<vst::IComponent>(info.ID());
            } else if (info.category() == kVstComponentControllerClass) {
                require(!controller && info.ID().toString() == identity.controller,
                        "unique matching loaded controller identity");
                controller = module_->getFactory().createInstance<vst::IEditController>(info.ID());
            } else { require(false, "unexpected factory class"); }
        }
        require(component && controller, "instantiate both loaded module classes");
        vst::IAudioProcessor* queried = nullptr;
        const auto query = component->queryInterface(vst::IAudioProcessor::iid,
            reinterpret_cast<void**>(&queried));
        audio = sdk::owned(queried);
        require(query == sdk::kResultOk && audio, "query the loaded audio interface");
        require(component->initialize(&host) == sdk::kResultOk, "initialize loaded component");
        initialized_ = true;
        require(controller->initialize(&host) == sdk::kResultOk, "initialize loaded controller");
        controller_initialized_ = true;
        sdk::TUID advertised{};
        require(component->getControllerClassId(advertised) == sdk::kResultOk &&
                VST3::UID{advertised}.toString() == identity.controller,
                "processor advertises its matching controller");
        require(controller->getParameterCount() == 24, "unchanged public parameter count");
        require(audio->canProcessSampleSize(format) == sdk::kResultOk, "supported host sample format");
        vst::ProcessSetup setup{vst::kRealtime, format, block_frames, 48000.0};
        require(audio->setupProcessing(setup) == sdk::kResultOk, "prepare 48 kHz loaded processing");
        require(component->activateBus(vst::kAudio, vst::kOutput, 0, true) == sdk::kResultOk &&
                component->activateBus(vst::kEvent, vst::kInput, 0, true) == sdk::kResultOk,
                "activate audio output and MIDI input buses");
        require(audio->getLatencySamples() == (identity.model == 1 ? 0U : 48U),
                "preset target retains its model latency");
        require(component->setActive(true) == sdk::kResultOk, "activate loaded component");
        active_ = true;
        require(audio->setProcessing(true) == sdk::kResultOk, "start loaded processing");
        processing_ = true;
    }
    bool load_file(const std::filesystem::path& path) {
        auto stream = sdk::owned(vst::FileStream::open(path.string().c_str(), "rb"));
        require(stream != nullptr, "SDK FileStream opens the on-disk preset");
        return vst::PresetFile::loadPreset(stream, processor_id_, component, controller);
    }
    bool load_bytes(Bytes bytes) {
        sdk::MemoryStream stream{bytes.data(), static_cast<sdk::TSize>(bytes.size())};
        return vst::PresetFile::loadPreset(&stream, processor_id_, component, controller);
    }
    Bytes save_preset() {
        sdk::MemoryStream stream;
        require(vst::PresetFile::savePreset(&stream, processor_id_, component, controller),
                "SDK saves actual component and controller state into a preset");
        return stream_bytes(stream, maximum_file_bytes);
    }
    void check_state(const Fixture& expected) {
        require(snapshot(*component) == expected.component, "component export exactly matches bounded Comp bytes");
        require(snapshot(*controller) == expected.component, "controller export exactly matches bounded Comp bytes");
        for (std::size_t index = 0; index < expected.controls.size(); ++index) {
            require(controller->getParamNormalized(static_cast<vst::ParamID>(index)) == expected.controls[index],
                    "controller normalized value exactly matches independently decoded binary32");
        }
    }
};

template<class Sample>
struct Block {
    std::array<Sample, static_cast<std::size_t>(block_frames)> left{}, right{};
    sdk::uint64 silence_flags = 0;
};

template<class Sample>
Block<Sample> process(Instance& instance, vst::EventList* events = nullptr,
                      vst::ParameterChanges* changes = nullptr) {
    Block<Sample> block;
    block.left.fill(std::numeric_limits<Sample>::quiet_NaN());
    block.right.fill(std::numeric_limits<Sample>::quiet_NaN());
    std::array<Sample*, 2> pointers{block.left.data(), block.right.data()};
    vst::AudioBusBuffers output{};
    output.numChannels = 2;
    if constexpr (std::is_same_v<Sample, float>) { output.channelBuffers32 = pointers.data(); }
    else { output.channelBuffers64 = pointers.data(); }
    vst::ProcessData data{};
    data.processMode = vst::kRealtime;
    data.symbolicSampleSize = std::is_same_v<Sample, float> ? vst::kSample32 : vst::kSample64;
    data.numSamples = block_frames; data.numOutputs = 1; data.outputs = &output;
    data.inputEvents = events; data.inputParameterChanges = changes;
    require(instance.audio->process(data) == sdk::kResultOk, "actual loaded audio callback succeeds");
    ++callbacks;
    block.silence_flags = output.silenceFlags;
    for (std::size_t index = 0; index < block.left.size(); ++index) {
        require(std::isfinite(block.left[index]) && std::isfinite(block.right[index]),
                "callback writes finite samples to both channels");
    }
    return block;
}

vst::Event note(bool on, sdk::int32 offset) {
    vst::Event event{};
    event.sampleOffset = offset;
    event.type = on ? vst::Event::kNoteOnEvent : vst::Event::kNoteOffEvent;
    if (on) {
        event.noteOn.channel = 5; event.noteOn.pitch = 68; event.noteOn.noteId = 77;
        event.noteOn.velocity = .75F;
    } else {
        event.noteOff.channel = 5; event.noteOff.pitch = 68; event.noteOff.noteId = 77;
    }
    return event;
}

template<class Sample>
void dirty_with_sustain(Instance& instance) {
    constexpr Controls dirty{.75, 1, .25, .125, .875, .5, .25, 1};
    vst::ParameterChanges changes;
    for (std::size_t index = 0; index < dirty.size(); ++index) {
        sdk::int32 point_index = 0;
        auto* queue = changes.addParameterData(static_cast<vst::ParamID>(index), point_index);
        require(queue && queue->addPoint(0, dirty[index], point_index) == sdk::kResultOk &&
                instance.controller->setParamNormalized(static_cast<vst::ParamID>(index), dirty[index]) == sdk::kResultOk,
                "dirty all processor/controller controls before preset replacement");
    }
    vst::EventList events{2};
    auto on = note(true, 13), off = note(false, 129);
    require(events.addEvent(on) == sdk::kResultOk && events.addEvent(off) == sdk::kResultOk,
            "press and release a note while sustain is down");
    (void)process<Sample>(instance, &events, &changes);
    const auto ringing = process<Sample>(instance);
    require(std::any_of(ringing.left.begin(), ringing.left.end(), [](Sample value) { return value != 0; }),
            "pre-recall sustained note really produces audio");
    const auto state = snapshot(*instance.component);
    require(little(state, 12, 4) == 0x3f800000U && instance.controller->getParamNormalized(1) == 1,
            "pre-recall sustain is actually enabled in component and controller");
}

template<class Sample>
void silence_after_recall(Instance& instance) {
    const auto silent = process<Sample>(instance);
    require(silent.silence_flags == 3 &&
            std::all_of(silent.left.begin(), silent.left.end(), [](Sample value) { return value == 0; }) &&
            std::all_of(silent.right.begin(), silent.right.end(), [](Sample value) { return value == 0; }),
            "preset recall clears previous sustained notes, tails and output history");
}

template<class Sample>
std::vector<Sample> render_note(Instance& instance) {
    std::vector<Sample> trace;
    trace.reserve(static_cast<std::size_t>(note_frames) * 2);
    double left_peak = 0, right_peak = 0;
    for (sdk::int32 start = 0; start < note_frames; start += block_frames) {
        vst::EventList events{2};
        for (const bool on : {true, false}) {
            const sdk::int32 frame = on ? 17 : 2085;
            if (frame >= start && frame < start + block_frames) {
                auto event = note(on, frame - start);
                require(events.addEvent(event) == sdk::kResultOk, "append sample-offset note event");
            }
        }
        const auto block = process<Sample>(instance, &events);
        for (std::size_t index = 0; index < block.left.size(); ++index) {
            trace.push_back(block.left[index]); trace.push_back(block.right[index]);
            left_peak = std::max(left_peak, std::abs(static_cast<double>(block.left[index])));
            right_peak = std::max(right_peak, std::abs(static_cast<double>(block.right[index])));
        }
    }
    require(left_peak > 1e-6 && right_peak > 1e-6, "preset renders a nonzero note on both stereo channels");
    return trace;
}

template<class Sample>
bool same_bits(Sample left, Sample right) {
    using Bits = std::conditional_t<std::is_same_v<Sample, float>, std::uint32_t, std::uint64_t>;
    ++compared_samples;
    return std::bit_cast<Bits>(left) == std::bit_cast<Bits>(right);
}

void rejection_cases(Instance& instance, const Fixture& fixture,
                     const std::array<std::array<Fixture, 6>, 3>& bank,
                     std::size_t model, std::size_t preset) {
    for (std::size_t foreign = 0; foreign < identities.size(); ++foreign) {
        if (foreign == model) { continue; }
        require(!instance.load_file(bank[foreign][preset].path), "SDK rejects a different variant's on-disk preset");
        instance.check_state(fixture);
        ++rejections;
    }
    const auto reject = [&](Bytes bytes, std::string_view reason) {
        require(!instance.load_bytes(std::move(bytes)), reason);
        instance.check_state(fixture);
        ++rejections;
    };
    auto invalid = fixture.container;
    invalid[0] = '?';
    reject(invalid, "SDK rejects corrupt container magic without configuration changes");
    invalid = fixture.container; invalid[fixture.list_offset] = '?';
    reject(invalid, "SDK rejects corrupt chunk-list magic");
    invalid = fixture.container; invalid[fixture.component_entry] = '?';
    reject(invalid, "SDK rejects a container with no Comp chunk");
    invalid = fixture.container;
    write_little(invalid, fixture.component_entry + 12, fixture.component.size() - 1);
    reject(invalid, "component rejects a truncated bounded Comp state");
    invalid = fixture.container;
    write_little(invalid, fixture.component_entry + 12, fixture.component.size() + 1);
    reject(invalid, "component rejects Comp extent leaking into metadata");
    invalid = fixture.container;
    invalid[fixture.component_offset + 6] = static_cast<std::uint8_t>((model + 1) % identities.size() + 1);
    reject(invalid, "matching container ID cannot override a foreign RHST model");
    invalid = fixture.container; invalid.resize(fixture.list_offset + 8 + 19);
    reject(invalid, "SDK rejects an incomplete first chunk-table entry");
}

template<class Sample>
void exercise(const Module::Ptr& module, vst::HostApplication& host,
              const std::array<std::array<Fixture, 6>, 3>& bank,
              std::size_t model, std::size_t preset) {
    constexpr auto format = std::is_same_v<Sample, float> ? vst::kSample32 : vst::kSample64;
    const auto& fixture = bank[model][preset];
    context = std::string{identities[model].directory} + "/" + filenames[preset] +
        (format == vst::kSample32 ? " sample32" : " sample64");
    Instance original;
    original.open(module, identities[model], host, format);
    dirty_with_sustain<Sample>(original);
    require(original.load_file(fixture.path), "SDK PresetFile loads the actual starter file");
    original.check_state(fixture);
    silence_after_recall<Sample>(original);
    const auto first = render_note<Sample>(original);
    original.check_state(fixture);
    const auto saved = original.save_preset();
    Instance reopened;
    reopened.open(module, identities[model], host, format);
    require(reopened.load_bytes(saved), "SDK reloads the exported preset into fresh loaded instances");
    reopened.check_state(fixture);
    silence_after_recall<Sample>(reopened);
    const auto second = render_note<Sample>(reopened);
    require(first.size() == second.size() &&
            std::equal(first.begin(), first.end(), second.begin(), same_bits<Sample>),
            "saved/reloaded preset produces bit-identical note and release audio");
    rejection_cases(original, fixture, bank, model, preset);
    const auto continued = process<Sample>(original), reference = process<Sample>(reopened);
    require(std::equal(continued.left.begin(), continued.left.end(), reference.left.begin(), same_bits<Sample>) &&
            std::equal(continued.right.begin(), continued.right.end(), reference.right.begin(), same_bits<Sample>),
            "rejected presets leave the already-running note/release history unchanged");
    ++cases;
    std::cout << "PASS " << context << '\n';
}
} // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 5, "usage: starter-presets DIRECT.vst3 FILTERED.vst3 QUADRATURE.vst3 PRESET_ROOT");
        std::array<std::array<Fixture, 6>, 3> bank{};
        std::array<Module::Ptr, 3> modules{};
        vst::HostApplication host;
        for (std::size_t model = 0; model < identities.size(); ++model) {
            context = identities[model].directory;
            std::string error;
            modules[model] = Module::create(argv[model + 1], error);
            require(modules[model] != nullptr, "load production bundle: " + error);
            for (std::size_t preset = 0; preset < filenames.size(); ++preset) {
                context = std::string{identities[model].directory} + "/" + filenames[preset];
                bank[model][preset] = read_fixture(std::filesystem::path{argv[4]} /
                    identities[model].directory / filenames[preset], identities[model], preset == 0);
            }
        }
        for (std::size_t model = 0; model < identities.size(); ++model) {
            for (std::size_t preset = 0; preset < filenames.size(); ++preset) {
                exercise<float>(modules[model], host, bank, model, preset);
                exercise<double>(modules[model], host, bank, model, preset);
            }
        }
        require(cases == 36 && rejections == 324, "complete eighteen-preset, two-format coverage");
        std::cout << "PASS starter presets: files=18 formats=2 cases=" << cases
                  << " rejections=" << rejections << " callbacks=" << callbacks
                  << " bit_compared_samples=" << compared_samples << " checks=" << checks << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "FAIL starter presets: " << error.what() << '\n';
        return 1;
    }
}
