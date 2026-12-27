# Light and dark: where the time went (real G5, X1900, 27-12-2026)

Measured with `tests/wissel-g5.sh` (a second, invisible session on the Mac: bar, dock, wallpaper, Files, editor, terminal). Time until nothing changes on the screen any more:

| | seconds |
|---|---|
| version 21 (Python script, all settings one by one) | 2.8 to 3.5, then the icons of the bar once more after 1, 3 and 10 s |
| `src/widgets/uiterlijk.c`, the bar's own dark mode off | 1.8 to 2.1 |
| + GTK keeps the themes it has read (`src/bureau/gtk-bewaar.patch`) | 1.3 to 1.4 |
| + the wallpaper program keeps its pictures (`src/bureau/xfdesktop-bewaar.patch`) | 0.93 |

- `/panels/dark-mode` of xfce4-panel cost 1.5 s of processor time by itself: every part of the bar set the GTK setting again, and each time the whole theme (271 KB of CSS) was read. The theme WhiteSur-Dark is dark without it, the bar looks the same.
- The first change after logging in still reads the other theme and the other picture once: about 1.5 s.
- What is left is the drawing of the windows themselves.
- A picture of the old screen lies over everything meanwhile and fades away in 0.2 s, so nothing changes in bits and pieces. Not without a compositor and not over a film on the whole screen.
- Known and older than this: the small folder in the address bar of Files keeps the colour of before the change (white on white in light).
