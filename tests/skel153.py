#!/usr/bin/env python3
# skel153.py HOME OUT: take from a used Firefox profile (HOME, closed tidily) only what a new user needs to start quickly, and refuse everything that could identify somebody.
# Nothing is taken unless it is named here. The lists of dangerous sites stay where tests/lijsten-skel.sh puts them.
import sys,os,re,json,shutil,sqlite3,struct,uuid,subprocess
H,OUT=sys.argv[1:3]; P='.mozilla/firefox/poweros.default'; C='.cache/mozilla/firefox/poweros.default'; REAL=os.environ.get('REALHOME','/home/power')
PREFS=r'''extensions\.(webextensions\.uuids|webextensions\.ExtensionStorageIDB\.(migrated\.uBlock0@raymondhill\.net|enabled)|activeThemeID|lastAppVersion|lastPlatformVersion|lastAppBuildId|databaseSchema|signatureCheckpoint|getAddons\.databaseSchema|blocklist\.pingCountVersion|colorway-builtin-themes-cleanup|pendingOperations|pictureinpicture\.enable_picture_in_picture_overrides)
services\.settings\.(last_etag|last_update_seconds|[a-z-]+\.[a-z0-9-]+\.last_check)
browser\.(migration\.version|proton\.toolbar\.version|newtabpage\.storageVersion|pagethumbnails\.storage_version|policies\.applied|urlbar\.quicksuggest\.migrationVersion|termsofuse\.prefMigrationCheck|bookmarks\.restore_default_bookmarks|uiCustomization\.state|pageActions\.persistedActions|contentblocking\.category|download\.viewableInternally\.typeWasRegistered\.[a-z]+)
distribution\.iniFile\.exists\.(appversion|value)
gecko\.handlerService\.defaultHandlersVersion
network\.cookie\.(CHIPS\.lastMigrateDatabase|validation\.lastEpoch)
nimbus\.migrations\.[a-z-]+
app\.normandy\.(first_run|migrationsApplied)
pdfjs\.(migrationVersion|enabledCache\.state)
privacy\.(bounceTrackingProtection\.hasMigratedUserActivationData|trackingprotection\.allow_list\.hasMigratedCategoryPrefs)
toolkit\.telemetry\.(previousBuildID|reportingpolicy\.firstRun)
media\.gmp\.storage\.version\.observed'''.split('\n')
ok=re.compile('|'.join('(?:%s)'%p for p in PREFS)); FILES=['compatibility.ini','extensions.json','addonStartup.json.lz4','extension-preferences.json','extension-settings.json','extension-store/data.safe.bin','containers.json','storage/permanent/.metadata-v2']+os.environ.get('EXTRA','').split()
TREES=['security_state','storage/permanent/chrome']; stop=[]
shutil.rmtree(OUT,ignore_errors=True)
src=os.path.join(H,P); dst=os.path.join(OUT,P); os.makedirs(dst+'/extensions')
def cp(a,b): os.makedirs(os.path.dirname(b),exist_ok=True); shutil.copy2(a,b)
for f in FILES:
    if os.path.exists(f'{src}/{f}'): cp(f'{src}/{f}',f'{dst}/{f}')
    else: print('not there:',f)
for t in TREES:
    if os.path.isdir(f'{src}/{t}'): shutil.copytree(f'{src}/{t}',f'{dst}/{t}',ignore=lambda d,n: [x for x in n if d.endswith('/idb') and not x.startswith('3870112724rsegmnoittet-es')])   # only the database of Mozilla's public lists (not: push, new tab, studies)
kept=[l for l in open(f'{src}/prefs.js',encoding='utf8') if (m:=re.match(r'user_pref\("([^"]+)"',l)) and ok.fullmatch(m.group(1))]
if not any('autoDisableScopes' in l for l in kept): kept.append('user_pref("extensions.autoDisableScopes", 14);\n')   # 14 = add-ons that lie in the profile itself are on at once
open(f'{dst}/prefs.js','w',encoding='utf8').writelines(sorted(kept))
uu=json.loads(json.loads('"'+re.search(r'webextensions\.uuids", "(.*)"\);',''.join(kept)).group(1)+'"')); ub=uu['uBlock0@raymondhill.net']
sd=f'{src}/storage/default'
for d in (os.listdir(sd) if os.path.isdir(sd) else []):
    if d.startswith('moz-extension+++'+ub): shutil.copytree(f'{sd}/{d}',f'{dst}/storage/default/{d}')
cp(f'{src}/extensions/uBlock0@raymondhill.net.xpi',f'{dst}/extensions/uBlock0@raymondhill.net.xpi')
lp=f'{src}/extensions/langpack-nl@firefox.mozilla.org.xpi'
if os.path.exists(lp): cp(lp,f'{dst}/extensions/langpack-nl@firefox.mozilla.org.xpi')
# a sync id per add-on is made at random: use one that follows from the add-on's name
x=json.load(open(f'{dst}/extensions.json')); 
for a in x['addons']:
    if a.get('syncGUID'): a['syncGUID']='{%s}'%uuid.uuid5(uuid.NAMESPACE_URL,'poweros:'+a['id'])
json.dump(x,open(f'{dst}/extensions.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
# ready-made start caches, only valid for this build of Firefox (urlCache.bin holds paths of this one home)
sc=f'{H}/{C}/startupCache'
names=set(os.listdir(sc)); print('start caches:',sorted(names))
for f in sorted(names):   # Firefox renames NAME.bin to NAME-current.bin when it uses it and writes a new NAME.bin only when something changed: take the newest, under its normal name
    n=f.replace('-current.bin','.bin')
    if not re.fullmatch(r'scriptCache(-child)?\.bin|startupCache\.8\.\w+|webext\.sc\.lz4',n) or (n!=f and n in names): continue
    cp(f'{sc}/{f}',f'{OUT}/{C}/startupCache/{n}')
# databases: everything in one file, whole
for r,_,fs in os.walk(OUT):
    for f in fs:
        if f.endswith('.sqlite'):
            c=sqlite3.connect(f'{r}/{f}'); c.execute('pragma wal_checkpoint(truncate)'); c.execute('pragma journal_mode=delete'); good=c.execute('pragma integrity_check').fetchone()==('ok',); c.close()
            if not good: stop.append('damaged database '+f)
for r,ds,fs in os.walk(OUT):
    for f in fs:
        if f.endswith(('-wal','-shm')): os.remove(f'{r}/{f}')
        else: os.chmod(f'{r}/{f}',0o600)
    os.chmod(r,0o700)
# --- checks
U=re.compile(rb'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'); allowed={v.encode() for v in uu.values()}|{str(uuid.uuid5(uuid.NAMESPACE_URL,'poweros:'+a['id'])).encode() for a in x['addons']}
def unlz4(s):   # one LZ4 block
    o=bytearray(); i=0
    while i<len(s):
        t=s[i]; i+=1; n=t>>4
        if n==15:
            while True:
                b=s[i]; i+=1; n+=b
                if b<255: break
        o+=s[i:i+n]; i+=n
        if i>=len(s): break
        k=s[i]|s[i+1]<<8; i+=2; n=t&15
        if n==15:
            while True:
                b=s[i]; i+=1; n+=b
                if b<255: break
        for _ in range(n+4): o.append(o[-k])
    return bytes(o)
def text(f):
    d=open(f,'rb').read()
    if d[:8]==b'mozLz40\0': 
        d=unlz4(d[12:])
    return d
for r,_,fs in os.walk(dst):
    for f in fs:
        p=f'{r}/{f}'; rel=os.path.relpath(p,dst)
        if '/idb/' in rel or rel.startswith(('security_state','extensions/')): continue
        d=text(p); bad={u for u in U.findall(d)}-allowed
        if bad: stop.append(f'unknown id in {rel}: {sorted(bad)[:4]}')
        for h in set(re.findall(rb'/(?:home|tmp|root)/[\w.-]+(?:/[\w.-]+)?',d)):
            if not (h+b'/').startswith(REAL.encode()+b'/'): stop.append(f'strange path in {rel}: {h}')
for l in kept:
    if 'uuids' not in l and re.search(r'[0-9a-f]{24,}|@(?!raymondhill|mozilla)[a-z]+\.[a-z]{2,}(?<!mozilla\.org)',l): stop.append('looks like an id: '+l[:120])
# every random number that Firefox made for this one profile (settings that were not taken, telemetry, push, accounts) may appear nowhere in the result, not in databases or caches either
ids=set()
for l in open(f'{src}/prefs.js',encoding='utf8'):
    if l in kept: continue
    ids|={m.encode() for m in re.findall(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])',l)}
    if (m:=re.search(r'storeID", "([^"]+)"',l)): ids.add(m.group(1).encode())
for f in ('datareporting/state.json','times.json','sessionCheckpoints.json'):
    if os.path.exists(f'{src}/{f}'): ids|=set(U.findall(open(f'{src}/{f}','rb').read()))
ids-=allowed|{b'beefbeef-beef-beef-beef-beeefbeefbee',b'b0bacafe-b0ba-cafe-b0ba-cafeb0bacafe',b'c0ffeec0-ffee-c0ff-eec0-ffeec0ffeec0',b'decafdec-afde-cafd-ecaf-decafdecafde'}   # the last four mean 'telemetry is off' and are the same everywhere
bad=[(os.path.relpath(f'{r}/{f}',OUT),i) for r,_,fs in os.walk(OUT) for f in fs for d in [open(f'{r}/{f}','rb').read()] for i in ids|{x.encode() for x in os.environ.get('NOOIT','').split()} if i in d]
print('looked for',len(ids),'random numbers of the test profile in every file: found',len(bad)); stop+=[f'number of this profile in {a}: {b}' for a,b in bad]
print(subprocess.run(['du','-sh',OUT],capture_output=True,text=True).stdout.strip(),'-',len(kept),'settings')
if stop: print('STOP:\n '+'\n '.join(stop)); shutil.rmtree(OUT+'-afgekeurd',ignore_errors=True); os.rename(OUT,OUT+'-afgekeurd'); sys.exit(1)
print('READY')
