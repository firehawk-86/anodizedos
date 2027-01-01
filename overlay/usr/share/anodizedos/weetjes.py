"""weetjes.py: what the installer tells about the G5 while it copies. Every line was looked up (2026-12-27); the source stands beside it. Nothing here that could not be found.
lijst(en, team) gives (picture on the plate, colour, title, text) and for the team also what stands in front of the plate. In Dutch, and in English for everybody else."""
import glob, os, random, sys, time
import plaat as P
MODEL = {"PowerMac7,2": ("Power Mac G5", 2003, 6), "PowerMac7,3": ("Power Mac G5", 2004, 6), "PowerMac9,1": ("Power Mac G5", 2004, 10), "PowerMac11,2": ("Power Mac G5", 2005, 10), "RackMac3,1": ("Xserve G5", 2004, 1), "PowerMac8,1": ("iMac G5", 2004, 8), "PowerMac8,2": ("iMac G5", 2005, 5), "PowerMac12,1": ("iMac G5", 2005, 10)}   # the same months as weetje.sh
def lees(f):
    try: return open(f).read().strip("\0\n ")
    except (OSError, UnicodeDecodeError): return ""
def deze_mac(en):
    m = MODEL.get(os.environ.get("MODEL") or lees("/proc/device-tree/model")); klok = [l.split(":")[1].strip() for l in lees("/proc/cpuinfo").splitlines() if l.startswith("clock")]
    if not m: return None
    naam, jaar, maand = m; t = time.localtime(); oud = t.tm_year - jaar - (t.tm_mon < maand); n = len(klok)   # oud < 0: the clock of this Mac is wrong
    try: ghz = f"{float(klok[0].rstrip('MHz')) / 1000:.1f}"
    except (IndexError, ValueError): n = 0
    if en: tekst = f"Apple brought out this {naam} " + (f"{oud} years ago." if oud >= 0 else f"in {jaar}.") + (f" It has {('one processor', 'two processor cores', '', 'four processor cores')[n - 1]} at {ghz} GHz, and today it gets a system of this year." if n in (1, 2, 4) else " Today it gets a system of this year.")
    else: tekst = f"Apple bracht deze {naam} " + (f"{oud} jaar geleden uit." if oud >= 0 else f"uit in {jaar}.") + (f" Hij heeft {('één processor', 'twee processorkernen', '', 'vier processorkernen')[n - 1]} van {ghz.replace('.', ',')} GHz, en krijgt vandaag een systeem van dit jaar." if n in (1, 2, 4) else " Vandaag krijgt hij een systeem van dit jaar.")
    return P.jaartal(jaar), "blauw", (f"Your G5 is from {jaar}" if en else f"Jouw G5 komt uit {jaar}"), tekst
def nu(en, map_="/sys/devices/platform/windfarm*"):
    """measured at the moment itself, from the fan control"""
    T = [float(w) for w in (lees(f) for f in glob.glob(map_ + "/cpu-temp*") + glob.glob(map_ + "/cpu-diode-temp*")) if w.replace(".", "", 1).isdigit()]; V = [int(w.split()[0]) for w in (lees(f) for f in glob.glob(map_ + "/*fan*")) if w.endswith(" RPM") and w.split()[0].isdigit() and int(w.split()[0])]
    if not T: return None
    g = round(max(T)); n = len(V); w = (f" {n} fans keep it cool; the fastest turns {max(V)} times a minute." if en else f" {n} ventilatoren houden hem koel, de snelste draait {max(V)} keer per minuut.") if n > 1 else ""
    return P.thermometer((g - 20) / 70), "rood", (f"{g} °C at this moment" if en else f"Op dit moment {g} °C"), ("That is how warm your processor is while it unpacks AnodizedOS." if en else "Zo warm is je processor terwijl hij AnodizedOS uitpakt.") + w
GATEN = len(P.GATEN); PER = round(58e6 / GATEN / 1000)
VAST = [
    # Apple's user manual of 2003: "four discrete thermal zones", "seven of the nine fans to spin at very low speeds"
    (P.ventilatoren, "blauw", ("Nine fans, four zones", "The first Power Mac G5 is divided into four zones, each with fans of its own. Seven of the nine turn very slowly: that keeps it quiet."), ("Negen ventilatoren, vier zones", "De eerste Power Mac G5 is verdeeld in vier zones, elk met eigen ventilatoren. Zeven van de negen draaien heel langzaam: dat houdt hem stil.")),
    # news.vt.edu 2003-352; top500.org/system/173225 (10.28 TFlop/s, number 3, November 2003); 5.2 million dollars: Dongarra, gcn.com
    (lambda: P.eerste(1100), "koper", ("1,100 G5s, one supercomputer", "In 2003 the university Virginia Tech joined 1,100 Power Mac G5s together. It became the third fastest computer in the world, for 5.2 million dollars. Every lit hole is one Mac."), ("1.100 G5's, één supercomputer", "In 2003 koppelde de universiteit Virginia Tech 1.100 Power Mac G5's aan elkaar. Dat werd de op twee na snelste computer ter wereld, voor 5,2 miljoen dollar. Elk gaatje met licht is één Mac.")),
    # Independent Television Commission, November 2003 (theregister.com/2003/11/11, pinsentmasons.com)
    (P.tv, "rood", ("Taken off British television", "The advert called the G5 the world's fastest personal computer. Eight viewers complained, the regulator found too little proof, and it was not to be shown again in that form."), ("Van de Britse televisie gehaald", "De reclame noemde de G5 de snelste pc ter wereld. Acht kijkers klaagden, de toezichthouder vond het bewijs te mager, en zo mocht hij niet meer worden uitgezonden.")),
    # anandtech.com/show/1686 (E3 2005, day 1)
    (P.spel, "groen", ("The Xbox 360 began on a G5", "The Xbox 360 games at the E3 fair of 2005 ran on Power Mac G5s, kept out of sight. Both have a PowerPC processor from IBM."), ("De Xbox 360 begon op een G5", "De Xbox 360-spellen op de beurs E3 van 2005 draaiden op Power Mac G5's, die uit het zicht stonden. Allebei hebben ze een PowerPC-processor van IBM.")),
    # theregister.com/2004/06/09/apple_g5_promise, 512pixels.net; 2.7 GHz: Apple's specifications of early 2005
    (P.balken, "koper", ("3 GHz within a year", "Steve Jobs promised it in June 2003. The fastest G5 ever sold stopped at 2.7 GHz. On the left what came, on the right what was promised."), ("3 GHz binnen een jaar", "Dat beloofde Steve Jobs in juni 2003. De snelste G5 die ooit te koop was, bleef steken op 2,7 GHz. Links wat er kwam, rechts wat er was beloofd.")),
    # everymac.com (Quad, October 2005); computerworld.com: "mostly of water with some propylene glycol"
    (P.druppel, "blauw", ("Cooled with water", "The fastest models have a closed cooling system with water and a little antifreeze, like a car. The Quad of 2005 needs it for four cores at 2.5 GHz."), ("Gekoeld met water", "De snelste modellen hebben een gesloten koelsysteem met water en wat antivries, net als een auto. De Quad uit 2005 heeft dat nodig voor vier kernen van 2,5 GHz.")),
    # apple.com/newsroom/2003/06/23 (Apple and IBM introduce the PowerPC G5)
    (P.alles, "goud", ("58 million transistors", f"That is how many the first G5 processor has. If this whole plate is one processor, every hole stands for about {PER},000 of them."), ("58 miljoen transistors", f"Zoveel heeft de eerste G5-processor. Als deze hele plaat één processor is, staat elk gaatje voor ongeveer {PER}.000 stuks.")),
    # support.apple.com/112316 (17.8 kg) and 112557 (early 2005, 20.2 kg)
    (P.gewicht, "koper", ("17.8 kilograms", "That is what the first Power Mac G5 weighs (39 pounds). In 2005 it was over 20. The handles are not decoration."), ("17,8 kilo", "Zoveel weegt de eerste Power Mac G5. In 2005 was het al ruim 20 kilo. De handvatten zitten er niet voor de sier.")),
    # Wikipedia, Power Mac G5 (discontinued 7 August 2006, replaced by the Mac Pro)
    (P.kast, "blauw", ("The case outlived the chip", "On 7 August 2006 the Mac Pro took its place, with processors from Intel. The aluminium case stayed almost the same."), ("De kast overleefde de chip", "Op 7 augustus 2006 nam de Mac Pro het over, met processors van Intel. De aluminium kast bleef bijna hetzelfde.")),
    # Wikipedia, AltiVec (128 bits, "Velocity Engine"); ours: src/, FFmpeg with AltiVec
    (P.vier, "goud", ("128 bits at a time", "The G5 can do the same sum on four numbers at once. Apple called that the Velocity Engine. AnodizedOS uses it to play films."), ("128 bits tegelijk", "De G5 kan dezelfde som met vier getallen tegelijk maken. Apple noemde dat de Velocity Engine. AnodizedOS gebruikt het om films af te spelen.")),
    # measured on a photo of the case: ontwerp-anodizedos/README.md
    (P.letter_a, "blauw", ("Where the name comes from", "This plate is the front of the Power Mac G5: holes in rows, each half as wide as the distance to the next. The aluminium is anodised, and AnodizedOS is named after it."), ("Waar de naam vandaan komt", "Deze plaat is de voorkant van de Power Mac G5: gaatjes in rijen, elk half zo breed als de afstand tot het volgende. Het aluminium is geanodiseerd, en daar is AnodizedOS naar genoemd.")),
]
def ons_team(en):
    """the two figures of this Mac in front of a sun of holes, as on their wallpaper"""
    try:
        import team; a, b, na, nb, _ = team.wie(True)
        if not a: return None
        beeld, zon = team.voor_plaat(a, b, P.B, P.H); return P.rond(P.X, zon, 128), team.PLAAT.get(team.KLEUR.get(b), "goud"), (na + (f" + {nb}" if b else "")), ("Every kind of G5 has a fighter of its own in AnodizedOS, and every kind of graphics card a mate. This is the team of your Mac." if b else "Every kind of G5 has a fighter of its own in AnodizedOS. This is the one of your Mac.") if en else ("Elke soort G5 heeft in AnodizedOS een eigen vechter, en elke soort videokaart een maat. Dit is het team van jouw Mac." if b else "Elke soort G5 heeft in AnodizedOS een eigen vechter. Dit is die van jouw Mac."), beeld
    except Exception as e: print("weetjes: no team:", e, file=sys.stderr); return None   # a picture must never stop an installation
def lijst(en, team=False):
    """this Mac first, then the others in another order every time; None = measure at the moment it is shown"""
    r = [(v(), k, *(e if en else n)) for v, k, e, n in VAST]; random.shuffle(r); m = deze_mac(en); uit = [w for w in (m, ons_team(en) if team else None) if w] + r
    if nu(en): uit.insert(2, None)
    return uit
