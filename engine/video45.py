"""Videos #4 (Netflix: portadas personalizadas) y #5 (Escasez: 'quedan solo 2'). Uso: python3 video45.py <4|5> plan|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video3 import paw, cup  # noqa
from video2 import cart  # noqa

PINK = (236, 72, 140)

def headline(img, l1, l2, t, y=660):
    sc = 1 + 0.03 * math.sin(t * 5)
    d = ImageDraw.Draw(img)
    base = 140
    for txt in (l1, l2):
        while base > 60 and d.textlength(txt, font=font(int(base * 1.03))) > 960: base -= 4
    text_c(img, l1, W / 2, y, int(base * sc), YELLOW, 10, NAVY)
    text_c(img, l2, W / 2, y + int(base * 1.07), int(base * sc), WHITE, 10, NAVY)

def brand_bg(img, t, rays_on=True, col=(80, 140, 255)):
    if rays_on: rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, col, 110); particles(img, t)

def comment_pill(img, t, D, start=0.45, y=1640):
    if t <= D * start: return
    q = ease_back(clamp((t - D * start) / 0.4)); sc = clamp(q, 0, 1.2) * (1 + 0.08 * math.sin(t * 8))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((W / 2 - 330 * sc, y - 85 * sc, W / 2 + 330 * sc, y + 85 * sc), radius=int(85 * sc) + 1, fill=(255, 255, 255, 235))
    paw(img, W / 2 - 220 * sc, y + 10, 0.75 * sc, PINK)
    text_c(img, "Comenta", W / 2 + 60 * sc, y, int(66 * sc) + 1, NAVY)

# ---------- video 4 ----------
def poster(img, cx, cy, s, kind, ang=0):
    S = lambda v: int(v * s)
    lay = Image.new("RGBA", (S(340), S(480)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bg = {"comedy": (255, 200, 60), "romance": (240, 110, 160), "action": (230, 90, 60)}[kind]
    d.rounded_rectangle((S(10), S(10), S(330), S(470)), radius=S(26), fill=bg + (255,))
    face = (205, 150, 110)
    if kind == "comedy":
        d.ellipse((S(80), S(90), S(260), S(270)), fill=face + (255,))
        d.chord((S(115), S(170), S(225), S(250)), 0, 180, fill=(80, 30, 30, 255))
        for x in (135, 205): d.arc((S(x - 22), S(140), S(x + 22), S(175)), 200, 340, fill=(40, 30, 30, 255), width=S(8))
        d.ellipse((S(70), S(60), S(270), S(130)), fill=(60, 40, 30, 255))
    elif kind == "romance":
        for x, hc in ((115, (60, 40, 30)), (225, (150, 90, 40))):
            d.ellipse((S(x - 65), S(130), S(x + 65), S(260)), fill=face + (255,))
            d.chord((S(x - 70), S(110), S(x + 70), S(210)), 180, 360, fill=hc + (255,))
        hx, hy = S(170), S(90)
        d.ellipse((hx - S(34), hy - S(20), hx, hy + S(14)), fill=(255, 255, 255, 255)); d.ellipse((hx, hy - S(20), hx + S(34), hy + S(14)), fill=(255, 255, 255, 255))
        d.polygon([(hx - S(33), hy + S(2)), (hx + S(33), hy + S(2)), (hx, hy + S(42))], fill=(255, 255, 255, 255))
    else:
        d.polygon([(S(170), S(70)), (S(205), S(150)), (S(290), S(130)), (S(230), S(200)), (S(280), S(280)), (S(190), S(250)), (S(170), S(330)),
                   (S(150), S(250)), (S(60), S(280)), (S(110), S(200)), (S(50), S(130)), (S(135), S(150))], fill=(255, 220, 80, 255))
    d.rectangle((S(10), S(360), S(330), S(440)), fill=(15, 20, 35, 220))
    f = font(max(8, S(38))); bb = d.textbbox((0, 0), "LA PELÍCULA", font=f)
    d.text((S(170) - (bb[2] - bb[0]) / 2 - bb[0], S(400) - (bb[3] - bb[1]) / 2 - bb[1]), "LA PELÍCULA", font=f, fill=WHITE)
    if ang: lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def phone(img, cx, cy, s, kind, ang=0):
    S = lambda v: int(v * s)
    lay = Image.new("RGBA", (S(420), S(780)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((S(10), S(10), S(410), S(770)), radius=S(60), fill=(20, 22, 30, 255))
    d.rounded_rectangle((S(30), S(40), S(390), S(740)), radius=S(42), fill=(10, 12, 20, 255))
    d.rounded_rectangle((S(160), S(22), S(260), S(36)), radius=S(7), fill=(50, 52, 60, 255))
    img2 = lay; poster(img2, S(210), S(380), s * 0.95, kind)
    if ang: img2 = img2.rotate(ang, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(img2, (int(cx - img2.width / 2), int(cy - img2.height / 2)))

def S4_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿PORTADA", "DIFERENTE?", t)
    V.draw_princesa(img, 300, 1330, 1.0)
    phone(img, 720, 1380, 0.55, "comedy", 6 + math.sin(t * 2) * 2)
    phone(img, 930, 1330, 0.55, "romance", -6 + math.sin(t * 2 + 1) * 2)

def S4_error(t, D, img):
    brand_bg(img, t, False)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((110, 760, 970, 1420), radius=36, fill=(20, 22, 30, 255))
    d.rounded_rectangle((140, 790, 940, 1390), radius=24, fill=(10, 12, 20, 255))
    d.rectangle((480, 1420, 600, 1500), fill=(20, 22, 30, 255)); d.rounded_rectangle((360, 1490, 720, 1530), radius=14, fill=(20, 22, 30, 255))
    kinds = ["comedy", "romance", "action"]
    poster(img, 540, 1090, 1.05, kinds[int(t / 0.45) % 3])
    if t > 0.7:
        q = ease_back(clamp((t - 0.7) / 0.35))
        paste_rot(img, price_tag("A PROPÓSITO", 0.2 + 0.32 * clamp(q, 0, 1.1), color=YELLOW, txtcol=RED, w=700, fs=90, red=True), 540, 700, -6)

def S4_history(t, D, img):
    brand_bg(img, t, False)
    text_c(img, "Lo que tú ves", 330, 690, 52, WHITE)
    for i in range(3):
        p = ease_back(clamp((t - 0.2 * i) / 0.35))
        if p > 0: poster(img, 170 + i * 160, 900, 0.42 * clamp(p, 0, 1.1), "comedy")
    if t > 0.9:
        d = ImageDraw.Draw(img); q = ease_out(clamp((t - 0.9) / 0.4))
        d.line((540, 1080, 540, 1080 + 160 * q), fill=YELLOW + (255,), width=16)
        d.polygon([(500, 1080 + 160 * q), (580, 1080 + 160 * q), (540, 1130 + 160 * q)], fill=YELLOW + (255,))
    if t > 1.3:
        q = ease_back(clamp((t - 1.3) / 0.4))
        poster(img, 540, 1500, 0.85 * clamp(q, 0, 1.1), "comedy")

def S4_split(t, D, img):
    brand_bg(img, t, False)
    a = ease_back(clamp(t / 0.4)); b = ease_back(clamp((t - D * 0.48) / 0.4))
    if a > 0:
        poster(img, 290, 1180, 1.0 * clamp(a, 0, 1.1), "comedy", -4)
        text_c(img, "COMEDIA", 290, 820, int(64 * clamp(a, 0, 1.1)) + 1, YELLOW, 6, NAVY)
    if b > 0:
        poster(img, 790, 1180, 1.0 * clamp(b, 0, 1.1), "romance", 4)
        text_c(img, "ROMANCE", 790, 820, int(64 * clamp(b, 0, 1.1)) + 1, (255, 150, 200), 6, NAVY)

def S4_door(t, D, img):
    brand_bg(img, t, True, (255, 200, 100))
    d = ImageDraw.Draw(img)
    for x, c in ((230, (255, 200, 60)), (850, (240, 110, 160))):
        d.rounded_rectangle((x - 120, 1000, x + 120, 1460), radius=20, fill=c + (255,))
        d.rounded_rectangle((x - 95, 1030, x + 95, 1430), radius=14, outline=(255, 255, 255, 200), width=6)
        d.ellipse((x + 60, 1230, x + 84, 1254), fill=(255, 255, 255, 255))
    q = ease_out(clamp((t - 0.3) / 0.6))
    for x0 in (350, 730):
        x1 = x0 + (540 - x0) * 0.55 * q
        d.line((x0, 1230, x1, 1230), fill=YELLOW + (255,), width=14)
    p = ease_back(clamp((t - 0.6) / 0.4))
    if p > 0:
        r = 120 * clamp(p, 0, 1.1)
        d.ellipse((540 - r, 1230 - r, 540 + r, 1230 + r), fill=(40, 40, 50, 255), outline=WHITE, width=8)
        for k in range(6):
            a2 = k * math.pi / 3 + t
            d.ellipse((540 + r * 0.55 * math.cos(a2) - r * 0.18, 1230 + r * 0.55 * math.sin(a2) - r * 0.18, 540 + r * 0.55 * math.cos(a2) + r * 0.18, 1230 + r * 0.55 * math.sin(a2) + r * 0.18), fill=(200, 200, 210, 255))
        text_c(img, "MISMA PELÍCULA", 540, 1430, int(60 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)

def S4_tip(t, D, img):
    brand_bg(img, t, False)
    V.draw_princesa(img, 230, 1420, 0.8)
    d = ImageDraw.Draw(img)
    items = [("Precio", (120, 200, 255)), ("Calidad", YELLOW), ("Rapidez", (255, 150, 200))]
    for i, (lab, c) in enumerate(items):
        p = ease_back(clamp((t - 0.5 - 0.35 * i) / 0.35))
        if p <= 0: continue
        y = 860 + i * 260; x = 820; sc = clamp(p, 0, 1.1)
        d.ellipse((x - 70 * sc + 120, y - 70 * sc, x + 70 * sc + 120, y + 70 * sc), fill=c + (255,))
        d.ellipse((x - 30 * sc + 120, y - 40 * sc, x + 30 * sc + 120, y + 20 * sc), fill=(255, 255, 255, 220))
        d.rounded_rectangle((x - 230 * sc - 60, y - 60 * sc, x + 30 * sc, y + 60 * sc), radius=int(40 * sc) + 1, fill=(255, 255, 255, 255))
        text_c(img, lab, x - 100, y, int(56 * sc) + 1, NAVY)

def S4_comm(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.0)
    p = ease_back(clamp(t / 0.4))
    if p > 0:
        poster(img, 180, 1120, 0.5 * clamp(p, 0, 1.1), "comedy", -6); poster(img, 900, 1120, 0.5 * clamp(p, 0, 1.1), "romance", 6)
        text_c(img, "¿Cuál te salió?", W / 2, 690, int(70 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS4 = [
    ("n_hook", ["¿Por qué Netflix", "te muestra una portada", "*diferente*", "a la de tu amigo?"]),
    ("n_err", ["No es un *error*"]),
    ("n_hist", ["Netflix cambia", "la imagen", "de la *misma* película…", "según lo que *tú* ves"]),
    ("n_split", ["Si te gustan", "las *comedias*", "te muestra al actor", "más *gracioso*", "Si ves *romance*…", "te muestra a la *pareja*"]),
    ("n_door", ["Y lo mejor:", "la película es la *MISMA*", "solo cambia", "la *puerta de entrada*"]),
    ("n_tip", ["¿Tienes un *negocio*?", "No le muestres", "lo *mismo* a todos:", "háblale a cada cliente", "de lo que a él", "le *importa*"]),
    ("n_comm", ["Y cuéntame:", "¿qué portada", "te *salió* a ti?", "Si aprendiste algo", "comenta una *patita*", "y te *respondo*"]),
]
FIRST4 = [["¿Por", "te", "diferente", "a"], ["No"], ["Netflix", "la", "de", "según"],
          ["Si", "las", "te", "más", "Si", "te"], ["Y", "la", "Solo", "la"],
          ["¿Tienes", "No", "lo", "háblale", "de", "le"], ["Y", "¿qué", "te", "Si", "comenta", "y"]]
SCN4 = {"n_hook": S4_hook, "n_err": S4_error, "n_hist": S4_history, "n_split": S4_split, "n_door": S4_door, "n_tip": S4_tip, "n_comm": S4_comm}

# ---------- video 5 ----------
def product_box(img, cx, cy, s, badge=None):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(130), cy - S(150), cx + S(130), cy + S(150)), radius=int(S(18)), fill=(255, 255, 255, 255))
    d.rectangle((cx - S(130), cy - S(40), cx + S(130), cy + S(30)), fill=(120, 200, 255, 255))
    d.ellipse((cx - S(50), cy + S(55), cx + S(50), cy + S(125)), fill=YELLOW + (255,))
    if badge:
        bx, by = cx + S(110), cy - S(150)
        d.ellipse((bx - S(90), by - S(90), bx + S(90), by + S(90)), fill=RED + (255,), outline=WHITE, width=max(1, int(S(8))))
        text_c(img, badge, bx, by, max(8, int(S(52))), WHITE)

def S5_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿QUEDAN", "SOLO 2?", t)
    V.draw_princesa(img, 330, 1330, 1.0)
    product_box(img, 800, 1360, 1.0 + 0.04 * math.sin(t * 6), "¡2!")

def S5_brain(t, D, img):
    brand_bg(img, t, False, (255, 100, 100))
    brain(img, W / 2, 1050, 1.1, math.sin(t * 6) * 0.6, t)
    if int(t * 4) % 2 == 0:
        glow(img, W / 2, 700, 260, (255, 60, 60), 170)
    p = ease_back(clamp((t - 0.6) / 0.4))
    if p > 0: text_c(img, "PERDER = DOLOR", W / 2, 1480, int(80 * clamp(p, 0, 1.1)) + 1, RED, 8, (255, 255, 255))

def S5_vanish(t, D, img):
    brand_bg(img, t, False)
    d = ImageDraw.Draw(img)
    d.rectangle((90, 1330, 990, 1360), fill=(150, 100, 60, 255))
    n = max(2, 6 - int(t / (D / 5)))
    for i in range(6):
        x = 170 + i * 150
        if i < n: product_box(img, x, 1210, 0.42)
    text_c(img, f"Quedan {n}", W / 2, 1520, 110, RED if n <= 2 else WHITE, 8, NAVY)

def S5_want(t, D, img):
    brand_bg(img, t, False, (255, 170, 80))
    cart(img, W / 2, 1300, 1.2, 0, t)
    p = ease_back(clamp((t - 0.2) / 0.35))
    if p > 0: product_box(img, W / 2, 1080 - (1 - clamp(p)) * 300, 0.55)
    q = ease_back(clamp((t - D * 0.5) / 0.35))
    if q > 0:
        d = ImageDraw.Draw(img); hx, hy, r = 820, 780, 70 * clamp(q, 0, 1.2)
        d.ellipse((hx - r, hy - r * 0.6, hx, hy + r * 0.4), fill=RED + (255,)); d.ellipse((hx, hy - r * 0.6, hx + r, hy + r * 0.4), fill=RED + (255,))
        d.polygon([(hx - r * 0.98, hy), (hx + r * 0.98, hy), (hx, hy + r * 1.1)], fill=RED + (255,))

def hourglass(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(150), cy - S(240), cx + S(150), cy - S(210)), fill=(212, 175, 55, 255))
    d.rectangle((cx - S(150), cy + S(210), cx + S(150), cy + S(240)), fill=(212, 175, 55, 255))
    d.polygon([(cx - S(120), cy - S(210)), (cx + S(120), cy - S(210)), (cx + S(10), cy), (cx + S(120), cy + S(210)), (cx - S(120), cy + S(210)), (cx - S(10), cy)], fill=(200, 230, 255, 120), outline=WHITE)
    k = clamp((t % 4) / 4)
    top = S(170) * (1 - k); bot = S(170) * k
    d.polygon([(cx - S(100) * (1 - k), cy - S(20) - top), (cx + S(100) * (1 - k), cy - S(20) - top), (cx, cy - S(10))], fill=YELLOW + (255,))
    d.polygon([(cx - S(100), cy + S(205)), (cx + S(100), cy + S(205)), (cx, cy + S(205) - bot)], fill=YELLOW + (255,))
    d.line((cx, cy, cx, cy + S(200)), fill=YELLOW + (255,), width=max(1, int(S(6))))

def S5_name(t, D, img):
    rays(img, W / 2, 1100, 18, -t * 0.2, (255, 210, 63), 30); glow(img, W / 2, 1100, 620, (255, 210, 90), 100); particles(img, t)
    p = ease_back(clamp(t / 0.45))
    text_c(img, "ESCASEZ", W / 2, 780, int(150 * clamp(p, 0, 1.1)) + 1, YELLOW, 8, NAVY)
    hourglass(img, W / 2, 1280, 1.0, t)

def S5_tip(t, D, img):
    brand_bg(img, t, False)
    V.draw_princesa(img, 230, 1420, 0.8)
    p = ease_back(clamp((t - 0.6) / 0.4))
    if p > 0: paste_rot(img, price_tag("REAL ✓".replace("✓", ""), 0.2 + 0.36 * clamp(p, 0, 1.1), color=(120, 220, 140), txtcol=NAVY, w=520, fs=110), 780, 950, -5)
    q = ease_back(clamp((t - D * 0.55) / 0.4))
    if q > 0:
        paste_rot(img, price_tag("INVENTADO", 0.2 + 0.36 * clamp(q, 0, 1.1), color=(240, 235, 230), txtcol=NAVY, w=640, fs=100, strike=ease_out(clamp((t - D * 0.55 - 0.3) / 0.5)), red=True), 780, 1250, 4)

def S5_comm(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.0)
    p = ease_back(clamp(t / 0.4))
    if p > 0:
        product_box(img, 180, 1130, 0.55 * clamp(p, 0, 1.1), "¡2!")
        text_c(img, "¿Qué compraste así?", W / 2, 690, int(66 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS5 = [
    ("q_hook", ["¿Por qué cuando dice", "*“quedan solo dos”*…", "te dan ganas", "de comprar *YA*?", "No es *casualidad*"]),
    ("q_brain", ["Tu cerebro", "*odia perder*"]),
    ("q_van", ["Cuando algo parece", "que se *acaba*", "sientes que lo *pierdes*…", "aunque nunca", "lo hayas *tenido*"]),
    ("q_want", ["Y lo *peor*:", "ni siquiera", "lo *necesitabas*", "pero ahora", "sí lo *quieres*"]),
    ("q_name", ["Se llama *escasez*:", "lo que es *poco*", "se siente más *valioso*"]),
    ("q_tip", ["¿Tienes un *negocio*?", "Muestra cuando algo", "*de verdad* se acaba…", "pero nunca lo *inventes*", "porque pierdes", "la *confianza*"]),
    ("q_comm", ["Y cuéntame:", "¿qué compraste por un", "*“últimas unidades”*?", "Si aprendiste algo", "comenta una *patita*", "y te *respondo*"]),
]
FIRST5 = [["¿Por", "\"quedan", "te", "de", "No"], ["Tu", "odia"], ["Cuando", "que", "sientes", "aunque", "lo"],
          ["Y", "ni", "lo", "Pero", "sí"], ["Se", "lo", "se"], ["¿Tienes", "Muestra", "de", "pero", "porque", "la"],
          ["Y", "¿qué", "\"últimas", "Si", "comenta", "y"]]
SCN5 = {"q_hook": S5_hook, "q_brain": S5_brain, "q_van": S5_vanish, "q_want": S5_want, "q_name": S5_name, "q_tip": S5_tip, "q_comm": S5_comm}

def setup(which):
    R.SCENES.update(SCN4 if which == "4" else SCN5)
    R.BGS.update({k: ((24, 60, 130), NAVY) for k in (SCN4 if which == "4" else SCN5)})
    R.IMPACT.update({"n_hook", "q_hook", "n_split", "q_brain"})
    V.MAIN = {"n_hook", "n_tip", "n_comm", "q_hook", "q_tip", "q_comm"}
    V.SEGS[:] = SEGS4 if which == "4" else SEGS5
    return FIRST4 if which == "4" else FIRST5

if __name__ == "__main__":
    which, mode = sys.argv[1], sys.argv[2]
    first = setup(which)
    if mode == "plan":
        import video2 as V2
        V2.FIRST[:] = first
        segs = V2.build_plan(sys.argv[3], float(sys.argv[4]), sys.argv[5])
        for s in segs: print(round(s["start"], 2), round(s["end"] - s["start"], 2))
        sys.exit()
    if mode == "sheet":
        plan = json.load(open(sys.argv[3])); V.WORDS[:] = [tuple(w) for w in plan["words"]]
        ims = []
        for idx, sg in enumerate(plan["segs"]):
            name, ch = V.SEGS[idx]; D = sg["end"] - sg["start"]; t = D * 0.7
            ct = [(sg["chunks"][k] - sg["start"], (sg["chunks"][k + 1] if k + 1 < len(sg["chunks"]) else sg["end"]) - sg["start"]) for k in range(len(sg["chunks"]))]
            for tt in ((0.0,) if idx == 0 else ()) + (t,):
                V.STATE["T"] = sg["start"] + tt; ims.append(V.frame(name, tt, D, ch, ct).resize((180, 320)))
        sheet = Image.new("RGB", (180 * len(ims), 320))
        for i, im in enumerate(ims): sheet.paste(im, (i * 180, 0))
        sheet.save(sys.argv[4], quality=85); sys.exit()
    plan = json.load(open(sys.argv[3])); outdir = sys.argv[4]; idxs = [int(x) for x in sys.argv[5].split(",")]
    V.WORDS[:] = [tuple(w) for w in plan["words"]]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        sg = plan["segs"][i]
        V.render_scene(i, sg["start"], sg["end"], sg["chunks"], outdir)
        print("done", i, flush=True)
