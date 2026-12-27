Report for https://gitlab.xfce.org/xfce/xfwm4/-/issues (not sent: on 2026-12-25 the owner chose to keep it to our own fix; checked 2026-12-25: master still has the line, no issue found about it)

**Title:** New windows never get focus on 64-bit big-endian: _NET_WM_USER_TIME is read as guint32 instead of long

xfwm4 4.21.0 and current master, seen on ppc64 (big-endian). s390x and sparc64 should have it too.

`getNetWMUserTime()` in `src/hints.c`:

    *timestamp = *((guint32 *) (gpointer) data);

`XGetWindowProperty()` returns format 32 data as an array of `long`. On 64-bit big-endian the first four bytes of that long are the upper half, so the result is always 0. `clientFocusNew()` then takes 0 as "do not focus this window".

What the user sees: a program that sets `_NET_WM_USER_TIME` before its window appears (Firefox started from a dock with startup notification, or its About window) opens without the focus.

Steps: map a window with `_NET_WM_USER_TIME` set to the current server time and "Automatically give focus to newly created windows" switched on. Expected: it becomes `_NET_ACTIVE_WINDOW`. Result on ppc64: it does not. Without the property it does.

Fix, tested on ppc64 (other properties in the same file already go through `long`, such as `getHint()`):

    -        *timestamp = *((guint32 *) (gpointer) data);
    +        *timestamp = (guint32) *((unsigned long *) (gpointer) data);
