#!/bin/bash
# hand.sh STEP...: mouse and keyboard of the test system, as somebody at the machine (tests/hand.py of AnodizedOS; "password" types the one of the test account)
export RES=1280x800; podman exec -e RES ats-gui python3 /work/tests/hand.py /ts/uit/vol/qmp "$@"
