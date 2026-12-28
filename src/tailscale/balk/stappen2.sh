sed '/^X=/,$d' /ts/balk/stappen.sh > /tmp/a.sh; . /tmp/a.sh; X=${BX:-817}
klik $X 13 1; foto 2-uit; klik 740 ${KY:-121} 2.5; foto 3-code; U=$(ts status | grep -oE "http://[^ ]*auth[^ ]*" | head -1); python3 -c "import urllib.request,sys;print(urllib.request.urlopen(sys.argv[1]).read())" "$U"; sleep 2.5
klik 660 112 .4; foto 6-kopie; echo "clipboard: $(als 'command -v xclip >/dev/null && xclip -o -selection clipboard || xsel -bo' 2>&1 | tail -1)"; sleep 1.5
klik 766 173 1.5; als 'xdotool mousemove 300 400'; sleep .6; foto 7-via; echo "exit node: $(ts status | grep -c 'exit node;')$(ts debug prefs | grep -E 'ExitNodeID|AllowLAN' | tr -d ' \n')"; klik 766 173 1.5; echo "direct again: $(ts debug prefs | grep -E 'ExitNodeID"' | tr -d ' \n')"
head -c 200000 /dev/urandom > "/home/anna/Mijn tekst.pdf"; klik 800 112 3; foto 9-kies; klik 383 151 .6; klik 735 495; sleep 3; foto 10-gestuurd; cmp "/home/anna/Mijn tekst.pdf" "/net/imac/in/Mijn tekst.pdf" && echo "arrived at the imac, equal"
sleep 3; klik $X 13 1; echo power-mac-g5 > /net/stuur; sleep 3; foto 8-ontvangen; ls -la /home/anna/Downloads | tail -1; echo power-mac-g5 > /net/stuur; sleep 2.5; ls /home/anna/Downloads
