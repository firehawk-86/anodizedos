<p align="center"><img src="schermen/logo.svg" width="112" alt="The AnodizedOS logo: a folded metal A"></p>
<h1 align="center">AnodizedOS</h1>
<p align="center">A modern desktop system for the Power Mac G5, <b>based on Debian Linux</b>.<br>Current programs, 3D on a Radeon X1900, Radeon HD 5770 or GeForce 6600 LE, and an installer that asks one question at a time.</p>
<p align="center"><a href="#try-it"><b>Try it</b></a> &nbsp;·&nbsp; <a href="https://anodizedos.github.io/">Website</a> &nbsp;·&nbsp; <a href="#will-it-run-on-my-mac">Will it run on my Mac?</a> &nbsp;·&nbsp; <a href="#what-is-different-from-plain-debian">What is different</a> &nbsp;·&nbsp; <a href="https://github.com/firehawk-86/anodizedos/issues">Report a problem</a></p>

<picture>
<source media="(prefers-color-scheme: light)" srcset="schermen/bureau-licht.jpg">
<img src="schermen/bureau.jpg" alt="The AnodizedOS desktop on a real Power Mac G5: the browser Anode and About This Mac, with the cat and the red panda of this Mac as the wallpaper, the menu bar with meters, and the dock">
</picture>

> [!NOTE]
> **Test version.** Made for one machine and tested on it: a Power Mac G5 Dual Core 2.0 (PowerMac11,2), with a Radeon X1900, with a Radeon HD 5770 from a PC, and with the GeForce 6600 LE that Apple put in it. It has also run on a Quad 2.5. Other G5s may work; please [report what happens](https://github.com/firehawk-86/anodizedos/issues), also when it simply works.
>
> **Mainly built by an AI, steered and tested by me.** Claude, the AI model of Anthropic, wrote most of the code. I ([firehawk-86](https://github.com/firehawk-86)) thought up AnodizedOS, decide what goes in and try it on my own G5. [How it was made](#how-it-was-made) says who did what, and what nobody has checked.

## See it run
https://github.com/user-attachments/assets/554684ae-ccc6-4064-bfec-c3eaced052a5

**[Watch it in 4K on YouTube](https://youtu.be/WWYDD7dDRWc)**

<sub>90 seconds. Every screen was recorded on the real G5 by the machine itself, which slows it down a little. Music and figures made with AI. The film in it is <a href="https://studio.blender.org/projects/spring/">Spring</a>, (CC) Blender Foundation | studio.blender.org, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Photo of the G5: Bernie Kohl, CC0.</sub>

<details>
<summary><b>The same G5, filmed with a phone</b>: the start with its chime, the desktop, Anode, Cathode and the meters</summary>

https://github.com/user-attachments/assets/fc6b2e8b-5d51-49ee-8c68-c8818fe4be99

[In 4K on YouTube](https://youtu.be/dLYnHhdyLkY). 83 seconds, a little grainy; parts that play faster say so on screen.
</details>

## What you get
- **Programs for every day:** Anode (a current web browser, built from Firefox 153 ESR, with uBlock Origin), LibreOffice, GIMP, VLC, mpv, Gapless for music, a PDF reader, and a terminal with btop and fastfetch
- ***Cathode*, YouTube without the website:** our own program to search, follow channels and watch in one window
- ***Programs and Updates*:** add programs from Debian, and bring the whole system up to date
- ***Backups* (Back In Time):** only what changed takes room, and every day can be opened
- **Your own look:** light or dark, four screensavers of our own, and a lock that follows five minutes later. *First Steps* asks for your choices after installing
- **15 languages** for the desktop and most programs. Our own windows, Help, Anode and LibreOffice are in English and Dutch only
- **Meters, if you want them:** processor, memory, graphics card (ATI up to the X1950, in btop too; NVIDIA since 1.0.26), temperature, fans, network and the weather in the bar
- **Sound where you want it:** speakers, headphones, line out or the optical output, chosen by name in the bar
- **Messages you can read back:** a bell in the bar keeps the last ones, with their whole text and the time. A click opens the program that sent it
- **The G5 family:** a figure for your processor and one for your graphics card, in *About This Mac*, in the terminal and as a wallpaper. One switch turns them off
- **Network:** folders over SMB and NFS, printing, and remote login (SSH), which stays off until you switch it on, in the installer or later in *First Steps*. Tailscale, to reach your own computers from anywhere, is one click away in *Programs and Updates*

Everything runs natively on the 64-bit PowerPC processor. Video, the browser and the desktop use AltiVec, its unit for doing many sums at once.

<table>
<tr>
<td width="50%"><img src="schermen/cathode.jpg" alt="Cathode plays a film from YouTube in its own window, in 1080p"><br><b>Cathode</b></td>
<td width="50%"><img src="schermen/meters.jpg" alt="The meters in the bar, opened while a film plays: both processors, the graphics card, memory, network, temperatures and fans"><br><b>Meters in the bar</b></td>
</tr>
<tr>
<td width="50%"><img src="schermen/eerste-stappen.jpg" alt="First Steps: choose light or dark, meters, weather, screensaver and remote login"><br><b>First Steps</b></td>
<td width="50%"><img src="schermen/programmas-raster.jpg" alt="All programs in a grid with a search field"><br><b>Programs</b></td>
</tr>
</table>

<sub>The screenshots were made on the real G5, except First Steps, which comes from an emulated one. The page shown in the browser Anode is the article <a href="https://en.wikipedia.org/wiki/Power_Mac_G5">Power Mac G5</a> on Wikipedia (text <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, photo by <a href="https://commons.wikimedia.org/wiki/File:Apple_Power_Macintosh_G5_Late_2005_02.jpg">Bernie Kohl</a>, CC0). The film is <a href="https://studio.blender.org/projects/spring/">Spring</a>, (CC) Blender Foundation | studio.blender.org (<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>).</sub>

<p align="center"><img src="schermen/g5-familie.jpg" alt="Poster of the G5 family: thirteen samurai animals in Power Mac armour, four for the processors and nine for the graphics cards"></p>

<details>
<summary><b>Which one is yours?</b></summary>

| Processor | Figure |
|---|---|
| One processor | kitten |
| Two processors | two cats, brothers |
| Dual Core | cat |
| Quad | bear |

| Graphics card | Figure |
|---|---|
| GeForce FX 5200 | tortoise |
| GeForce 6600 | tanuki |
| GeForce 6800 | frog |
| GeForce 7800 | crocodile |
| Quadro FX 4500 | beetle |
| Radeon 9600, X600 | squirrel |
| Radeon 9700, 9800 | rooster |
| Radeon X800, X850 | fox |
| Radeon X1800, X1900, X1950 | red panda |
| Radeon HD 5770 | wolf |

Seen on real Macs so far: the Dual Core with a Radeon X1900 or an HD 5770, and the Quad with a GeForce 6600. Do you get the wrong one, or none? Please [tell us](https://github.com/firehawk-86/anodizedos/issues), with the name of your card.

</details>

## What is different from plain Debian
Debian runs on a G5, but is not tuned for one. These are our main changes, measured on a Dual Core 2.0 with a Radeon X1900.

| | Without our changes | AnodizedOS |
|---|---|---|
| JavaScript in the browser (our own test, less is better) | 1485 ms | **194 ms** |
| Film in 1080p, H.264 at 12 Mbit/s, in mpv | 16 pictures a second | **over 40** |
| Drawing on the screen in *Safe graphics* | 48 MB/s | **1533 MB/s** |
| Moving the mouse over the dock | 78% of one processor | **29%** |

![A Power Mac G5 from 2005 with AnodizedOS on its screen](schermen/g5-echt.jpg)
*Made and measured on this one: a Power Mac G5 from late 2005, with its side open.*

<details>
<summary><b>Kernel and graphics:</b> 3D on a card that Linux could not use</summary>

- **3D on the Radeon X1900 for the Mac.** Apple's firmware never starts the 3D part of this card, and the card has no tables that Linux can read. Our kernel does the first. For the second we wrote a free video BIOS from AMD's public documents. Nothing is written to the card.
- **Doom 3 runs** at 1920x1200, at high quality with shadows: about 41 pictures a second while walking through the demo and 28 standing still, on my X1950 XT. The coloured noise that some textures had before 1.1.28 is gone. *Programs and Updates* installs the game and fetches the free demo, or takes over the game you own.
- **A flashed X1950 XT gets all of its memory back** (since 1.1.28). A PC card with a Mac ROM ran with 256 MB; now it gets its 512 MB. The memory is tested at every start, and after a start that does not reach the desktop this is switched off. The settings come from AMD's public documents and our own measurements; nothing is written to the card. Tried on one card so far. The clocks stay at those of the Mac ROM (503 and 600 MHz).
- **That card can also run faster** (since 1.1.29, off by default): 574 MHz with the memory at 900. Doom 3 then goes from 41 to 47 pictures a second while walking. It is off because one card is not much proof. To try it, put `options radeon x1950=1` in `/etc/modprobe.d/x1950.conf` and restart. If a start does not reach the desktop, the clocks of the ROM come back by themselves. Since 1.1.30 that takes two failed starts, and a quick restart from the menu does not count as one. To try again, remove `/var/lib/anodizedos/x1950-uit` and restart.
- **Hibernation, to try out** (since 1.1.29, off by default): a switch in *First Steps* puts *Hibernate* in the A menu. It keeps everything that is open on the disk and switches the Mac off; the power button brings it back. Tried on one Mac, with a Radeon X1950 XT and with a GeForce 6600 LE. Save your work before the first time.
- **3D on a Radeon HD 5770 made for a PC** (since 1.1.33), in a G5 of late 2005: Linux drew wrong colours with it on a PowerPC, and in the x16 slot it stopped the Mac. Both are repaired. The card also decodes H.264 films itself, up to 2048x1152: 1080p takes 5 to 8% of both processors. Tried on one Mac with one card. It shows nothing before Linux starts, so keep the card of the Mac for the start menu, and read [MODELS.md](MODELS.md) before you swap.
- **The fan of the X1900 follows the temperature** of the card, where it would otherwise run at full speed: about 2000 turns a minute at rest, 2900 after four minutes of 3D (58 °C).
- *Safe graphics* has the right colours and is fast. Linux took these cards for a much older kind.
- **Films without tearing on the GeForce 6600 LE**, also on the full screen: two repairs of ours, in the kernel and in the graphics driver. Since 1.0.26 the stripes at the start and at the login screen are gone too.
- **Starting or ending a 3D program on a GeForce no longer stops the desktop for good** (since 1.1.32): 360 of 360 tries went well on a GeForce 6600 in a Quad. After a full-screen program, the screensaver or another screen size the picture comes back too.
- **3D on the GeForce 6600 is faster** (since 1.1.32): the card fetches its own drawing data, and some games, like OpenArena and Doom 3, can use the second processor. OpenArena at 640x400 went from 43 to 77 pictures a second. Doom 3 is still slow with it.
- Programs that use 3D no longer open an empty window or swap their colours, and need about 50 MB less memory each.
- The kernel leaves out what a G5 has no use for. Once Linux itself starts, the desktop is there in about 20 seconds, from a USB stick.
- A USB device that does not answer no longer holds up the start. The USB part of an Apple Cinema display did that now and then on my G5: 45 seconds before, 17 after (seen once each).

![The screen of the real G5: About This Mac, More Info and btop](schermen/g5-scherm.jpg)
*On the real G5: 3D on, 543 MB of memory in use with three windows open, 43 °C.*

</details>

<details>
<summary><b>Anode, the browser:</b> JavaScript over seven times as fast</summary>

- A JIT compiler, which turns JavaScript and WebAssembly into real machine code. Firefox itself does not have one for this processor. That is the work of runlevel5 and others; we built it in and repaired what was left.
- Video and pages are drawn with AltiVec, and films are unpacked on four threads.
- Warnings for dangerous websites work again: the lists were refused on this processor.
- Trained with a recording of real use, which builds pages about 30% faster.

</details>

<details>
<summary><b>Films and music:</b> 1080p in mpv, YouTube in Cathode</summary>

- Debian builds the video library FFmpeg for this processor without AltiVec. Ours has it, with the patches of PowerVLC and three of our own. mpv, VLC and Anode all use it. A film in 720p takes about half of one of the two processors in mpv.
- **Even movement on a Radeon X1900 or X1950** (since 1.1.31): mpv keeps step with the screen. Of the pictures of a 1080p film, 3 to 8 in 100 stayed a moment too long or too short before; now fewer than 1 in 100.
- **Cathode plays YouTube without its website**, which keeps both processors busy before a film even starts. Cathode asks YouTube for the films and lets mpv play them in its own window, with the comments beside the film. On the full screen, with a GeForce 6600 LE: 1080p at 24 pictures a second used 48% of both processors, with no picture left out in a test of 14 seconds. 720p used 18%.
- From the browser, a button left of the star plays the YouTube page you are on in mpv. YouTube's scripts got no answer on this processor before.
- The volume control works on the optical output too. Choose *Optical* in the bar to use it: *Automatic* means the speaker, or what you plug in.

</details>

<details>
<summary><b>Desktop:</b> type in a new window at once, light to dark in a second</summary>

- Hold Option while the Mac starts, and the disk with AnodizedOS shows our own A.
- **AnodizedOS on a second disk, next to Mac OS X:** a new start line (since 1.1.32) repairs a Mac where it did not start. Installed before that? See *Two hard disks* in Help.
- The eject key of the keyboard opens and closes the drive.
- **CDs and DVDs that were made only for the Mac open on the desktop** (since 1.1.32), always read-only. Linux did not see anything on them before. Some discs in the older format, from the time of Mac OS 9 and before, showed an icon but did not open until 1.1.33.
- **Print Screen, or F13 on an Apple keyboard, takes a picture of the screen** (since 1.1.32): a part, a window or everything. It is saved and on the clipboard at once. ⌘ ⇧ 4 and ⌘ ⇧ 3 work as on a Mac.
- You can type in a new window at once. Before, you often had to click it first, because the window manager misread its time.
- Changing between light and dark takes about 1 second instead of 3, with a soft transition. The first time after a start it takes a little longer.
- The dock and the toolkit under the programs are lighter: Settings and Terminal open a quarter faster.
- **Anode opens in about 5 seconds the first time after a start, Writer in 2.5** (since 1.1.30; it was 7 and 5). While the login screen waits, the Mac already reads them into memory. Most other programs open 8 to 16% faster than in 1.1.29. Measured with an SSD.
- **A firewall** (since 1.1.30): on in a new installation, off after an update from before 1.1.30. The switch is in *Settings* > *Firewall* (since 1.1.31) and in *First Steps*. Remote login, Tailscale and finding other computers on your network keep working.

</details>

All changes and their patches: [BUILDING.md](BUILDING.md).

## Will it run on my Mac?
| Mac | Status |
|---|---|
| Power Mac G5 Dual Core 2.0 (PowerMac11,2) | **Tested** |
| Power Mac G5 Quad 2.5 (PowerMac11,2) | **Works**, at full speed too when the cooling is good: another owner showed that. Mine only manages half speed, its liquid cooling is worn out |
| Power Mac G5 of 2003, dual 2.0 (PowerMac7,2) | Works for one owner, from the DVD and from its own disk |
| Power Mac G5 dual 2.0 (PowerMac7,3) | It installs and starts for one owner |
| Other Power Mac G5, iMac G5, Xserve G5 | Not tested, the drivers are there |
| Power Mac G4, iBook, PowerBook | **No**, they are 32-bit |

| Graphics card | Status |
|---|---|
| Radeon X1900 for the Mac, or a PC card flashed as one | **Tested** on a flashed X1950 XT, 3D works without extra files |
| Radeon HD 5770, made for a PC | **Tested**, 3D works in a G5 of late 2005 (since 1.1.33). No picture before AnodizedOS itself starts |
| GeForce 6600 LE, Apple's own card for this Mac | **Tested**, 3D works, with repairs of our own. Another owner gets around 10 pictures a second in Doom 3 (1024x768, some settings off) since 1.1.32. Mac OS X is faster there: 25 to 30 |
| Radeon 9600 (64 MB, the card of the first G5) | Picture good and 3D on for one owner, but the desktop is slow. Being looked into |
| Radeon 9800, X600, X800 | Not tested, the driver supports them |
| GeForce 6600 | **Works**, 3D too, tested in the Quad. Heavy games like Doom 3 are slow |
| Quadro FX 4500 | **Works** in another owner's Quad: desktop, browser and YouTube. Films on the full screen stutter, 3D games not heard of yet |
| GeForce 6800, 7800 GT | Not tested, same driver as the 6600 LE |
| GeForce FX 5200 | The installer works for one owner. The rest is not known yet |
| Other NVIDIA cards | Not tested, the open driver is known to be weak on these Macs |

You need 2 GB of memory (4 GB or more is better) and, to install, a disk of at least 14 GB. Every model and card, one by one: [MODELS.md](MODELS.md).

<sub>The tested card is a Sapphire Radeon X1950 XT for the PC (1002:7244) with a Mac ROM.</sub>

## Try it
1. Download the stick image (`…-usb.img`) from [**Releases**](https://github.com/firehawk-86/anodizedos/releases) and check it: `sha256sum -c --ignore-missing SHA256SUMS`. (How to check that it really comes from us: [below](#check-the-signature).)
2. Write it to a USB stick of 4 GB or more. **This erases the stick.** Use balenaEtcher, Raspberry Pi Imager, or `dd`.
3. Put the stick in the G5, start it and hold **Cmd+Option+O+F** until a white screen with text appears. Type `boot ud:2,\\:tbxi` and press Return.
   Holding **Option (⌥)** and choosing the stick may work too, but on my G5 the stick does not show there.
   **Be patient here:** the Mac itself reads a stick slowly, so it can take a few minutes before Linux starts.
4. Choose your language, then **Try** or **Install**. Trying changes nothing on your Mac. Installing took about two minutes on my G5, on an SSD.

**Rather a DVD?** Nothing to type then. Burn the ISO (`…-g5.iso`) to a disc, put it in the G5, start it while holding **Option (⌥)** and choose the disc with our A on it. On a G5 of 2003 choosing the disc there did nothing; hold **C** at the start instead. On my G5, with a DVD+RW, the desktop was there after about five minutes. The drive keeps reading for a while after that; that is meant to be so. Installing from the disc works too: an owner did it on a G5 of 2003.

New here? **Help** in the A menu, at the top left, is a short handbook in English and Dutch that you can search. It is in the system, so it also works without the internet, and since 1.1.32 it is a window of its own that opens in about two seconds.

> [!CAUTION]
> **Installing erases the whole disk you choose.** Other disks are left alone, so a second disk with Mac OS X stays as it is.

### Check the signature
The list of checksums is signed with the key of AnodizedOS, [anodizedos.gpg](overlay/usr/share/keyrings/anodizedos.gpg). With that file, `SHA256SUMS` and `SHA256SUMS.asc` in one folder:

```
gpg --import anodizedos.gpg
gpg --verify SHA256SUMS.asc SHA256SUMS
```

It should say *Good signature from "AnodizedOS"* with the fingerprint `EBDD E539 386F BDD3 6C75 9377 CC5C 37C3 314A F672`. The warning that the key is not certified only means that you have not marked it as trusted yourself.

## Updates
You install once. After that *Programs and Updates* brings everything: a new kernel, a new Anode, changes to the desktop and the updates from Debian. Once a day your Mac looks whether there is something new. If so, a small arrow appears in the bar; click it to see what is waiting. Nothing is installed by itself, and the arrow is gone when you are up to date. A red arrow means that an update should not wait; the message says why.

- Settings you changed stay as you made them.
- Your Mac refuses to shut down or restart while programs are being installed, so an update is not cut off halfway.
- The previous kernel stays in the start menu: *Previous kernel, if the new one does not start*. Hold the down arrow after the start sound to get that menu.
- Debian's part is frozen on the day a version was tested, because Debian changes daily for this processor. Repairs from Debian therefore arrive with our next version, not the same day.

How it works inside: [uitgave/README.md](uitgave/README.md).

## If something goes wrong
- No picture or a garbled one: restart, hold the down arrow after the start sound and choose **Safe graphics, if the screen stays black** in the start menu.
- Once AnodizedOS is on a disk, a failed start with 3D is remembered and the next start uses safe graphics by itself. The stick and the DVD cannot remember that: choose it there yourself.
- Want to tell how it goes on your Mac? *About This Mac*, then *Copy Summary*: a short text without serial numbers, network addresses or names, to paste on [MacRumors](https://forums.macrumors.com/threads/2497474/), Reddit or another forum, or to mail to anodizedos@proton.me. It works from the stick or DVD too, and nothing is sent by itself.
- Still stuck? Open an [issue](https://github.com/firehawk-86/anodizedos/issues): what you did, what you saw, which Mac and which card.
- *Create Report* in the menu collects the facts about your Mac in one file, without serial numbers, network addresses, names or the BIOS of your card. Look through it before you attach it to an issue, which everybody can read: a program does not recognise everything. **Never attach a report made with `--all`:** that one still holds all of it.

## Known limits
- Standby is off: the picture does not come back on a Radeon X1900.
- YouTube's website is heavy: 480p is the most the browser can do. Use *Cathode*, or the button left of the star in the address bar, for up to 1080p at 24 to 30 pictures a second. 1080p at 60 is too much for a G5.
- Cathode and that button depend on YouTube. When YouTube changes something, they can stop working until there is an update. Cathode is not made by YouTube or Google and has no connection with them.
- Local films play up to 1080p in mpv. At 30 pictures a second and 12 Mbit/s that takes about 80% of both processors of a dual 2.0.
- Netflix, Spotify's web player and other sites with copy protection do not work: there is no official module for this processor.
- **AirPort needs one step first.** The card wants a file from Broadcom that we may not pass on. Connect the Mac with a network cable once and press the button in *First Steps* (since 1.1.29).
- Debian offers this processor as a *port*, without the security team of its main systems. Repairs reach you with the next version of AnodizedOS.

## Why I started this
Hi! I am a Dutch millennial guy who likes to tinker with old computers, arcade machines and consoles. I also work out three times a week, which is useful when your computer weighs 20 kilos and lives in the attic.

The Power Mac G5 appeals to me because of its PowerPC processor: something different for once from x86 and ARM. It also keeps that attic nice and warm. Linux has been a hobby of mine for many years too, and it is what I run on my own PC.

On the G5 I always ran into the same problems. The Linux systems were too old or too hard to install, and above all my Radeon X1900 XT never worked properly. Then AI became this good, I ran out of excuses, and I decided to try making one myself.

And it is always fun to give "obsolete" hardware a purpose again. Mine is 21 now: finally old enough to drink, even in America.

## How it was made
AnodizedOS is mainly built by an AI, and steered and tested by me. I would rather say so myself.

- **I** ([firehawk-86](https://github.com/firehawk-86)) had the idea, and decide what goes in and how it looks and feels: the perforated metal of the G5 as its style, the icons and the dock, the music player, and that 3D has to work at once for everybody, without searching for files. I use it on my own G5 and found faults that no test script had noticed, all repaired since: YouTube in mpv that stopped after 25 seconds, a screensaver preview that stayed empty, a *First Steps* window that never came after an update.
- **Claude** (Anthropic), working in Claude Code, wrote nearly all of our own scripts, patches, tests and texts, this page included. It also does the measuring, and looks for the cause when something is wrong.

What that means for you:

- **What is tested:** AnodizedOS runs on my own G5, installed on its disk and started from a stick, and the numbers on this page were measured there. Scripts also start, install and update every version in an emulated G5. Version 1.1.32 was put on as an update in the Dual Core with the Radeon X1950 XT and started there three times; Help, the screenshot keys and First Steps were tried. It also ran in the Quad with a GeForce 6600, the only GeForce its repairs were tested on: a match in OpenArena, Doom 3, and the screen off and on again. The last changes, for the desktop icons, OpenArena and the start menu, were tried there one by one, not yet as the finished version. Version 1.1.31 was put on as an update in that Quad with a GeForce 6600, where the desktop, the firewall window, Files, Doom 3 and OpenArena were tried. The same disk then ran in the Dual Core with the Radeon X1950 XT, with 1080p films of 24, 25 and 30 pictures a second. The stick with 1.1.31 has only been started in the emulator so far; the one with 1.1.30 was started on the real G5. With 1.1.30 the firewall was switched on there as well: a test port was closed from outside, while remote login, the folders of the NAS, finding other computers and the internet kept working. Doom 3 was started twenty times on the real G5 with the faster clocks and the driver that this version still has, without a fault. Installing from the stick was last done on the real G5 with 1.0.26, and with 1.1.30 in the emulator. On the GeForce 6600 LE the new browser and hibernation were tried on the real card, just before 1.1.29 was finished. Version 1.1.27 has also run on a Quad 2.5 with a GeForce 6600, from the same disk: the desktop, 3D, sound, films in 720p and 1080p, and all four cores at work for 44 seconds. That was at 1.25 GHz, because the liquid cooling of that Mac is worn out. At 2.5 GHz it froze within seconds with all four cores at work. It has frozen under Mac OS X at full speed too, so the cooling is the likely cause. The DVD was tried with an earlier version.
- **What is not:** no human has reviewed our code line by line, and no kernel or graphics specialist has looked at the patches. Installing erases a whole disk, so make a backup of what matters to you first, and do not use this as your only computer.
- **Look for yourself:** every patch, script and test is in this repository. If you find a mistake, please open an [issue](https://github.com/firehawk-86/anodizedos/issues).

The figures of the G5 family were drawn by an AI image model (Krea 2), from descriptions by Claude; I chose the style and the figures. The logo on the helmets, the cut-outs, the wallpapers and the poster were made with programs of our own.

The system underneath is not ours: that is Debian, with the work of the projects named below.

## Built on Debian
Most of AnodizedOS comes unchanged from [Debian Ports](https://www.ports.debian.org/) for 64-bit PowerPC (`ppc64`), with the Xfce desktop. Without the people who keep that port going, this system would not exist.

What we changed is in [What is different from plain Debian](#what-is-different-from-plain-debian). All versions are tested together as one set.

Thanks also to runlevel5/firefox-ppc64 (the browser on this processor), Olsro/powervlc (most of the AltiVec work for video), the G4 Linux project and Vince Liuice (WhiteSur theme and icons).

## Build it yourself
Everything is in this repository: see [BUILDING.md](BUILDING.md).

## Licences
Our own scripts are MIT, our wallpapers, logo and the figures of the G5 family CC0. The kernel changes are GPL-2.0, the browser changes MPL-2.0. All other programs keep the licence they have in Debian. Details: [LICENSES.md](LICENSES.md).

The complete source code is next to the images in every release, in the files `source-1.tar`, `source-2.tar` and so on; our own changes and the scripts that build it are in this repository. You do not need them to use AnodizedOS.

The weather comes from [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). It is asked only when you switch the weather on, and then gets the place you chose.

AnodizedOS is not made or endorsed by Apple, Mozilla, Debian, AMD, NVIDIA, Krea, Anthropic, id Software or Wikipedia. Power Mac is a trademark of Apple, Firefox of Mozilla. GeForce, Quadro and Radeon are names of NVIDIA and AMD, used here only to say which card is meant. Debian is a registered trademark owned by Software in the Public Interest, Inc.; AnodizedOS is not affiliated with Debian.
