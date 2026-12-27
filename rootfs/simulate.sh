A=/work/build/aptsim; mkdir -p $A/{state/lists/partial,cache/archives/partial}; touch $A/status
printf 'deb [trusted=yes] http://ftp.ports.debian.org/debian-ports %s main\n' sid unreleased > $A/sources.list
(cd /work/rootfs/extra-debs && dpkg-scanpackages -m . > Packages 2>/dev/null)
echo 'deb [trusted=yes] file:/work/rootfs/extra-debs ./' >> $A/sources.list
O="-o APT::Architecture=ppc64 -o APT::Architectures=ppc64 -o Dir::State=$A/state -o Dir::State::status=$A/status -o Dir::Cache=$A/cache -o Dir::Etc::sourcelist=$A/sources.list -o Dir::Etc::sourceparts=/dev/null -o APT::Install-Recommends=false -o APT::Sandbox::User=root"
apt-get $O update 2>&1 | tail -1
P=$(grep -v '^#' /work/rootfs/packages.list | tr '\n' ' '); [ -n "$NOFX" ] && P=${P/firefox /}
apt-get $O --print-uris -y install $P $EXTRA > /tmp/sim 2>&1 && awk '/^\x27http/{n++;s+=$3} END{print "OK " n " packages, " s/1e6 " MB"}' /tmp/sim || tail -8 /tmp/sim
