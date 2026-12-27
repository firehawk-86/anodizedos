#!/bin/bash
# doom3-g5.sh [SSH-SCRIPT]: put the Doom 3 package on the G5 before our package source is online, with the demo that is already on this PC (no download). Ask the owner first; needs 600 MB. The owner accepts the demo's licence at the first start.
cd "$(dirname "$0")/.."; X=${1:-tests/g5ssh}; set -e
$X 'cat > /tmp/d3.deb && sudo apt-get install -y /tmp/d3.deb && rm /tmp/d3.deb' < "$(ls build/los/anodizedos-doom3_*.deb)"
$X 'sudo tee /usr/share/icons/hicolor/scalable/apps/anodizedos-doom3.svg >/dev/null; sudo gtk-update-icon-cache -q -f /usr/share/icons/hicolor' < overlay/usr/share/icons/hicolor/scalable/apps/anodizedos-doom3.svg
$X 'mkdir -p ~/"Games/Doom 3/demo"; cat > ~/"Games/Doom 3/demo/License.txt"' < build/doom3/demo/x/License.txt; $X 'cat > ~/"Games/Doom 3/demo/demo00.pk4"' < build/doom3/demo00.pk4
