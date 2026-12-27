apt-get update -qq >/dev/null 2>&1
for p in $(sed -n '/apt-get install/,/apt-get clean/p' /c/Containerfile | tr '\\' ' ' | sed 's/.*--no-install-recommends//; s/&& apt-get clean//'); do apt-cache show $p >/dev/null 2>&1 || echo "MISSING $p"; done; echo checked
apt-cache policy qemu-system-data | sed -n 3p; apt-get install -y --no-install-recommends -qq apt-file >/dev/null 2>&1; apt-file update >/dev/null 2>&1; apt-file search openbios-ppc | head -3
