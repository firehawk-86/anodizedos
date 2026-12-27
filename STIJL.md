# AnodizedOS style
The design, how it is made and why: `ontwerp-anodizedos/README.md`. After a change there: `ontwerp-anodizedos/inbouwen.sh`, then `build-all.sh`.
- Mark: a sharp A of folded plate metal with a small triangle, only black, white and grey. Menu bar, boot screen and terminal = the same mark.
- Icons: bare aluminium and graphite with ONE anodised colour each: red #CF3440, copper #E57A2E, gold #E3AB34, green #3F9F63, teal #1C9A92, blue #2F74C8, violet #7350C6. No shapes of Apple's (`rootfs/apple-weg.py` takes the rest out of WhiteSur).
- Accent (selection, buttons): #2B68B0; `src/bureau/thema/kleur.py` puts it in the window theme.
- Light: window #F5F5F7, bar the same at 92%, text #1D1D1F, grey #6E6E73
- Dark: window #1E1E20, bar #16171A at 80%, text #F5F5F7, grey #98989D
- Wallpaper: the perforated case of the G5; the version with the blue glow stays as a choice. Rendered set in the same material: Folded (the mark), Close-Up, Samples (the seven icon colours as anodised plates), Edge, Lit.
- Terminal: 12 x 14 px room around the text, colours from the icon palette with at least 4.4 : 1 contrast on their background (deeper on white, lighter on black), one line prompt `folder branch ❯`, red ❯ after an error.
- Window switcher and search window: the same plate, accent blue under the choice in the search window, a neutral field in the switcher (blue folders disappear on blue).
- Letters: Inter for the interface, JetBrains Mono in the terminal. Corners 12 px, dialogs 16 px.
- Words: Dutch, short, no program names in the interface (Bestanden, Zoeken, Uiterlijk).
