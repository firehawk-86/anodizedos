"""Helper of proef.py: draws the menu bar on a wallpaper, with the real icons and clock cut out of screenshots. Needs the scratch folder S (fonts, symtmp)."""
import os,sys,io,subprocess
from PIL import Image,ImageDraw,ImageFont
S="/tmp/claude-1000/s/783327356504/scratchpad"; R=os.path.expanduser("~/Work/poweros/tests/run/")
F=lambda w,s: ImageFont.truetype(f"{S}/inter/usr/share/fonts/opentype/inter/Inter-{w}.otf",s)
def sym(ink,name,n): 
    s=open(f"{S}/symtmp/{name}.svg").read().replace("#1d1d1f",ink); return Image.open(io.BytesIO(subprocess.run(["rsvg-convert","-w",str(n),"-h",str(n)],input=s.encode(),capture_output=True,check=True).stdout)).convert("RGBA")
def right(shot,wall,box,ink):
    # cut the real icons + clock out of a real screenshot: alpha from the difference with the bar behind it
    a=Image.open(shot).convert("L").crop(box); px=a.load(); m=Image.new("L",a.size)
    for x in range(a.width):
        bg=px[x,2]
        for y in range(a.height):
            t=(bg-px[x,y])/(bg-29) if ink=="#1d1d1f" else (px[x,y]-bg)/(245-bg); m.putpixel((x,y),max(0,min(255,round(255*(t-.06)/.94))))
    i=Image.new("RGBA",a.size,ink); i.putalpha(m); return i
def bar(wall,dark,app,name="c-pitjes-dik",W=1280,H=110,sh=None):
    im=Image.open(wall).convert("RGB").resize((1280,800),Image.LANCZOS); ink="#f5f5f7" if dark else "#1d1d1f"
    col,a=((22,23,26),.80) if dark else ((245,245,247),.92)   # less see-through than now (light .72): the holes must not show behind the text
    b=im.crop((0,0,1280,26)); im.paste(Image.blend(b,Image.new("RGB",b.size,col),a),(0,0))
    l=im.crop((0,26,1280,27)); im.paste(Image.blend(l,Image.new("RGB",l.size,(0,0,0)),.12 if not dark else .15),(0,26))
    s=sym(ink,name,16); im.paste(s,(8,5),s); ImageDraw.Draw(im).text((32,12.5),app,font=F("Medium",13.4),fill=ink,anchor="lm")
    shot,box=(R+"v1.png",(1040,1,1280,25)) if dark else (R+"nu-stick.png",(1040,1,1280,25)); r=right(shot,None,box,ink); im.paste(r,(1040,1),r); return im
if __name__=="__main__":
    A=os.path.expanduser("~/Work/poweros/ontwerp-anodizedos/uit/achtergrond/"); out=[]
    for w,d,t in ((A+"Perforated-Light.jpg",0,"AnodizedOS"),(A+"Perforated-Dark.jpg",1,"AnodizedOS")):
        i=bar(w,d,t); i.save(f"{S}/kijk/tb/vol-{d}.png"); out+=[i.crop((0,0,520,60)).resize((1560,180),Image.LANCZOS),i.crop((760,0,1280,60)).resize((1560,180),Image.LANCZOS)]
    im=Image.new("RGB",(1560,4*190),"#888"); [im.paste(o,(0,n*190)) for n,o in enumerate(out)]; im.save(S+"/kijk/tb/nieuw.png")
