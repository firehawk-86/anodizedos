#!/bin/bash
# klaar-g5.sh: after a restart of the live G5 put my test files back in /tmp/kan (RAM only)
cd "$(dirname "$0")/.."; tar cf - -C tests snelheid reeks-g5.sh titels-g5.sh ffperf-g5.sh nieuwe-gebruiker-g5.sh sv.py -C ../build/clips h264-360.mp4 h264-480.mp4 t720.mp4 vp9-480.webm av1-480.mp4 -C ../ff153 yuvproef 2>/dev/null | timeout 40 tests/g5ssh 'mkdir -p /tmp/kan && cd /tmp/kan && tar xf - && rm -rf /tmp/snelheid && cp -r snelheid /tmp/snelheid && mv snelheid/*.html . && ls | tr "\n" " "'
