# ruimte.sh: (as root in the emulator VM) does the system ask for a saved memory that fits the swap space?
H=/usr/lib/systemd/system-sleep/anodizedos-ruimte; I=/sys/power/image_size; o=$(cat $I)
awk 'NR>1{print "swap", $3, "used", $4, "kB"}' /proc/swaps
echo 6800000000 > $I; $H pre hibernate; echo "16 GB of memory asks 6.8 GB -> $(cat $I)"
echo 6800000000 > $I; $H pre suspend; echo "ordinary sleep: untouched $(cat $I)"
echo 6800000000 > $I; $H post hibernate; echo "after waking: untouched $(cat $I)"
echo 800000000 > $I; $H pre hibernate; echo "small one stays: $(cat $I)"
echo $o > $I
