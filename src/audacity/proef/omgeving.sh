# source this: the session's environment, settings of Audacity in /tmp/aud, and the helpers
cd /tmp/aud; D=/tmp/aud
P=$(pgrep -u $USER -x xfdesktop | head -1); while IFS= read -r -d '' e; do case $e in DISPLAY=*|DBUS_SESSION*|XDG_*|XAUTH*|GTK*|LANG=*|QT_*) export "$e";; esac; done < /proc/$P/environ
export XDG_CONFIG_HOME=$D/cfg XDG_DATA_HOME=$D/data XDG_STATE_HOME=$D/state XDG_CACHE_HOME=$D/cache; C=$D/cfg/audacity/audacity.cfg
proef() { pw-cli ls Node 2>/dev/null | grep -q '"proef"' || pw-cli create-node adapter "{ factory.name=support.null-audio-sink node.name=proef node.description=Proef media.class=Audio/Sink object.linger=true priority.session=1 audio.position=[FL FR] audio.rate=44100 }" >/dev/null 2>&1; }
schoon() { rm -rf $D/data/audacity /var/tmp/audacity-$USER /tmp/audacity_script_pipe*; sed -i 's/^mod-script-pipe=[0-9]$/mod-script-pipe=1/; /^\[ActiveProjects/,/^\[/{/^\[ActiveProjects/d;/^[^[]/d}' $C; }
open() { PIPEWIRE_NODE=proef PIPEWIRE_ALSA='{ target.object=proef }' setsid audacity >$D/op.log 2>&1 </dev/null & for i in $(seq 1 60); do [ -p /tmp/audacity_script_pipe.to.$(id -u) ] && xprop -root _NET_CLIENT_LIST | grep -o "0x[0-9a-f]*" | while read i; do xprop -id $i WM_NAME; done 2>/dev/null | grep -q Welcome && break; sleep 0.2; done; sleep 1; python3 $D/sluit.py "Welcome to Audacity" >/dev/null; sleep 0.5; }
tik() { awk '{print $14+$15}' /proc/$(pgrep -x $1 | head -1)/stat; }
