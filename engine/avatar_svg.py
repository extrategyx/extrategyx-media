"""Avatar vectorial del host de Extrategyx (gorra negra, fade, barba, arete, cadena).
Genera variantes PNG (boca y ojos) con rsvg-convert para animar en los videos."""
import subprocess, os

SKIN = "#9b6547"; SKIN_SH = "#7e4d34"; SKIN_HI = "#b27b58"
BEARD = "#221814"; HAIR = "#1a1311"
CAP = "#1b1b20"; CAP_FRONT = "#24242b"; CAP_SEAM = "#3a3a44"; BRIM = "#2b2b33"; BRIM_UNDER = "#111115"
GOLD = "#dcb44a"; GOLD_HI = "#f6dc8c"; SHIRT = "#19191d"; SHIRT_SEAM = "#2c2c33"

def mouth_svg(kind):
    if kind == "closed":
        return f'''<path d="M262,523 Q281,512 300,518 Q319,512 338,523 Q300,529 262,523 Z" fill="#7c4239"/>
<path d="M264,525 Q300,552 336,525 Q300,533 264,525 Z" fill="#94564b"/>
<path d="M286,538 Q300,543 314,538" stroke="#b07465" stroke-width="3" fill="none" stroke-linecap="round"/>'''
    if kind == "smile":
        return f'''<path d="M258,519 Q300,532 342,517 Q332,552 300,556 Q268,552 258,519 Z" fill="#4a1c1c"/>
<path d="M266,522 Q300,533 334,521 L331,532 Q300,540 269,532 Z" fill="#f3eee6"/>
<path d="M256,518 Q281,509 300,514 Q319,509 344,516" stroke="#7c4239" stroke-width="5" fill="none" stroke-linecap="round"/>
<path d="M272,548 Q300,562 328,548" stroke="#94564b" stroke-width="6" fill="none" stroke-linecap="round"/>'''
    if kind == "half":
        return f'''<path d="M264,520 Q300,515 336,520 Q330,545 300,548 Q270,545 264,520 Z" fill="#4a1c1c"/>
<path d="M268,522 Q300,518 332,522 L330,528 Q300,526 270,528 Z" fill="#f3eee6"/>
<path d="M262,520 Q281,510 300,515 Q319,510 338,520" stroke="#7c4239" stroke-width="5" fill="none" stroke-linecap="round"/>
<path d="M270,545 Q300,558 330,545" stroke="#94564b" stroke-width="7" fill="none" stroke-linecap="round"/>'''
    # open
    return f'''<path d="M266,518 Q300,512 334,518 Q332,566 300,570 Q268,566 266,518 Z" fill="#3d1616"/>
<path d="M270,520 Q300,515 330,520 L328,530 Q300,527 272,530 Z" fill="#f3eee6"/>
<ellipse cx="300" cy="558" rx="20" ry="9" fill="#c46a72"/>
<path d="M263,518 Q281,508 300,513 Q319,508 337,518" stroke="#7c4239" stroke-width="5" fill="none" stroke-linecap="round"/>
<path d="M272,567 Q300,580 328,567" stroke="#94564b" stroke-width="7" fill="none" stroke-linecap="round"/>'''

def eyes_svg(blink=False, look=0, brow=0):
    out = []
    for cx, sx in ((252, -1), (348, 1)):
        cy = 420
        by = 384 - brow * 8
        out.append(f'<path d="M{cx - sx * 30},{by + 4} Q{cx},{by - 12} {cx + sx * 32},{by + 2}" stroke="{HAIR}" stroke-width="9" fill="none" stroke-linecap="round"/>')
        if blink:
            out.append(f'<path d="M{cx - 24},{cy} Q{cx},{cy + 12} {cx + 24},{cy}" stroke="#2a1a14" stroke-width="5" fill="none" stroke-linecap="round"/>')
            continue
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="26" ry="24" fill="#f6f1ea"/>')
        ix = cx + look * 5
        out.append(f'<circle cx="{ix}" cy="{cy + 1}" r="17" fill="url(#hiris)"/>')
        out.append(f'<circle cx="{ix}" cy="{cy + 2}" r="9" fill="#140b07"/>')
        out.append(f'<ellipse cx="{ix + 6}" cy="{cy - 6}" rx="5.5" ry="5" fill="#fff"/>')
        out.append(f'<circle cx="{ix - 6}" cy="{cy + 8}" r="2.2" fill="#fff" opacity="0.6"/>')
        out.append(f'<path d="M{cx - 27},{cy - 2} Q{cx},{cy - 30} {cx + 27},{cy - 2}" stroke="#2b1b14" stroke-width="4" fill="none" stroke-linecap="round"/>')
    return "\n".join(out)

def avatar(mouth="closed", blink=False, look=0, brow=0):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 800" width="1200" height="1600">
<defs>
 <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HAIR}" stop-opacity="0.95"/><stop offset="1" stop-color="{HAIR}" stop-opacity="0"/></linearGradient>
 <linearGradient id="shirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#202026"/><stop offset="1" stop-color="{SHIRT}"/></linearGradient>
 <radialGradient id="face" cx="0.45" cy="0.42" r="0.6"><stop offset="0" stop-color="{SKIN_HI}"/><stop offset="0.55" stop-color="{SKIN}"/><stop offset="1" stop-color="{SKIN_SH}"/></radialGradient>
 <radialGradient id="hiris" cx="0.5" cy="0.6" r="0.55"><stop offset="0" stop-color="#7a4a28"/><stop offset="1" stop-color="#2e1a0f"/></radialGradient>
 <linearGradient id="brimshade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0.45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
</defs>
<!-- torso -->
<path d="M30,800 C40,700 120,655 230,640 L370,640 C480,655 560,700 570,800 Z" fill="url(#shirt)"/>
<path d="M175,660 C150,700 135,750 128,800" stroke="{SHIRT_SEAM}" stroke-width="4" fill="none"/>
<path d="M425,660 C450,700 465,750 472,800" stroke="{SHIRT_SEAM}" stroke-width="4" fill="none"/>
<!-- neck -->
<path d="M252,560 L252,655 Q300,690 348,655 L348,560 Z" fill="{SKIN_SH}"/>
<path d="M232,646 Q300,700 368,646" stroke="#2a2a31" stroke-width="16" fill="none" stroke-linecap="round"/>
<!-- chain -->
<path d="M258,650 Q262,742 300,770 Q338,742 342,650" stroke="{GOLD}" stroke-width="4" fill="none"/>
<path d="M258,650 Q262,742 300,770 Q338,742 342,650" stroke="{GOLD_HI}" stroke-width="1.5" fill="none" stroke-dasharray="4 4"/>
<!-- ears -->
<ellipse cx="168" cy="432" rx="23" ry="40" fill="{SKIN}"/><path d="M165,410 Q178,432 166,455" stroke="{SKIN_SH}" stroke-width="5" fill="none"/>
<ellipse cx="432" cy="432" rx="23" ry="40" fill="{SKIN}"/><path d="M435,410 Q422,432 434,455" stroke="{SKIN_SH}" stroke-width="5" fill="none"/>
<!-- head -->
<path d="M300,228 C388,228 430,292 430,382 C430,452 418,500 391,540 C365,577 334,600 300,602 C266,600 235,577 209,540 C182,500 170,452 170,382 C170,292 212,228 300,228 Z" fill="url(#face)"/>
<!-- fade on the sides below the cap -->
<path d="M171,330 C172,316 180,306 195,300 L203,300 L201,392 C188,384 176,370 171,356 Z" fill="url(#fade)" opacity="0.8"/>
<path d="M429,330 C428,316 420,306 405,300 L397,300 L399,392 C412,384 424,370 429,356 Z" fill="url(#fade)" opacity="0.8"/>
<!-- beard (full, short, connected to mustache) -->
<path d="M173,438 C178,470 188,505 209,540 C235,577 266,600 300,602 C334,600 365,577 391,540 C412,505 422,470 427,438
         C424,470 414,500 396,518 C378,534 360,538 342,532 Q320,524 300,526 Q280,524 258,532 C240,538 222,534 204,518 C186,500 176,470 173,438 Z" fill="{BEARD}" opacity="0.55"/>
<path d="M252,530 Q262,548 270,560 Q300,572 330,560 Q338,548 348,530 Q330,545 300,548 Q270,545 252,530 Z" fill="{BEARD}" opacity="0.6"/>
<path d="M262,508 Q281,497 300,501 Q319,497 338,508 Q328,511 300,509 Q272,511 262,508 Z" fill="{BEARD}"/>
<path d="M262,508 Q252,515 254,528" stroke="{BEARD}" stroke-width="6" fill="none"/><path d="M338,508 Q348,515 346,528" stroke="{BEARD}" stroke-width="6" fill="none"/>
<!-- nose -->
<path d="M292,425 Q287,450 280,468" stroke="{SKIN_SH}" stroke-width="3" fill="none" opacity="0.6"/>
<path d="M272,468 C266,486 284,494 300,490 C316,494 334,486 328,468" stroke="{SKIN_SH}" stroke-width="5" fill="none" stroke-linecap="round"/>
<ellipse cx="300" cy="476" rx="15" ry="10" fill="{SKIN_HI}" opacity="0.55"/>
<ellipse cx="285" cy="485" rx="6" ry="3.5" fill="#4a2a1d"/><ellipse cx="315" cy="485" rx="6" ry="3.5" fill="#4a2a1d"/>
<!-- eyes + brows -->
{eyes_svg(blink, look, brow)}
<!-- mouth -->
{mouth_svg(mouth)}
<!-- earring on his left ear -->
<circle cx="434" cy="470" r="7" fill="{GOLD}"/><circle cx="432" cy="468" r="2.5" fill="{GOLD_HI}"/>
<!-- short hair: fade sides + short textured curly top -->
<path d="M172,338 C168,258 222,206 300,204 C378,206 432,258 428,338 C424,322 416,306 404,298 C386,284 350,278 300,280 C250,278 214,284 196,298 C184,306 176,322 172,338 Z" fill="{HAIR}"/>
<g fill="{HAIR}">
<circle cx="220" cy="230" r="16"/><circle cx="240" cy="234" r="16"/><circle cx="260" cy="222" r="16"/><circle cx="280" cy="226" r="16"/><circle cx="300" cy="214" r="16"/><circle cx="320" cy="226" r="16"/><circle cx="340" cy="222" r="16"/><circle cx="360" cy="234" r="16"/><circle cx="380" cy="230" r="16"/>
</g>
<g stroke="#3e302a" stroke-width="3" fill="none" stroke-linecap="round">
<path d="M222,226 q6,-8 12,0"/><path d="M242,232 q6,-8 12,0"/><path d="M262,226 q6,-8 12,0"/><path d="M282,232 q6,-8 12,0"/><path d="M302,226 q6,-8 12,0"/><path d="M322,232 q6,-8 12,0"/><path d="M342,226 q6,-8 12,0"/><path d="M362,232 q6,-8 12,0"/>
</g>
</svg>'''

def build(outdir="avatar"):
    os.makedirs(outdir, exist_ok=True)
    variants = {"closed": dict(mouth="closed"), "half": dict(mouth="half"), "open": dict(mouth="open"),
                "smile": dict(mouth="smile"), "blink": dict(mouth="closed", blink=True),
                "surprised": dict(mouth="open", brow=1.5), "look": dict(mouth="smile", look=1, brow=-0.3)}
    for name, kw in variants.items():
        p = f"{outdir}/{name}.svg"; open(p, "w").write(avatar(**kw))
        subprocess.run(["rsvg-convert", p, "-o", f"{outdir}/{name}.png"], check=True)
    return outdir

if __name__ == "__main__":
    build()
