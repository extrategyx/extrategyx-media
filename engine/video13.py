"""Video #13: ¿Por qué las papas de paquete suenan tan crujientes? Uso: python3 video13.py plan|sheet|render ...
Mejora visual vs #12: onomatopeya tipo cómic ("CRUNCH!") que tiembla en cada crujido, papas con textura
(ondas y sal) y ecualizador de sonido que reacciona a la voz."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video3 import paw  # noqa
import video8 as V8

GOLD = (246, 196, 82); GOLD_D = (214, 150, 52); GREEN = (90, 200, 120)

def chip(img, cx, cy, s, ang=0, bite=False):
    S = lambda v: int(v * s)
    lay = Image.new("RGBA", (S(260) + 2, S(200) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = []
    for i in range(24):
        a = i / 24 * 2 * math.pi
        r = 1 + 0.07 * math.sin(a * 3 + 1) + 0.05 * math.sin(a * 5)
        pts.append((S(130) + math.cos(a) * S(118) * r, S(100) + math.sin(a) * S(84) * r))
    d.polygon(pts, fill=GOLD + (255,), outline=GOLD_D + (255,))
    for k in range(4):  # ondas de la papa
        y = S(50) + k * S(32)
        d.arc((S(40), y - S(20), S(220), y + S(20)), 200, 340, fill=GOLD_D + (255,), width=max(1, S(6)))
    for k in range(9):  # sal
        x = S(60) + (k * 53) % S(150); y = S(45) + (k * 37) % S(110)
        d.ellipse((x - S(4), y - S(4), x + S(4), y + S(4)), fill=(255, 250, 230, 255))
    if bite:
        for bx, by, br in ((230, 60, 34), (240, 110, 30)):
            d.ellipse((S(bx) - S(br), S(by) - S(br), S(bx) + S(br), S(by) + S(br)), fill=(0, 0, 0, 0))
    paste_rot(img, lay, cx, cy, ang)

def bag(img, cx, cy, s, t, ang=0):
    """Paquete genérico (marca inventada): cuerpo rojo, franjas, ventana con papa, bordes sellados en zigzag."""
    S = lambda v: int(v * s)
    lay = Image.new("RGBA", (S(420) + 2, S(620) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    w0, w1 = S(30), S(390)
    body = [(w0, S(60))] + [(S(30) + S(10) * math.sin(i), S(60) + i * S(50)) for i in range(1, 10)] + [(w0, S(560)), (w1, S(560))] + \
           [(S(390) + S(10) * math.sin(i + 2), S(560) - i * S(50)) for i in range(1, 10)] + [(w1, S(60))]
    d.polygon(body, fill=RED + (255,))
    for top in (True, False):  # sellos dentados
        y0 = S(20) if top else S(560); y1 = S(60) if top else S(600)
        d.rectangle((w0, y0, w1, y1), fill=(200, 40, 55, 255))
        for k in range(12):
            x = w0 + k * (w1 - w0) / 12
            yy = y0 if top else y1
            d.polygon([(x, yy), (x + (w1 - w0) / 24, yy + (-S(12) if top else S(12))), (x + (w1 - w0) / 12, yy)], fill=(200, 40, 55, 255))
    d.rectangle((w0, S(120), w1, S(200)), fill=YELLOW + (255,))
    f = font(max(8, S(66))); bb = d.textbbox((0, 0), "PAPAS", font=f)
    d.text((S(210) - (bb[2] - bb[0]) / 2 - bb[0], S(160) - (bb[3] - bb[1]) / 2 - bb[1]), "PAPAS", font=f, fill=RED + (255,))
    d.ellipse((S(90), S(250), S(330), S(480)), fill=(255, 245, 225, 255))
    for k in range(5):  # brillos/arrugas del empaque
        x = S(60) + k * S(70)
        d.line((x, S(220), x + S(20), S(520)), fill=(255, 255, 255, 50), width=max(1, S(5)))
    lay2 = lay.copy(); chip(lay2, S(210), S(365), 0.8 * s, 10 + math.sin(t * 3) * 5)
    paste_rot(img, lay2, cx, cy, ang)

def burst(img, cx, cy, s, t, txt="CRUNCH!", col=YELLOW, tcol=RED):
    """Onomatopeya de cómic que tiembla."""
    if s <= 0.02: return
    jx = math.sin(t * 47) * 6 * s; jy = math.cos(t * 39) * 5 * s
    d = ImageDraw.Draw(img); pts = []
    for i in range(28):
        a = i / 28 * 2 * math.pi + 0.1
        r = (230 if i % 2 == 0 else 150) * s * (1 + 0.04 * math.sin(t * 20 + i))
        pts.append((cx + jx + math.cos(a) * r * 1.35, cy + jy + math.sin(a) * r * 0.85))
    d.polygon([(x + 10, y + 12) for x, y in pts], fill=(0, 0, 0, 90))
    d.polygon(pts, fill=col + (255,), outline=NAVY + (255,))
    lay = Image.new("RGBA", (int(700 * s) + 4, int(260 * s) + 4), (0, 0, 0, 0))
    text_c(lay, txt, lay.width / 2, lay.height / 2, max(8, int(110 * s)), tcol, max(1, int(8 * s)), WHITE)
    paste_rot(img, lay, cx + jx, cy + jy, -8)

def eq_bars(img, cx, cy, s, t, level=1.0, n=11, col=YELLOW):
    """Ecualizador que reacciona a la voz (más alto cuando hay palabra hablada)."""
    T = V.STATE["T"]; speaking = any(a <= T <= b + 0.05 for a, b in V.WORDS)
    d = ImageDraw.Draw(img); amp = (1.0 if speaking else 0.35) * level
    for i in range(n):
        h = (30 + 150 * amp * abs(math.sin(T * 9 + i * 1.3) * math.cos(T * 4 + i))) * s
        x = cx + (i - (n - 1) / 2) * 34 * s
        d.rounded_rectangle((x - 11 * s, cy - h / 2, x + 11 * s, cy + h / 2), radius=int(10 * s) + 1, fill=col + (255,))

def headphones(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.arc((cx - S(170), cy - S(200), cx + S(170), cy + S(140)), 180, 360, fill=(40, 46, 70, 255), width=int(S(30)))
    for sx in (-1, 1):
        x = cx + sx * S(170)
        d.rounded_rectangle((x - S(50), cy - S(40), x + S(50), cy + S(110)), radius=int(S(30)), fill=(40, 46, 70, 255))
        d.rounded_rectangle((x - S(34), cy - S(20), x + S(34), cy + S(90)), radius=int(S(22)), fill=YELLOW + (255,))

def counter(img, cx, cy, val, label, p, col=YELLOW):
    if p <= 0: return
    s = clamp(p, 0, 1.15)
    text_c(img, str(val), cx, cy, int(170 * s) + 1, col, 10, NAVY)
    text_c(img, label, cx, cy + 120 * s, int(50 * s) + 1, WHITE, 5, NAVY)

def slider(img, x, y0, y1, level, label):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 22, y0, x + 22, y1), radius=22, fill=(255, 255, 255, 60))
    yl = y1 - (y1 - y0) * level
    d.rounded_rectangle((x - 22, yl, x + 22, y1), radius=22, fill=YELLOW + (255,))
    d.ellipse((x - 46, yl - 46, x + 46, yl + 46), fill=WHITE + (255,), outline=NAVY + (255,), width=6)
    text_c(img, label, x, y1 + 70, 44, WHITE, 4, NAVY)

def meter(img, x, y0, y1, level, label):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 60, y0, x + 60, y1), radius=30, fill=(255, 255, 255, 50), outline=WHITE + (200,), width=5)
    yl = y1 - (y1 - y0) * level
    c = (int(lerp(230, 90, level)), int(lerp(57, 200, level)), int(lerp(70, 120, level)))
    d.rounded_rectangle((x - 46, yl, x + 46, y1 - 14), radius=24, fill=c + (255,))
    text_c(img, label, x, y1 + 70, 44, WHITE, 4, NAVY)

def person_icon(img, cx, cy, s, col, hand=False):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 26 * s, cy - 80 * s, cx + 26 * s, cy - 28 * s), fill=col + (255,))
    d.rounded_rectangle((cx - 40 * s, cy - 20 * s, cx + 40 * s, cy + 60 * s), radius=int(26 * s), fill=col + (255,))
    if hand: d.line((cx + 34 * s, cy - 10 * s, cx + 60 * s, cy - 90 * s), fill=col + (255,), width=int(16 * s))

def bell(img, cx, cy, s, t):
    lay = Image.new("RGBA", (int(260 * s), int(260 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); S = lambda v: v * s
    d.pieslice((S(50), S(40), S(210), S(220)), 180, 360, fill=YELLOW + (255,))
    d.polygon([(S(50), S(130)), (S(210), S(130)), (S(235), S(195)), (S(25), S(195))], fill=YELLOW + (255,))
    d.ellipse((S(110), S(185), S(150), S(225)), fill=GOLD_D + (255,))
    d.ellipse((S(118), S(20), S(142), S(46)), fill=YELLOW + (255,))
    paste_rot(img, lay, cx, cy, math.sin(t * 14) * 14)

def phone_tap(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(95), cy - S(160), cx + S(95), cy + S(160)), radius=int(S(26)), fill=(20, 22, 30, 255))
    d.rounded_rectangle((cx - S(80), cy - S(140), cx + S(80), cy + S(140)), radius=int(S(18)), fill=BLUE + (255,))
    d.rounded_rectangle((cx - S(60), cy + S(30), cx + S(60), cy + S(80)), radius=int(S(20)), fill=YELLOW + (255,))
    ph = (t * 1.5) % 1
    r = S(30 + 60 * ph)
    d.ellipse((cx - r, cy + S(55) - r, cx + r, cy + S(55) + r), outline=(255, 255, 255, int(220 * (1 - ph))), width=5)
    cursor(img, cx + S(10), cy + S(60), 0.8 * s)

def box(img, cx, cy, s, t, open_p):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(110), cy - S(40), cx + S(110), cy + S(120)), fill=(200, 140, 80, 255))
    d.rectangle((cx - S(18), cy - S(40), cx + S(18), cy + S(120)), fill=PINK + (255,))
    a = open_p * 1.9
    for sx in (-1, 1):
        hx = cx + sx * S(110)
        ex = hx - sx * math.cos(a) * S(110); ey = cy - S(40) - math.sin(a) * S(110)
        d.polygon([(hx, cy - S(40)), (ex, ey), (ex, ey - S(10)), (hx, cy - S(50))], fill=(225, 165, 100, 255))
    if open_p > 0.6:
        for k in range(5):
            sparkle_y = cy - S(80) - S(60) * ((t * 1.2 + k / 5) % 1)
            d.ellipse((cx + S(-60 + k * 30) - 6, sparkle_y - 6, cx + S(-60 + k * 30) + 6, sparkle_y + 6), fill=YELLOW + (230,))

def ear(img, cx, cy, s):
    lay = Image.new("RGBA", (int(320 * s) + 2, int(440 * s) + 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); S = lambda v: v * s
    d.ellipse((S(30), S(10), S(290), S(330)), fill=SKIN + (255,))
    d.ellipse((S(110), S(250), S(250), S(430)), fill=SKIN + (255,))          # lóbulo
    d.arc((S(60), S(40), S(260), S(300)), 200, 430, fill=SKIN_D + (255,), width=int(S(26)))  # hélix
    d.arc((S(110), S(100), S(220), S(250)), 150, 400, fill=SKIN_D + (255,), width=int(S(18)))
    d.ellipse((S(135), S(185), S(185), S(240)), fill=(120, 70, 50, 255))    # conducto
    paste_rot(img, lay, cx, cy, 0)

def sound_rings(img, cx, cy, t, n=3, col=YELLOW, r0=60, r1=300):
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1; r = r0 + (r1 - r0) * ph
        d.arc((cx - r, cy - r, cx + r, cy + r), -50, 50, fill=col + (int(230 * (1 - ph)),), width=10)

# ---------------- escenas ----------------
def crunch_times(D, ks=(0.18, 0.55, 0.85)):
    return [D * k for k in ks]

def S_hook(t, D, img):
    brand_bg(img, t, True, (255, 150, 90)); headline(img, "¿POR QUÉ LAS PAPAS", "SUENAN TAN CRUJIENTES?", t)
    bag(img, 760, 1390, 0.95, t, -8 + math.sin(t * 2) * 3)
    for k in range(4):  # papas que saltan del paquete
        u = ((t * 0.45 + k / 4) % 1)
        chip(img, 760 + (k - 1.5) * 90 + math.sin(u * 5 + k) * 30, 1080 - u * 180, 0.45, u * 300 + k * 50)
    V.draw_princesa(img, 290, 1420, 0.9)
    if t < D * 0.45: p = max(0.6, ease_back(clamp(t / 0.25))) * (1 - clamp((t - D * 0.35) / (D * 0.1)))
    else: p = ease_back(clamp((t - D * 0.62) / 0.3))
    burst(img, 560, 1010, 0.5 * clamp(p, 0, 1.15), t)

def S_study(t, D, img):
    brand_bg(img, t, False, (255, 200, 120))
    headphones(img, W / 2, 1060, 1.15)
    chip(img, W / 2, 1150, 0.9, math.sin(t * 2) * 8, bite=t > D * 0.55)
    eq_bars(img, W / 2, 1420, 1.0, t, 0.8)
    counter(img, 220, 1560, 20, "PERSONAS", ease_back(clamp((t - D * 0.12) / 0.35)))
    pc = clamp((t - D * 0.42) / 0.6)
    counter(img, 560, 1560, int(round(180 * ease_out(pc))), "PAPAS C/U", ease_back(clamp((t - D * 0.42) / 0.35)), WHITE)
    if t > D * 0.8:
        q = ease_back(clamp((t - D * 0.8) / 0.3))
        paste_rot(img, price_tag("OXFORD", 0.2 + 0.25 * clamp(q, 0, 1.1), color=YELLOW, txtcol=NAVY, w=520, fs=100), W / 2, 830, -5)

def S_volume(t, D, img):
    brand_bg(img, t, True, (120, 230, 160))
    lv = ease_out(clamp((t - D * 0.15) / (D * 0.55)))
    slider(img, 220, 880, 1380, 0.15 + 0.8 * lv, "VOLUMEN")
    meter(img, 700, 880, 1380, 0.15 + 0.8 * clamp((t - D * 0.3) / (D * 0.55)), "FRESCURA")
    eq_bars(img, 460, 1130, 0.8, t, 0.4 + lv, n=5)
    burst(img, 460, 900, 0.22 + 0.3 * lv, t)
    if t > D * 0.72:
        q = ease_back(clamp((t - D * 0.72) / 0.3))
        paste_rot(img, price_tag("+ FRESCAS", 0.2 + 0.3 * clamp(q, 0, 1.1), color=GREEN, txtcol=WHITE, w=620, fs=100), 430, 1640, -4)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    n = int(clamp(t / (D * 0.45)) * 19.99) + 1
    for i in range(n):
        c, r = i % 5, i // 5
        person_icon(img, 200 + c * 170, 940 + r * 170, 1.0, (200, 210, 235) if i != 13 else YELLOW, hand=(i == 13 and t > D * 0.5))
    if t > D * 0.62:
        q = ease_back(clamp((t - D * 0.62) / 0.3))
        paste_rot(img, price_tag("NADIE LO NOTÓ", 0.2 + 0.3 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=760, fs=96), 430, 1690, -4)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    q0 = ease_back(clamp((t - D * 0.02) / 0.35))
    if t < D * 0.4:
        ear(img, W / 2 - 60, 1150, 1.1 * clamp(q0, 0, 1.1)); sound_rings(img, W / 2 + 90, 1150, t)
        if t > D * 0.22:
            q = ease_back(clamp((t - D * 0.22) / 0.3))
            paste_rot(img, price_tag("COMPRA CON LOS OÍDOS", 0.22 + 0.36 * clamp(q, 0, 1.1), color=YELLOW, txtcol=NAVY, w=1180, fs=78), 470, 1480, -3)
        return
    items = [(phone_tap, "CLIC", 0.42), (bell, "CAMPANITA", 0.6), (box, "CAJA", 0.78)]
    for i, (fn, lab, at) in enumerate(items):
        p = ease_back(clamp((t - D * at) / 0.3))
        if p <= 0: continue
        s = clamp(p, 0, 1.15); cx = 200 + i * 340; cy = 1150
        d = ImageDraw.Draw(img)
        d.ellipse((cx - 150 * s, cy - 150 * s, cx + 150 * s, cy + 150 * s), fill=(255, 255, 255, 40))
        if fn is box: box(img, cx, cy, 0.9 * s, t, clamp((t - D * at - 0.2) / 0.5))
        elif fn is bell: bell(img, cx, cy, 0.9 * s, t)
        else: phone_tap(img, cx, cy, 0.75 * s, t)
        text_c(img, lab, cx, cy + 210, 46, WHITE, 5, NAVY)
    eq_bars(img, W / 2, 1520, 0.9, t, 0.9, n=15)

def S_end(t, D, img):
    brand_bg(img, t, True, (255, 150, 90))
    bag(img, 790, 1360, 0.75, t, 8 + math.sin(t * 2) * 3)
    V.draw_princesa(img, 380, 1330, 1.0)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Qué sonido te da antojo?", W / 2, 690, int(60 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    burst(img, 800, 960, 0.38 * ease_back(clamp((t - D * 0.15) / 0.3)), t)
    comment_pill(img, t, D, 0.5, y=1700); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("chip_hook", ["¿Por qué las *papas de paquete*", "suenan tan ^crujientes^?", "No es *casualidad*:", "el ^crujido^ también vende"]),
    ("think", ["En *Oxford*,", "*veinte* personas", "mordieron ^ciento ochenta^ papas", "cada una, con *audífonos*"]),
    ("chip_vol", ["Cuando subían", "el *volumen* del crujido,", "las sentían ^más frescas^"]),
    ("peor", ["Y lo ^PEOR^…", "casi *nadie* notó", "que les cambiaban", "el ^sonido^"]),
    ("chip_tip", ["¿Tienes un *negocio*?", "Tu cliente también compra", "con los ^oídos^:", "el *clic* de tu app,", "la *campanita*,", "el sonido al abrir", "tu ^caja^"]),
    ("end", ["Y cuéntame:", "¿qué *sonido*", "te da ^antojo^?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "suenan", "No", "el"], ["En", "veinte", "mordieron", "cada"], ["Cuando", "el", "las"],
         ["Y", "casi", "que", "el"], ["¿Tienes", "Tu", "con", "el", "la", "el", "tu"], ["Y", "¿qué", "te", "Comenta", "y"]]
SCN = {"chip_hook": S_hook, "think": S_study, "chip_vol": S_volume, "peor": S_peor, "chip_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"chip_hook", "peor", "chip_vol"})
    V.MAIN = {"chip_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
