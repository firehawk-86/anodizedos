# Tailscale for AnodizedOS

Tailscale connects your own computers and phones, wherever they are. This is Tailscale's own open source program, built for the PowerPC 970 of the Power Mac G5; it is not an official build of Tailscale Inc.

- The icon in the bar: log in, on and off, the other computers (a click copies the address), send files, use the internet of another computer. Received files are in Downloads.
- In a terminal: `tailscale status`, `tailscale up --qr`, `tailscale ssh NAME`, `tailscale --help`.
- Networks that another computer shares (`--accept-routes`) are off, as Tailscale has it by default: `tailscale set --accept-routes` switches it on.
- Other than the official build: no logs go to Tailscale, it does not update itself (Programs and Updates does), and parts for clouds and other machines are left out.
- Two repairs for 64-bit big-endian processors and the changed Go compiler are in the source of AnodizedOS.

Trademarks: Tailscale is a registered trademark of Tailscale Inc., WireGuard of Jason A. Donenfeld.
