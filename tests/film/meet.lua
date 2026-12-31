-- one line a second: time, left-out by the screen, left-out by the decoder, too late, uneven, sound against picture, jitter
local f = io.open(os.getenv("MEET") or "/tmp/meet.txt", "w"); local g = mp.get_property_number
f:write("t drop dec delayed mistimed avsync jitter ratio fps buffer\n")
mp.add_periodic_timer(1, function() f:write(string.format("%.1f %d %d %d %d %.4f %.4f %.4f %.3f %.2f\n", g("time-pos", 0), g("frame-drop-count", 0), g("decoder-frame-drop-count", 0), g("vo-delayed-frame-count", 0), g("mistimed-frame-count", -1), g("avsync", 0), g("vsync-jitter", -1), g("vsync-ratio", -1), g("estimated-vf-fps", 0), g("demuxer-cache-duration", 0))); f:flush() end)
