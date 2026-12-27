#!/bin/bash
# proef.sh [VM]: put the window "Programs and Updates" and its helper from overlay/ in a running emulator
cd "$(dirname "$0")/../.."; export VM=${1:-prog}; tar cf - --owner=0 --group=0 -C overlay usr/local/bin/anodizedos-programmas usr/local/sbin/anodizedos-pakket usr/share/anodizedos/programmas.tsv usr/share/anodizedos/menu/22-software.desktop usr/share/applications/anodizedos-programmas.desktop usr/share/polkit-1/actions/org.anodizedos.policy | tests/vssh 'sudo tar xf - -C / && ls -la /usr/local/sbin/anodizedos-pakket /usr/local/bin/anodizedos-programmas'
