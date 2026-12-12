"""Video #11: ¿Página web o landing page? Uso: python3 video11.py plan|sheet|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
import video8 as V8
from video9 import browser

def card(img, cx, cy, w, h, title, col=(255, 255, 255), tcol=NAVY, fs=52, r=28):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=r, fill=col + (255,))
    text_c(img, title, cx, cy, fs, tcol)

def house(img, cx, cy, s, t, n_rooms):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.polygon([(cx - S(380), cy - S(230)), (cx, cy - S(470)), (cx + S(380), cy - S(230))], fill=RED + (255,))
    d.rectangle((cx - S(340), cy - S(230), cx + S(340), cy + S(330)), fill=(245, 240, 230, 255))
    rooms = ["INICIO", "SERVICIOS", "NOSOTROS", "BLOG", "CONTACTO", "PORTAFOLIO"]
    for i in range(min(n_rooms, 6)):
        col, row = i % 2, i // 2
        x0 = cx - S(320) + col * S(330); y0 = cy - S(205) + row * S(175)
        d.rounded_rectangle((x0, y0, x0 + S(310), y0 + S(155)), radius=int(S(16)), fill=(30, 79, 163, 255))
        text_c(img, rooms[i], x0 + S(155), y0 + S(78), max(8, int(S(40))), WHITE)

def S_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿PÁGINA WEB O", "LANDING PAGE?", t)
    b1 = ease_back(clamp((t - 0.3) / 0.4)); b2 = ease_back(clamp((t - 0.7) / 0.4))
    if b1 > 0: browser(img, 560, 1080, 0.55 * clamp(b1, 0, 1.1), t)
    if b2 > 0:
        s = clamp(b2, 0, 1.1); d = ImageDraw.Draw(img)
        d.rounded_rectangle((820 - 120 * s, 1080 - 200 * s, 820 + 120 * s, 1080 + 200 * s), radius=int(20 * s) + 1, fill=(250, 250, 255, 255))
        d.rounded_rectangle((820 - 90 * s, 1080 + 60 * s, 820 + 90 * s, 1080 + 120 * s), radius=int(20 * s) + 1, fill=YELLOW + (255,))
    if t > 1.0: text_c(img, "VS", 700, 1330, 90, YELLOW, 8, NAVY)
    V.draw_princesa(img, 260, 1450, 0.8)

def S_web(t, D, img):
    brand_bg(img, t, False)
    n = int(clamp((t - D * 0.2) / (D * 0.6)) * 6.99)
    house(img, W / 2, 1100, 1.0, t, n)
    p = ease_back(clamp((t - D * 0.72) / 0.35))
    if p > 0: paste_rot(img, price_tag("+ GOOGLE + CONFIANZA", 0.2 + 0.26 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=820, fs=84), 470, 1560, -3)

def S_landing(t, D, img):
    brand_bg(img, t, False, (255, 200, 120))
    d = ImageDraw.Draw(img); cx, cy = W / 2 - 60, 1100
    d.rounded_rectangle((cx - 230, cy - 400, cx + 230, cy + 400), radius=36, fill=(250, 250, 255, 255))
    d.rounded_rectangle((cx - 190, cy - 360, cx + 190, cy - 200), radius=20, fill=(30, 79, 163, 255))
    for k in range(3): d.rounded_rectangle((cx - 190, cy - 160 + k * 50, cx + 120 - k * 50, cy - 130 + k * 50), radius=10, fill=(205, 210, 225, 255))
    pulse = 1 + 0.06 * math.sin(t * 7)
    bw, bh = 170 * pulse, 60 * pulse
    d.rounded_rectangle((cx - bw, cy + 120 - bh, cx + bw, cy + 120 + bh), radius=int(bh), fill=YELLOW + (255,))
    text_c(img, "ESCRÍBENOS", cx, cy + 120, 50, NAVY)
    k = clamp((t - D * 0.55) / (D * 0.25))
    cursor_x, cursor_y = lerp(cx + 330, cx + 40, ease_out(k)), lerp(cy + 380, cy + 140, ease_out(k))
    try: cursor(img, cursor_x, cursor_y, 1.2)
    except Exception: d.polygon([(cursor_x, cursor_y), (cursor_x + 40, cursor_y + 90), (cursor_x + 10, cursor_y + 80)], fill=WHITE + (255,))
    text_c(img, "1 OBJETIVO", cx, cy + 300, 64, NAVY)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    d = ImageDraw.Draw(img)
    p = ease_back(clamp(t / 0.4))
    card(img, 230, 820, 300, 200, "ANUNCIO", YELLOW, NAVY, 54)
    if t > D * 0.15:
        d.line((390, 820, 560, 920), fill=WHITE + (255,), width=12); d.polygon([(560, 900), (600, 940), (545, 945)], fill=WHITE + (255,))
    if t > D * 0.25:
        x0, y0 = 600, 880
        d.rounded_rectangle((x0, y0, x0 + 400, y0 + 520), radius=28, fill=(250, 250, 255, 255))
        cols = [(230, 57, 70), (30, 79, 163), (255, 210, 63), (90, 200, 120)]
        for i in range(20):
            if t < D * 0.25 + i * 0.12: break
            c, r = i % 4, i // 4
            d.rounded_rectangle((x0 + 25 + c * 92, y0 + 30 + r * 95, x0 + 100 + c * 92, y0 + 95 + r * 95), radius=12, fill=cols[(i * 3) % 4] + (255,))
    if t > D * 0.7:
        u = clamp((t - D * 0.7) / (D * 0.3))
        px = 360 - u * 300; a = int(255 * (1 - u))
        d.ellipse((px - 40, 1480, px + 40, 1560), fill=(200, 210, 240, a))
        d.rounded_rectangle((px - 50, 1570, px + 50, 1700), radius=30, fill=(200, 210, 240, a))
        paste_rot(img, price_tag("SE VA", 0.2 + 0.3 * clamp(u * 3, 0, 1.1), color=RED, txtcol=WHITE, w=380, fs=110), 300, 1350, -6)

def S_rule(t, D, img):
    brand_bg(img, t, False)
    a = ease_back(clamp((t - D * 0.05) / 0.4)); b = ease_back(clamp((t - D * 0.45) / 0.4))
    if a > 0:
        s = clamp(a, 0, 1.1)
        card(img, W / 2, 860, 900 * s, 200 * s, "Presencia + Google", WHITE, NAVY, int(54 * s) + 1)
        if t > D * 0.3: card(img, W / 2, 1060, 600, 120, "PÁGINA WEB", YELLOW, NAVY, 60)
    if b > 0:
        s = clamp(b, 0, 1.1)
        card(img, W / 2, 1260, 900 * s, 200 * s, "Campaña o anuncio", WHITE, NAVY, int(54 * s) + 1)
        if t > D * 0.65: card(img, W / 2, 1460, 600, 120, "LANDING PAGE", YELLOW, NAVY, 60)
    if t > D * 0.82:
        q = ease_back(clamp((t - D * 0.82) / 0.3))
        paste_rot(img, price_tag("¡LAS DOS!", 0.2 + 0.3 * clamp(q, 0, 1.1), color=RED, txtcol=WHITE, w=480, fs=110), W / 2 - 60, 1650, -6)

def S_end(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.05)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Tu negocio ya tiene alguna?", W / 2, 690, int(56 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.4); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("w_hook", ["¿Página web", "o *landing page*?", "¿Cuál necesita", "tu *negocio*?", "No son lo mismo…", "y elegir mal", "te puede costar ^clientes^"]),
    ("think", ["Una *página web*", "es tu ^casa^ en internet:", "tiene varias *secciones*", "para que te *conozcan*,", "te encuentren en *Google*", "y *confíen* en ti"]),
    ("w_landing", ["Una *landing page*", "es una ^sola página^", "con un solo *objetivo*:", "que la persona", "haga una *acción*,", "como escribirte", "o *comprar*"]),
    ("peor", ["Y lo ^PEOR^…", "mucha gente manda", "sus *anuncios*", "a la página de inicio,", "donde el cliente", "se distrae", "con *veinte botones*…", "y ^se va^"]),
    ("w_rule", ["¿La *regla*?", "Si quieres presencia", "y *Google*:", "^página web^", "Si haces una campaña", "o un anuncio:", "^landing page^", "Y lo ideal", "es tener *las dos*"]),
    ("end", ["Y cuéntame:", "¿tu negocio", "ya tiene *alguna*?", "comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Página", "o", "¿Cuál", "tu", "No", "y", "te"], ["Una", "es", "tiene", "para", "encuentren", "y"],
         ["Una", "es", "con", "que", "haga", "como", "o"], ["Y", "mucha", "sus", "a", "donde", "se", "con", "y"],
         ["¿La", "Si", "y", "página", "Si", "o", "landing", "Y", "es"], ["Y", "¿tu", "ya", "Comenta", "y"]]
SCN = {"w_hook": S_hook, "think": S_web, "w_landing": S_landing, "peor": S_peor, "w_rule": S_rule, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"w_hook", "peor", "w_rule"})
    V.MAIN = {"w_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
