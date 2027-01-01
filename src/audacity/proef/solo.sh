# first play after opening Audacity, with new memory filled with rubbish on purpose: how loud are the first blocks?
sed -i 's/seq 1 60/seq 1 300/; s/grep -q Welcome/grep -q "Audacity!"/; s/"Welcome to Audacity"/"Audacity!"/' /tmp/aud/omgeving.sh; . /tmp/aud/omgeving.sh; pkill -x audacity; sleep 1; mkdir -p cfg/audacity data state cache; proef
if [ ! -f klaar ]; then rm -rf cfg/audacity/*; printf 'NewPrefsInitialized=1\n' > $C; audacity >/dev/null 2>&1 & for i in $(seq 1 90); do grep -q "^mod-script-pipe=" $C 2>/dev/null && break; sleep 1; done; sleep 3; pkill -x audacity; sleep 2; touch klaar; fi
schoon; grep -c "^mod-script-pipe=1$" $C; rm -f blokjes.txt
export LD_PRELOAD=/tmp/aud/proef.so MALLOC_PERTURB_=165; open; unset LD_PRELOAD MALLOC_PERTURB_
python3 tijd.py "Import2: Filename=$D/kort.flac" | tail -1
for r in 1 2; do echo "== play $r" >> blokjes.txt; timeout 30 python3 tijd.py "SelectTime: Start=1 End=3" "DefaultPlayStop:" | tail -1; sleep 7; done; pkill -x audacity; echo KLAAR
