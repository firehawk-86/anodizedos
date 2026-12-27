#!/usr/bin/python3
"""opstart.py OUTDIR: six pictures for the AnodizedOS boot screen (mock-up). The A stands there in dark steel and fills with bright aluminium from the bottom up while the Mac starts."""
import sys, subprocess, iconen as I
for n in range(6):
    y = 210 - 164 * n / 5
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="28 28 200 200"><defs>{I.metal()}<clipPath id="c"><rect x="0" y="{y}" width="256" height="256"/></clipPath></defs><path fill-rule="evenodd" d="{I.A}" fill="#30343a"/><path d="{I.RIGHT}" fill="#23262b"/><path d="{I.TRI}" fill="#383c43"/><g clip-path="url(#c)">{I.part()}</g></svg>'
    subprocess.run(["rsvg-convert", "-o", f"{sys.argv[1]}/logo{n}.png"], input=s.encode(), check=True)
