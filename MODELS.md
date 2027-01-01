# Which Macs and which graphics cards

Six machines have really run AnodizedOS. Two are mine: a Power Mac G5 Dual Core 2.0 (Late 2005), with a Radeon X1900, a GeForce 6600 LE and a Radeon HD 5770; and a Quad 2.5 with a GeForce 6600, at half speed, because its cooling is worn out. Four are of other owners: a Quad 2.5 with a Quadro FX 4500, at full speed; a Dual Core 2.0 (Late 2005) with a GeForce 6600 LE and 16 GB of memory, installed on an external FireWire disk; a dual 2.0 of 2003 (PowerMac7,2) with a Radeon 9600; and a dual 2.0 (PowerMac7,3) with a GeForce FX 5200. For everything else this page says what the software contains, not what has been seen. **If you try one of the others, please report it**, also when it simply works: *Copy Summary* in *About This Mac* makes a short text to paste on MacRumors or in a mail; *Create Report* in the menu collects everything for when something is wrong.

## Macs
All of them have the same 64-bit processor family, and the kernel has the drivers for each: disks, network, sound, fans and processor speed.

| Mac | Model name | Bus for the card | Status |
|---|---|---|---|
| Power Mac G5, Late 2005 (Dual Core 2.0 / 2.3, Quad 2.5) | PowerMac11,2 | PCI Express | **tested** (Dual Core 2.0; Quad 2.5, at full speed when the cooling is good) |
| Power Mac G5, June 2003 (single 1.6 and 1.8, dual 2.0) | PowerMac7,2 | AGP | one report (dual 2.0, Boot ROM 5.0.7f0): works from the DVD; the installed disk starts after one setting, not yet from the Option screen |
| Power Mac G5, late 2003 to early 2005 (dual 1.8 to 2.7) | PowerMac7,3 (some 7,2) | AGP | one report (dual 2.0, 3 GB): it installs, and the installed disk starts |
| Power Mac G5, Late 2004 (single 1.8) | PowerMac9,1 | AGP | not tested |
| iMac G5, 2004 | PowerMac8,1 | built in | not tested |
| iMac G5, 2005 with ambient light sensor | PowerMac8,2 | built in | not tested |
| iMac G5, late 2005 with iSight | PowerMac12,1 | built in | not tested; the camera and the remote control are not looked at |
| Xserve G5 | RackMac3,1 | PCI, often no card at all | not tested; needs a card for the desktop, or use it over SSH |
| Power Mac G4, iMac G4, eMac, Mac mini G4, iBook, PowerBook | | | **no**: these are 32-bit |

**Starting from a USB stick** does not work on every G5 of before late 2005; that is the firmware of the Mac, not the stick. On the tested Mac the screen of the Option key (⌥) shows the disk and a DVD, but not the stick; the stick starts with Cmd+Option+O+F and `boot ud:2,\\:tbxi`. Does that not work either? Burn the ISO to a DVD and choose it with the Option key: that works on the tested Mac (with a DVD+RW), and every one of these Macs came with a drive that reads it.

**AirPort** does not work right after installing: the card needs a file from Broadcom that we may not pass on. Connect the Mac with a network cable once, open *First Steps*, press the button for the AirPort card and wait about a minute. That fetches the file and puts it in the right place; no restart needed. Before 1.1.29, or if you prefer to type: `sudo apt update && sudo apt install firmware-b43-installer`, then restart. The packages and the download were checked, a real AirPort card was not: the tested Mac has none. Please report how it goes.

**Memory:** 2 GB or more. Many early models came with 256 or 512 MB: add memory first.

**Listen to the fans.** On a Mac that has not been tested: do they become and stay loud, or does the Mac get hot while they stay silent? Switch it off and report it.

**A Quad** is cooled with liquid, and after twenty years that cooling is often worn out. AnodizedOS runs at full speed. Does yours get hot? This keeps it at half speed until the next restart: `sudo modprobe cpufreq_powersave`, then `echo powersave | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor`. On our Quad, with worn out cooling, all four cores then stayed below 80 °C under full load. At full speed it froze within seconds of heavy work, as it has done under Mac OS X too. A Quad with good cooling has not been tried. The meters in the bar show the temperature.

## Graphics cards
"3D" means the desktop, films and the browser are drawn by the card. Without it everything works, but slower.

| Card | Came with | Driver | What to expect |
|---|---|---|---|
| Radeon X1900 G5 Edition (R580) | sold separately, Late 2005 | radeon | **tested, 3D works** (a PC card flashed as the Mac one). The card has no BIOS that Linux can read; AnodizedOS brings its own free one. *About This Mac* calls the tested card Radeon X1950 XT, because the public PCI list gives that name to its number, 1002:7244 |
| Radeon 9600, 9600 Pro, 9600 XT, 9650 | AGP models | radeon | one report (Radeon 9600 with 64 MB, at 1680x1050): picture good, 3D on, but the desktop is slow as soon as Anode is open. Being looked into |
| Radeon 9800 Pro, 9800 XT | AGP models | radeon | the driver supports the chip but has no wiring table for this Mac card: the picture may come out on the wrong connector. Not tested |
| Radeon X800 XT | AGP models | radeon | the driver knows Apple's card by name. 3D should work, not tested |
| Radeon X850 XT | sold separately | radeon | as the 9800: chip supported, not tested |
| Radeon 9600 in the iMac G5 (2005), X600 in the iMac with iSight | built in | radeon | the iMac with iSight is known by name, the other is not. Not tested |
| Radeon HD 5770 | not sold for the G5; from a PC or a Mac Pro, fits Late 2005 only | radeon | **tested on one Dual Core 2.0 with one card, 3D works** (since 1.1.33), in the x16 slot and in slot 3. It decodes H.264 films up to 2048x1152. It shows nothing before Linux starts: no Option screen and no start menu. On a system that was updated to 1.1.33, open *Graphics Card* and choose *Prepare* before you take the old card out |
| GeForce 6600 LE, 6600 | Late 2005 | nouveau | **6600 LE tested, 3D works** (NV43, OpenGL 2.1), with repairs of our own. Slower than the X1900. Another owner had 1 picture a second or less in the Doom 3 demo; since 1.1.32 it loads in about 20 seconds instead of minutes, runs at around 10 pictures a second (1024x768, some advanced settings off), and the desktop is no longer slow afterwards. That is not the limit of the card: a third owner gets 25 to 30 with the same card in Mac OS X 10.5.8 (1024x768, High Quality). The 6600 is tested in a Quad at half speed: with 1.1.32 OpenArena runs at about 58 pictures a second at 1024x768, Doom 3 at 15 to 20 |
| GeForce 7800 GT, Quadro FX 4500 | Late 2005 | nouveau | same driver family as the 6600. **The FX 4500 works in another owner's Quad:** desktop, browser and YouTube, though films on the full screen stutter; nothing heard about 3D games yet. Wrong 3D pictures have been reported by others |
| GeForce 6800 GT / Ultra DDL | AGP models | nouveau | same driver family. Not tested |
| GeForce FX 5200 Ultra | AGP models, iMac G5 | nouveau | an old chip with little memory (64 MB): expect a plain desktop, no more. One report (FX 5200 in a PowerMac7,3): the installer works without safe graphics; the installed system came up in safe graphics, why is not known yet |
| Radeon 7000 and other PCI cards | Xserve | radeon | picture, no useful 3D |

**Two different connectors on the card?** Many cards of the AGP models have one DVI and one ADC, the connector of Apple's own displays of that time. Use DVI: others got no picture from ADC under Linux on these Macs. Not tested by us.

If a card does not work, choose **Safe graphics, if the screen stays black** in the start menu (hold the down arrow after the start sound): the plain screen that the Mac's own firmware leaves. Once AnodizedOS is on a disk, the next start after a failed one does this by itself; the stick and the DVD cannot remember it.
