# AnodizedOS Help

## Finding your way
- The **A** at the top left is the menu of your Mac: settings, updates, lock, restart and shut down.
- The dock at the bottom holds your programs. It slides away when a window reaches it. Move the mouse to the bottom edge to see it again.
- Search with the magnifier in the bar: type the first letters of a program.
- The half circle in the bar switches between light and dark. In **Appearance** you can let the clock decide. You choose another wallpaper there too, and it is also used on the login screen. Light and dark each have their own.
- Double-click an empty part of the bar to change its background.
- Meters, the weather and the screensaver are in **First Steps**.

## Keys
⌘ C copies and ⌘ V pastes, as on every Mac. On a keyboard for Windows, the Windows key and Ctrl both do what ⌘ does, and Alt is ⌥.

| Keys | What they do |
|---|---|
| ⌘ Space | Search |
| F4 | All programs |
| F3 | Show the desktop |
| ⌥ Tab | Next window |
| ⌥ F4 | Close the window |
| F13 | Picture of the screen: drag a part, or click a window |
| ⌘ ⇧ 4 | The same, for a keyboard without F13 |
| ⌘ ⇧ 3 | Picture of the whole screen, at once |
| ⌘ ⌥ L | Lock the screen |
| ⌘ ⌥ Esc | Force quit: click the window that hangs |
| ⌘ ⌥ T | Terminal |
| ⌘ ⌥ ← → | Other desktop |

A picture of the screen is saved in **Pictures** and is also on the clipboard: paste it right away with ⌘ V.

## Programs and updates
With **Programs and Updates** you find, install and remove programs.

Once a day your Mac looks whether there is something new. If so, a small arrow appears in the bar. Nothing is installed until you say so, and settings you changed stay as they are.

## Files, disks and servers
- A USB stick or disk appears on the desktop. Eject it there before you pull it out.
- Disks with Mac OS X can be read. Most of them cannot be written to, because Mac OS X keeps a journal that Linux leaves alone.
- For a NAS or another computer choose **Connect to Server**. It finds NFS and SMB shares and can connect them each time you start.

## Two hard disks
You can keep Mac OS X on one hard disk and have AnodizedOS on the other, in the upper or the lower bay.

- To choose a disk, hold Option (⌥) while the Mac starts.
- After you move the disk to the other bay you may see a small folder for a moment. The Mac looks in the old bay first, and then goes on.

Did you install AnodizedOS before version 1.1.32, and does it not start from the lower bay? Start it once by hand. Hold ⌘ ⌥ O F while the Mac starts. In the white screen, type these two lines, each followed by Return:

```
load sd1:2,\System\Library\CoreServices\grub.elf
go
```

Then renew the start files in **Terminal**. After that it starts by itself:

```
sudo anodizedos-opstart again
```

## A graphics card made for a PC
AnodizedOS knows the **Radeon HD 5770**, also one made for a PC. Only a G5 of late 2005 (Dual-Core or Quad) has a slot for it.

1. Leave the Mac's own graphics card in, and put the new card in beside it.
2. Start the Mac and open **Graphics Card** in the menu. Under "Starting with only this card" it says whether the Mac is ready for that. If not, choose **Prepare**.
3. Only then take the Mac's own card out. Otherwise the Mac hangs when it starts: no picture, and the fans blow at full speed. Put the Mac card back in and it starts again.

With only a PC card you do not see the start menu. The picture comes when AnodizedOS starts.

## Films and YouTube
- **Cathode** is our own program for YouTube: search, follow channels and watch in one window.
- Films from your disk play best in **mpv**, up to 1080p. **VLC** plays them too and has menus and buttons.
- YouTube in the browser is heavy for a G5: 480p is the most it can do. Click the button left of the star in the address bar and the same film plays in mpv.

## Music, photos, office and mail
- **Gapless** plays the music in your Music folder. You can choose another folder in its settings.
- **Ristretto** shows photos, **GIMP** edits them.
- **LibreOffice** opens and saves Word, Excel and PowerPoint files.
- **Claws Mail** is there for mail. It asks for the servers of your mail provider.

## Backup
Back In Time copies your files to another disk or a server, and can do so by itself every day. You reach it from **First Steps**. Set it up before you need it.

## Remote login
Remote login (SSH) is off unless you ticked it during installation. Switch it on and off in **First Steps**. It also shows what to type on the other computer.

When you start from the stick there is a password with it that lasts until the next start. Anyone on your network can then try to log in, so choose a good password.

## Firewall
The **Firewall** keeps out connections you did not ask for. In a new installation it is on. If your system was updated from before 1.1.30, it is off until you switch it on.

Remote login, Tailscale and finding printers and other computers keep working. The same window shows how to let a program of your own through.

## The Terminal
You can use your Mac without ever opening the **Terminal**. It is useful when something does not work, because programs tell more there than in a window.

Open it with ⌘ ⌥ T, type a line and press Return.

| Type | What it shows |
|---|---|
| `ls` | the files in this folder |
| `cd Documents` | nothing: it goes into the folder Documents. Only `cd` brings you back |
| `df -h /` | how full your disk is |
| `lsblk` | all disks and their parts |
| `ip -br address` | your network, and your address in it |
| `btop` | which program keeps the Mac busy. Press Q to leave |
| `fastfetch` | a summary of your Mac |

- `sudo` in front of a line means: do this as the administrator. It asks for your password. You see nothing while you type it, not even dots. That is normal.
- Ctrl C stops something. Q leaves a long text.
- Do not paste a line with `sudo` that you do not understand. The administrator can also erase a disk. Ask first.

A good book to learn more is [The Linux Command Line](https://linuxcommand.org/tlcl.php) by William Shotts.

## When something goes wrong
Restart once, and write down what you did just before it happened. That helps more often than anything else.

### The picture stays black or looks wrong
Restart and hold the down arrow after the start sound. The start menu then stays, instead of going on after one second. Choose **Safe graphics, if the screen stays black**. It is slow, but you can work.

### A folder with a question mark
The Mac does not know which disk to start from, for example after you cleared its PRAM. Hold Option (⌥) at the start and choose AnodizedOS. Does nothing happen then, as on a G5 of 2003? Start from our DVD (hold C), choose **Try AnodizedOS** and paste this line in the **Terminal**. It is for a disk in the upper bay. Then restart:
```
sudo nvsetenv boot-device 'hd:2,\System\Library\CoreServices\grub.elf'
```

### It does not start after an update
Choose **Previous kernel, if the new one does not start** in the same menu. It is there once the kernel has been updated.

### 3D is off
Open **Graphics Card**. It says what is wrong and what you can do.

### No internet
With a cable: try another cable, and restart your router. With AirPort: the card needs a file from Broadcom that we may not include. Connect a network cable once, open **First Steps** and click Fetch at AirPort.

### No sound
Click the speaker in the bar and choose another output.

### A program hangs
Press ⌘ ⌥ Esc and click its window. It closes at once, so what you did not save is lost.

### Look for the reason yourself
Type one of these lines in the **Terminal**:

| Type | What it shows |
|---|---|
| `sudo dmesg \| tail -50` | the last messages of the kernel: disks, USB, the graphics card |
| `sudo journalctl -b -p err` | the errors since the Mac started |
| `sudo journalctl -b -1 -p err` | the errors of the time before, for when you had to restart |
| `systemctl --failed` | parts of the system that did not start. "0 loaded units" is good |

Not every red line is a problem. Look for one that came at the moment it went wrong, and put that line in your question.

## Ask for help
Tell which Mac and which graphics card you have, what you did, what you saw, and whether it happens every time. A photo of the screen is fine.

- Open **About This Mac** and click Copy Summary. You get a short text about your Mac, without serial numbers or names, to paste in your question.
- Ask it in [the topic on MacRumors](https://forums.macrumors.com/threads/2497474/), [on GitHub](https://github.com/firehawk-86/anodizedos/issues) or in a mail to anodizedos@proton.me.
- Did somebody ask for more? **Create Report** puts the logs and the facts about your Mac in one file in your home folder. Serial numbers and names are taken out, but read it through before you share it.

## What does not work
- Ordinary sleep, where the Mac stays on quietly. There is hibernation instead: it keeps everything that is open on the disk and switches the Mac off. Press the power button and you go on where you were. Switch it on in **First Steps**, after that it is in the A menu. It is new and tried on one Mac, so save your work before the first time.
- Netflix and Spotify in the browser, and other sites with copy protection. There is no official module for this processor.
- AirPort, until you have fetched its file once. See "No internet" in [When something goes wrong](#when-something-goes-wrong).
