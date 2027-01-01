#!/usr/bin/python3
"""proef.py: the forum text on made-up Macs (folders and programs that imitate them), with a name, serial number and addresses in everything it could read: none of those may come out."""
import os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); M = H + "/../../overlay/usr/share/anodizedos"; fout = 0
GELUID = {"PowerMac7,3": " 0 [Snapper        ]: PMac Snapper - PowerMac Snapper\n                      PowerMac Snapper of piet\n",   # snd-powermac; SoundByLayout is what the late 2005 G5 says (seen on the real one)
          "PowerMac11,2": " 0 [SoundByLayout  ]: SoundByLayout - SoundByLayout\n                      SoundByLayout\n 1 [Jansen         ]: USB-Audio - Headset of Jansen\n                      Piet Headset at usb-0001:03:0b.1-1, full speed\n"}
GEHEIM = ["jansen", "piet", "zolder-g5", "CK5291ABCDE", "00:0a:95:aa:bb:cc", "000a95aabbcc", "192.168.7.31", "Fotos-van-oma"]
def mac(naam, model, kaart, cmdline, mounts, wf, glx, stuk, drie_d, wil):
    global fout
    with tempfile.TemporaryDirectory() as d:
        def f(p, x): os.makedirs(os.path.dirname(d + p), exist_ok=True); open(d + p, "w").write(x)
        f("/proc/device-tree/model", model + "\0"); f("/proc/device-tree/serial-number", "CK5291ABCDE"); f("/proc/cmdline", cmdline); f("/proc/mounts", mounts); f("/etc/os-release", 'VERSION_ID="1.1"\n'); f("/etc/hostname", "zolder-g5"); f("/proc/device-tree/rom@0,ff800000/boot-rom@fff00000/model", "Apple PowerMac7,3 5.1.8f7 BootROM built on 06/09/04 at 13:55:09\0")
        f("/var/lib/anodizedos/gpu.log", "2026-12-30 11:43:56 safe graphics chosen in the boot menu\n2026-12-30 11:44:01 nouveau failed to load\nUSER piet@zolder-g5\n")
        for k, w in (("enx000a95aabbcc", 0), ("wlx00:0a:95:aa:bb:cc", 1)):
            if drie_d: f(f"/sys/class/net/{k}/device/x", ""); f(f"/sys/class/net/{k}/operstate", "down" if w else "up"); f(f"/sys/class/net/{k}/address", "00:0a:95:aa:bb:cc"); w and os.makedirs(d + f"/sys/class/net/{k}/wireless")
        f("/proc/asound/cards", GELUID.get(model, "--- no soundcards ---\n")); f("/sys/bus/drv/%s/x" % ("radeon" if drie_d else "ofdrm"), ""); os.makedirs(d + "/sys/class/drm/card0/device"); os.makedirs(d + "/sys/class/drm/card0-DVI-I-1"); os.symlink(d + "/sys/bus/drv/" + ("radeon" if drie_d else "ofdrm"), d + "/sys/class/drm/card0/device/driver")
        for k, v in wf.items(): f("/sys/devices/platform/windfarm.0/" + k, v)
        for p, x in (("lspci", kaart), ("glxinfo", glx), ("systemctl", stuk), ("dpkg-query", "1.1.30"), ("xrandr", "Screen 0: minimum 320 x 200\nDVI-0 connected primary 1280x1024+0+0 (normal left inverted) 376mm x 301mm\nDIN disconnected (normal)")):
            f("/bin/" + p, "#!/bin/sh\ncat <<'Z'\n" + x + "\nZ\n"); os.chmod(d + "/bin/" + p, 0o755)
        u = subprocess.run([sys.executable, "-B", "-c", f"import sys; sys.path.insert(0, {M!r}); import forumtekst; print(forumtekst.tekst({naam!r}, '2 × 2.0 GHz PowerPC G5', '8 GB', {drie_d}))"], capture_output=True, text=True, env={"PATH": d + "/bin:/usr/bin", "ANODIZEDOS_WORTEL": d, "USER": "piet", "HOME": "/home/piet"})
    print(u.stdout + u.stderr); mis = [w for w in wil if w not in u.stdout] + ["LEAK: " + g for g in GEHEIM if g.lower() in u.stdout.lower()] + (["error"] if u.returncode else [])
    print("ok" if not mis else "FAIL " + repr(mis), "\n" + "-" * 60); fout |= bool(mis)
mac("Power Mac G5", "PowerMac7,3", "0000:f0:10.0 VGA compatible controller [0300]: Advanced Micro Devices, Inc. [AMD/ATI] RV350 [Radeon 9550/9600/X1050 Series] [1002:4150]\n0001:03:0f.0 Ethernet controller [0200]: Apple Inc. K2 GMAC (Sun GEM) [106b:004c] 00:0a:95:aa:bb:cc",
    "BOOT_IMAGE=/live/vmlinux boot=live quiet", "/dev/sr0 /run/live/medium iso9660 ro 0 0", {"cpu-diode-temp-0": "51.312", "cpu-diode-temp-1": "48.900", "cpu-amb-temp-0": "61.0", "cpu-front-fan-0": "497 RPM", "slots-fan": "1560 RPM", "hd-temp": "24.0", "cpu-voltage-0": "1.1"}, "    Video memory: 64MB", "", True,
    ["AnodizedOS 1.1.30, kernel ", ", started from: DVD", "PowerMac7,3", "Radeon 9550/9600/X1050 Series (1002:4150), 64 MB | 3D: on", "Temperature: 51 °C | Fans: 2, 500 to 1560 rpm", "Failed services: 0", "What works: \nWhat doesn't: ", "Boot ROM 5.1.8f7", "Driver: radeon\n", "Screen: 1280x1024 on DVI-0", "Sound: built-in | Network cable: connected | Wi-Fi: not connected"])
mac("iMac G5", "PowerMac8,1", "0000:f0:10.0 VGA compatible controller [0300]: NVIDIA Corporation NV34M [GeForce FX Go5200] [10de:0329] (rev a1)\n0001:02:0b.0 Network controller [0280]: Broadcom Inc. BCM4306 [14e4:4320]", "boot=live", "/dev/sdb2 /run/live/medium ext4 ro 0 0", {}, "    Video memory: 7900MB",
    "home-piet-Fotos-van-oma.mount loaded failed failed /home/piet/Fotos-van-oma\nuser@1000.service loaded failed failed x\nbluetooth.service loaded failed failed Bluetooth van jansen", False,
    ["Sound: none found", "started from: USB stick", "GeForce FX Go5200 (10de:0329) | 3D: off", "Temperature: not measured | Fans: not measured", "Failed services: 3 (bluetooth)\nGraphics log: safe graphics chosen in the boot menu; nouveau failed to load\n\nWhat works", "Driver: ofdrm\n", "Sound: none found | Network cable: no port found | Wi-Fi: card found, not in use"])
mac("Power Mac G5", "PowerMac11,2", "0000:0a:00.0 VGA compatible controller [0300]: Advanced Micro Devices, Inc. [AMD/ATI] R600 [1002:9400]\n0000:0b:00.0 Display controller [0380]: NVIDIA Corporation NV43 [GeForce 6600 LE] [10de:0142] (rev a2)", "root=UUID=1cd1b942 quiet", "/dev/sda3 / ext4 rw 0 0", {"cpu-temp-0": "33.4", "a-fan": "1000 RPM"}, "", "", True,
    ["Sound: built-in + USB device | Network", "started from: disk", "R600 (1002:9400) + GeForce 6600 LE (10de:0142) | 3D: on", "Fans: 1, 1000 rpm"])
sys.exit(fout)
