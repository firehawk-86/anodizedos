#!/bin/bash
# meet2.sh NAME(oud|kaal) K: on the G5, one run of the Doom 3 demo: 18 s wait, 6 s standing, 12 s walking (loop.py, the same steps every time). Pictures counted by tel.so in memory.
# oud = as doom28.sh measured: counter on the screen, com_speeds and a log that goes to the disk at every line. kaal = nothing of that, as somebody plays it.
export DISPLAY=:0 XAUTHORITY=$HOME/.Xauthority mesa_glthread=true; cd ~/proef/d3/overlap; N=$1; T=/tmp/tel-$1-$2; S=~/proef/d3/save; pgrep -x dhewm3 >/dev/null && { echo "a game is open"; exit 1; }
P="+set com_machineSpec 2 +set image_useCompression 1 +set image_usePrecompressedTextures 1 +set image_useNormalCompression 0 +set r_shadows 1 +set r_gammaInShader 1 +set r_fillWindowAlphaChan -1 +set r_useSoftParticles 0 +set image_anisotropy 1"
[ $N = oud ] && X="+set com_showFPS 1 +set com_speeds 1 +set logFile 2" || X="+set com_showFPS 0 +set com_speeds 0 +set logFile 0"
nu() { python3 -c 'import time; print(time.clock_gettime_ns(time.CLOCK_MONOTONIC))'; }
TEL_FILE=$T.tel LD_PRELOAD=$HOME/proef/d3/tel.so stdbuf -oL ./dhewm3 +set fs_basepath ~/proef/d3/data +set fs_savepath $S +set r_mode -1 +set r_customWidth 1920 +set r_customHeight 1200 +set r_fullscreen 1 +set s_volume_dB -50 +set r_swapInterval 0 +set r_swapLate 1 $X $P +map game/demo_mc_underground > $T.uit 2>&1 < /dev/null & p=$!
for i in $(seq 70); do sleep 1; grep -qa "GenerateAllInteractions" $T.uit && break; kill -0 $p 2>/dev/null || { echo GONE; tail -4 $T.uit; exit 1; }; done; sleep 18
a=$(nu); sleep 6; b=$(nu); python3 ~/proef/d3/loop.py 12; c=$(nu); kill $p; for i in $(seq 12); do kill -0 $p 2>/dev/null || break; sleep 1; done
python3 - $T.tel $a $b $c $N $T.uit <<'P'
import struct, sys, re
d = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('=Q', d)[0]; t = struct.unpack_from('=%dQ' % n, d, 8); a, b, c = map(int, sys.argv[2:5])
for naam, x, y in ('standing', a, b), ('walking', b, c):
    f = [q for q in t if x <= q <= y]; m = sorted((q - p) / 1e6 for p, q in zip(f, f[1:])); print('%-5s %-9s %4d pictures, %.1f a second, slowest 5%% %.0f ms' % (sys.argv[5], naam, len(f), (len(f) - 1) * 1e9 / (f[-1] - f[0]), m[int(len(m) * .95)]))
P
