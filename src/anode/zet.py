#!/usr/bin/python3
"""zet.py SOURCE: make a Firefox 153 source tree into Anode. Run it on a clean tree, after the patches (ff153-pgo.sh, step src); then build with --with-branding=browser/branding/anode.
Only the look and the visible name change. MOZ_APP_NAME, remoting name, profile folder, user agent and package name stay "firefox": logins and sites keep working.
Every place is checked: when Mozilla changes a line this stops and says which one."""
import base64, os, shutil, sys
S = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); D = S + "/browser/branding/anode"; todo = {}
def sub(f, a, b, n=1):
    t = todo.get(f) or open(f"{S}/{f}", encoding="utf-8").read(); assert b not in t, f"{f}: done before, use a clean tree"; assert t.count(a) == n, f"{f}: {t.count(a)} times, not {n}: {a[:70]!r}"; todo[f] = t.replace(a, b)
# 1. Names of parts that carry the browser's name. Services of Mozilla itself (Monitor, Relay, VPN, ...) keep theirs.
for k, v in (("firefox-home", "Home"), ("firefox-suggest", "Suggest"), ("firefoxview", "View"), ("firefoxlabs", "Labs"), ("screenshots", "Screenshots"), ("translations", "Translations")):
    sub("toolkit/locales/en-US/toolkit/branding/brandings.ftl", f"-{k}-brand-name = Firefox {v}\n", f"-{k}-brand-name = Anode {v}\n")
# 2. Language packs bring a brand file of their own that says Firefox. They are signed by Mozilla and stay as they are; our names go in front, the way Mozilla's own start page does it (AboutNewTabResourceMapping, shadow source).
X = "toolkit/components/extensions/Extension.sys.mjs"
sub(X, "    L10nRegistry.getInstance().registerSources(fileSources);\n", """    // Anode: our brand names win from those in the language pack.
    const names = this.startupData.languages.includes("nl") ? "nl" : "all";
    fileSources.push(
      new L10nFileSource(
        `anode-${langpackId}`,
        langpackId,
        this.startupData.languages,
        `resource://app/localization/anode-${names}/`
      )
    );

    L10nRegistry.getInstance().registerSources(fileSources);
""")
sub(X, "    ).map(sourceName => `${sourceName}-${this.startupData.langpackId}`);\n", "    ).map(sourceName => `${sourceName}-${this.startupData.langpackId}`);\n    sourcesToRemove.push(`anode-${this.startupData.langpackId}`);\n")
sub(X, "        this.startupData.chromeEntries\n", '        // Anode: without its brand.properties the one of the application is used.\n        this.startupData.chromeEntries.filter(entry => entry[1] != "branding")\n')
# 3. Start page: the perforated case of the G5, very quiet; our greys and blue instead of purple. One small tile that repeats, so software drawing has nothing to work out.
def tegel(gat, rand):
    c = "".join(f'<circle cx="{x}" cy="{x + 1}" r="5" fill="{rand}"/><circle cx="{x}" cy="{x}" r="5" fill="{gat}"/>' for x in (9, 27))
    return 'url("data:image/svg+xml;base64,' + base64.b64encode(f'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36" viewBox="0 0 36 36">{c}</svg>'.encode()).decode() + '")'
LICHT, DONKER = f"#f5f5f7 {tegel('#e9eaee', '#ffffff')}", f"#1e1e20 {tegel('#17171a', '#29292d')}"
f = "browser/extensions/newtab/css/activity-stream.css"; t = open(f"{S}/{f}", encoding="utf-8").read(); assert "--newtab-wordmark-color" in t and "Anode" not in t
todo[f] = t.rstrip("\n") + f"""

/* Anode */
@media not (prefers-contrast) {{
  :root:root {{ --newtab-wordmark-color: #1d1d1f !important; --newtab-primary-action-background: #2b68b0 !important; --color-accent-primary: #2b68b0 !important; }}
  body {{ background: {LICHT} !important; }}
  @media (prefers-color-scheme: dark) {{
    :root:root {{ --newtab-wordmark-color: #f5f5f7 !important; --newtab-background-color: #1e1e20 !important; --newtab-background-color-secondary: #2f3035 !important; --newtab-background-card: #2f3035 !important; --newtab-text-primary-color: #f5f5f7 !important; --newtab-primary-action-background: #5b9be6 !important; --color-accent-primary: #5b9be6 !important; }}
    body {{ background: {DONKER} !important; }}
  }}
}}
"""
# 4. A private window is always dark, whatever the look of the desktop: that keeps it easy to tell apart.
f = "browser/themes/shared/privatebrowsing/aboutPrivateBrowsing.css"
for a, b, n in (("--background-color-canvas: #25003e;", "--background-color-canvas: #1e1e20;", 1), ("#321c64", "#2f3035", 3), ("rgb(149, 43, 185)", "#6b6e76", 1), ("rgba(149, 43, 185, 0.5)", "#45474e", 1), ("#0060df", "#4482ce", 2)): sub(f, a, b, n)
todo[f] += "\n/* Anode. The page may not load data: pictures, so the tile is a file of the brand. */\n@media not (prefers-contrast) {\n  html.private body { background: #1e1e20 url(\"chrome://branding/content/gaatjes-donker.svg\"); }\n}\n"
# 5. The empty page while a tab opens
f = "browser/themes/shared/tabbrowser/content-area.css"; sub(f, "--tabpanel-background-color: #f9f9fb;", "--tabpanel-background-color: #f5f5f7;"); sub(f, "--tabpanel-background-color: #2b2a33;", "--tabpanel-background-color: #1e1e20;"); sub(f, "--tabpanel-background-color: linear-gradient(45deg, #722291 0%, #45278d 50%, #393473 100%) !important;", "--tabpanel-background-color: #1e1e20 !important;")
# 6. No tile on the start page that carries the Firefox logo
sub("browser/app/profile/firefox.js", 'pref("browser.topsites.useRemoteSetting", true);', 'pref("browser.topsites.useRemoteSetting", false); // Anode: the list below, not the one Mozilla sends')
f = "browser/extensions/newtab/lib/DefaultSites.sys.mjs"; t = open(f"{S}/{f}", encoding="utf-8").read(); assert ",https://addons.mozilla.org" in t; todo[f] = t.replace(",https://addons.mozilla.org", "")
if os.path.exists(D): sys.exit(D + " is there already, use a clean tree")
for f, t in todo.items(): open(f"{S}/{f}", "w", encoding="utf-8").write(t)
shutil.copytree(H + "/branding", D); print(f"Anode: {len(todo)} files changed, brand in browser/branding/anode")
