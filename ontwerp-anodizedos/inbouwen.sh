#!/bin/bash
# inbouwen.sh: make the look again and put it into the system: overlay/ (logo, wallpapers, boot screen, terminal logo) and build/themeout/ (icon themes, blue of the windows).
# Run it after a change in this folder, before build-all.sh. Takes a few seconds; starts nothing.
set -e; H=$(dirname "$(readlink -f "$0")"); cd "$H/.."; O=overlay/usr/share; T=build/themeout
python3 $H/maak-thema.py $T/icons $T/icons | cut -c1-60
N=$(mktemp -d); python3 src/bureau/thema/kleur.py src/bureau/thema/themes $N; podman unshare cp -r $N/. $T/themes/; rm -rf $N   # source = the lighter themes of src/bureau/thema/lichter.py; the folder belongs to the container's user
I=$O/icons/hicolor/scalable/apps; cp $H/uit/logo/anodizedos-licht.svg $I/anodizedos.svg; cp $H/uit/logo/anodizedos-symbolic.svg $I/anodizedos-symbolic.svg
cp $H/uit/achtergrond/Perforated*.jpg $O/backgrounds/anodizedos/; ln -sfn anodizedos/Close-Up-Light.jpg $O/backgrounds/anodizedos-licht.jpg; ln -sfn anodizedos/Close-Up-Dark.jpg $O/backgrounds/anodizedos-donker.jpg   # Close-Up and the other rendered ones: ruimte/bewaar.py
cp $H/uit/plymouth/* $O/plymouth/themes/anodizedos/
python3 $H/terminal.py write >/dev/null   # logo of the terminal; the settings of fastfetch are edited by hand in overlay/
