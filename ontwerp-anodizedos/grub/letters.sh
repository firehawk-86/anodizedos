# letters.sh FONTFOLDER: the letters of the boot menu (Inter and JetBrains Mono, both OFL; the same fonts are in the system), only plain characters. In a container with grub-mkfont.
set -e; O=/work/overlay/usr/share/anodizedos/opstartmenu; F="-r 0x20-0x7e"
grub-mkfont $F -s 20 -n Inter -o $O/i20.pf2 $1/Inter-Regular.otf; grub-mkfont $F -s 24 -n InterM -o $O/m24.pf2 $1/Inter-Medium.otf; grub-mkfont $F -s 14 -n JetMono -o $O/j14.pf2 $1/JetBrainsMono-Regular.ttf
for i in $O/*.pf2; do strings $i | sed -n 2,3p | tr '\n' ' '; done
