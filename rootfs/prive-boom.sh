#!/bin/bash
# prive-boom.sh TREE MOUNTPOINT: the owner's private system = the public tree with overlay-prive over it, and on top a home folder made from both /etc/skel folders. Only read-only layers, nothing has to be deleted in them.
set -e; R=$1; M=$2; P=/tmp/prive-top; mkdir -p $M $P/home/power $P/etc $P/var
mount -t overlay overlay -o ro,lowerdir=${PRIVE:-/work/overlay-prive}:$R $M; cp -a $M/etc/skel/. $P/home/power/; umount $M
chown -R 1000:1000 $P/home/power; chmod 700 $P/home/power; sleep 1; touch $P/home/power/.klaar $P/etc/.updated $P/var/.updated
mount -t overlay overlay -o ro,lowerdir=$P:${PRIVE:-/work/overlay-prive}:$R $M
