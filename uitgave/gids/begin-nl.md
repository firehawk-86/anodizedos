# Je eerste keer met AnodizedOS

Voor mensen die hun Mac kennen, maar Linux niet. Van een lege usb-stick tot een werkende G5, en wat je zelf kunt doen als er iets misgaat.

## Voordat je begint
- **Een Mac met een G5-processor.** Een G4, iBook of PowerBook werkt niet. Welke modellen en videokaarten zijn geprobeerd, staat in [deze lijst](MODELS.md).
- **2 GB geheugen.** 4 GB of meer is beter.
- **Een harde schijf of ssd van minstens 14 GB die gewist mag worden.** AnodizedOS neemt de hele schijf.
- **Een usb-stick van 4 GB of meer** die gewist mag worden, en een andere computer om hem op te maken.
- **Een kopie van de bestanden die je wilt houden.** Installeren kun je niet terugdraaien.

Heb je twee harde schijven in je Mac? Lees dan eerst [Twee harde schijven](#twee-harde-schijven).

## De usb-stick maken
1. Download het bestand dat eindigt op `-usb.img` van [Releases](https://github.com/firehawk-86/anodizedos/releases).
2. Open [balenaEtcher](https://etcher.balena.io/) of Raspberry Pi Imager, kies het bestand, kies de stick en schrijf. Kijk twee keer naar de naam van de stick: alles wat erop staat wordt gewist.
3. Je computer zegt daarna misschien dat hij de stick niet kan lezen. Dat is normaal. Laat hem de stick niet formatteren.

Je kunt ook het bestand dat eindigt op `.iso` op een dvd branden. Starten vanaf een dvd is makkelijker, maar trager.

## De G5 starten vanaf de stick
1. Steek de stick in de G5 terwijl die uit staat.
2. Druk op de aan-knop en houd meteen **Cmd + Option + O + F** ingedrukt, tot je een wit scherm met tekst ziet. Dit is Open Firmware, het deel van de Mac dat alles opstart.
3. Typ deze regel en druk op Return:
   ```
   boot ud:2,\\:tbxi
   ```
   Er staan twee backslashes in, en er komt geen spatie na de komma.
4. Wacht. De Mac leest een stick op dit moment langzaam, dus het kan een paar minuten duren voordat je onze A ziet.
5. Er verschijnt een menu. **Try or install AnodizedOS** start vanzelf.

**Met een dvd:** houd **Option (⌥)** ingedrukt terwijl de Mac start, en kies de schijf met onze A erop. Gebeurt er niets, zoals op een G5 uit 2003? Houd dan bij het starten **C** ingedrukt.

**Geen Amerikaans toetsenbord?** Open Firmware leest elk toetsenbord als een Amerikaans, dus sommige toetsen geven een ander teken dan erop staat:

- `:` is Shift met de toets rechts van de L. Op een Duits toetsenbord is dat de Ö.
- `\` zit op de toets naast Return. Op een Duits toetsenbord is dat #.
- Geeft geen enkele toets een `\`? Dan doet deze regel hetzelfde zonder dat teken. Hij komt uit de [handleiding van NetBSD](https://netbsd.org/ports/macppc/faq.html); zelf heb ik hem niet nodig gehad.
  ```
  " boot ud:2,"(5C5C):tbxi" evaluate
  ```
  De spatie na de eerste `"` hoort erbij. `"` is Shift met de tweede toets rechts van de L, `(` is Shift 9 en `)` is Shift 0.

**Iets verkeerd getypt?** Typ de regel opnieuw. Wil je weg uit Open Firmware, typ dan `mac-boot` en druk op Return: de Mac start dan zoals altijd.

## Eerst proberen
Kies je taal en daarna **AnodizedOS proberen**. Er verandert niets op je Mac. Kijk hiernaar voordat je installeert:

- Kloppen de kleuren, en staat het beeld stil?
- Hoor je geluid? Klik op de luidspreker in de balk om te kiezen tussen luidsprekers, koptelefoon en lijnuitgang.
- Werkt het internet? Een netwerkkabel werkt meteen. Voor AirPort is eerst één stap nodig, zie "Geen internet" bij [Als er iets misgaat](#als-er-iets-misgaat).
- Open **Over deze Mac** in het A-menu. Daar staan je model, je videokaart en of 3D aan staat.

Vanaf een stick is alles trager dan vanaf een schijf.

## Installeren
Dubbelklik op **AnodizedOS installeren** op het bureaublad, of kies het bij het starten.

1. **Taal.**
2. **De schijf.** Je ziet elke schijf die groot genoeg is. Kijk goed naar de grootte en de naam.
3. **Deze schijf wissen?** Het venster vertelt wat je kwijtraakt. Dit is het laatste moment om terug te gaan. Het kopiëren begint meteen daarna.
4. **Toetsenbord en tijdzone.** Er is een veld om je toetsen te proberen.
5. **Licht of donker.** Je kunt het later veranderen.
6. **Je account.** Kies een wachtwoord dat je onthoudt: je hebt het ook nodig om programma's te installeren. De naam is later lastig te veranderen, dus kijk hem na op typefouten.

Op mijn G5 met een ssd duurt het ongeveer twee minuten. Met een oude harde schijf duurt het langer. Is het klaar, herstart dan en haal de stick eruit zodra het scherm zwart wordt.

## De eerste tien minuten
1. **Eerste stappen** opent vanzelf: je uiterlijk, de balk, het weer, de schermbeveiliging, AirPort en reservekopieën. Je vindt het terug in het A-menu.
2. **Programma's en updates**, ook in het A-menu, zoekt, installeert en vernieuwt programma's. Een pijltje in de balk laat zien dat er iets nieuws klaarstaat. Er wordt niets geïnstalleerd voordat jij het zegt.
3. **YouTube** speelt het best in **Cathode**, ons eigen programma. De website zelf is zwaar voor een G5.
4. **Back In Time** maakt reservekopieën. Stel het in voordat je het nodig hebt.

Alles hieronder staat ook in **Help** in het A-menu. Dat werkt ook zonder internet.
