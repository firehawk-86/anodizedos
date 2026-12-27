#!/bin/bash
# meet.sh W H: start a level, record 12 s of it while walking, play that back as fast as it goes
export DISPLAY=:0 XAUTHORITY=$HOME/.Xauthority; cd ~/proef/d3/${ENG:-altivec2}; D=~/proef/d3/data; S=~/proef/d3/save; mkdir -p $S/demo
cat > $D/demo/meet.cfg <<C
wait 120
recordDemo proef
_forward
wait 120
_left
wait 60
_forward
wait 180
stopRecording
wait 10
benchmark
wait 5
timeDemoQuit proef
C
ulimit -c unlimited; timeout ${T:-110} ./dhewm3 +set fs_basepath $D +set fs_savepath $S +set r_mode -1 +set r_customWidth $1 +set r_customHeight $2 +set r_fullscreen ${F:-1} +set s_volume_dB -50 +set com_showFPS 1 +set r_swapInterval 0 +set logFile 2 $X +map game/demo_mc_underground > ~/proef/d3/uit-$1.txt 2>&1
echo "exit $?"; grep -iE "GL_RENDERER|SIMD|kpix|fps|frames|error|seconds|ARB2|mode" ~/proef/d3/uit-$1.txt | tail -${N:-25}
