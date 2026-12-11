"""Avatar v2 del usuario: cara alargada y mandíbula marcada, pelo corto con fade, barba corta,
ojos almendrados café, sonrisa segura. Mismo trazo vectorial que Princesa."""
import subprocess, os
SKIN="#bb8159"; SH="#93603f"; HI="#d59c72"; HAIR="#16100d"; BEARD="#1d1511"
GOLD="#dcb44a"; GOLD_HI="#f6dc8c"

FACE="M300,168 C362,168 404,190 410,244 L417,338 C419,398 411,440 399,462 L358,518 Q300,538 242,518 L201,462 C189,440 181,398 183,338 L190,244 C196,190 238,168 300,168 Z"

def eyes(blink=False, look=0, brow=0):
    o=[]
    for cx,s in ((252,-1),(348,1)):
        cy=300; by=262-brow*8
        # ceja gruesa, recta, un poco caída hacia el centro (mirada segura)
        o.append(f'<path d="M{cx+s*-34},{by+6} Q{cx},{by-6} {cx+s*34},{by-4} L{cx+s*34},{by+6} Q{cx},{by+4} {cx+s*-34},{by+16} Z" fill="{HAIR}"/>')
        if blink:
            o.append(f'<path d="M{cx-26},{cy} Q{cx},{cy+8} {cx+26},{cy}" stroke="#2a1a12" stroke-width="5" fill="none" stroke-linecap="round"/>'); continue
        # ojo almendrado
        o.append(f'<path d="M{cx-27},{cy+2} Q{cx-6},{cy-17} {cx+27},{cy-2} Q{cx+6},{cy+14} {cx-27},{cy+2} Z" fill="#f4eee6"/>')
        ix=cx+look*6
        o.append(f'<clipPath id="e{cx}{int(blink)}"><path d="M{cx-27},{cy+2} Q{cx-6},{cy-17} {cx+27},{cy-2} Q{cx+6},{cy+14} {cx-27},{cy+2} Z"/></clipPath>')
        o.append(f'<g clip-path="url(#e{cx}{int(blink)})"><circle cx="{ix}" cy="{cy}" r="12.5" fill="url(#iris)"/><circle cx="{ix}" cy="{cy}" r="6" fill="#120a06"/>'
                 f'<circle cx="{ix+4}" cy="{cy-4}" r="3.4" fill="#fff"/></g>')
        # párpado superior marcado
        o.append(f'<path d="M{cx-29},{cy+3} Q{cx-6},{cy-19} {cx+29},{cy-3}" stroke="#24150e" stroke-width="5" fill="none" stroke-linecap="round"/>')
        o.append(f'<path d="M{cx-18},{cy-14} Q{cx},{cy-22} {cx+20},{cy-12}" stroke="{SH}" stroke-width="3" fill="none" opacity="0.6"/>')
    return "\n".join(o)

def mouth(kind):
    if kind=="smile":   # sonrisa segura
        return f'''<path d="M266,436 Q300,446 336,432 Q328,458 301,461 Q273,459 266,436 Z" fill="#3a1414"/>
<path d="M270,438 Q300,447 332,435 L330,444 Q300,452 272,446 Z" fill="#f5f0e8"/>
<path d="M278,462 Q300,470 322,461" stroke="#a5604f" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.85"/>'''
    if kind=="half":
        return f'''<path d="M266,438 Q300,442 336,436 Q330,462 300,465 Q272,463 266,438 Z" fill="#3a1414"/>
<path d="M270,440 Q300,444 332,438 L330,446 Q300,449 272,446 Z" fill="#f5f0e8"/>'''
    if kind=="open":
        return f'''<path d="M268,436 Q300,440 334,436 Q332,480 300,484 Q270,480 268,436 Z" fill="#3a1414"/>
<path d="M272,438 Q300,442 330,438 L328,447 Q300,450 274,447 Z" fill="#f5f0e8"/><ellipse cx="300" cy="474" rx="16" ry="7" fill="#c46a72"/>'''
    return f'''<path d="M268,442 Q300,452 334,440" stroke="#7a3d33" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M276,452 Q300,462 324,451" stroke="#a5604f" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.8"/>'''

def head(m="smile", blink=False, look=0, brow=0):
    return f'''
<!-- orejas -->
<path d="M186,292 C166,286 160,312 166,336 C170,356 180,366 192,364 Z" fill="{SKIN}"/>
<path d="M414,292 C434,286 440,312 434,336 C430,356 420,366 408,364 Z" fill="{SKIN}"/>
<path d="M180,306 Q172,326 182,346" stroke="{SH}" stroke-width="4" fill="none"/><path d="M420,306 Q428,326 418,346" stroke="{SH}" stroke-width="4" fill="none"/>
<circle cx="428" cy="358" r="6.5" fill="{GOLD}"/><circle cx="426" cy="356" r="2.3" fill="{GOLD_HI}"/>
<!-- cara -->
<path d="{FACE}" fill="url(#face)"/>
<!-- pómulos marcados -->
<path d="M206,352 Q226,372 236,392" stroke="{SH}" stroke-width="4" fill="none" opacity="0.45"/>
<path d="M394,352 Q374,372 364,392" stroke="{SH}" stroke-width="4" fill="none" opacity="0.45"/>
<!-- barba corta: patillas finas + mandíbula + candado -->
<path d="M188,286 L201,286 C203,356 211,404 230,436 Q248,466 266,478 Q300,488 334,478 Q352,466 370,436 C389,404 397,356 399,286 L412,286 L417,338 C419,398 411,440 399,462 L358,518 Q300,538 242,518 L201,462 C189,440 181,398 183,338 Z" fill="{BEARD}" opacity="0.72"/>
<path d="M258,440 Q262,486 300,492 Q338,486 342,440 Q330,470 300,474 Q270,470 258,440 Z" fill="{BEARD}" opacity="0.72"/>
<!-- bigote -->
<path d="M260,430 Q280,414 300,419 Q320,414 340,428 Q322,426 300,430 Q278,426 260,430 Z" fill="{BEARD}"/>
<!-- nariz -->
<path d="M294,300 Q292,350 282,382" stroke="{SH}" stroke-width="3" fill="none" opacity="0.55"/>
<path d="M276,384 C270,400 288,406 300,402 C312,406 330,400 324,384" stroke="{SH}" stroke-width="5" fill="none" stroke-linecap="round"/>
<ellipse cx="300" cy="388" rx="13" ry="9" fill="{HI}" opacity="0.5"/>
<ellipse cx="288" cy="398" rx="5.5" ry="3" fill="#4a2a1d"/><ellipse cx="312" cy="398" rx="5.5" ry="3" fill="#4a2a1d"/>
{eyes(blink,look,brow)}
{mouth(m)}
<!-- pelo corto, parte de arriba plana, entradas leves -->
<path d="M186,268 C180,196 226,150 300,148 C374,150 420,196 414,268 L406,262 C402,240 392,226 376,220 Q352,208 326,214 Q312,206 300,210 Q288,206 274,214 Q248,208 224,220 C208,226 198,240 194,262 Z" fill="{HAIR}"/>
<path d="M186,268 L194,262 L196,316 Q188,300 186,268 Z" fill="url(#fadeL)"/>
<path d="M414,268 L406,262 L404,316 Q412,300 414,268 Z" fill="url(#fadeL)"/>
<g stroke="#3b2c24" stroke-width="2.6" fill="none" stroke-linecap="round" opacity="0.9">
<path d="M232,176 q5,-6 10,0"/><path d="M256,166 q5,-6 10,0"/><path d="M282,160 q5,-6 10,0"/><path d="M308,160 q5,-6 10,0"/><path d="M334,166 q5,-6 10,0"/><path d="M358,176 q5,-6 10,0"/>
<path d="M244,190 q5,-6 10,0"/><path d="M270,182 q5,-6 10,0"/><path d="M296,178 q5,-6 10,0"/><path d="M322,182 q5,-6 10,0"/><path d="M348,190 q5,-6 10,0"/>
<path d="M216,198 q5,-6 10,0"/><path d="M376,198 q5,-6 10,0"/>
</g>
'''

def full(m="smile", blink=False, look=0, brow=0, aura=True):
    glow = '''<circle cx="300" cy="380" r="300" fill="url(#aura)"/>''' if aura else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900" width="1200" height="1800">
<defs>
<radialGradient id="face" cx="0.42" cy="0.38" r="0.7"><stop offset="0" stop-color="{HI}"/><stop offset="0.55" stop-color="{SKIN}"/><stop offset="1" stop-color="{SH}"/></radialGradient>
<radialGradient id="iris" cx="0.5" cy="0.6" r="0.6"><stop offset="0" stop-color="#6e4222"/><stop offset="1" stop-color="#26150b"/></radialGradient>
<linearGradient id="fadeL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HAIR}" stop-opacity="0.9"/><stop offset="1" stop-color="{HAIR}" stop-opacity="0"/></linearGradient>
<linearGradient id="shirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#24242b"/><stop offset="1" stop-color="#141418"/></linearGradient>
<radialGradient id="aura" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffd23f" stop-opacity="0.35"/><stop offset="0.6" stop-color="#ffd23f" stop-opacity="0.08"/><stop offset="1" stop-color="#ffd23f" stop-opacity="0"/></radialGradient>
</defs>
{glow}
<ellipse cx="300" cy="872" rx="160" ry="15" fill="#000" opacity="0.28"/>
<!-- piernas y tenis -->
<path d="M222,700 L226,830 L292,830 L296,706 Z" fill="#1c1d24"/><path d="M304,706 L308,830 L374,830 L378,700 Z" fill="#1c1d24"/>
<path d="M208,828 Q208,810 232,808 L294,808 Q304,810 304,828 L304,852 L208,852 Z" fill="#2a2523"/>
<path d="M296,828 Q296,810 320,808 L382,808 Q392,810 392,828 L392,852 L296,852 Z" fill="#2a2523"/>
<rect x="206" y="846" width="100" height="13" rx="6" fill="#d9792e"/><rect x="294" y="846" width="100" height="13" rx="6" fill="#d9792e"/>
<!-- brazos -->
<path d="M176,560 Q150,620 156,680" stroke="{SKIN}" stroke-width="38" fill="none" stroke-linecap="round"/>
<path d="M424,560 Q450,620 444,680" stroke="{SKIN}" stroke-width="38" fill="none" stroke-linecap="round"/>
<circle cx="157" cy="688" r="23" fill="{SKIN}"/><circle cx="443" cy="688" r="23" fill="{SKIN}"/>
<!-- camiseta negra, hombros cuadrados -->
<path d="M190,508 L410,508 Q452,516 462,560 L470,606 L424,618 L416,590 L418,718 Q300,732 182,718 L184,590 L176,618 L130,606 L138,560 Q148,516 190,508 Z" fill="url(#shirt)"/>
<!-- cuello -->
<path d="M262,500 L262,530 Q300,548 338,530 L338,500 Z" fill="{SH}"/>
<path d="M252,520 Q300,556 348,520" stroke="#2c2c33" stroke-width="10" fill="none" stroke-linecap="round"/>
<path d="M268,530 Q272,592 300,608 Q328,592 332,530" stroke="{GOLD}" stroke-width="4" fill="none"/>
<path d="M268,530 Q272,592 300,608 Q328,592 332,530" stroke="{GOLD_HI}" stroke-width="1.5" fill="none" stroke-dasharray="4 4"/>
<!-- cabeza -->
<g transform="translate(0,-10)">{head(m,blink,look,brow)}</g>
</svg>'''

def build(outdir="avatar2"):
    os.makedirs(outdir, exist_ok=True)
    V={"smile":dict(m="smile"),"closed":dict(m="closed"),"half":dict(m="half"),"open":dict(m="open"),
       "blink":dict(m="smile",blink=True),"surprised":dict(m="open",brow=1.5),"look":dict(m="smile",look=1,brow=-0.3)}
    for n,kw in V.items():
        for a in (True,False):
            p=f"{outdir}/{n}{'' if a else '_noaura'}.svg"; open(p,"w").write(full(aura=a,**kw))
            subprocess.run(["rsvg-convert",p,"-o",p[:-4]+".png"],check=True)
if __name__=="__main__": build()
