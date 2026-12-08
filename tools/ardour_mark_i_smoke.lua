-- Run each mode in a separate invocation of Ardour's luasession.
local mode, directory = arg[1], arg[2]
local rate = tonumber(arg[3] or "48000")
assert((mode == "create" or mode == "recall") and directory,
       "usage: luasession ardour_mark_i_smoke.lua create|recall SESSION_DIRECTORY [SAMPLE_RATE]")
assert(rate and rate > 0 and rate % 1 == 0, "expected a positive integer sample rate")

local snapshot = "MarkI"
local track_name = "Mark I Smoke"
local plugin_name = "Rhodes Mark I"
local plugin_id = "52484D31734B45599A2B4C8D1973F001"
local controls = {
    { index = 0, name = "Volume", value = 0.43 },
    { index = 10, name = "Cabinet", value = 1.0 },
    { index = 17, name = "Phaser Mix", value = 0.36 },
}
local session, track

if mode == "create" then
    session = assert(create_session(directory, snapshot, rate))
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

assert(session:sample_rate() == rate, "unexpected session engine sample rate")
assert(not track:isnil() and track:output():n_ports():n_audio() == 2,
       "expected a stereo instrument track")
local processor = track:nth_plugin(0)
assert(not processor:isnil() and processor:name() == plugin_name, "wrong instrument insert")

for _, control in ipairs(controls) do
    if mode == "create" then
        assert(ARDOUR.LuaAPI.set_processor_param(processor, control.index, control.value),
               "Ardour could not set " .. control.name)
    end
    local value = ARDOUR.LuaAPI.get_processor_param(processor, control.index)
    assert(math.abs(value - control.value) < 1e-5,
           string.format("unexpected %s %.5f (expected %.5f)", control.name, value, control.value))
end

local parser = ARDOUR.RawMidiParser()
local function send_midi(status, key, velocity)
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
send_midi(0x90, 60, 96)
local left, right
for _ = 1, 25 do
    ARDOUR.LuaAPI.usleep(20000)
    left, right = peak(0), peak(1)
    if left > -50 and right > -50 then break end
end
send_midi(0x80, 60, 0)
assert(left > -50 and right > -50,
       string.format("expected MIDI-triggered stereo audio (L %.2f dB, R %.2f dB)", left, right))
-- Compare the same held note with the damper open and after closing it.
ARDOUR.LuaAPI.usleep(1000000)
send_midi(0xB0, 64, 127)
send_midi(0x90, 48, 96)
ARDOUR.LuaAPI.usleep(150000)
send_midi(0x80, 48, 0)
ARDOUR.LuaAPI.usleep(750000)
meter:reset_max()
ARDOUR.LuaAPI.usleep(100000)
local sustained = math.max(peak(0), peak(1))
send_midi(0xB0, 64, 0)
ARDOUR.LuaAPI.usleep(750000)
meter:reset_max()
ARDOUR.LuaAPI.usleep(100000)
local released = math.max(peak(0), peak(1))
assert(sustained > -45 and released < sustained - 20,
       string.format("expected pedal hold and damper release (down %.2f, up %.2f dBFS)",
                     sustained, released))
send_midi(0x90, 48, 96)
ARDOUR.LuaAPI.usleep(150000)
send_midi(0xB0, 123, 0)
ARDOUR.LuaAPI.usleep(750000)
meter:reset_max()
ARDOUR.LuaAPI.usleep(100000)
local all_off = math.max(peak(0), peak(1))
assert(all_off < -45, string.format("CC123 left an undamped note at %.2f dBFS", all_off))
if mode == "create" then
    assert(session:save_state("", false, false, false, false, false) == 0)
end
-- Tear down the session and dummy backend before the runner destroys Lua.
close_session()
AudioEngine:stop()
print(string.format("PASS %s at %d Hz, %d controls, stereo peaks %.2f %.2f dBFS, pedal down/up %.2f %.2f dBFS",
                    mode, rate, #controls, left, right, sustained, released))
