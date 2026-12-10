"""Princesa (vectorial): gris azulada, pecho y patas blancas, orejas caídas, ojos color miel,
collar rosado con figuras de colores, lengua larga. Variantes para animar el habla."""
import subprocess, os

FUR = "#7c828b"; FUR_D = "#62676f"; FUR_DD = "#4f535a"; FUR_L = "#979ca5"; MUZ = "#8e939b"
WHITE = "#ece8e3"; NOSE = "#2f3136"; EYE = "#6a4127"; TONGUE = "#e3728a"; TONGUE_D = "#c9566f"
PINK = "#ea4c92"; GOLD = "#dcb44a"

def eyes(blink=False, wide=0, look=0):
    out = []
    for cx, sx in ((250, -1), (350, 1)):
        cy = 276
        out.append(f'<ellipse cx="{cx}" cy="{cy - 26}" rx="38" ry="14" fill="{FUR_D}" opacity="0.3" filter="url(#soft)"/>')
        # inner brow raised (pleading puppy look)
        out.append(f'<path d="M{cx - sx * 24},{cy - 40 - wide * 8} Q{cx - sx * 4},{cy - 46 - wide * 10} {cx + sx * 26},{cy - 30 - wide * 4}" stroke="{FUR_L}" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.7"/>')
        if blink:
            out.append(f'<path d="M{cx - 24},{cy + 2} Q{cx},{cy + 12} {cx + 24},{cy + 4}" stroke="#2b2727" stroke-width="5" fill="none" stroke-linecap="round"/>')
            continue
        r = 24 + wide * 3
        # rounded eye, outer corner slightly lower (soft, sweet)
        ix0, iy0 = cx - sx * r, cy - 1; ox0, oy0 = cx + sx * r, cy + 5
        shape = f"M{ix0},{iy0} C{ix0},{cy - r - 4} {ox0},{cy - r + 2} {ox0},{oy0} C{ox0},{cy + r - 2} {ix0},{cy + r - 2} {ix0},{iy0} Z"
        out.append(f'<path d="{shape}" fill="#1f1611" transform="translate(0,1)" filter="url(#tiny)" opacity="0.9"/>')
        out.append(f'<clipPath id="pe{cx}"><path d="{shape}"/></clipPath>')
        px = cx + look * 4
        out.append(f'<g clip-path="url(#pe{cx})"><rect x="{cx - 40}" y="{cy - 40}" width="80" height="80" fill="url(#iris)"/>'
                   f'<circle cx="{px}" cy="{cy + 2}" r="{r - 9}" fill="#120a07" opacity="0.85" filter="url(#tiny)"/>'
                   f'<ellipse cx="{cx}" cy="{cy - r + 4}" rx="{r + 6}" ry="9" fill="#000" opacity="0.3" filter="url(#soft)"/></g>')
        out.append(f'<ellipse cx="{px + 7}" cy="{cy - 7}" rx="7.5" ry="6.5" fill="#fff" opacity="0.92"/>')
        out.append(f'<circle cx="{px - 8}" cy="{cy + 9}" r="3" fill="#fff" opacity="0.55"/>')
    return "\n".join(out)

def mouth(kind):
    if kind == "open":
        return f'''<path d="M246,418 Q300,436 354,418 Q346,478 300,486 Q254,478 246,418 Z" fill="#3a1a22"/>
<path d="M272,448 Q300,436 328,448 Q334,500 300,510 Q266,500 272,448 Z" fill="{TONGUE}"/>
<path d="M300,450 L300,498" stroke="{TONGUE_D}" stroke-width="3"/>
<path d="M244,416 Q272,430 300,420 Q328,430 356,416" stroke="#2e2c2e" stroke-width="5" fill="none" stroke-linecap="round"/>'''
    if kind == "half":
        return f'''<path d="M250,418 Q300,432 350,418 Q342,452 300,458 Q258,452 250,418 Z" fill="#3a1a22"/>
<path d="M276,436 Q300,428 324,436 Q330,478 300,486 Q270,478 276,436 Z" fill="{TONGUE}"/>
<path d="M300,438 L300,478" stroke="{TONGUE_D}" stroke-width="3"/>
<path d="M248,416 Q274,430 300,420 Q326,430 352,416" stroke="#2e2c2e" stroke-width="5" fill="none" stroke-linecap="round"/>'''
    if kind == "tongue":
        return f'''<path d="M284,428 Q300,422 318,428 Q324,478 306,496 Q286,502 280,484 Q277,456 284,428 Z" fill="{TONGUE}"/>
<path d="M300,432 Q302,462 299,488" stroke="{TONGUE_D}" stroke-width="3" fill="none"/>
<path d="M232,404 Q268,440 300,422 Q332,440 368,404" stroke="#2e2c2e" stroke-width="5" fill="none" stroke-linecap="round"/>'''
    # closed smile
    return f'''<path d="M232,404 Q268,438 300,421 Q332,438 368,404" stroke="#2e2c2e" stroke-width="5" fill="none" stroke-linecap="round"/>'''

def collar_text(txt="CEO"):
    import math
    P0, P1, P2 = (214, 530), (300, 590), (386, 530)
    def pt(t):
        x = (1-t)**2*P0[0] + 2*(1-t)*t*P1[0] + t**2*P2[0]; y = (1-t)**2*P0[1] + 2*(1-t)*t*P1[1] + t**2*P2[1]
        dx = 2*(1-t)*(P1[0]-P0[0]) + 2*t*(P2[0]-P1[0]); dy = 2*(1-t)*(P1[1]-P0[1]) + 2*t*(P2[1]-P1[1])
        return x, y, math.degrees(math.atan2(dy, dx))
    out = []; n = len(txt); span = 0.34
    for i, ch in enumerate(txt):
        if ch == " ": continue
        t = 0.5 - span / 2 + span * (i + 0.5) / n
        x, y, ang = pt(t)
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({ang:.1f} {x:.1f} {y:.1f})" font-family="Poppins" font-weight="700" font-size="30" fill="#ffffff" text-anchor="middle">{ch}</text>')
    return "\n".join(out)

def princesa(m="tongue", blink=False, wide=0, look=0, ears=0):
    e = ears * 12
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 600 800" width="1200" height="1600">
<defs>
 <radialGradient id="head" cx="0.5" cy="0.3" r="0.75"><stop offset="0" stop-color="{FUR_L}"/><stop offset="0.6" stop-color="{FUR}"/><stop offset="1" stop-color="{FUR_D}"/></radialGradient>
 <radialGradient id="body" cx="0.5" cy="0.2" r="0.9"><stop offset="0" stop-color="{FUR}"/><stop offset="1" stop-color="{FUR_DD}"/></radialGradient>
 <radialGradient id="iris" cx="0.5" cy="0.6" r="0.5"><stop offset="0" stop-color="#7a4a28"/><stop offset="0.6" stop-color="#4a2c19"/><stop offset="1" stop-color="#24160e"/></radialGradient>
 <filter id="soft"><feGaussianBlur stdDeviation="5"/></filter><filter id="tiny"><feGaussianBlur stdDeviation="1.2"/></filter>
 <linearGradient id="nose" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4d54"/><stop offset="1" stop-color="{NOSE}"/></linearGradient>
</defs>
<!-- body: broad pitbull chest -->
<path d="M95,800 C100,650 170,548 232,500 L368,500 C430,548 500,650 505,800 Z" fill="url(#body)"/>
<path d="M255,545 C236,630 250,725 300,800 C350,725 364,630 345,545 Q300,572 255,545 Z" fill="{WHITE}"/>
<path d="M180,640 C200,620 225,612 250,610" stroke="{FUR_DD}" stroke-width="6" fill="none" opacity="0.35"/>
<path d="M420,640 C400,620 375,612 350,610" stroke="{FUR_DD}" stroke-width="6" fill="none" opacity="0.35"/>
<!-- thick neck -->
<path d="M212,395 L206,540 Q300,585 394,540 L388,395 Z" fill="{FUR}"/>
<!-- collar -->
<path d="M208,500 Q300,560 392,500 L398,542 Q300,604 202,542 Z" fill="{PINK}"/>
<path d="M208,500 Q300,560 392,500" stroke="#f47fb2" stroke-width="3" fill="none"/>
{collar_text()}
<circle cx="300" cy="590" r="11" fill="none" stroke="#9aa0a8" stroke-width="4"/>
<path d="M286,600 L314,600 L310,632 Q300,640 290,632 Z" fill="{GOLD}"/><path d="M291,606 L309,606" stroke="#f6dc8c" stroke-width="3"/>
<!-- rose ears: folded flaps with pointed tips -->
<path d="M222,{200 - e} C196,{172 - e} 160,{168 - e} 128,{196 - e} C150,{198 - e} 168,{214 - e * 0.6} 180,{240 - e * 0.3} C194,226 206,216 226,214 Z" fill="{FUR_D}"/>
<path d="M210,{192 - e} C188,{182 - e} 162,{184 - e} 140,{196 - e}" stroke="{FUR_DD}" stroke-width="4" fill="none"/>
<path d="M378,{200 - e} C404,{172 - e} 440,{168 - e} 472,{196 - e} C450,{198 - e} 432,{214 - e * 0.6} 420,{240 - e * 0.3} C406,226 394,216 374,214 Z" fill="{FUR_D}"/>
<path d="M390,{192 - e} C412,{182 - e} 438,{184 - e} 460,{196 - e}" stroke="{FUR_DD}" stroke-width="4" fill="none"/>
<!-- head: broad blocky skull with muscular cheeks -->
<path d="M300,165 C384,165 432,208 434,268 C436,312 428,340 414,362 C410,418 366,462 300,466 C234,462 190,418 186,362 C172,340 164,312 166,268 C168,208 216,165 300,165 Z" fill="url(#head)"/>
<path d="M206,330 Q222,372 246,392" stroke="{FUR_D}" stroke-width="5" fill="none" opacity="0.45"/>
<path d="M394,330 Q378,372 354,392" stroke="{FUR_D}" stroke-width="5" fill="none" opacity="0.45"/>
<!-- forehead details -->
<path d="M300,176 Q297,206 300,240" stroke="{FUR_L}" stroke-width="9" fill="none" stroke-linecap="round" opacity="0.7"/>
<path d="M268,205 Q284,212 290,226" stroke="{FUR_D}" stroke-width="3" fill="none" opacity="0.5"/>
<path d="M332,205 Q316,212 310,226" stroke="{FUR_D}" stroke-width="3" fill="none" opacity="0.5"/>
<!-- cheeks / muzzle -->
<path d="M214,382 C214,336 254,322 300,322 C346,322 386,336 386,382 C386,430 346,452 300,452 C254,452 214,430 214,382 Z" fill="{MUZ}"/>
<path d="M232,380 Q248,410 262,418" stroke="{FUR_D}" stroke-width="4" fill="none" opacity="0.4"/>
<path d="M368,380 Q352,410 338,418" stroke="{FUR_D}" stroke-width="4" fill="none" opacity="0.4"/>
<g fill="#5d6168"><circle cx="262" cy="396" r="2.6"/><circle cx="272" cy="404" r="2.6"/><circle cx="258" cy="408" r="2.6"/><circle cx="338" cy="396" r="2.6"/><circle cx="328" cy="404" r="2.6"/><circle cx="342" cy="408" r="2.6"/></g>
<!-- eyes -->
{eyes(blink, wide, look)}
<!-- mouth -->
{mouth(m)}
<!-- nose -->
<path d="M258,350 C258,330 342,330 342,350 C342,374 316,388 300,390 C284,388 258,374 258,350 Z" fill="url(#nose)"/>
<ellipse cx="288" cy="346" rx="10" ry="5" fill="#6c7078" opacity="0.8"/>
<path d="M280,366 Q288,360 294,368 Q290,374 282,372 Z" fill="#141416"/><path d="M320,366 Q312,360 306,368 Q310,374 318,372 Z" fill="#141416"/>
<path d="M300,390 L300,420" stroke="#2e2c2e" stroke-width="4"/>
</svg>'''

VARIANTS = {"closed": dict(m="closed"), "half": dict(m="half"), "open": dict(m="open"), "tongue": dict(m="tongue"),
            "blink": dict(m="closed", blink=True), "surprised": dict(m="open", wide=1, ears=1), "curious": dict(m="closed", look=1, ears=0.6)}

def build(outdir="princesa"):
    os.makedirs(outdir, exist_ok=True)
    for name, kw in VARIANTS.items():
        p = f"{outdir}/{name}.svg"; open(p, "w").write(princesa(**kw))
        subprocess.run(["rsvg-convert", p, "-o", f"{outdir}/{name}.png"], check=True)

if __name__ == "__main__":
    build()
