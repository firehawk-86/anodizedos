#!/bin/bash
# foto.sh NAME: picture of the screen of the test system -> uit/vol/NAME.png
podman exec ats-gui bash -c "echo 'screendump /ts/uit/vol/$1.ppm' | socat -t1 - unix-connect:/ts/uit/vol/mon >/dev/null; sleep .6; convert /ts/uit/vol/$1.ppm /ts/uit/vol/$1.png; rm /ts/uit/vol/$1.ppm"
