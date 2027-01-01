# AnodizedOS Hulp

## De weg vinden
- De **A** linksboven is het menu van je Mac: instellingen, updates, vergrendelen, herstarten en uitzetten.
- In het dock onderaan staan je programma's. Het schuift weg als een venster het raakt. Ga met de muis naar de onderrand om het terug te halen.
- Zoeken doe je met het vergrootglas in de balk: typ de eerste letters van een programma.
- De halve cirkel in de balk wisselt tussen licht en donker. Bij **Uiterlijk** kun je dat ook door de klok laten doen. Een andere achtergrond kies je daar ook; die komt ook op het inlogscherm. Licht en donker hebben elk hun eigen.
- Dubbelklik op een leeg stuk van de balk om de achtergrond ervan te wisselen.
- Meters, het weer en de schermbeveiliging vind je bij **Eerste stappen**.

## Toetsen
⌘ C kopieert en ⌘ V plakt, zoals op elke Mac. Op een toetsenbord voor Windows doen de Windows-toets en Ctrl allebei wat ⌘ doet, en Alt is ⌥.

| Toetsen | Wat ze doen |
|---|---|
| ⌘ spatie | Zoeken |
| F4 | Alle programma's |
| F3 | Bureaublad tonen |
| ⌥ Tab | Volgend venster |
| ⌥ F4 | Venster sluiten |
| F13 | Foto van het scherm: sleep over een stuk, of klik op een venster |
| ⌘ ⇧ 4 | Hetzelfde, voor een toetsenbord zonder F13 |
| ⌘ ⇧ 3 | Foto van het hele scherm, meteen |
| ⌘ ⌥ L | Scherm vergrendelen |
| ⌘ ⌥ Esc | Forceer stop: klik op het venster dat hangt |
| ⌘ ⌥ T | Terminal |
| ⌘ ⌥ ← → | Ander bureaublad |

Een foto van het scherm staat in **Afbeeldingen** en ook op het klembord: plak hem meteen met ⌘ V.

## Programma's en updates
Met **Programma's en updates** zoek, installeer en verwijder je programma's.

Eén keer per dag kijkt je Mac of er iets nieuws is. Is dat zo, dan verschijnt er een pijltje in de balk. Er wordt niets geïnstalleerd zonder dat jij het zegt, en instellingen die je zelf hebt veranderd blijven zo.

## Bestanden, schijven en servers
- Een USB-stick of schijf verschijnt op het bureaublad. Werp hem daar uit voordat je hem eruit trekt.
- Schijven met Mac OS X kun je lezen. Schrijven kan meestal niet: Mac OS X houdt een logboek bij waar Linux van afblijft.
- Kies voor een NAS of andere computer **Verbind met server**. Dat vindt gedeelde mappen via NFS en SMB, en kan ze bij elke start opnieuw verbinden.

## Twee harde schijven
Je kunt Mac OS X op de ene harde schijf houden en AnodizedOS op de andere zetten, in het bovenste of het onderste vak.

- Houd Option (⌥) ingedrukt tijdens het starten om een schijf te kiezen.
- Zet je de schijf in het andere vak, dan zie je misschien even een mapje. De Mac kijkt eerst in het oude vak en gaat daarna verder.

Heb je AnodizedOS geïnstalleerd vóór versie 1.1.32, en start het niet vanaf het onderste vak? Start het dan één keer met de hand. Houd ⌘ ⌥ O F ingedrukt tijdens het starten. Typ in het witte scherm deze twee regels, elk met Return erna:

```
load sd1:2,\System\Library\CoreServices\grub.elf
go
```

Vernieuw daarna de opstartbestanden in **Terminal**. Vanaf dan start het vanzelf:

```
sudo anodizedos-opstart again
```

## Een videokaart die voor een pc is gemaakt
AnodizedOS kent de **Radeon HD 5770**, ook als die voor een pc is gemaakt. Alleen een G5 van eind 2005 (Dual-Core of Quad) heeft er een slot voor.

1. Laat de eigen videokaart van de Mac zitten en zet de nieuwe kaart ernaast.
2. Start de Mac en open **Videokaart** in het menu. Onder "Starten met alleen deze kaart" staat of de Mac daar klaar voor is. Zo niet, kies dan **Bereid voor**.
3. Haal pas daarna de eigen kaart van de Mac eruit. Anders blijft de Mac bij het starten hangen: geen beeld, en de ventilatoren gaan hard blazen. Zet de Mac-kaart terug en hij start weer.

Met alleen een pc-kaart zie je het startmenu niet. Het beeld komt als AnodizedOS start.

## Films en YouTube
- **Cathode** is ons eigen programma voor YouTube: zoeken, kanalen volgen en kijken in één venster.
- Films van je schijf spelen het best in **mpv**, tot en met 1080p. **VLC** kan het ook en heeft menu's en knoppen.
- YouTube in de browser is zwaar voor een G5: 480p is het hoogste wat lukt. Klik op de knop links van de ster in de adresbalk, dan speelt dezelfde film in mpv.

## Muziek, foto's, kantoor en mail
- **Gapless** speelt de muziek uit je map Muziek. In de instellingen ervan kun je een andere map kiezen.
- **Ristretto** toont foto's, **GIMP** bewerkt ze.
- **LibreOffice** opent en bewaart bestanden van Word, Excel en PowerPoint.
- **Claws Mail** is er voor mail. Het vraagt om de servers van je mailaanbieder.

## Reservekopie
Back In Time kopieert je bestanden naar een andere schijf of een server, en kan dat elke dag vanzelf doen. Je opent het vanuit **Eerste stappen**. Stel het in voordat je het nodig hebt.

## Beheer op afstand
Inloggen op afstand (SSH) staat uit, tenzij je het bij het installeren hebt aangevinkt. Aan- en uitzetten doe je in **Eerste stappen**. Daar staat dan ook wat je op de andere computer intypt.

Start je van de stick, dan staat er een wachtwoord bij dat tot de volgende start geldt. Iedereen op je netwerk kan dan proberen in te loggen, dus kies een goed wachtwoord.

## Firewall
De **Firewall** houdt verbindingen tegen waar je niet om hebt gevraagd. In een nieuwe installatie staat hij aan. Is je systeem bijgewerkt van voor 1.1.30, dan staat hij uit tot je hem aanzet.

Inloggen op afstand, Tailscale en het zoeken van printers en andere computers blijven werken. In hetzelfde venster staat hoe je een eigen programma doorlaat.

## De Terminal
Je kunt je Mac gebruiken zonder ooit de **Terminal** te openen. Hij is handig als iets niet werkt, want daar vertellen programma's meer dan in een venster.

Open hem met ⌘ ⌥ T, typ een regel en druk op Return.

| Typ | Wat je ziet |
|---|---|
| `ls` | de bestanden in deze map |
| `cd Documenten` | niets: hij gaat naar de map Documenten. Alleen `cd` brengt je terug |
| `df -h /` | hoe vol je schijf is |
| `lsblk` | alle schijven en hun delen |
| `ip -br address` | je netwerk, en je adres daarin |
| `btop` | welk programma de Mac bezighoudt. Druk op Q om te stoppen |
| `fastfetch` | een overzicht van je Mac |

- `sudo` voor een regel betekent: doe dit als beheerder. Er wordt om je wachtwoord gevraagd. Tijdens het typen zie je niets, ook geen puntjes. Dat hoort zo.
- Ctrl C stopt iets. Met Q verlaat je een lange tekst.
- Plak geen regel met `sudo` die je niet begrijpt. De beheerder kan ook een schijf wissen. Vraag het eerst.

Een goed boek om meer te leren is [The Linux Command Line](https://linuxcommand.org/tlcl.php) van William Shotts, in het Engels.

## Als er iets misgaat
Start één keer opnieuw, en schrijf op wat je vlak daarvoor deed. Dat helpt vaker dan al het andere.

### Het scherm blijft zwart of ziet er vreemd uit
Herstart en houd na de opstarttoon de pijl omlaag ingedrukt. Het opstartmenu blijft dan staan, in plaats van na één seconde door te gaan. Kies **Safe graphics, if the screen stays black**. Dat is traag, maar je kunt werken.

### Een map met een vraagteken
De Mac weet niet van welke schijf hij moet starten, bijvoorbeeld nadat je het PRAM hebt gewist. Houd bij het starten Option (⌥) ingedrukt en kies AnodizedOS. Gebeurt er dan niets, zoals op een G5 uit 2003? Start dan van onze dvd (houd C ingedrukt), kies **AnodizedOS proberen** en plak deze regel in de **Terminal**. Hij is voor een schijf in het bovenste vak. Start daarna opnieuw op:
```
sudo nvsetenv boot-device 'hd:2,\System\Library\CoreServices\grub.elf'
```

### Hij start niet na een update
Kies in hetzelfde menu **Previous kernel, if the new one does not start**. Die regel staat er zodra de kernel een keer is bijgewerkt.

### 3D staat uit
Open **Videokaart**. Daar staat wat er mis is en wat je kunt doen.

### Geen internet
Met een kabel: probeer een andere kabel en herstart je router. Met AirPort: de kaart heeft een bestand van Broadcom nodig dat wij niet mogen meeleveren. Sluit één keer een netwerkkabel aan, open **Eerste stappen** en klik bij AirPort op Ophalen.

### Geen geluid
Klik op de luidspreker in de balk en kies een andere uitgang.

### Een programma hangt
Druk op ⌘ ⌥ Esc en klik op het venster. Het sluit meteen, dus wat je niet had bewaard is weg.

### Zelf de reden zoeken
Typ een van deze regels in de **Terminal**:

| Typ | Wat je ziet |
|---|---|
| `sudo dmesg \| tail -50` | de laatste meldingen van de kernel: schijven, USB, de videokaart |
| `sudo journalctl -b -p err` | de fouten sinds de Mac is gestart |
| `sudo journalctl -b -1 -p err` | de fouten van de keer daarvoor, als je moest herstarten |
| `systemctl --failed` | delen van het systeem die niet zijn gestart. "0 loaded units" is goed |

Niet elke rode regel is een probleem. Zoek er een van het moment waarop het misging, en zet die regel bij je vraag.

## Hulp vragen
Vertel welke Mac en welke videokaart je hebt, wat je deed, wat je zag, en of het elke keer gebeurt. Een foto van het scherm is prima.

- Open **Over deze Mac** en klik op Samenvatting kopiëren. Je krijgt een korte tekst over je Mac, zonder serienummers of namen, om bij je vraag te plakken.
- Stel je vraag in [het onderwerp op MacRumors](https://forums.macrumors.com/threads/2497474/), [op GitHub](https://github.com/firehawk-86/anodizedos/issues) of in een mail aan anodizedos@proton.me.
- Vraagt iemand om meer? **Rapport maken** zet de logboeken en de gegevens van je Mac in één bestand in je persoonlijke map. Serienummers en namen zijn eruit gehaald, maar lees het door voordat je het deelt.

## Wat niet werkt
- De gewone sluimerstand, waarbij de Mac zachtjes aan blijft. Wel is er de slaapstand: die bewaart alles wat openstaat op de schijf en zet de Mac helemaal uit. Druk op de aan-knop en je gaat verder waar je was. Zet hem aan in **Eerste stappen**, daarna staat hij in het A-menu. Hij is nieuw en op één Mac getest, dus bewaar de eerste keer eerst je werk.
- Netflix en Spotify in de browser, en andere sites met kopieerbeveiliging. Er is geen officiële module voor deze processor.
- AirPort, tot je één keer het bestand ervoor hebt opgehaald. Zie "Geen internet" bij [Als er iets misgaat](#als-er-iets-misgaat).
