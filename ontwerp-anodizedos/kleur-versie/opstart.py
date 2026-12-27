#!/usr/bin/python3
"""opstart.py OUTDIR: frames of the AnodizedOS boot screen (mock-up). The part starts as bare aluminium and takes the colour of each voltage, as in an anodising bath; at the end it shows the whole range."""
import sys, subprocess, iconen as I
for n, c in enumerate(I.VOLT):
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200" viewBox="28 32 200 200"><defs>' + (I.ox() if c is None else I.ox(stops=[(0, c), (1, "#ffffff" if n == 0 else c)])) + "</defs>" + I.part() + "</svg>"
    subprocess.run(["rsvg-convert", "-o", f"{sys.argv[1]}/logo{n}.png"], input=s.encode(), check=True)
