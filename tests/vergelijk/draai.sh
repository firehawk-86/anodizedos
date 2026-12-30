#!/bin/bash
# draai.sh leopard|anodizedos [ROUNDS]: run vergelijk.sh on the real G5, result in build/meting/vergelijk/.
# leopard goes through a computer whose key is already on that SSD, so nothing has to be added (build/leopard.adres: user@address, and the name
# that computer has for the G5), and needs LEOPARD=JA:
# it puts about 600 MB in ~/vergelijk.* on the Leopard SSD for some minutes and removes it - only after the owner's yes.
cd ~/Work/poweros; U=build/meting/vergelijk; mkdir -p $U; W=$1; R=${2:-3}; F=$U/$W-$(date +%m%d-%H%M).tsv; read -r VIA NAAR < build/leopard.adres 2>/dev/null; L="ssh -o BatchMode=yes -o ControlPath=$HOME/.ssh/lenovo.sock $VIA"
stuur() { tar cf - -C tests/vergelijk vergelijk.sh maat.c "$@"; }; K="D=\$(mktemp -d ~/vg.XXXXXX) && cd \$D && tar xf - && sh vergelijk.sh $R; c=\$?; cd; rm -rf \$D; exit \$c"
case $W in
anodizedos) [ -x tests/run/maat ] || { echo "build tests/run/maat first"; exit 1; }; tests/g5ssh 'test -d /usr/share/anodizedos' || { echo "the G5 does not run AnodizedOS now"; exit 1; }
	stuur -C ../run maat | tests/g5ssh "$K" > $F 2> $F.fout;;
leopard) [ "$LEOPARD" = JA ] || { echo "needs the owner's yes (LEOPARD=JA)"; exit 1; }; $L "ssh -o BatchMode=yes $NAAR uname -s" | grep -q Darwin || { echo "no Leopard behind $VIA"; exit 1; }
	stuur | $L "ssh -o BatchMode=yes $NAAR '$K'" > $F 2> $F.fout;;
*) echo "draai.sh leopard|anodizedos [ROUNDS]"; exit 1;;
esac
echo "code $?, $(grep -vc '^#' $F) numbers in $F"; [ -s $F.fout ] && head -5 $F.fout || rm -f $F.fout
