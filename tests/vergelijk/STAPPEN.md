# Leopard tegen AnodizedOS: wat we doen

Zelfde G5 (dual-core 2,0 GHz, 6 GB), zelfde X1950 XT, zelfde beeldscherm op 1920 x 1200.
De twee ssd's zijn niet gelijk; daarom staat hun eigen snelheid apart in de tabel.
Eerst alles op het ene systeem, dan de ssd wisselen, dan alles op het andere.

## Vooraf
- Leopard: Energiestand > Prestaties op **Hoogste**. AnodizedOS regelt dit zelf; het script schrijft op waar het op staat.
- Beide: schermbeveiliging uit, geen programma's open, na het opstarten vijf minuten met rust laten.
- Lenovo aan: daar zit de sleutel van Leopard al in, dus er hoeft niets op die ssd bij.
- **Ja nodig van de eigenaar:** het script zet een paar minuten lang ongeveer 600 MB aan proefbestanden op de Leopard-ssd en haalt die zelf weer weg.

## Wat het script doet (Claude start het, ongeveer 5 minuten)
`tests/vergelijk/draai.sh anodizedos` en `LEOPARD=JA tests/vergelijk/draai.sh leopard`
Drie rondes: rust, rekenen, geheugen, inpakken, kopiëren, kleine bestanden, schijf, warmte en ventilatoren.
Helemaal aan het eind één keer: hoeveel geheugen er over is.

## Wat we samen doen
1. **Opstarten**, drie keer, gefilmd met de telefoon: van de aan-knop tot het bureaublad er helemaal staat. Automatisch inloggen op beide hetzelfde (allebei aan of allebei uit).
2. **Browser:** Claude start `browser.py` op de pc, jij opent het adres in PowerFox en in Anode. Een minuut niets aanraken.
3. **Film:** hetzelfde bestand in 1080p, volledig scherm, 60 seconden. Leopard met PowerVLC, AnodizedOS met mpv. We tellen gemiste beelden en processor.
4. **Programma's openen**, gefilmd, drie keer: browser, bestandsbeheer, tekstverwerker. Eerste keer na het opstarten en nog een keer.
5. **Doom 3**, als dezelfde versie van het spel op beide draait: `timedemo demo1`, 1280 x 1024, High, drie keer.

## Eerlijk blijven
- De kaart: AnodizedOS draait op deze Mac op 574/900 MHz. Doom ook één keer op 503/600 (`radeon.x1950=0`, herstart nodig), want Leopard gebruikt vermoedelijk die stand.
- Geheugen in rust tellen de systemen anders. Vergelijk daarom "geheugen over voor je programma's".
- Rekenen vergelijkt vooral de vertalers (GCC 10 daar, GCC 16 hier), niet het systeem. Dat komt erbij te staan.
- Winst telt pas boven 5% en boven de spreiding van de drie rondes. Verlies komt gewoon in de tabel.
- Al bekend van 2 december, zelfde Mac met de X1900: PowerVLC liet bij 1080p50 in 40 seconden 1092 beelden te laat zien, bij 188 tot 194% processor. Opnieuw meten, met hetzelfde bestand.

## Al gemeten: AnodizedOS 1.1.29, 30 december 2026
Alles in `build/meting/vergelijk/` (`ANODIZEDOS.tsv`, `film-anodizedos-1230.txt`), de film is `film-1080p30.mp4` (van onszelf, H.264, 1920 x 1080, 30 beelden, 7,7 Mbit/s).
Rust: 0,2% processor, 5216 MB over voor programma's, 30 graden; na het werk 33 tot 34 graden, ventilatoren onveranderd.
Film met mpv: 2 van 1920 beelden gemist, 107% van 200% processor. Browser: schuiven 46 beelden per seconde.
De schermbeveiliging was tijdens het meten tegengehouden, op verzoek van de eigenaar. Doe dat op Leopard ook.
Nog te doen op AnodizedOS: opstarten filmen, programma's openen filmen, Doom 3 (1280 x 1024, High; ook op 503/600).
