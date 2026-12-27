#!/bin/bash
# dokrand-anode.sh: (in a session, Anode open) the same as dokrand.py for the browser window: at which seen edge does the dock go away? 0 = away. About 35 s.
export DISPLAY=:0; W=$(wmctrl -lx | awk '/Navigator.firefox/{print $1; exit}'); [ -n "$W" ] || { echo "Anode is not open"; exit 1; }
wmctrl -i -r $W -b remove,maximized_vert,maximized_horz; sleep 2; xdotool windowsize $W 700 500; sleep 2; H=$(xwininfo -root | awk '/Height/{print $2}')
wmctrl -i -a $W; sleep 2; echo "active: $(xprop -root _NET_ACTIVE_WINDOW | cut -d" " -f5), Anode: $W"   # the dock only looks at the program in use
D=$(xdotool search --class plank | while read i; do xwininfo -id $i | awk '/Width/{w=$2}/Height/{h=$2}END{exit !(w>200&&h>40)}' && echo $i; done | head -1)
for o in 400 60 12 4 -4 -12 400; do xdotool windowmove $W 60 $((H-500-o)); sleep 2.6; eval $(xdotool getwindowgeometry --shell $W); e=$(xprop -id $W _GTK_FRAME_EXTENTS | cut -d= -f2)
echo "seen edge $((Y+HEIGHT-${e##*,})), with border $((Y+HEIGHT)) of $H: dock $(import -window $D -colorspace Gray -format "%[fx:standard_deviation]" info:)"; done
