"""Video #16: ¿Por qué el menú tiene un plato carísimo? (efecto ancla). Uso: python3 video16.py plan|sheet|render ...
Mejora visual vs #15: dígitos tipo tablero de aeropuerto que giran y se detienen (flip), y un ancla que cae con
cadena y rebote sobre el plato caro. Zona x>750, y>1400 libre en escenas con Princesa en la esquina."""
import math, sys
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD  # noqa
from video14 import card, red_tag
import video8 as V8

GREY = (170, 180, 205); PAPER = (250, 244, 228); STEEL = (190, 198, 215); STEEL_D = (120, 130, 150)

MENU = [("LANGOSTA", "$180.000"), ("LOMO", "$62.000"), ("SALMÓN", "$55.000"), ("PASTA", "$38.000")]

def menu_card(img, cx, cy, s, t, glow_top=True, show=1.0):
    S = lambda v: v * s
    lay = Image.new("RGBA", (int(S(520)) + 2, int(S(700)) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((S(8), S(8), S(512), S(692)), radius=int(S(30)), fill=PAPER + (255,), outline=(170, 115, 65, 255), width=max(2, int(S(8))))
    text_c(lay, "MENÚ", S(260), S(80), max(8, int(S(56))), NAVY)
    d.line((S(140), S(130), S(380), S(130)), fill=(170, 115, 65, 255), width=max(2, int(S(4))))
    for i, (n, p) in enumerate(MENU):
        if i / len(MENU) > show: break
        y = S(200 + i * 120)
        if i == 0 and glow_top:
            a = int(110 + 80 * math.sin(t * 6))
            d.rounded_rectangle((S(30), y - S(48), S(490), y + S(48)), radius=int(S(20)), fill=YELLOW + (a,))
        d.text((S(50), y), n, font=font(max(8, int(S(40)))), fill=NAVY + (255,), anchor="lm")
        d.text((S(470), y), p, font=font(max(8, int(S(40)))), fill=((170, 20, 40) if i == 0 else NAVY) + (255,), anchor="rm")
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def anchor(img, cx, cy, s, ang=0):
    S = lambda v: v * s
    lay = Image.new("RGBA", (int(S(300)) + 2, int(S(360)) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x = S(150)
    d.ellipse((x - S(34), S(10), x + S(34), S(78)), outline=STEEL + (255,), width=max(3, int(S(16))))
    d.rounded_rectangle((x - S(14), S(70), x + S(14), S(300)), radius=int(S(10)), fill=STEEL + (255,))
    d.rounded_rectangle((x - S(80), S(110), x + S(80), S(138)), radius=int(S(12)), fill=STEEL + (255,))
    d.arc((x - S(130), S(150), x + S(130), S(340)), 20, 160, fill=STEEL + (255,), width=max(3, int(S(26))))
    for sx in (-1, 1):
        tx = x + sx * S(124); ty = S(282)
        d.polygon([(tx, ty - S(40)), (tx + sx * S(30), ty + S(10)), (tx - sx * S(20), ty + S(10))], fill=STEEL + (255,))
    d.line((x - S(6), S(80), x - S(6), S(290)), fill=(255, 255, 255, 120), width=max(2, int(S(5))))
    paste_rot(img, lay, cx, cy, ang)

def drop_anchor(img, cx, ty, s, q, t):
    """Ancla que cae desde arriba con cadena y rebota (q 0..1)."""
    if q <= 0: return
    e = ease_back(clamp(q))
    y = lerp(-300, ty, clamp(e, 0, 1.08))
    d = ImageDraw.Draw(img)
    for k in range(int((y + 300) / 34)):
        yy = y - 160 * s - k * 34
        if yy < -40: break
        d.ellipse((cx - 12, yy - 18, cx + 12, yy + 18), outline=STEEL_D + (255,), width=6)
    anchor(img, cx, y, s, ang=8 * math.sin(t * 3) * (1 - clamp(q)))
    if 0.35 < q < 0.8:
        p = (q - 0.35) / 0.45; r = 60 + 160 * p; a = int(200 * (1 - p))
        for k in range(10):
            ang = k / 10 * 2 * math.pi
            d.line((cx + math.cos(ang) * r * 0.6, ty + 140 * s + math.sin(ang) * r * 0.3, cx + math.cos(ang) * r, ty + 140 * s + math.sin(ang) * r * 0.5), fill=YELLOW + (a,), width=7)

def flip_digits(img, cx, cy, s, target, settle, t, col=YELLOW, label=None):
    """Dos dígitos tipo tablero de aeropuerto que giran hasta detenerse en target (settle: 0..1)."""
    d = ImageDraw.Draw(img)
    for k, ch in enumerate(target):
        x = cx + (k - 0.5) * 150 * s
        done = settle >= 0.6 + 0.4 * k
        val = ch if done else str(int(t * 18 + k * 3) % 10)
        d.rounded_rectangle((x - 66 * s, cy - 95 * s, x + 66 * s, cy + 95 * s), radius=int(16 * s) + 1, fill=(18, 26, 50, 255), outline=(255, 255, 255, 90), width=3)
        flip = 0 if done else abs(math.sin(t * 28 + k))
        text_c(img, val, x, cy + flip * 6 * s, max(8, int(130 * s)), col if done else (220, 225, 240))
        d.line((x - 66 * s, cy, x + 66 * s, cy), fill=(0, 0, 0, 200), width=max(2, int(4 * s)))
    if label: text_c(img, label, cx, cy + 140 * s, max(8, int(40 * s)), WHITE, 4, NAVY)

def wine(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(20), cy - S(200), cx + S(20), cy - S(100)), radius=int(S(8)), fill=(60, 30, 50, 255))
    d.rounded_rectangle((cx - S(55), cy - S(110), cx + S(55), cy + S(130)), radius=int(S(40)), fill=(90, 30, 60, 255))
    d.rounded_rectangle((cx - S(45), cy - S(20), cx + S(45), cy + S(70)), radius=int(S(10)), fill=PAPER + (255,))
    d.rectangle((cx - S(22), cy - S(214), cx + S(22), cy - S(196)), fill=GOLD + (255,))
    d.line((cx - S(30), cy - S(90), cx - S(30), cy + S(100)), fill=(255, 255, 255, 70), width=max(2, int(S(8))))

def paddle(img, cx, cy, s, txt, col):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - 10 * s, cy, cx + 10 * s, cy + 150 * s), radius=int(8 * s) + 1, fill=(214, 160, 102, 255))
    d.ellipse((cx - 85 * s, cy - 150 * s, cx + 85 * s, cy + 20 * s), fill=col + (255,), outline=WHITE + (255,), width=max(2, int(6 * s)))
    text_c(img, txt, cx, cy - 65 * s, max(8, int(54 * s)), NAVY)

def bar(img, x, ybase, hmax, p, col, val):
    d = ImageDraw.Draw(img); h = hmax * ease_out(p)
    if h > 4: d.rounded_rectangle((x - 95, ybase - h, x + 95, ybase), radius=28, fill=col + (255,))
    if p > 0: text_c(img, val, x, ybase - h - 60, 70, WHITE, 6, NAVY)

def plan_card(img, cx, cy, p, title, price, col, badge=None, t=0):
    if p <= 0: return
    s = clamp(p, 0, 1.12); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 135 * s, cy - 200 * s, cx + 135 * s, cy + 200 * s), radius=int(32 * s) + 1, fill=(255, 255, 255, 45), outline=col + (230,), width=6)
    img.alpha_composite(lay)
    text_c(img, title, cx, cy - 130 * s, int(40 * s) + 1, col, 4, NAVY)
    text_c(img, price, cx, cy, int(74 * s) + 1, WHITE, 6, NAVY)
    if badge:
        bq = clamp(p - 0.2, 0, 1)
        if bq > 0:
            d2 = ImageDraw.Draw(img)
            d2.ellipse((cx - 50 * s, cy + 80 * s, cx + 50 * s, cy + 180 * s), fill=GREEN + (255,))
            d2.line((cx - 24 * s, cy + 130 * s, cx - 4 * s, cy + 152 * s, cx + 28 * s, cy + 108 * s), fill=WHITE + (255,), width=max(3, int(12 * s)), joint="curve")

def dice(img, cx, cy, s, t, ang):
    lay = Image.new("RGBA", (int(180 * s) + 2, int(180 * s) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((5, 5, 170 * s, 170 * s), radius=int(28 * s), fill=WHITE + (255,))
    face = int(t * 8) % 6 + 1
    pts = {1: [(0.5, 0.5)], 2: [(0.27, 0.27), (0.73, 0.73)], 3: [(0.27, 0.27), (0.5, 0.5), (0.73, 0.73)],
           4: [(0.27, 0.27), (0.73, 0.27), (0.27, 0.73), (0.73, 0.73)], 5: [(0.27, 0.27), (0.73, 0.27), (0.5, 0.5), (0.27, 0.73), (0.73, 0.73)],
           6: [(0.27, 0.25), (0.73, 0.25), (0.27, 0.5), (0.73, 0.5), (0.27, 0.75), (0.73, 0.75)]}[face]
    for px, py in pts:
        x, y = 5 + px * 165 * s, 5 + py * 165 * s
        d.ellipse((x - 14 * s, y - 14 * s, x + 14 * s, y + 14 * s), fill=NAVY + (255,))
    paste_rot(img, lay, cx, cy, ang)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    brand_bg(img, t, True, (255, 190, 110))
    menu_card(img, 720, 1380, 0.95, t)
    drop_anchor(img, 720, 1020, 0.7, clamp((t - D * 0.78) / 0.6), t)
    headline(img, "¿POR QUÉ EL MENÚ TIENE", "UN PLATO CARÍSIMO?", t)
    V.draw_princesa(img, 270, 1560, 0.72)
    if t > D * 0.84:
        paste_rot(img, red_tag("¡ANCLA!", ease_back(clamp((t - D * 0.84) / 0.3)), 520, 110), 300, 1110, -6)

def S_study(t, D, img):
    brand_bg(img, t, False, (120, 170, 255))
    q = ease_back(clamp((t - D * 0.02) / 0.3))
    if t < D * 0.62:
        if q > 0: paste_rot(img, price_tag("MIT", 0.2 + 0.3 * clamp(q, 0, 1.1), color=WHITE, txtcol=NAVY, w=360, fs=110), W / 2, 780, -4)
        st = clamp((t - D * 0.2) / (D * 0.38))
        if t > D * 0.15:
            text_c(img, "SEGURO SOCIAL", W / 2, 960, 44, WHITE, 5, NAVY)
            text_c(img, "•••-••-••", W / 2, 1030, 44, GREY, 4, NAVY)
            flip_digits(img, 280, 1230, 1.0, "87", st, t, YELLOW, "NÚMERO ALTO")
            flip_digits(img, 720, 1230, 1.0, "12", st, t, GREY, "NÚMERO BAJO")
        return
    p = ease_back(clamp((t - D * 0.62) / 0.3))
    wine(img, W / 2, 1180, 1.1 * clamp(p, 0, 1.1))
    text_c(img, "¿CUÁNTO PAGAS?", W / 2, 850, int(60 * clamp(p, 0, 1.1)) + 1, YELLOW, 6, NAVY)
    up = ease_out(clamp((t - D * 0.78) / 0.25))
    paddle(img, 220, 1350 - 80 * up, 0.9, "87", YELLOW)
    paddle(img, 690, 1350 - 80 * up, 0.9, "12", GREY)

def S_bids(t, D, img):
    brand_bg(img, t, True, (255, 210, 120))
    pa = clamp((t - D * 0.08) / (D * 0.55))
    bar(img, 270, 1560, 560, pa, YELLOW, "$%d" % int(round(56 * ease_out(pa))))
    bar(img, 620, 1560, 160, pa, GREY, "$%d" % int(round(16 * ease_out(pa))))
    text_c(img, "NÚM. ALTO", 270, 1625, 40, WHITE, 4, NAVY); text_c(img, "NÚM. BAJO", 620, 1625, 40, WHITE, 4, NAVY)
    text_c(img, "OFERTA POR UN TECLADO", 450, 850, 44, WHITE, 5, NAVY)
    if t > D * 0.6:
        q = ease_back(clamp((t - D * 0.6) / 0.3))
        paste_rot(img, red_tag("×3", q, 300, 130), 620, 1120, 8)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    flip_digits(img, 260, 1000, 0.85, "87", 1.0, t, YELLOW)
    q = ease_back(clamp((t - D * 0.05) / 0.3))
    if q > 0: paste_rot(img, price_tag("$ PRECIO", 0.2 + 0.25 * clamp(q, 0, 1.1), color=WHITE, txtcol=NAVY, w=560, fs=100), 760, 1000, 4)
    if t > D * 0.35:
        p = ease_back(clamp((t - D * 0.35) / 0.3))
        text_c(img, "≠", 500, 990, int(200 * clamp(p, 0, 1.1)) + 1, RED, 10, NAVY)
    if t > D * 0.5:
        k = clamp((t - D * 0.5) / 0.6)
        dice(img, lerp(-100, 320, ease_out(k)), 1380, 1.0, t, t * 400 * (1 - k))
        dice(img, lerp(1180, 600, ease_out(k)), 1400, 1.0, t + 0.3, -t * 380 * (1 - k))
        text_c(img, "¡AL AZAR!", 460, 1600, int(70 * clamp(ease_back(k), 0, 1.1)) + 1, YELLOW, 6, NAVY)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    plan_card(img, 230, 1120, ease_back(clamp((t - D * 0.2) / 0.3)), "PREMIUM", "$$$", GOLD)
    plan_card(img, 540, 1120, ease_back(clamp((t - D * 0.55) / 0.3)), "ESTÁNDAR", "$$", WHITE, badge=True)
    plan_card(img, 850, 1120, ease_back(clamp((t - D * 0.65) / 0.3)), "BÁSICO", "$", GREY)
    if t > D * 0.8:
        paste_rot(img, price_tag("¡RAZONABLE!", 0.2 + 0.25 * clamp(ease_back(clamp((t - D * 0.8) / 0.3)), 0, 1.1), color=YELLOW, txtcol=NAVY, w=640, fs=90), 540, 820, -3)
    elif t < D * 0.2:
        text_c(img, "PRIMERO LO PREMIUM", W / 2, 1120, int(64 * clamp(ease_back(t / 0.35), 0, 1.1)) + 1, YELLOW, 6, NAVY)

def S_end(t, D, img):
    brand_bg(img, t, True, (255, 190, 110))
    menu_card(img, 740, 1300, 0.85, t)
    anchor(img, 740, 960, 0.6, 4 * math.sin(t * 2))
    V.draw_princesa(img, 290, 1450, 0.8)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Qué plato carísimo has visto?", W / 2, 700, int(56 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.45, y=1740); text_c(img, "EXTRATEGYX", W / 2, 1860, 34, (255, 255, 255, 170))

SEGS = [
    ("menu_hook", ["¿Por qué el *menú* tiene", "un plato ^carísimo^", "que casi *nadie pide*?", "No está ahí *para venderse*:", "es un ^ancla^"]),
    ("think", ["En un estudio del *MIT*,", "estudiantes *escribieron*", "los dos últimos números", "de su ^seguro social^", "antes de *ofertar*", "por unos *productos*"]),
    ("bids", ["Los de números *altos*", "ofrecieron hasta ^tres veces más^"]),
    ("peor", ["Y lo ^PEOR^…", "ese *número*", "no tenía *nada que ver*", "con el ^precio^"]),
    ("menu_tip", ["¿Tienes un *negocio*?", "Muestra primero tu ^opción premium^:", "las demás se verán", "más ^razonables^"]),
    ("end", ["¿Qué plato *carísimo*", "has ^visto^?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "un", "que", "No", "es"], ["En", "estudiantes", "los", "de", "antes", "por"], ["Los", "ofrecieron"],
         ["Y", "ese", "no", "con"], ["¿Tienes", "Muestra", "las", "más"], ["¿Qué", "has", "Comenta", "y"]]
SCN = {"menu_hook": S_hook, "think": S_study, "bids": S_bids, "peor": S_peor, "menu_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"menu_hook", "bids", "peor", "menu_tip"})
    V.MAIN = {"menu_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
