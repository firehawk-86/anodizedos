"""midden.py: do the menus on the left leave room for the middle of the bar? In a test Mac: python3 - < tests/midden.py (DISPLAY=:0, on the desktop, no window in front)
The menu part once took all the free room when it was slower than the others at login; the date then stood at the right (2026-12-28)."""
import re, time, subprocess as s
r = lambda *a: s.run(a, capture_output=True, text=True).stdout
def meet():
    w = []
    for i in r("xdotool", "search", "--class", "wrapper").split():
        m = re.search(r"Position: (-?\d+),(-?\d+).*?Geometry: (\d+)x(\d+)", r("xdotool", "getwindowgeometry", i), re.S); x, y, br, h = map(int, m.groups()) if m else (0, 0, 0, 0)
        if y == 0 and x < 60 and h > 15: w.append((br, x))
    return max(w, default=(0, 0))
b = 0
for n in range(45):   # until the desktop is there and the menus are filled, and then a little longer
    g = r("xdotool", "getdisplaygeometry").split(); b = int(g[0]) if g else 0
    if b and meet()[0] > 40: time.sleep(4); break
    time.sleep(1)
br, x = meet()
print("FAIL middle: no menus in the bar" if br <= 40 else ("good" if x + br < b / 2 - 60 else "FAIL") + f" middle: the menus end at {x + br} of {b}")
