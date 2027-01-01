# Your first time with AnodizedOS

For people who know their Mac, but not Linux. From an empty USB stick to a working G5, and what you can do yourself when something goes wrong.

## Before you start
- **A Mac with a G5 processor.** A G4, iBook or PowerBook will not work. Which models and graphics cards have been tried is in [this list](MODELS.md).
- **2 GB of memory.** 4 GB or more is better.
- **A hard disk or SSD of at least 14 GB that may be erased.** AnodizedOS takes the whole disk.
- **A USB stick of 4 GB or more** that may be erased, and another computer to make it on.
- **A copy of the files you want to keep.** Installing cannot be undone.

Two hard disks in your Mac? Read [Two hard disks](#two-hard-disks) first.

## Make the USB stick
1. Download the file that ends in `-usb.img` from [Releases](https://github.com/firehawk-86/anodizedos/releases).
2. Open [balenaEtcher](https://etcher.balena.io/) or Raspberry Pi Imager, pick the file, pick the stick, and write. Look twice at the name of the stick: everything on it is erased.
3. Your computer may say afterwards that it cannot read the stick. That is normal. Do not let it format the stick.

You can also burn the file that ends in `.iso` to a DVD. Starting from a DVD is easier, but slower.

## Start the G5 from the stick
1. Put the stick in the G5 while it is off.
2. Press the power button and hold **Cmd + Option + O + F** right away, until a white screen with text appears. This is Open Firmware, the part of the Mac that starts everything.
3. Type this line and press Return:
   ```
   boot ud:2,\\:tbxi
   ```
   There are two backslashes, and no space after the comma.
4. Wait. The Mac reads a stick slowly at this point, so it can take a few minutes before you see our A.
5. A menu appears. **Try or install AnodizedOS** starts by itself.

**With a DVD:** hold **Option (⌥)** while the Mac starts, and choose the disc with our A on it. Nothing happens, as on a G5 of 2003? Hold **C** at the start instead.

**No American keyboard?** Open Firmware reads every keyboard as an American one, so some keys give another sign than the one printed on them:

- `:` is Shift with the key to the right of L. On a German keyboard that is Ö.
- `\` is on the key next to Return. On a German keyboard that is #.
- Is there no key that gives `\`? Then this line does the same without it. It comes from the [NetBSD guide](https://netbsd.org/ports/macppc/faq.html); I have not needed it myself.
  ```
  " boot ud:2,"(5C5C):tbxi" evaluate
  ```
  The space after the first `"` belongs there. `"` is Shift with the second key to the right of L, `(` is Shift 9 and `)` is Shift 0.

**Typed something wrong?** Type the line again. To leave Open Firmware, type `mac-boot` and press Return: the Mac then starts as usual.

## Try it first
Choose your language, then **Try AnodizedOS**. Nothing on your Mac changes. Look at these before you install:

- Are the colours right, and is the picture steady?
- Do you hear sound? Click the speaker in the bar to choose between speakers, headphones and line out.
- Does the internet work? A network cable works right away. AirPort needs one step first, see "No internet" in [When something goes wrong](#when-something-goes-wrong).
- Open **About This Mac** in the A menu. It shows your model, your graphics card and whether 3D is on.

From a stick everything is slower than from a disk.

## Install it
Double-click **Install AnodizedOS** on the desktop, or choose it at the start.

1. **Language.**
2. **The disk.** You see every disk that is large enough. Look at the size and the name.
3. **Erase this disk?** The window tells you what will be lost. This is the last moment to go back. Copying starts right after it.
4. **Keyboard and time zone.** There is a field to test your keys.
5. **Light or dark.** You can change it later.
6. **Your account.** Choose a password you will remember: you also need it to install programs. The name is hard to change later, so check it for typing mistakes.

On my G5 with an SSD it takes about two minutes. An old hard disk takes longer. When it is done, restart and take the stick out as soon as the screen turns black.

## The first ten minutes
1. **First Steps** opens by itself: your look, the bar, the weather, the screensaver, AirPort and backups. You find it again in the A menu.
2. **Programs and Updates**, also in the A menu, finds, installs and updates programs. A small arrow in the bar tells you when something new is waiting. Nothing is installed until you say so.
3. **YouTube** plays best in **Cathode**, our own program. The website itself is heavy for a G5.
4. **Back In Time** makes backups. Set it up before you need it.

Everything below is also in **Help** in the A menu. That works without the internet too.
