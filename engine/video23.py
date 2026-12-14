"""Video #23: ¿Por qué la tienda de barrio no se muere, si el D1 es más barato? Uso: python3 video23.py plan|sheet|render ...
Fuentes: NielsenIQ citado por La República (31 ago 2026): las tiendas de barrio concentran el 37 % de las ventas de consumo
masivo en Colombia (453.750 tiendas; 92 % de los colombianos las visita). NielsenIQ citado por Forbes Colombia (25 ago 2026):
el descuento duro concentra el 20,4 % de las ventas del retail ("casi el doble" = 37 vs 20,4). Servipunto citado por Portafolio
(12 feb 2026): ticket promedio en tiendas de $10.160 en 2025 ($10.850 en enero de 2026).
Mejora visual vs #22: **calle de barrio con parallax** (3 capas que se mueven a distinta velocidad: cerros, casas con tejas y
andén con postes) que da profundidad de cámara; cuadrícula de 100 monedas que se llenan hasta 37 con contador; barras que
crecen 37 vs 20; mapa con ruta punteada que se dibuja; ondas de "cercanía" alrededor de la tienda; chat de domicilio.
Final = misma calle del inicio (loop). Se mantiene el whip pan del #22."""
import math, sys
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag  # noqa
from video22 import store, whip, ptag, cart, check  # noqa
import video8 as V8

FACADES = [(255, 200, 90), (120, 200, 230), (240, 140, 150), (170, 220, 140), (255, 240, 200), (200, 170, 240)]
ROOF = (190, 80, 50)

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

# ---------- piezas ----------
def house(d, x, base, w, h, col, k):
    d.rectangle((x, base - h, x + w, base), fill=col + (255,), outline=(40, 46, 80, 255), width=4)
    d.polygon([(x - 14, base - h), (x + w / 2, base - h - 70), (x + w + 14, base - h)], fill=ROOF + (255,), outline=(120, 50, 30, 255))
    for j in range(3):  # tejas
        yy = base - h - 15 - j * 18
        d.line((x + w / 2 - (60 - j * 18) * w / 200, yy, x + w / 2 + (60 - j * 18) * w / 200, yy), fill=(150, 60, 35, 255), width=3)
    d.rectangle((x + w * 0.15, base - h * 0.75, x + w * 0.42, base - h * 0.45), fill=(150, 210, 255, 255), outline=(40, 46, 80, 255), width=3)
    d.rectangle((x + w * 0.58, base - h * 0.55, x + w * 0.85, base), fill=(110, 70, 50, 255), outline=(40, 46, 80, 255), width=3)
    if k % 2 == 0:  # matera con flores
        d.rectangle((x + w * 0.12, base - h * 0.42, x + w * 0.45, base - h * 0.36), fill=(150, 90, 50, 255))
        for f in range(4): d.ellipse((x + w * 0.14 + f * w * 0.08 - 7, base - h * 0.47 - 7, x + w * 0.14 + f * w * 0.08 + 7, base - h * 0.47 + 7), fill=(255, 90, 140, 255))

def street(img, t, speed=1.0, y0=1180, with_store=True, store_x=None):
    """Calle de barrio con parallax de 3 capas (nuevo en el #23)."""
    d = ImageDraw.Draw(img)
    # capa 1: cerros (lenta)
    off1 = (t * 30 * speed) % 600
    for k in range(-1, 4):
        cx = k * 600 - off1 + 300
        d.ellipse((cx - 420, y0 - 260, cx + 420, y0 + 300), fill=(52, 70, 150, 255))
    for k in range(-1, 6):  # casitas lejanas en los cerros
        x = k * 260 - (t * 30 * speed) % 260 + 60
        d.rectangle((x, y0 - 120, x + 40, y0 - 90), fill=(255, 230, 150, 150))
    # capa 2: casas (media)
    base = y0 + 360; off2 = (t * 90 * speed) % 1300
    for k in range(-1, 5):
        x = k * 260 - off2 % 260
        idx = (k + int((t * 90 * speed) // 260)) % len(FACADES)
        house(d, x, base, 230, 280 + 30 * (idx % 3), FACADES[idx], idx)
    # andén
    d.rectangle((0, base, W, base + 60), fill=(170, 175, 190, 255))
    d.rectangle((0, base + 60, W, H), fill=(70, 75, 95, 255))
    for k in range(-1, 8):  # rayas de la calle (rápida)
        x = k * 220 - (t * 220 * speed) % 220
        d.rectangle((x, base + 200, x + 110, base + 216), fill=(255, 220, 90, 255))
    if with_store:
        sx = store_x if store_x is not None else W * 0.66
        store(img, sx, base, 0.95, t, big=False)
        d.rectangle((sx - 95, base - 330, sx + 95, base - 290), fill=NAVY + (255,))
        text_c(img, "TIENDA", sx, base - 310, 34, YELLOW)
    # capa 3: postes (rápida, encima)
    for k in range(-1, 4):
        x = k * 420 - (t * 220 * speed) % 420 + 40
        d.rectangle((x, base - 420, x + 16, base + 50), fill=(60, 64, 90, 255))
        d.rounded_rectangle((x - 30, base - 440, x + 40, base - 410), radius=12, fill=(80, 84, 110, 255))
        d.ellipse((x - 18, base - 418, x + 28, base - 396), fill=(255, 235, 150, 220))

def coin_grid(img, x0, y0, n_on, t, cols=10, sz=70):
    d = ImageDraw.Draw(img)
    for k in range(100):
        r, c = divmod(k, cols); x = x0 + c * (sz + 8); y = y0 + r * (sz + 8)
        on = k < n_on
        if on:
            bounce = 6 * max(0, 1 - (n_on - k) / 6)
            d.ellipse((x, y - bounce, x + sz, y + sz - bounce), fill=(255, 210, 63, 255), outline=(160, 120, 40, 255), width=4)
            d.ellipse((x + 12, y + 12 - bounce, x + sz - 12, y + sz - 12 - bounce), outline=(230, 170, 40, 255), width=3)
        else:
            d.ellipse((x, y, x + sz, y + sz), fill=(60, 72, 130, 255), outline=(90, 104, 170, 255), width=3)

def bar(img, x, base, w, hmax, p, col, label, val):
    d = ImageDraw.Draw(img); h = hmax * p
    d.rounded_rectangle((x, base - h, x + w, base), radius=18, fill=col + (255,), outline=WHITE + (255,), width=5)
    text_c(img, val, x + w / 2, base - h - 70, 96, WHITE, 7, NAVY)
    text_c(img, label, x + w / 2, base + 60, 46, WHITE, 5, NAVY)

def mini_house(d, cx, cy, s, col=(255, 200, 90)):
    d.rectangle((cx - 50 * s, cy - 40 * s, cx + 50 * s, cy + 40 * s), fill=col + (255,), outline=NAVY + (255,), width=4)
    d.polygon([(cx - 62 * s, cy - 40 * s), (cx, cy - 95 * s), (cx + 62 * s, cy - 40 * s)], fill=ROOF + (255,))
    d.rectangle((cx - 14 * s, cy, cx + 14 * s, cy + 40 * s), fill=(110, 70, 50, 255))

def dotted_path(img, pts, prog, col=YELLOW):
    d = ImageDraw.Draw(img)
    segs = []; L = 0
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b); segs.append((a, b, l)); L += l
    goal = L * clamp(prog); acc = 0
    for a, b, l in segs:
        n = int(l / 34)
        for j in range(n):
            if acc + j * 34 > goal: return
            u = j * 34 / l; x = lerp(a[0], b[0], u); y = lerp(a[1], b[1], u)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col + (255,))
        acc += l

def bread(d, cx, cy, s):
    d.rounded_rectangle((cx - 60 * s, cy - 28 * s, cx + 60 * s, cy + 28 * s), radius=int(28 * s) + 1, fill=(225, 160, 80, 255), outline=(150, 95, 40, 255), width=3)
    for k in (-1, 0, 1): d.line((cx + k * 30 * s - 8, cy - 16 * s, cx + k * 30 * s + 8, cy + 16 * s), fill=(250, 210, 140, 255), width=4)

def egg(d, cx, cy, s):
    d.ellipse((cx - 26 * s, cy - 34 * s, cx + 26 * s, cy + 34 * s), fill=(255, 245, 225, 255), outline=(200, 180, 150, 255), width=3)

def milk(d, cx, cy, s):
    d.rectangle((cx - 34 * s, cy - 50 * s, cx + 34 * s, cy + 60 * s), fill=(245, 248, 255, 255), outline=(60, 140, 230, 255), width=4)
    d.polygon([(cx - 34 * s, cy - 50 * s), (cx, cy - 80 * s), (cx + 34 * s, cy - 50 * s)], fill=(60, 140, 230, 255))

def chat(img, x, y, txt, q, me=False):
    if q <= 0: return
    f = font(int(44 * q) + 1); w = f.getlength(txt) + 60 * q; h = 90 * q
    d = ImageDraw.Draw(img); col = (37, 190, 100) if me else (245, 248, 255)
    x0 = x - w if me else x
    d.rounded_rectangle((x0, y - h / 2, x0 + w, y + h / 2), radius=int(30 * q) + 1, fill=col + (255,))
    d.text((x0 + 30 * q, y), txt, font=f, fill=(WHITE if me else NAVY) + (255,), anchor="lm")

def moto(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    for wx in (cx - S(90), cx + S(90)):
        d.ellipse((wx - S(42), cy - S(42), wx + S(42), cy + S(42)), fill=(40, 46, 70, 255), outline=WHITE + (255,), width=5)
    d.polygon([(cx - S(90), cy), (cx - S(20), cy - S(70)), (cx + S(70), cy - S(70)), (cx + S(90), cy)], fill=RED + (255,))
    d.rounded_rectangle((cx - S(110), cy - S(170), cx - S(10), cy - S(75)), radius=12, fill=YELLOW + (255,), outline=NAVY + (255,), width=4)
    d.line((cx + S(60), cy - S(70), cx + S(100), cy - S(130)), fill=(60, 64, 90, 255), width=8)
    for k in range(3):  # líneas de velocidad
        y = cy - S(120) + k * S(40); x = cx - S(170) - (t * 600 + k * 40) % 120
        d.line((x - 80, y, x, y), fill=(255, 255, 255, 180), width=6)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, False)
    street(img, t, 1.0, y0=1180, with_store=True, store_x=730 - 30 * t)
    headline(img, "¿POR QUÉ LA TIENDA", "NO SE MUERE?", t, y=700)
    V.draw_princesa(img, 230, 1660, 0.6)

def S_near(t, D, img):
    bg19(img, t, True, (255, 220, 120))
    c2 = 1.6
    d = ImageDraw.Draw(img)
    mini_house(d, 170, 1560, 1.6, (255, 200, 90))
    store(img, 500, 1660, 0.75, t, big=False)
    store(img, 760, 1200, 0.55, t, big=True)
    dotted_path(img, [(260, 1570), (360, 1570)], clamp(t / 0.5), GREEN)
    dotted_path(img, [(170, 1430), (170, 1290), (600, 1290), (640, 1230)], clamp((t - 0.3) / 1.2), RED)
    if t > c2:
        paste_rot(img, tag("CERCANÍA", pop(t, c2), GREEN, fs=72), W / 2, 880, -3)
        check(img, 500, 1380, 50, pop(t, c2 + 0.1))
    else:
        paste_rot(img, tag("¿PRECIO?", pop(t, 0.05), RED, fs=72), W / 2, 880, 3)

def S_share(t, D, img):
    bg19(img, t, True, (255, 210, 120))
    c2 = 1.24
    n = int(37 * ease_out(clamp((t - c2 * 0.6) / 1.6)))
    coin_grid(img, 150, 930, n, t)
    q = pop(t, c2 * 0.6)
    if q > 0:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((W / 2 - 200, 1730, W / 2 + 200, 1860), radius=40, fill=(11, 30, 63, 235), outline=YELLOW + (255,), width=6)
        text_c(img, "%d de 100" % n, W / 2, 1795, int(70 * q) + 1, YELLOW, 6, NAVY)

def S_double(t, D, img):
    bg19(img, t, True, (140, 255, 170))
    p = ease_out(clamp(t / 1.2))
    bar(img, 140, 1650, 260, 700, p, YELLOW, "TIENDAS", "%d%%" % round(37 * p))
    bar(img, 460, 1650, 260, 700 * 20.4 / 37, ease_out(clamp((t - 0.3) / 1.0)), (120, 140, 200), "DESCUENTO", "%d%%" % round(20 * ease_out(clamp((t - 0.3) / 1.0))))
    if t > 0.9: paste_rot(img, tag("x2", pop(t, 0.9), RED, fs=90), 820, 1000, -6)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3 = 0.82, 2.38
    if t < c2:
        burst(img, W / 2, 1150, 0.95 * pop(t, 0.0, m=1.15), t, "¡Y LO PEOR!", YELLOW, RED)
        return
    d = ImageDraw.Draw(img)
    # bolsita con la compra del día
    items = [(bread, 330, 1250), (egg, 520, 1230), (egg, 590, 1240), (milk, 700, 1220)]
    for k, (fn, x, y) in enumerate(items):
        q = pop(t, c2 + 0.15 + k * 0.18)
        if q <= 0: continue
        yy = lerp(y - 500, y, ease_out(clamp((t - c2 - 0.15 - k * 0.18) / 0.35)))
        fn(d, x, yy, 1.2 * q)
    d.polygon([(250, 1300), (830, 1300), (790, 1640), (290, 1640)], fill=(240, 240, 250, 235), outline=(170, 175, 200, 255))
    d.arc((420, 1240, 660, 1380), 180, 360, fill=(170, 175, 200, 255), width=10)
    if t > c3:
        val = 10160 * ease_out(clamp((t - c3) / 0.7))
        paste_rot(img, ptag("$%s" % format(int(round(val / 10) * 10), ",").replace(",", "."), pop(t, c3) * 0.9, color=YELLOW, fs=110), W / 2, 920, -4)
        text_c(img, "COMPRA PROMEDIO", W / 2 - 70, 1720, int(50 * pop(t, c3 + 0.2)) + 1, WHITE, 5, NAVY)

def S_block(t, D, img):
    bg19(img, t, False)
    c2 = 0.76
    street(img, t + 3, 0.0, y0=1100, with_store=True, store_x=620)
    # vecina que camina de su casa a la tienda (y vuelve con su bolsa)
    u = clamp(t / (D * 0.8)); x = lerp(60, 540, ease_out(u))
    person_icon(img, x, 1530 + 8 * abs(math.sin(t * 12)), 1.5, (255, 150, 170))
    if t > c2:
        paste_rot(img, tag("1 CUADRA", pop(t, c2), GREEN, fs=72), W / 2, 860, -3)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2, c3 = 1.25, 3.05
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1150, int(84 * pop(t, 0.0)) + 1, WHITE, 7, NAVY)
        return
    if t < c3:
        paste_rot(img, ptag("$ PRECIO", pop(t, c2) * 0.8, fs=90, strike=clamp((t - c2 - 0.5) / 0.4)), W / 2, 1150, -4)
        text_c(img, "NO SOLO", W / 2, 920, int(80 * pop(t, c2 + 0.1)) + 1, YELLOW, 7, NAVY)
        return
    # cercanía: ondas + chat de domicilio + moto
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(3):
        r = 80 + ((t * 160 + k * 110) % 330)
        ld.ellipse((330 - r, 1500 - r, 330 + r, 1500 + r), outline=(255, 210, 63, int(200 * (1 - (r - 80) / 330))), width=8)
    img.alpha_composite(lay)
    store(img, 330, 1580, 0.6, t, big=False)
    chat(img, 120, 960, "¿Me lo mandas?", pop(t, c3 + 0.1))
    chat(img, 960, 1090, "¡Ya va! 🛵" if False else "¡Ya va!", pop(t, c3 + 0.5), me=True)
    mx = lerp(-200, 560, ease_out(clamp((t - c3 - 0.6) / 0.8)))
    if t > c3 + 0.6: moto(img, mx, 1300, 0.8, t)

def S_end(t, D, img):
    bg19(img, t, False)
    street(img, t, 1.0, y0=1180, with_store=True, store_x=730 - 30 * t)
    V.draw_princesa(img, 210, 1450, 0.58)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿CUÁL ES LA TUYA?", W / 2, 700, int(84 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); whip(img, t, direction=direction)
    return g

from segs23 import SEGS, FIRST  # noqa: E402
_raw = {"barrio_hook": S_hook, "near": S_near, "share": S_share, "double": S_double, "peor": S_peor, "block": S_block,
        "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "barrio_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"barrio_hook", "share", "peor"})
    V.MAIN = {"barrio_hook", "end", "block", "share"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
