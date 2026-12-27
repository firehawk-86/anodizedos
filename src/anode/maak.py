#!/usr/bin/python3
"""maak.py FONT.otf: make src/anode/branding (browser/branding/anode of the Firefox source) out of icoon.svg and one name. Needed only after a change of icon or name; the result is in git.
FONT: Inter SemiBold (OFL), used for the word mark only and drawn as shapes. Needs fontTools, Pillow, rsvg-convert.
Mozilla's rule (mozilla.org/foundation/trademarks/distribution-policy): a changed Firefox may not be spread under that name or logo; saying truthfully what it is built from is allowed, trademarkInfo does that."""
import io, os, re, shutil, subprocess, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image
NAME = "Anode"; H = os.path.dirname(os.path.abspath(__file__)); O = H + "/branding"; MPL = "This Source Code Form is subject to the terms of the Mozilla Public\n{0}License, v. 2.0. If a copy of the MPL was not distributed with this\n{0}file, You can obtain one at http://mozilla.org/MPL/2.0/."
shutil.rmtree(O, ignore_errors=True)
def w(p, t): p = f"{O}/{p}"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(t)
hek = "# " + MPL.format("# ") + "\n\n"; ster = "/* " + MPL.format(" * ") + " */\n\n"
full = open(H + "/icoon.svg").read()                                                      # ball on its graphite plate: dock, menu, window list
bare = re.sub(r"(</defs>).*?(<defs>)", r"\1\2", full, count=1, flags=re.S).replace('viewBox="0 0 256 256"', 'viewBox="22 26 212 212"'); assert bare.count("<svg") == 1 and bare != full   # ball only: tabs, start page, About
priv = bare
for a_, b_ in (("#ffffff", "#a9adb6"), ("#d9dce2", "#5d6169"), ("#8d919b", "#33353c"), ("#17181c", "#0c0c0f")): assert a_ in priv; priv = priv.replace(f'stop-color="{a_}"', f'stop-color="{b_}"') if a_ != "#17181c" else priv.replace(a_, b_)   # private window: the same ball in graphite
def png(svg, s): return Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(s), "-h", str(s)], input=svg.encode(), capture_output=True, check=True).stdout)).convert("RGBA")
def beeld(svg, s, n): os.makedirs(os.path.dirname(f"{O}/{n}"), exist_ok=True); png(svg, s).save(f"{O}/{n}", optimize=True)
for s in (16, 22, 24, 32, 48, 64, 128, 256): beeld(bare if s < 48 else full, s, f"default{s}.png")
for n, v in (("about-logo", bare), ("about-logo-private", priv)): beeld(v, 192, f"content/{n}.png"); beeld(v, 384, f"content/{n}@2x.png")   # two equal files would stop Mozilla's packager (find-dupes.py)
png(bare, 64).save(O + "/document.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)]); w("content/about-logo.svg", bare)
a = Image.new("RGB", (300, 236), "#1e1e20"); b = png(bare, 160); a.paste(b, (70, 38), b); a.save(O + "/content/about.png", optimize=True)
w("content/document_pdf.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><path d="M14 4h26l12 12v42a2 2 0 0 1-2 2H14a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z" fill="#f5f5f7" stroke="#8d919b" stroke-width="2"/><path d="M40 4v12h12" fill="none" stroke="#8d919b" stroke-width="2"/><path d="M20 28h24M20 36h24M20 44h15" stroke="#2f74c8" stroke-width="4" stroke-linecap="round"/></svg>\n')
import math
gat = "".join(f'<circle cx="{16 + x}" cy="{16 + y}" r="1.55" fill="#000"/>' for x, y in ((-4.2, -8.2), (.3, -8.6), (4.6, -7.6), (-7.6, -4), (-2.6, -4.2), (2.4, -4), (-6.4, 9.4), (-1.6, 10), (3.4, 9.2), (7, 6)))
open(H + "/symbolisch.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><mask id="m"><rect width="32" height="32" fill="#fff"/>{gat}<path d="M4 20.5C12 21 21 17 27 9.6" fill="none" stroke="#000" stroke-width="5.4"/><circle cx="27.4" cy="8.6" r="4.8" fill="#000"/></mask><circle cx="16" cy="16" r="13" fill="#2e3436" mask="url(#m)"/><path d="M4 20.5C12 21 21 17 27 9.6" fill="none" stroke="#2e3436" stroke-width="2.2" stroke-linecap="round"/><circle cx="27.4" cy="8.6" r="3" fill="#2e3436"/></svg>\n')
f = TTFont(sys.argv[1]); gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]; x, d = 0, ""; k = 76 / f["OS/2"].sCapHeight
for c in NAME: g = cm[ord(c)]; p = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}"); gs[g].draw(TransformPen(p, (k, 0, 0, -k, x * k, 88))); d += p.getCommands(); x += hm[g][0] - 24
for n in ("about-wordmark", "firefox-wordmark"): w(f"content/{n}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x * k:.0f} 112"><title>{n}</title><path fill="context-fill" d="{d}"/></svg>\n')   # the second name is asked for by the start page and the private window
w("content/aboutDialog.css", ster + """@media not ((prefers-contrast) and (prefers-color-scheme: light)) {
  #aboutDialogContainer { background-color: #1e1e20; color: #fff; color-scheme: dark; }
  #bottomBox { background-color: #17171a; }
  #trademark { color: #a8a8ad; }
}
#rightBox { background-size: auto 44px; margin-inline: 30px; padding-top: 76px; -moz-context-properties: fill; fill: #fff; }
#bottomBox { padding: 15px 10px; }
/* Mozilla's text about its own community, donations, terms of use and privacy notice: true for Firefox, not for a browser made by somebody else. The licences stay. */
#communityDesc, #contributeDesc, .bottom-link:not([href="about:license"]) { display: none; }
#trademark { font-size: small; text-align: center; margin-block: 10px; }
""")
w("content/gaatjes-donker.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">' + "".join(f'<circle cx="{x}" cy="{x + 1}" r="5" fill="#29292d"/><circle cx="{x}" cy="{x}" r="5" fill="#17171a"/>' for x in (9, 27)) + "</svg>\n")   # private window; the start page has the same tile inside its style, see zet.py
names = ("about.png", "about-logo.png", "about-logo.svg", "about-logo@2x.png", "about-wordmark.svg", "about-logo-private.png", "about-logo-private@2x.png", "document_pdf.svg", "firefox-wordmark.svg", "gaatjes-donker.svg", "aboutDialog.css")
w("content/jar.mn", hek + "browser.jar:\n% content branding %content/branding/ contentaccessible=yes\n" + "".join(f"  content/branding/{n}\n" for n in names) + "  content/branding/document.ico  (../document.ico)\n" + "".join(f"  content/branding/icon{s}.png  (../default{s}.png)\n" for s in (16, 32, 48, 64, 128)))
w("content/moz.build", hek + 'JAR_MANIFESTS += ["jar.mn"]\n'); w("locales/moz.build", hek + 'JAR_MANIFESTS += ["jar.mn"]\n')
w("locales/jar.mn", "#filter substitution\n" + hek + "[localization] @AB_CD@.jar:\n  branding                                          (%*.ftl)\n\n@AB_CD@.jar:\n% locale branding @AB_CD@ %locale/branding/\n  locale/branding/brand.properties (%brand.properties)\n")
def ftl(tm): return hek + "".join(f"-brand-{n}-name = {NAME}\n" for n in ("shorter", "short", "shortcut", "full", "product")) + f"-vendor-short-name = AnodizedOS\ntrademarkInfo = {tm}\n"
EN = f"{NAME} is built from the source code of Firefox. Firefox is a trademark of the Mozilla Foundation; Mozilla does not make or support {NAME}."
NL = f"{NAME} is gemaakt uit de broncode van Firefox. Firefox is een handelsmerk van de Mozilla Foundation; Mozilla maakt en ondersteunt {NAME} niet."
w("locales/en-US/brand.ftl", ftl(EN)); w("locales/en-US/brand.properties", hek + f"brandShorterName={NAME}\nbrandShortName={NAME}\nbrandFullName={NAME}\n")
# The same names again for language packs, whose own files say Firefox: zet.py lets these win. "nl" for Dutch, "all" for every other language.
def sub(home, sug, scr, tr): return hek + open(H + "/brandings-dienst.ftl").read() + "".join(f"-{k}-brand-name = {v}\n" for k, v in (("firefox-home", home), ("firefox-suggest", sug), ("firefoxview", NAME + " View"), ("firefoxlabs", NAME + " Labs"), ("screenshots", scr), ("translations", tr)))
for l, tm, s in (("all", EN, (f"{NAME} Home", f"{NAME} Suggest", f"{NAME} Screenshots", f"{NAME} Translations")), ("nl", NL, (f"{NAME}-startpagina", f"{NAME} Suggesties", f"{NAME} Screenshots", f"{NAME} Vertalingen"))): w(f"taal/{l}/brand.ftl", ftl(tm)); w(f"taal/{l}/brandings.ftl", sub(*s))
w("configure.sh", hek + f"MOZ_APP_DISPLAYNAME={NAME}\n")
w("moz.build", hek + 'DIRS += ["content", "locales"]\n\nDIST_SUBDIR = "browser"\nexport("DIST_SUBDIR")\n\ninclude("../branding-common.mozbuild")\nFirefoxBranding()\n\nfor taal in ("all", "nl"):\n    FINAL_TARGET_FILES.localization["anode-" + taal].branding += ["taal/%s/brand.ftl" % taal]\n    FINAL_TARGET_FILES.localization["anode-" + taal].toolkit.branding += ["taal/%s/brandings.ftl" % taal]\n')
w("pref/firefox-branding.js", ster + """pref("startup.homepage_override_url", "");
pref("startup.homepage_welcome_url", "");
pref("startup.homepage_welcome_url.additional", "");
// no updates from Mozilla: a new version comes with AnodizedOS
pref("app.update.interval", 86400);
pref("app.update.promptWaitTime", 691200);
pref("app.update.url.manual", "");
pref("app.update.url.details", "");
pref("app.update.checkInstallTime.days", 63);
pref("app.update.badgeWaitTime", 4);
pref("app.releaseNotesURL", "https://www.firefox.com/%LOCALE%/firefox/%VERSION%/releasenotes/");
pref("app.releaseNotesURL.aboutDialog", "https://www.firefox.com/%LOCALE%/firefox/%VERSION%/releasenotes/");
pref("devtools.selfxss.count", 5);
""")
print(sum(len(f) for _, _, f in os.walk(O)), "files in", O)
