import subprocess, textwrap, sys
from PIL import Image, ImageDraw, ImageFont
R="/home/claude/extrategyx-media/"
F="/usr/share/fonts/truetype/google-fonts/Poppins-"
def f(w,s): return ImageFont.truetype(F+w+".ttf",s)
NAVY=(11,30,63); BLUE=(30,79,163); Y=(255,210,63); W=(255,255,255); RED=(230,57,70)
caps=[("1","princesa-001-precio-9900.mp4","¿Por qué todo cuesta $9.900 y no $10.000?","Precios psicológicos"),
("2","princesa-003-cafe-mediano.mp4","¿Por qué existe el café mediano?","Efecto señuelo"),
("3","princesa-007-menu-sin-signo.mp4","¿Por qué el menú no tiene el signo $?","El dolor de pagar"),
("4","princesa-016-plato-caro-ancla.mp4","¿Por qué el plato más caro va primero?","Efecto ancla"),
("5","princesa-017-mermeladas.mp4","¿Más opciones venden más?","La paradoja de elegir")]
pr=Image.open(R+"assets/princesa-ceo.png").convert("RGBA")
def bg():
    im=Image.new("RGB",(1920,1080),NAVY); d=ImageDraw.Draw(im)
    for y in range(1080):
        t=y/1080; d.line([(0,y),(1920,y)],fill=tuple(int(NAVY[i]*(1-t)+BLUE[i]*t*0.6+NAVY[i]*t*0.4) for i in range(3)))
    return im
def princesa(im,x,y,h):
    p=pr.copy(); p.thumbnail((h,h)); im.paste(p,(x,y),p)
def wrap(d,txt,font,maxw):
    words=txt.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def panel(n,title,tag):
    im=bg(); d=ImageDraw.Draw(im)
    d.text((80,150),f"TRUCO {n} DE 5",font=f("Bold",44),fill=Y)
    y=230
    for l in wrap(d,title,f("Bold",62),560): d.text((80,y),l,font=f("Bold",62),fill=W); y+=84
    d.rounded_rectangle((80,y+30,80+d.textlength(tag,font=f("Bold",38))+48,y+100),18,fill=RED)
    d.text((104,y+42),tag,font=f("Bold",38),fill=W)
    for i in range(5):
        c=Y if i<int(n) else (60,80,120); d.rounded_rectangle((80+i*70,960,130+i*70,976),8,fill=c)
    princesa(im,1390,330,520)
    d.text((1420,900),"extrategyx.com",font=f("Bold",42),fill=Y)
    return im
def card(lines,sub,name):
    im=bg(); d=ImageDraw.Draw(im); y=260
    for i,l in enumerate(lines):
        fo=f("Bold",76); col=Y if i==0 else W
        d.text(((1920-d.textlength(l,font=fo))/2-260,y),l,font=fo,fill=col); y+=112
    fo=f("Medium",46); d.text(((1920-d.textlength(sub,font=fo))/2-260,y+40),sub,font=fo,fill=W)
    princesa(im,1400,320,520); im.save(name)
for n,fn,t,tag in caps: panel(n,t,tag).save(f"p{n}.png")
card(["5 TRUCOS DE PSICOLOGÍA","DE PRECIOS","que usan las grandes marcas"],"Te los explica Princesa 🐾".replace(" 🐾",""),"intro.png")
card(["¿CUÁL TE SORPRENDIÓ MÁS?","Comenta una patita","y te respondo"],"¿Quieres aplicarlos en tu negocio? extrategyx.com","outro.png")
