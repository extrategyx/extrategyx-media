"""Video #25: ¿Por qué en Crepes casi todas son mujeres? Uso: python3 video25.py plan|sheet|render ...
Fuente: Valora Analitik (10 jul 2025, entrevista): "el 91 % de las 9.300 personas que hacen parte en Colombia de Crepes &
Waffles son mujeres" y "de esas el 85 % son madres cabeza de familia" (en el guion: "más de ocho de cada diez"). Bloomberg Línea
(19 sep 2022): 90 % de personal femenino y política de contratar madres cabeza de hogar.
Mejora visual vs #24: **"waffle chart" que es un waffle de verdad**: 100 cuadritos de un waffle dorado que se llenan uno a uno de
salsa de fresa (con gota que cae y brillo) hasta 91. Además: multitud que aparece con contador 0→9.300, diana con dardo,
mamás con su hijo de la mano y corazón que late, megáfono tachado, mesera que sirve con estrellas. Final = mismo plato (loop).
No se dibuja el logo de la marca: solo se nombra en texto. Se mantiene el whip pan del #22."""
import math, sys
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag, heart  # noqa
from video22 import whip, xmark, check  # noqa
import video8 as V8

DOUGH = (226, 170, 80); DOUGH_D = (180, 120, 50); DOUGH_L = (245, 205, 120)
BERRY = (225, 45, 85); CREAM = (255, 248, 235)
WOMEN = [(255, 120, 170), (255, 170, 90), (180, 120, 240), (255, 210, 63), (120, 210, 230), (240, 110, 130)]

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

# ---------- piezas ----------
def waffle(img, cx, cy, s, n_fill=0, t=0.0, cols=4, fill_age=None):
    """Waffle dorado de cols x cols cuadritos; los primeros n_fill se llenan de salsa de fresa."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    size = S(80) * cols + S(24)
    x0, y0 = cx - size / 2, cy - size / 2
    d.rounded_rectangle((x0 + S(10), y0 + S(14), x0 + size + S(10), y0 + size + S(14)), radius=int(S(30)) + 1, fill=(0, 0, 0, 70))
    d.rounded_rectangle((x0, y0, x0 + size, y0 + size), radius=int(S(30)) + 1, fill=DOUGH + (255,), outline=DOUGH_D + (255,), width=max(2, int(S(6))))
    for k in range(cols * cols):
        r, c = divmod(k, cols)
        ax = x0 + S(14) + c * S(80); ay = y0 + S(14) + r * S(80)
        d.rounded_rectangle((ax, ay, ax + S(68), ay + S(68)), radius=int(S(10)) + 1, fill=DOUGH_D + (255,))
        d.rounded_rectangle((ax + S(4), ay + S(4), ax + S(64), ay + S(64)), radius=int(S(9)) + 1, fill=(205, 145, 62, 255))
        if k < n_fill:
            age = 1.0 if fill_age is None else clamp(fill_age(k))
            q = ease_back(age)
            if age <= 0: continue
            m = S(27) * (1 - clamp(q, 0, 1))
            d.rounded_rectangle((ax + S(6) + m, ay + S(6) + m, ax + S(62) - m, ay + S(62) - m), radius=int(S(9)) + 1, fill=BERRY + (255,))
            if age > 0.6: d.ellipse((ax + S(14), ay + S(12), ax + S(28), ay + S(24)), fill=(255, 180, 200, 220))
            if age < 1:  # gota que cae
                gy = ay - S(90) * (1 - age)
                d.ellipse((ax + S(26), gy, ax + S(42), gy + S(20)), fill=BERRY + (255,))
    return x0, y0, size

def plate(img, cx, cy, s, t):
    """Plato con waffle, bola de helado, fresas y vapor (portada y final = loop)."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.ellipse((cx - S(330), cy - S(90), cx + S(330), cy + S(120)), fill=(0, 0, 0, 60))
    d.ellipse((cx - S(320), cy - S(110), cx + S(320), cy + S(90)), fill=(250, 250, 255, 255), outline=(210, 215, 230, 255), width=max(2, int(S(6))))
    d.ellipse((cx - S(250), cy - S(80), cx + S(250), cy + S(60)), outline=(225, 230, 240, 255), width=max(2, int(S(4))))
    # waffle inclinado (losange)
    lay = Image.new("RGBA", (int(S(420)) + 4, int(S(420)) + 4), (0, 0, 0, 0))
    waffle(lay, lay.width / 2, lay.height / 2, S(1.05), 0, t)
    lay = lay.rotate(12, resample=Image.BICUBIC, expand=True).resize((lay.width, int(lay.height * 0.55)))
    img.alpha_composite(lay, (int(cx - lay.width / 2 - S(30)), int(cy - lay.height / 2 - S(20))))
    # salsa que chorrea
    for k in range(5):
        x = cx - S(150) + k * S(70); L = S(40) + S(30) * math.sin(k * 1.7 + t * 2) + S(30)
        d.line((x, cy - S(70), x + S(10), cy - S(70) + L), fill=BERRY + (255,), width=max(3, int(S(14))))
        d.ellipse((x + S(2), cy - S(78) + L, x + S(20), cy - S(60) + L), fill=BERRY + (255,))
    # helado
    d.ellipse((cx + S(40), cy - S(200), cx + S(200), cy - S(60)), fill=CREAM + (255,), outline=(235, 220, 200, 255), width=3)
    d.ellipse((cx + S(70), cy - S(180), cx + S(110), cy - S(150)), fill=(255, 255, 255, 255))
    # fresas
    for k, (fx, fy) in enumerate([(-200, -60), (-120, -110), (230, -40)]):
        x, y = cx + S(fx), cy + S(fy) + S(6) * math.sin(t * 4 + k)
        d.polygon([(x - S(26), y - S(16)), (x + S(26), y - S(16)), (x, y + S(34))], fill=(230, 40, 60, 255))
        d.ellipse((x - S(27), y - S(30), x + S(27), y + S(4)), fill=(230, 40, 60, 255))
        d.polygon([(x - S(18), y - S(28)), (x, y - S(44)), (x + S(18), y - S(28))], fill=(60, 170, 80, 255))
        for j in range(3): d.ellipse((x - S(12) + j * S(10), y - S(8) + j % 2 * S(10), x - S(9) + j * S(10), y - S(5) + j % 2 * S(10)), fill=(255, 230, 120, 255))
    # vapor
    for k in range(3):
        ph = t * 1.8 + k * 2; x0 = cx - S(60) + k * S(60)
        pts = [(x0 + math.sin(u * 6 + ph) * S(18), cy - S(150) - u * S(200)) for u in [i / 12 for i in range(13)]]
        for i in range(12):
            d.line([pts[i], pts[i + 1]], fill=(255, 255, 255, int(150 * (1 - i / 12))), width=max(2, int(S(10)) - i // 2))

def woman(img, cx, cy, s, col, apron=True, t=0.0, k=0):
    """Persona (ícono) con delantal blanco y coleta."""
    d = ImageDraw.Draw(img)
    bob = 4 * s * math.sin(t * 5 + k)
    cy += bob
    d.ellipse((cx + 14 * s, cy - 92 * s, cx + 44 * s, cy - 60 * s), fill=col + (255,))  # coleta
    person_icon(img, cx, cy, s, col)
    if apron:
        d.rounded_rectangle((cx - 24 * s, cy - 6 * s, cx + 24 * s, cy + 52 * s), radius=int(8 * s) + 1, fill=(255, 255, 255, 235))
        d.line((cx - 24 * s, cy - 6 * s, cx - 14 * s, cy - 24 * s), fill=(255, 255, 255, 235), width=max(2, int(4 * s)))
        d.line((cx + 24 * s, cy - 6 * s, cx + 14 * s, cy - 24 * s), fill=(255, 255, 255, 235), width=max(2, int(4 * s)))

def dartboard(img, cx, cy, r, t, hit):
    d = ImageDraw.Draw(img)
    for i, col in enumerate([RED, WHITE, RED, WHITE, RED]):
        rr = r * (1 - i * 0.19)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col + (255,), outline=NAVY + (255,), width=4)
    if hit <= 0: return
    u = ease_out(clamp(hit))
    x = lerp(cx + 700, cx + 8, u); y = lerp(cy - 500, cy - 8, u)
    d.line((x, y, x + 150, y - 105), fill=(80, 60, 50, 255), width=12)
    d.polygon([(x + 150, y - 105), (x + 200, y - 160), (x + 175, y - 95)], fill=YELLOW + (255,))
    d.polygon([(x + 150, y - 105), (x + 205, y - 120), (x + 160, y - 80)], fill=YELLOW + (255,))
    d.polygon([(x, y), (x + 18, y - 28), (x + 28, y - 8)], fill=(200, 200, 210, 255))
    if hit >= 1:
        a = clamp(1 - (hit - 1) * 1.5)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for k in range(10):
            ang = k / 10 * 2 * math.pi; r0 = 40 + (hit - 1) * 300
            ld.line((cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * (r0 + 50), cy + math.sin(ang) * (r0 + 50)), fill=(255, 240, 150, int(255 * a)), width=8)
        img.alpha_composite(lay)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, False, (255, 160, 190))
    plate(img, 620, 1300, 1.2, t)
    for k in range(3):
        woman(img, 640 + (k - 1) * 150 + 30, 1720, 1.1, WOMEN[k], True, t, k)
    headline(img, "¿POR QUÉ CASI TODAS", "SON MUJERES?", t, y=700)
    V.draw_princesa(img, 200, 1640, 0.56)

def S_strat(t, D, img):
    bg19(img, t, True, (255, 200, 120))
    c2 = 1.43
    dartboard(img, 470, 1300, 260, t, (t - 0.25) / 0.35)
    if t < c2:
        paste_rot(img, tag("¿CASUALIDAD?", pop(t, 0.05), RED, fs=66), W / 2, 880, 4)
        xmark(img, 830, 880, 50, pop(t, 0.7))
    else:
        paste_rot(img, tag("ESTRATEGIA", pop(t, c2), GREEN, fs=72), W / 2, 880, -3)

def S_crowd(t, D, img):
    bg19(img, t, True, (255, 170, 200))
    n_show = int(60 * ease_out(clamp(t / 1.6)))
    for k in range(n_show):
        r, c = divmod(k, 10)
        x = 120 + c * 70 + (35 if r % 2 else 0); y = 1170 + r * 105
        if x > 700 and y > 1400: continue  # zona de la Princesa de la esquina
        q = pop(t, k * 1.6 / 60 * (1 - (1 - k / 60) ** 3) if False else k * 0.026, 0.25)
        woman(img, x, y, 0.62 * q, WOMEN[k % 6] if k % 11 else (120, 140, 200), False, t, k)
    val = int(9300 * ease_out(clamp(t / 1.8)))
    paste_rot(img, tag(format(val, ",").replace(",", "."), pop(t, 0.0), YELLOW, NAVY, fs=110), W / 2, 880, -3)
    text_c(img, "PERSONAS", W / 2, 1010, int(48 * pop(t, 0.15)) + 1, WHITE, 5, NAVY)

def S_waffle(t, D, img):
    bg19(img, t, True, (255, 140, 170))
    dur = 1.7
    n = int(91 * ease_out(clamp(t / dur)))
    def age(k):  # cada cuadrito tarda 0,25 s en llenarse desde que le toca
        tk = dur * (1 - (1 - k / 91) ** (1 / 3)) if k < 91 else dur
        return (t - tk) / 0.25
    waffle(img, W / 2, 1330, 0.98, n, t, cols=10, fill_age=age)
    paste_rot(img, tag("%d%%" % n, pop(t, 0.0), BERRY, fs=110), W / 2, 790, -3)

def S_moms(t, D, img):
    bg19(img, t, True, (255, 150, 190))
    c2 = 1.97
    for k in range(10):
        r, c = divmod(k, 5)
        x = 150 + c * 140; y = 1220 + r * 300
        q = pop(t, k * 0.08)
        if q <= 0: continue
        has_kid = k < 8 or (k == 8 and t > 1.4)
        col = WOMEN[k % 6] if has_kid else (120, 140, 200)
        woman(img, x, y, 1.0 * q, col, False, t, k)
        if has_kid:
            kq = pop(t, 0.6 + k * 0.08)
            if kq > 0:
                person_icon(img, x + 50, y + 30, 0.55 * kq, (255, 235, 190))
                if t > c2: heart(img, x + 20, y - 120 + 6 * math.sin(t * 8 + k), int(22 * pop(t, c2 + k * 0.05)) + 1)
    paste_rot(img, tag("8 DE 10", pop(t, 0.05), PINK, fs=90), W / 2, 880, -3)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3, c4 = 0.8, 2.27, 4.66
    if t < c2:
        burst(img, W / 2, 1150, 0.95 * pop(t, 0.0, m=1.15), t, "¡Y LO PEOR!", YELLOW, RED)
        return
    if t < c4:
        megaphone(img, 470, 1300, 1.0, 6 * math.sin(t * 30) if t > c3 else 0)
        if t < c3:
            paste_rot(img, tag("COMPETENCIA", pop(t, c2), RED, fs=66), W / 2, 880, 3)
        else:
            xmark(img, 470, 1300, 220, pop(t, c3 + 0.5))
            paste_rot(img, tag("NO SE COPIA", pop(t, c3), RED, fs=66), W / 2, 880, -3)
        return
    # mesera que sirve: estrellas y corazón
    woman(img, 330, 1560, 2.0, WOMEN[0], True, t, 0)
    plate(img, 620, 1430, 0.5, t)
    for k in range(5):
        q = pop(t, c4 + 0.15 + k * 0.1)
        if q <= 0: continue
        cx = 230 + k * 120; r = 40 * q
        pts = [(cx + math.cos(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * 0.45), 1000 + math.sin(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * 0.45)) for j in range(10)]
        ImageDraw.Draw(img).polygon(pts, fill=YELLOW + (255,), outline=(200, 150, 30, 255))
    heart(img, 470, 1190, int(50 * (1 + 0.12 * math.sin(t * 9)) * pop(t, c4 + 0.3)) + 1)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2 = 1.29
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1050, int(84 * pop(t, 0.0)) + 1, WHITE, 7, NAVY)
        return
    # equipo que forma la marca: personas alrededor de una estrella
    d = ImageDraw.Draw(img)
    q = pop(t, c2 + 0.2)
    r = 150 * q
    pts = [(470 + math.cos(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * 0.45), 1320 + math.sin(-math.pi / 2 + j * math.pi / 5) * (r if j % 2 == 0 else r * 0.45)) for j in range(10)]
    if q > 0: d.polygon(pts, fill=YELLOW + (255,), outline=WHITE + (255,))
    for k in range(6):
        ang = -math.pi / 2 + k * math.pi / 3 + 0.4 * (t - c2)
        u = ease_out(clamp((t - c2 - k * 0.08) / 0.5))
        x = 470 + math.cos(ang) * lerp(700, 300, u); y = 1320 + math.sin(ang) * lerp(700, 300, u) * 0.9
        woman(img, x, y + 40, 0.9, WOMEN[k], True, t, k)
    paste_rot(img, tag("EQUIPO = MARCA", pop(t, c2), GREEN, fs=62), W / 2, 880, -3)

def S_end(t, D, img):
    bg19(img, t, False, (255, 160, 190))
    plate(img, 640, 1330, 1.0, t)
    V.draw_princesa(img, 210, 1450, 0.58)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿CUÁL ES EL TUYO?", W / 2, 700, int(80 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); whip(img, t, direction=direction)
    return g

from segs25 import SEGS, FIRST  # noqa: E402
_raw = {"plate_hook": S_hook, "strat": S_strat, "crowd": S_crowd, "waffle": S_waffle, "moms": S_moms, "peor": S_peor,
        "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "plate_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"plate_hook", "waffle", "peor"})
    V.MAIN = {"plate_hook", "end", "waffle"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
