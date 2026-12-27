#!/usr/bin/python3
# openen.py [NAME...]: (on the G5, in the desktop's environment) how long programs take to open: until the window is there, and until the machine is quiet again (= usable); every program twice (first time / again). Closes only the windows it opened itself and uses own profiles for Firefox and LibreOffice.
import subprocess,time,sys,os,signal
P={'files':'thunar /usr/share','terminal':'xfce4-terminal --disable-server','editor':'mousepad --disable-server','settings':'xfce4-settings-manager','pdf':'atril','calculator':'galculator','launchpad':'','programs':'anodizedos-programmas','firefox':'firefox --no-remote --profile /tmp/kan/pf-open about:blank','writer':'libreoffice -env:UserInstallation=file:///tmp/kan/lo-open --norestore --nologo --writer','calc':'libreoffice -env:UserInstallation=file:///tmp/kan/lo-open --norestore --nologo --calc','vlc':'vlc','mpv':'mpv --force-window --idle','gapless':'g4music','gimp':'gimp --no-splash','audio':'pavucontrol','disks':'gnome-disks'}
wins=lambda:{l.split()[0]:l for l in subprocess.run(['wmctrl','-l'],capture_output=True,text=True).stdout.splitlines()}
def cpu():
    a=[int(x) for x in open('/proc/stat').readline().split()[1:9]]; return sum(a),a[3]+a[4]
os.makedirs('/tmp/kan/pf-open',exist_ok=True); open('/tmp/kan/pf-open/user.js','w').write('user_pref("browser.shell.checkDefaultBrowser",false);user_pref("browser.aboutwelcome.enabled",false);user_pref("datareporting.policy.dataSubmissionEnabled",false);')
for n in sys.argv[1:] or [k for k in P if P[k]]:
    r=[]
    for k in range(2):
        old=wins(); s=time.time(); p=subprocess.Popen(P[n].split(),stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True); w=q=None
        while time.time()-s<25:
            time.sleep(.04); new=[i for i in wins() if i not in old]
            if new: w=time.time()-s; break
        if w:
            a=cpu(); t0=time.time()
            while time.time()-s<30:
                time.sleep(.25); b=cpu(); busy=1-(b[1]-a[1])/max(1,b[0]-a[0]); a=b
                if busy<.12: q=t0-s; break
                t0=time.time()
        r.append('%s window %s ready %s'%('first' if k==0 else 'again','%.1f'%w if w else 'none','%.1f'%q if q else '>30'))
        for i in wins():
            if i not in old: subprocess.run(['wmctrl','-ic',i])
        for i in range(12):
            if p.poll() is not None: break
            time.sleep(.2)
        try: os.killpg(p.pid,signal.SIGTERM)
        except ProcessLookupError: pass
        time.sleep(.5)
    print('%-11s %s'%(n,'  |  '.join(r)),flush=True)
