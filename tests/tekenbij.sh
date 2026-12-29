#!/bin/bash
# tekenbij.sh DEB...: does somebody on version 27 get these packages through the update button? Throwaway layer over doel27.qcow2 (BASIS=file: another disk), package source with only these packages, then anodizedos-pakket bijwerken. About 5 minutes. Container tek-bij, taken away at the end.
set -e; cd "$(dirname "$0")/.."; H=$PWD; BASIS=${BASIS:-$HOME/Work/poweros/tests/run/doel27.qcow2}; A=$HOME/Work/poweros/tests/testaccount; mkdir -p tests/run build/tekenbij; rm -rf build/tekenbij/* tests/run/bij.qcow2; EIGEN=; [ -s tests/testaccount ] || { install -m600 $A tests/testaccount; EIGEN=1; }
trap 'podman stop -t 2 tek-bij >/dev/null 2>&1; rm -f tests/run/bij.qcow2; [ -z "$EIGEN" ] || rm -f tests/testaccount' EXIT
for d in "$@"; do cp $d build/tekenbij/; done; podman run --rm -v $H/build/tekenbij:/b localhost/poweros-build bash -c 'cd /b; command -v dpkg-scanpackages >/dev/null; dpkg-scanpackages . 2>/dev/null > Packages; printf "Origin: AnodizedOS\nLabel: AnodizedOS\nSuite: ./\nArchitectures: ppc64\nDate: %s\nSHA256:\n %s %s Packages\n" "$(date -Ru)" $(sha256sum Packages | cut -d" " -f1) $(stat -c%s Packages) > Release'
podman run -d --rm --name tek-bij -e MON=bij -v $H:/work -v $BASIS:$BASIS:ro localhost/poweros-build bash -c "cd /work && qemu-img create -q -f qcow2 -b $BASIS -F qcow2 tests/run/bij.qcow2 && exec bash tests/vm.sh -drive file=/work/tests/run/bij.qcow2,format=qcow2,if=ide,index=0 -boot c" >/dev/null; podman exec -d tek-bij python3 -m http.server 8099 -d /work/build/tekenbij
export VM=tek-bij VU=$(cut -d: -f1 $A); W=$(cut -d: -f2- $A); s=$SECONDS; until timeout 20 tests/vssh 'systemctl is-active -q lightdm' 2>/dev/null; do podman ps -q -f name=tek-bij | grep -q . || { echo "FAULT the emulator stopped"; exit 1; }; [ $((SECONDS-s)) -lt 900 ] || { echo "FAULT no start"; exit 1; }; sleep 4; done; echo "started after $((SECONDS-s)) s"
{ echo "W='$W'"; cat <<'Z'
s() { echo "$W" | sudo -S -p '' "$@"; }; export LC_ALL=C.UTF-8; P="libpixman-1-0 libvte-2.91-0"
s sh -c 'mkdir -p /root/bronnen; mv /etc/apt/sources.list.d/* /root/bronnen/; printf "Types: deb\nURIs: http://10.0.2.2:8099/\nSuites: ./\nTrusted: yes\n" > /etc/apt/sources.list.d/anodizedos-eigen.sources'
echo "before:"; dpkg-query -W $P; s apt-get -qq update 2>&1 | tail -3; apt-cache policy $P | grep -E "^lib|Candidate|990"
s /usr/local/sbin/anodizedos-pakket bijwerken 2>&1 | grep -vE '^(PCT|P|%)' | tail -6; echo "after:"; dpkg-query -W $P; echo "audit: $(dpkg --audit | wc -l) lines"; for p in $P; do dpkg -V $p && echo "$p: files right"; done
s apt-get -s --with-new-pkgs upgrade | grep -E '^[0-9]+ upgraded'
Z
} | timeout 600 tests/vssh 'cat > /tmp/bij.sh; bash /tmp/bij.sh; rm /tmp/bij.sh'
echo "TEKENBIJ DONE in $SECONDS s"
