-- Run each mode in a separate invocation of Ardour's luasession.
local mode, directory = arg[1], arg[2]
assert((mode == "create" or mode == "recall") and directory,
       "usage: luasession ardour_mark_i_smoke.lua create|recall SESSION_DIRECTORY")

local snapshot = "MarkI"
local track_name = "Mark I Smoke"
local plugin_name = "Rhodes Mark I"
local plugin_id = "52484D31734B45599A2B4C8D1973F001"
local volume_index, saved_volume = 0, 0.43
local session, track

if mode == "create" then
    session = assert(create_session(directory, snapshot, 48000))
    local info = ARDOUR.LuaAPI.new_plugin_info(plugin_name, ARDOUR.PluginType.VST3)
    assert(not info:isnil() and info.unique_id == plugin_id, "Mark I VST3 not found")
    local input = ARDOUR.ChanCount(ARDOUR.DataType("midi"), 1)
    local output = ARDOUR.ChanCount(ARDOUR.DataType("audio"), 2)
    local tracks = session:new_midi_track(input, output, false, info, nil, nil,
                                         1, track_name, 0, ARDOUR.TrackMode.Normal, false, false)
    track = tracks:front()
else
    session = assert(load_session(directory, snapshot))
    track = session:route_by_name(track_name)
end

assert(not track:isnil() and track:output():n_ports():n_audio() == 2,
       "expected a stereo instrument track")
local processor = track:nth_plugin(0)
assert(not processor:isnil() and processor:name() == plugin_name, "wrong instrument insert")

if mode == "create" then
    assert(ARDOUR.LuaAPI.set_processor_param(processor, volume_index, saved_volume),
           "Ardour could not change instrument volume")
end
local volume = ARDOUR.LuaAPI.get_processor_param(processor, volume_index)
assert(math.abs(volume - saved_volume) < 1e-5, "unexpected instrument volume")

local parser = ARDOUR.RawMidiParser()
local function send_note(status, key, velocity)
    assert(not parser:process_byte(status))
    assert(not parser:process_byte(key))
    assert(parser:process_byte(velocity))
    assert(processor:to_insert():write_immediate_event(
        Evoral.EventType.MIDI_EVENT, parser:buffer_size(), parser:midi_buffer()))
end

track:set_meter_point(ARDOUR.MeterPoint.MeterPostFader)
local meter = track:peak_meter()
local channels = meter:input_streams()
assert(channels:n_audio() == 2, "track meter is not downstream of the instrument")
local first_audio = channels:n_midi()
local function peak(channel)
    return meter:meter_level(first_audio + channel, ARDOUR.MeterType.MeterMaxPeak)
end
assert(peak(0) < -80 and peak(1) < -80, "expected silent track before MIDI")
send_note(0x90, 60, 96)
local left, right
for _ = 1, 25 do
    ARDOUR.LuaAPI.usleep(20000)
    left, right = peak(0), peak(1)
    if left > -50 and right > -50 then break end
end
send_note(0x80, 60, 0)
assert(left > -50 and right > -50,
       string.format("expected MIDI-triggered stereo audio (L %.2f dB, R %.2f dB)", left, right))
if mode == "create" then
    assert(session:save_state("", false, false, false, false, false) == 0)
end
print(string.format("PASS %s volume %.3f stereo peaks %.2f %.2f dBFS", mode, volume, left, right))
