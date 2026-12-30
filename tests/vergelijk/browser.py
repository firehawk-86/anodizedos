#!/usr/bin/python3 -I
"""browser.py [PORT]: a measuring page for the two browsers (Anode, PowerFox).
Start it on the PC, open http://PC:8770/ on the G5. The page does its tests by
itself (about a minute, three rounds) and sends the numbers back; they are
printed in the same form as vergelijk.sh, so tabel.py can read them.
No thousands of floats: Gecko needs time for the square of their number, and no page of today does that.
Old JavaScript only (ES5, XMLHttpRequest): the browser on Leopard is older."""
import http.server
import json
import sys

PAGINA = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Meten</title><style>
body{font:15px sans-serif;margin:0;background:#fff;color:#222} #s{position:fixed;top:0;left:0;right:0;padding:10px;background:#246;color:#fff;z-index:9}
#v{margin-top:60px} .k{display:inline-block;vertical-align:top;width:220px;margin:8px;padding:10px;border:1px solid #bbb;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,.3);background:linear-gradient(#fff,#e8eef6)}
</style></head><body><div id="s">Even wachten...</div><div id="v"></div><canvas id="c" width="800" height="400" style="display:none"></canvas><script>
var S=document.getElementById('s'),V=document.getElementById('v'),uit=[],ronde=1,nu=function(){return window.performance&&performance.now?performance.now():+new Date();};
function klaar(n,v,e,b){uit.push([ronde,n,v,e,b]);}
function duur(n,f){var t=nu();f();klaar(n,nu()-t,'ms','laag');}
var taken=[
 ['rekenen',function(){duur('web-rekenen',function(){var a=0,i,x=1;for(i=0;i<2e7;i++){x=(x*1103515245+12345)&0x7fffffff;a^=x>>3;}window.zz=a;});}],
 ['komma',function(){duur('web-komma',function(){var a=0,i;for(i=1;i<6e6;i++)a+=Math.sqrt(i)/(i+0.5);window.zz=a;});}],
 ['tekst',function(){duur('web-tekst',function(){var a=[],i,s;for(i=0;i<60000;i++)a.push('woord'+(i*7919%60000));s=a.join(' ');s=s.replace(/woord(\d)(\d*)/g,'$2-$1');a=s.split(' ');a.sort();window.zz=a.length+s.indexOf('59999');});}],
 ['lijsten',function(){duur('web-lijsten',function(){var a=[],i,m={},t;for(i=0;i<150000;i++)a.push({n:i*31%150000,s:'x'+i});a.sort(function(p,q){return p.n-q.n;});for(i=0;i<a.length;i++)m[a[i].s]=a[i].n;t=JSON.stringify(a.slice(0,40000));window.zz=JSON.parse(t).length;});}],
 ['pagina',function(){duur('web-pagina',function(){var i,h='';for(i=0;i<3000;i++)h+='<div class="k"><b>Kaart '+i+'</b><p>Een stukje tekst dat over <i>twee of drie</i> regels loopt, met <a href="#">een link</a> erin.</p></div>'+(i%3?'':'<p>Gewone tekst tussen de kaarten door, lang genoeg om bij elke breedte van het venster weer anders over de regels te lopen, zoals in een artikel.</p>');V.innerHTML=h;window.zz=document.body.offsetHeight;for(i=0;i<10;i++){V.style.width=(700+i*50)+'px';window.zz+=document.body.offsetHeight;}V.style.width='';});}],
 ['tekenen',function(){duur('web-tekenen',function(){var c=document.getElementById('c').getContext('2d'),i;for(i=0;i<20000;i++){c.fillStyle='rgba('+(i%255)+',90,'+(i*7%255)+',.5)';c.fillRect(i*13%800,i*7%400,60,40);if(i%10===0){c.beginPath();c.arc(i%800,i%400,30,0,7);c.fill();}}window.zz=c.getImageData(5,5,1,1).data[0];});}]
];
function schuiven(verder){var n=0,t=nu(),y=0,vorige=t,ergst=0,raf=window.requestAnimationFrame||window.mozRequestAnimationFrame;if(!raf){verder();return;}
 function stap(){var x=nu();ergst=Math.max(ergst,x-vorige);vorige=x;n++;y+=40;window.scrollTo(0,y);if(x-t<6000)raf(stap);else{klaar('web-schuiven',n*1000/(x-t),'beelden/s','hoog');klaar('web-schuiven-hapering',ergst,'ms','laag');window.scrollTo(0,0);verder();}}raf(stap);}
function stuur(){var x=new XMLHttpRequest();x.open('POST','/uit',true);x.onload=function(){S.innerHTML='Klaar, dank je. Je mag dit venster sluiten.';};x.send(JSON.stringify({wie:navigator.userAgent,scherm:window.innerWidth+'x'+window.innerHeight,uit:uit}));}
function doe(i){if(i<taken.length){S.innerHTML='Ronde '+ronde+' van 3: '+taken[i][0]+'...';setTimeout(function(){taken[i][1]();setTimeout(function(){doe(i+1);},300);},100);}
 else{S.innerHTML='Ronde '+ronde+' van 3: schuiven... (muis even stil)';schuiven(function(){V.innerHTML='';ronde++;if(ronde<=3)doe(0);else stuur();});}}
window.onload=function(){setTimeout(function(){doe(0);},2500);};
</script></body></html>"""


class Antwoord(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b = PAGINA.encode() if self.path == '/' else b''
        self.send_response(200 if b else 404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        d = json.loads(self.rfile.read(min(int(self.headers.get('Content-Length', 0)), 200000)))
        print('# browser:', str(d['wie'])[:200].replace('\n', ' '))
        print('# window:', str(d['scherm'])[:20])
        for r, n, v, e, b in d['uit']:
            print(f'{int(r)}\t{str(n)[:40]}\t{float(v):.3f}\t{str(e)[:12]}\t{str(b)[:5]}')
        print('# done', flush=True)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


http.server.HTTPServer(('', int(sys.argv[1]) if len(sys.argv) > 1 else 8770), Antwoord).serve_forever()
