#!/bin/sh
# vergelijk.sh [ROUNDS] [FOLDER]: the same measurements on Mac OS X 10.5 and on
# AnodizedOS. Plain sh (Leopard has bash 3.2 and BSD tools). Needs maat.c or a
# ready program ./maat next to it. Prints
#     round <tab> name <tab> value <tab> unit <tab> hoog|laag
# and lines with # about the computer. Works in a folder of its own on the disk
# (about 600 MB for a moment) and removes it afterwards; changes nothing else.
# Without a password. DEEL="rust werk greep" = which parts; RUST=30 seconds.
LC_ALL=C; export LC_ALL; PATH=/usr/bin:/bin:/usr/sbin:/sbin:/usr/local/bin; export PATH
RONDES=${1:-3}; HIER=$(cd "$(dirname "$0")" && pwd); BASIS=${2:-$HOME}; DEEL=${DEEL:-rust werk greep}; RUST=${RUST:-30}; OS=$(uname -s)
vrij=$(df -k "$BASIS" | awk 'END{print int($(NF-2)/1024)}'); [ "$vrij" -gt 1500 ] || { echo "too little room in $BASIS: $vrij MB" >&2; exit 1; }
W=$(mktemp -d "$BASIS/vergelijk.XXXXXX") || exit 1; trap 'rm -rf "$W"' 0; trap 'exit 1' 1 2 15
warm() {	# temperature and fans, one number each
	if [ "$OS" = Darwin ]; then
		if [ -x /usr/local/bin/g5temps ]; then g5temps 2>/dev/null | sed 's/^/# g5temps: /'
		else ioreg -w0 -l -c IOHWSensor 2>/dev/null | awk -F= '/"location"/{l=$2} /"current-value"/{v=$2/65536; if(v>0) printf "# sensor:%s %.1f\n", l, v}'; fi
	else
		for f in /sys/devices/platform/windfarm*/*temp* /sys/devices/platform/windfarm*/*fan*; do [ -f "$f" ] && echo "# sensor: $(basename "$f") $(cat "$f" 2>/dev/null)"; done
	fi; }
# --- the program: 64 bits on both; on Leopard also 32 bits, because most programs there are
M=$W/maat; M32=
VLAG="-O2 -fno-tree-vectorize -mcpu=970 -maltivec"
if [ "$OS" = Darwin ]; then
	for c in /opt/gcc-10.3.0/bin/gcc /usr/local/bin/gcc-10.3 /usr/bin/gcc-4.2 /usr/bin/gcc; do
		[ -x $c ] || continue
		$c $VLAG -m32 "$HIER/maat.c" -o "$W/maat32" -lpthread -lm 2>"$W/fout" && M32=$W/maat32 || { rm -f "$W/maat32"; continue; }
		$c $VLAG -m64 "$HIER/maat.c" -o "$M" -lpthread -lm 2>>"$W/fout" || { rm -f "$M"; M=$W/maat32; }
		CC=$c; break
	done
	[ -n "$CC" ] || { echo "no compiler made the program:" >&2; cat "$W/fout" >&2; exit 1; }
elif [ -x "$HIER/maat" ]; then cp "$HIER/maat" "$M"; CC="built on the PC"
else gcc $VLAG "$HIER/maat.c" -o "$M" -lpthread -lm || exit 1; CC=gcc; fi
"$M" proef >/dev/null || { echo "the program computes wrong" >&2; exit 1; }
# --- the computer
echo "# date: $(date '+%Y-%m-%d %H:%M:%S')"
if [ "$OS" = Darwin ]; then
	echo "# system: $(sw_vers -productName) $(sw_vers -productVersion) $(sw_vers -buildVersion), $(uname -r)"
	echo "# computer: $(sysctl -n hw.model), $(sysctl -n hw.ncpu) x $(($(sysctl -n hw.cpufrequency)/1000000)) MHz, $(($(sysctl -n hw.memsize)/1048576)) MB"
	system_profiler SPDisplaysDataType SPSerialATADataType 2>/dev/null | awk -F': *' '/Chipset Model|VRAM|Resolution|Quartz Extreme|Core Image| Model:/{gsub(/^ +/,"",$1); print "# " $1 ": " $2}'
else
	. /etc/os-release; echo "# system: $PRETTY_NAME, $(uname -r)"
	echo "# computer: $(tr -d '\0' </proc/device-tree/model 2>/dev/null), $(getconf _NPROCESSORS_ONLN) x $(awk '/^clock/{print $3; exit}' /proc/cpuinfo), $(awk '/^MemTotal/{print int($2/1024)}' /proc/meminfo) MB"
	echo "# governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null)"
	lspci 2>/dev/null | awk '/VGA|Display|3D/{sub(/^[^ ]+ /,""); print "# card: " $0}'
	cat /sys/block/sd*/device/model 2>/dev/null | sed 's/^/# disk: /'
fi
echo "# program: $CC, $([ "$M" = "$W/maat32" ] && echo 32 || echo 64) bits; $(gzip --version 2>&1 | head -1); $(tar --version 2>&1 | head -1)"
echo "# up: $(uptime | sed 's/^ *//')"
R=1
while [ "$R" -le "$RONDES" ]; do
	{ case " $DEEL " in *" rust "*) sleep 5; warm | sed "s/^#/# rest $R/"; "$M" rust "$RUST";; esac
	case " $DEEL " in *" werk "*)
		"$M" rekenen; [ -n "$M32" ] && [ "$M" != "$M32" ] && "$M32" rekenen | sed 's/^rekenen/rekenen32/'
		"$M" systeem; mkdir "$W/bron" "$W/uit"; "$M" vul "$W/bron"
		[ "$R" = 1 ] && echo "# test files: $(cat "$W"/bron/* | cksum)"
		( cd "$W" || exit 1
		"$M" tijd inpakken-gzip 'tar cf - bron | gzip -6 > a.tgz'; "$M" tijd uitpakken-gzip 'gzip -dc a.tgz | tar xf - -C uit'
		"$M" tijd inpakken-bzip2 'tar cf - bron | bzip2 -9 > a.tbz'; "$M" tijd uitpakken-bzip2 'bzip2 -dc a.tbz > /dev/null'
		"$M" tijd map-kopieren 'cp -R bron kopie && sync'; "$M" tijd tekst-sorteren 'cat bron/tekst0*.txt | sort > gesorteerd' )
		"$M" klein "$W"; "$M" schijf "$W"; warm | sed "s/^#/# after work $R/"
		rm -rf "$W/bron" "$W/uit" "$W/kopie" "$W"/a.t?z "$W/gesorteerd"; sync;;
	esac; } | awk -v r="$R" '/^#/{print; next} {print r "\t" $0}'
	R=$((R+1))
done
# once, at the very end: the disk may have to work after it
case " $DEEL " in *" greep "*) "$M" greep | awk '{print "1\t" $0}';; esac
echo "# done: $(date '+%H:%M:%S')"
