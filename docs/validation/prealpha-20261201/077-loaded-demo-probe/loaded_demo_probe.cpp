// Agent 077 bounded SDK-loaded demo integration probe, 2026-12-01.
// Instance, preset inspection, and process host infrastructure are adapted from
// tests/cpp/vst3_starter_presets_test.cpp. No product implementation is linked.
// The SMF parser below reads actual on-disk bytes independently of the generator.
// This headless callback probe is not DAW import, listening, or a timing test.
#include "public.sdk/source/common/memorystream.h"
#include "public.sdk/source/vst/hosting/eventlist.h"
#include "public.sdk/source/vst/hosting/hostclasses.h"
#include "public.sdk/source/vst/hosting/module.h"
#include "public.sdk/source/vst/hosting/parameterchanges.h"
#include "public.sdk/source/vst/vstpresetfile.h"
#include "pluginterfaces/vst/ivstaudioprocessor.h"
#include "pluginterfaces/vst/ivstcomponent.h"
#include "pluginterfaces/vst/ivsteditcontroller.h"
#include "pluginterfaces/vst/ivstmidicontrollers.h"

#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iomanip>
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
constexpr sdk::int32 block_frames = 256;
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
std::string context;
std::size_t checks = 0, callbacks = 0;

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


enum class MidiKind { on, off, pedal };
struct MidiInput {
    std::uint64_t tick = 0;
    std::uint64_t frame = 0;
    MidiKind kind = MidiKind::off;
    std::uint8_t channel = 0, pitch = 0, value = 0;
    sdk::int32 note_id = -1;
};
struct MidiFile {
    std::vector<MidiInput> inputs;
    std::uint64_t end_tick = 0, frames = 0;
    std::uint32_t ppq = 0, tempo = 0;
    std::size_t note_on = 0, note_off = 0, pedal = 0, meta = 0;
    std::size_t max_owners = 0, final_owners = 0;
    std::size_t max_notes_per_block = 0, max_pedals_per_block = 0;
    unsigned min_pitch = 127, max_pitch = 0;
    bool final_pedal = false;
};

MidiFile read_midi(const std::filesystem::path& path) {
    context = "independent SMF parser";
    std::ifstream input{path, std::ios::binary | std::ios::ate};
    require(static_cast<bool>(input), "open actual MIDI file");
    const auto length = input.tellg();
    require(length >= 22 && length <= 16384, "bounded actual SMF length");
    Bytes data(static_cast<std::size_t>(length));
    input.seekg(0);
    input.read(reinterpret_cast<char*>(data.data()), length);
    require(input && input.gcount() == length, "read entire MIDI file");
    const auto be = [&](std::size_t at, std::size_t size) {
        require(size <= 4 && at <= data.size() && size <= data.size() - at, "bounded big endian read");
        std::uint32_t value = 0;
        for (std::size_t i = 0; i < size; ++i) { value = (value << 8) | data[at + i]; }
        return value;
    };
    require(tag(data, 0, "MThd") && be(4, 4) == 6 && be(8, 2) == 0 && be(10, 2) == 1,
            "one-track format-0 SMF header");
    MidiFile midi;
    midi.ppq = be(12, 2);
    require(midi.ppq > 0 && (midi.ppq & 0x8000U) == 0, "positive PPQ timing");
    require(tag(data, 14, "MTrk") && be(18, 4) == data.size() - 22, "one exact track with no trailing bytes");
    std::size_t pos = 22;
    const auto byte = [&]() {
        require(pos < data.size(), "bounded event byte");
        return data[pos++];
    };
    const auto vlq = [&]() {
        std::uint32_t value = 0;
        for (unsigned i = 0; i < 4; ++i) {
            const auto next = byte();
            value = (value << 7) | (next & 0x7fU);
            if ((next & 0x80U) == 0) { return value; }
        }
        throw std::runtime_error("SMF variable-length integer exceeds four bytes");
    };
    std::uint64_t tick = 0;
    long double elapsed_frames = 0;
    std::uint32_t tempo = 500000;
    std::uint8_t running = 0;
    bool ended = false;
    std::array<std::array<sdk::int32, 128>, 16> owners{};
    for (auto& channel : owners) { channel.fill(-1); }
    sdk::int32 next_id = 1;
    std::size_t live_owners = 0;
    while (pos < data.size()) {
        const auto delta = vlq();
        tick += delta;
        elapsed_frames += static_cast<long double>(delta) * tempo * 48000.0L /
                          (static_cast<long double>(midi.ppq) * 1000000.0L);
        const auto frame = static_cast<std::uint64_t>(std::llround(elapsed_frames));
        auto status = byte();
        if (status < 0x80U) {
            require(running >= 0x80U && running < 0xf0U, "running status has a prior channel message");
            --pos;
            status = running;
        } else { running = status < 0xf0U ? status : 0; }
        if (status == 0xffU) {
            const auto type = byte();
            const auto size = vlq();
            require(size <= data.size() - pos, "bounded MIDI meta-event payload");
            ++midi.meta;
            if (type == 0x51U) {
                require(size == 3, "valid tempo payload");
                tempo = be(pos, 3);
                require(tempo > 0, "positive tempo");
                midi.tempo = tempo;
            }
            if (type == 0x2fU) {
                require(size == 0 && pos == data.size(), "single terminal end-of-track");
                ended = true;
                midi.end_tick = tick;
                midi.frames = frame;
            }
            pos += size;
            continue;
        }
        require(status < 0xf0U, "demo has channel events or metadata only");
        const auto kind = status & 0xf0U;
        require(kind == 0x80U || kind == 0x90U || kind == 0xb0U, "only notes and CC in the demo");
        const auto first = byte(), second = byte();
        require(first < 128 && second < 128, "seven-bit MIDI event data");
        MidiInput event{tick, frame, MidiKind::off, static_cast<std::uint8_t>(status & 0x0fU), first, second, -1};
        if (kind == 0xb0U) {
            require(first == 64, "CC64 is the only demo controller");
            event.kind = MidiKind::pedal;
            midi.final_pedal = second >= 64;
            ++midi.pedal;
        } else {
            require(first >= 28 && first <= 100, "note lies within the instrument's documented key range");
            midi.min_pitch = std::min(midi.min_pitch, static_cast<unsigned>(first));
            midi.max_pitch = std::max(midi.max_pitch, static_cast<unsigned>(first));
            auto& owner = owners[event.channel][first];
            if (kind == 0x90U && second != 0) {
                require(owner == -1, "no overlapping same-channel same-pitch owner");
                owner = next_id++;
                event.kind = MidiKind::on;
                event.note_id = owner;
                ++live_owners;
                ++midi.note_on;
            } else {
                require(owner != -1, "every note off matches a live note owner");
                event.kind = MidiKind::off;
                event.note_id = owner;
                owner = -1;
                --live_owners;
                ++midi.note_off;
            }
            midi.max_owners = std::max(midi.max_owners, live_owners);
        }
        midi.inputs.push_back(event);
    }
    midi.final_owners = live_owners;
    require(ended && midi.ppq == 480 && midi.tempo == 500000 && midi.frames == 768000,
            "actual demo resolves to exactly 16 seconds at 48 kHz");
    require(midi.note_on > 0 && midi.note_on == midi.note_off && live_owners == 0 && !midi.final_pedal,
            "actual demo ends with paired owners and released pedal");
    std::size_t cursor = 0;
    for (std::uint64_t start = 0; start < midi.frames; start += block_frames) {
        std::size_t notes = 0, pedals = 0;
        while (cursor < midi.inputs.size() && midi.inputs[cursor].frame < start + block_frames) {
            require(midi.inputs[cursor].frame >= start, "chronological quantized SMF events");
            if (midi.inputs[cursor].kind == MidiKind::pedal) { ++pedals; }
            else { ++notes; }
            ++cursor;
        }
        midi.max_notes_per_block = std::max(midi.max_notes_per_block, notes);
        midi.max_pedals_per_block = std::max(midi.max_pedals_per_block, pedals);
    }
    require(cursor == midi.inputs.size(), "all note/CC input events lie before end-of-track");
    return midi;
}

struct RenderResult {
    std::string variant;
    std::size_t accepted_callbacks = 0, notes_delivered = 0, cc64_delivered = 0;
    std::uint64_t finite_samples = 0, nonzero_samples = 0, samples_over_unity = 0;
    double peak_left = 0, peak_right = 0, rms = 0, final_half_second_peak = 0;
    double final_sustain_processor = -1, final_sustain_controller = -1;
    vst::ParamID sustain_id = std::numeric_limits<vst::ParamID>::max();
};

RenderResult render(const Module::Ptr& module, const Identity& identity, vst::HostApplication& host,
                    const std::filesystem::path& preset_root, const MidiFile& midi) {
    context = std::string{identity.directory} + " actual MIDI / Warm Comp";
    const auto fixture = read_fixture(preset_root / identity.directory / "02-Warm-Comp.vstpreset", identity, false);
    Instance instance;
    instance.open(module, identity, host, vst::kSample32);
    require(instance.load_file(fixture.path), "actual matching Warm Comp preset imports through SDK PresetFile");
    instance.check_state(fixture);
    vst::IMidiMapping* queried = nullptr;
    require(instance.controller->queryInterface(vst::IMidiMapping::iid, reinterpret_cast<void**>(&queried)) == sdk::kResultOk && queried,
            "loaded controller exposes public IMidiMapping");
    auto mapping = sdk::owned(queried);
    RenderResult result;
    result.variant = identity.directory;
    std::size_t cursor = 0;
    long double squares = 0;
    for (std::uint64_t start = 0; start < midi.frames; start += block_frames) {
        vst::EventList events{256};
        vst::ParameterChanges changes;
        while (cursor < midi.inputs.size() && midi.inputs[cursor].frame < start + block_frames) {
            const auto& input = midi.inputs[cursor++];
            const auto offset = static_cast<sdk::int32>(input.frame - start);
            if (input.kind == MidiKind::pedal) {
                vst::ParamID id = std::numeric_limits<vst::ParamID>::max();
                require(mapping->getMidiControllerAssignment(0, input.channel, vst::kCtrlSustainOnOff, id) == sdk::kResultOk,
                        "host translates actual CC64 through loaded IMidiMapping");
                require(result.sustain_id == std::numeric_limits<vst::ParamID>::max() || result.sustain_id == id,
                        "stable mapped global sustain parameter");
                result.sustain_id = id;
                sdk::int32 point_index = 0;
                const auto normalized = static_cast<double>(input.value) / 127.0;
                auto* queue = changes.addParameterData(id, point_index);
                require(queue && queue->addPoint(offset, normalized, point_index) == sdk::kResultOk,
                        "append actual CC64 at its quantized sample offset");
                require(instance.controller->setParamNormalized(id, normalized) == sdk::kResultOk,
                        "host mirrors CC64 to controller parameter state");
                ++result.cc64_delivered;
            } else {
                vst::Event event{};
                event.busIndex = 0;
                event.sampleOffset = offset;
                event.type = input.kind == MidiKind::on ? vst::Event::kNoteOnEvent : vst::Event::kNoteOffEvent;
                if (input.kind == MidiKind::on) {
                    event.noteOn.channel = input.channel;
                    event.noteOn.pitch = input.pitch;
                    event.noteOn.velocity = static_cast<float>(input.value) / 127.0F;
                    event.noteOn.noteId = input.note_id;
                } else {
                    event.noteOff.channel = input.channel;
                    event.noteOff.pitch = input.pitch;
                    event.noteOff.velocity = static_cast<float>(input.value) / 127.0F;
                    event.noteOff.noteId = input.note_id;
                }
                require(events.addEvent(event) == sdk::kResultOk, "append actual note with paired host note ID");
                ++result.notes_delivered;
            }
        }
        const auto block = process<float>(instance, &events, &changes);
        ++result.accepted_callbacks;
        for (std::size_t i = 0; i < block.left.size(); ++i) {
            const auto left = std::abs(static_cast<double>(block.left[i]));
            const auto right = std::abs(static_cast<double>(block.right[i]));
            result.peak_left = std::max(result.peak_left, left);
            result.peak_right = std::max(result.peak_right, right);
            squares += static_cast<long double>(left) * left + static_cast<long double>(right) * right;
            result.nonzero_samples += (left != 0) + (right != 0);
            result.samples_over_unity += (left > 1) + (right > 1);
            result.finite_samples += 2;
            if (start + i >= midi.frames - 24000) {
                result.final_half_second_peak = std::max({result.final_half_second_peak, left, right});
            }
        }
    }
    require(cursor == midi.inputs.size() && result.notes_delivered == midi.note_on + midi.note_off && result.cc64_delivered == midi.pedal,
            "all independently parsed actual events were delivered");
    require(result.peak_left > 1e-6 && result.peak_right > 1e-6, "actual MIDI produces nonzero finite stereo output");
    const auto final_state = snapshot(*instance.component);
    result.final_sustain_processor = std::bit_cast<float>(static_cast<std::uint32_t>(little(final_state, 12, 4)));
    result.final_sustain_controller = instance.controller->getParamNormalized(result.sustain_id);
    require(result.final_sustain_processor == 0 && result.final_sustain_controller == 0,
            "component export and host-mirrored controller finish with sustain off");
    result.rms = std::sqrt(static_cast<double>(squares / result.finite_samples));
    return result;
}
} // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 7, "usage: demo-probe DIRECT.vst3 FILTERED.vst3 QUADRATURE.vst3 PRESET_ROOT MIDI_FILE OUTPUT_JSON");
        const auto midi = read_midi(argv[5]);
        std::array<RenderResult, 3> results;
        vst::HostApplication host;
        for (std::size_t i = 0; i < identities.size(); ++i) {
            context = identities[i].directory;
            std::string error;
            const auto module = Module::create(argv[i + 1], error);
            require(module != nullptr, "SDK loads actual production bundle: " + error);
            results[i] = render(module, identities[i], host, argv[4], midi);
            std::cout << "PASS " << identities[i].directory << " callbacks=" << results[i].accepted_callbacks
                      << " peak=" << std::setprecision(17) << std::max(results[i].peak_left, results[i].peak_right)
                      << " over_unity=" << results[i].samples_over_unity << " final_sustain=" << results[i].final_sustain_processor << '\n';
        }
        std::ofstream out{argv[6]};
        require(static_cast<bool>(out), "create numeric JSON evidence");
        out << std::setprecision(17);
        out << "{\n  \"schema_version\": 1,\n  \"status\": \"passed\",\n  \"platform\": \"Linux\",\n"
            << "  \"mode\": \"SDK-loaded headless callback integration\",\n  \"sample_rate_hz\": 48000,\n"
            << "  \"sample_format\": \"float32\",\n  \"channels\": 2,\n  \"block_frames\": 256,\n"
            << "  \"duration_seconds_per_variant\": 16,\n  \"frames_per_variant\": " << midi.frames << ",\n"
            << "  \"midi\": {\"format\": 0, \"tracks\": 1, \"ppq\": " << midi.ppq
            << ", \"tempo_us_per_quarter\": " << midi.tempo << ", \"end_tick\": " << midi.end_tick
            << ", \"note_ons\": " << midi.note_on << ", \"note_offs\": " << midi.note_off << ", \"cc64_events\": " << midi.pedal
            << ", \"meta_events\": " << midi.meta << ", \"min_pitch\": " << midi.min_pitch << ", \"max_pitch\": " << midi.max_pitch
            << ", \"maximum_note_owners\": " << midi.max_owners << ", \"final_note_owners\": " << midi.final_owners
            << ", \"final_pedal_down\": " << (midi.final_pedal ? "true" : "false")
            << ", \"maximum_notes_per_callback\": " << midi.max_notes_per_block
            << ", \"maximum_cc64_points_per_callback\": " << midi.max_pedals_per_block << "},\n  \"variants\": [\n";
        for (std::size_t i = 0; i < results.size(); ++i) {
            const auto& r = results[i];
            out << "    {\"variant\": \"" << r.variant << "\", \"preset\": \"02-Warm-Comp.vstpreset\", \"preset_imported\": true"
                << ", \"accepted_callbacks\": " << r.accepted_callbacks << ", \"note_events_delivered\": " << r.notes_delivered
                << ", \"cc64_points_delivered\": " << r.cc64_delivered << ", \"mapped_sustain_param_id\": " << r.sustain_id
                << ", \"finite_samples\": " << r.finite_samples << ", \"nonzero_samples\": " << r.nonzero_samples
                << ", \"peak_abs_left\": " << r.peak_left << ", \"peak_abs_right\": " << r.peak_right
                << ", \"samples_abs_gt_1\": " << r.samples_over_unity << ", \"rms_stereo\": " << r.rms
                << ", \"final_half_second_peak_abs\": " << r.final_half_second_peak
                << ", \"final_sustain_processor\": " << r.final_sustain_processor
                << ", \"final_sustain_controller_host_mirrored\": " << r.final_sustain_controller << "}"
                << (i + 1 == results.size() ? "\n" : ",\n");
        }
        out << "  ],\n  \"accepted_callbacks_total\": " << callbacks << ",\n  \"checks\": " << checks
            << ",\n  \"limitations\": [\"Not a named-DAW import or playback test\", \"No listening or audio-device/deadline test\", "
            << "\"One MIDI file, preset per variant, sample rate, block size, format, and output layout only\", "
            << "\"Final input ownership is independently parsed; internal active voice count is not exposed by this SDK probe\", "
            << "\"Controller sustain is host-mirrored; processor sustain is independently read from component state\"]\n}\n";
        out.flush();
        require(static_cast<bool>(out), "complete numeric evidence write");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "FAIL loaded demo probe: " << error.what() << '\n';
        return 1;
    }
}
