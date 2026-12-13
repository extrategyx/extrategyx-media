"""Video #19: ¿Por qué te dan un dulce con la cuenta? (reciprocidad; Strohmetz, Rind, Fisher y Lynn 2002). Uso: python3 video19.py plan|sheet|render ...
Mejora visual vs #18: estrena el bloque #19–#27 con fondo azul-violeta sutil; dulces envueltos que giran con brillo y caen
con física (rebote) en una bandeja; frasco de propinas que se llena moneda a moneda; barras que crecen con contador (3 → 14 → 21 %);
mesero que se va caminando, se devuelve y entrega "solo para ti" con corazón que late; ciclo de reciprocidad con regalo y moneda
que orbitan. Final = misma bandeja con dulce del inicio (loop). Zona x>750, y>1400 libre en escenas con Princesa en la esquina."""
import math, sys
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst  # noqa
import video8 as V8

VIOLET = (140, 120, 255); MINT = (120, 230, 200); LEATHER = (92, 52, 36)
CANDY_COLS = [(230, 57, 70), (90, 200, 120), (255, 210, 63)]

def bg19(img, t, rays_on=True, col=VIOLET):
    """Bloque #19–#27: mismo azul noche con un toque violeta (cambio sutil cada 9 videos)."""
    if rays_on: rays(img, W / 2, 1150, 16, t * 0.15, (88, 100, 235), 45)
    glow(img, W / 2, 1150, 600, col, 105); particles(img, t)

def tag(txt, q, color=RED, txtcol=WHITE, fs=78, red=True):
    sc = 0.95 * clamp(q, 0.05, 1.1)
    w = int(font(fs).getlength(txt)) + 140
    return price_tag(txt, sc, color=color, txtcol=txtcol, w=w, h=150, fs=fs, red=red)

def candy(img, cx, cy, s, ang=0, col=(230, 57, 70), shine=0.0):
    """Dulce envuelto con puntas retorcidas, rayas y brillo."""
    S = lambda v: v * s
    w, h = int(S(330)) + 4, int(S(160)) + 4
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    mx, my = w / 2, h / 2
    lighter = tuple(min(255, c + 60) for c in col)
    for sx in (-1, 1):
        x0 = mx + sx * S(70); x1 = mx + sx * S(160)
        d.polygon([(x0, my), (x1, my - S(62)), (x1 - sx * S(18), my), (x1, my + S(62))], fill=lighter + (255,), outline=NAVY + (255,))
        for k in range(3):
            xx = lerp(x0, x1, 0.3 + 0.22 * k)
            d.line((xx, my - S(14 + 14 * k), xx, my + S(14 + 14 * k)), fill=col + (255,), width=max(1, int(S(4))))
    d.ellipse((mx - S(88), my - S(68), mx + S(88), my + S(68)), fill=col + (255,), outline=NAVY + (255,), width=max(2, int(S(6))))
    for k in range(-2, 3):
        d.arc((mx - S(88) + k * S(30), my - S(68), mx + S(88) + k * S(30), my + S(68)), 100, 140, fill=WHITE + (200,), width=max(2, int(S(9))))
    d.ellipse((mx - S(55), my - S(50), mx - S(15), my - S(28)), fill=(255, 255, 255, 170))
    paste_rot(img, lay, cx, cy, ang)
    if shine > 0:
        r = S(40) * shine; x, y = cx + S(60), cy - S(55)
        dd = ImageDraw.Draw(img)
        dd.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22), (x, y + r),
                    (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=WHITE + (int(255 * min(1, shine)),))

def drop_y(t, t0, y0, y1, dur=0.55):
    """Caída con rebote: devuelve (y, aplastamiento)."""
    u = (t - t0) / dur
    if u <= 0: return None, 0
    if u < 1: return lerp(y0, y1, u * u), 0
    b = u - 1
    return y1 - 60 * abs(math.sin(b * 6)) * math.exp(-b * 4), 0

def bill_tray(img, cx, cy, s, t):
    """Bandeja de cuenta: carpeta de cuero con recibo."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.ellipse((cx - S(330), cy + S(150), cx + S(330), cy + S(220)), fill=(0, 0, 0, 70))
    d.rounded_rectangle((cx - S(300), cy - S(150), cx + S(300), cy + S(180)), radius=int(S(30)) + 1, fill=LEATHER + (255,), outline=(60, 32, 22, 255), width=max(2, int(S(6))))
    d.rounded_rectangle((cx - S(270), cy - S(120), cx + S(270), cy + S(150)), radius=int(S(20)) + 1, outline=(150, 100, 60, 255), width=max(2, int(S(4))))
    # recibo
    d.polygon([(cx - S(150), cy - S(330)), (cx + S(110), cy - S(350)), (cx + S(150), cy + S(40)), (cx - S(120), cy + S(60))], fill=(252, 250, 244, 255))
    for k in range(5):
        y = cy - S(280) + k * S(55)
        d.line((cx - S(110) + k * S(4), y - k * S(2), cx + S(60) + k * S(4), y - S(8) - k * S(2)), fill=(170, 175, 195, 255), width=max(2, int(S(10))))
    text_c(img, "CUENTA", cx + S(5), cy - S(330) + S(25), int(S(40)) + 1, NAVY)

def tip_jar(img, cx, cy, s, level, t):
    """Frasco de propinas que se llena de monedas."""
    S = lambda v: v * s
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    top, bot = cy - S(210), cy + S(210)
    d.rounded_rectangle((cx - S(170), top, cx + S(170), bot), radius=int(S(60)) + 1, fill=(200, 230, 255, 60), outline=(230, 245, 255, 230), width=max(3, int(S(8))))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    n = int(level * 22)
    for i in range(n):
        row, col = divmod(i, 5)
        x = cx - S(115) + col * S(58) + (S(28) if row % 2 else 0); y = bot - S(45) - row * S(38)
        d.ellipse((x - S(30), y - S(17), x + S(30), y + S(17)), fill=(160, 120, 40, 255))
        d.ellipse((x - S(26), y - S(14), x + S(26), y + S(10)), fill=GOLD + (255,))
    d.rounded_rectangle((cx - S(185), top - S(40), cx + S(185), top + S(5)), radius=int(S(14)) + 1, fill=(120, 130, 160, 255))
    d.rounded_rectangle((cx - S(130), cy - S(40), cx + S(130), cy + S(40)), radius=int(S(14)) + 1, fill=WHITE + (235,))
    text_c(img, "PROPINAS", cx, cy, int(S(40)) + 1, NAVY)

def bars(img, t, vals, x0=110, base=1640, labels=("1 DULCE", "2 DULCES", "1 + 1"), hot=-1):
    """Barras con contador; vals = progreso 0..1 de cada barra (+3, +14, +21 %)."""
    tops = (3, 14, 21)
    d = ImageDraw.Draw(img)
    d.line((x0 - 20, base, x0 + 610, base), fill=WHITE + (220,), width=6)
    for i, p in enumerate(vals):
        if p <= 0: continue
        x = x0 + i * 205; h = 24 * tops[i] * ease_out(p)
        col = RED if i == hot else (YELLOW if i == 2 else WHITE)
        d.rounded_rectangle((x, base - h - 4, x + 160, base - 4), radius=18, fill=col + (255,))
        cnt = int(round(tops[i] * ease_out(clamp(p))))
        q = clamp(ease_back(clamp(p * 1.4)), 0, 1.1)
        text_c(img, "+%d%%" % cnt, x + 80, base - h - 60, int(64 * q) + 1, YELLOW if i != hot else WHITE, 7, NAVY)
        text_c(img, labels[i], x + 80, base + 48, int(36 * q) + 1, WHITE, 4, NAVY)
        for k in range(i if i < 2 else 1):
            pass

def heart(img, cx, cy, r, col=(255, 90, 140), a=255):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r * 0.8, cx, cy + r * 0.2), fill=col + (a,))
    d.ellipse((cx, cy - r * 0.8, cx + r, cy + r * 0.2), fill=col + (a,))
    d.polygon([(cx - r * 0.97, cy - r * 0.12), (cx + r * 0.97, cy - r * 0.12), (cx, cy + r * 1.0)], fill=col + (a,))

def gift(img, cx, cy, s, ang=0):
    S = lambda v: v * s
    lay = Image.new("RGBA", (int(S(260)) + 4, int(S(260)) + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    m = lay.width / 2
    d.rectangle((m - S(100), m - S(40), m + S(100), m + S(110)), fill=(230, 57, 70, 255))
    d.rectangle((m - S(115), m - S(80), m + S(115), m - S(30)), fill=(250, 90, 100, 255))
    d.rectangle((m - S(18), m - S(80), m + S(18), m + S(110)), fill=YELLOW + (255,))
    d.ellipse((m - S(70), m - S(125), m - S(5), m - S(78)), outline=YELLOW + (255,), width=max(2, int(S(14))))
    d.ellipse((m + S(5), m - S(125), m + S(70), m - S(78)), outline=YELLOW + (255,), width=max(2, int(S(14))))
    paste_rot(img, lay, cx, cy, ang)

def arc_arrow(img, cx, cy, r, a0, a1, col, prog=1.0, width=16):
    d = ImageDraw.Draw(img)
    a1p = a0 + (a1 - a0) * prog
    pts = [(cx + r * math.cos(math.radians(a0 + (a1p - a0) * k / 30)), cy + r * math.sin(math.radians(a0 + (a1p - a0) * k / 30))) for k in range(31)]
    d.line(pts, fill=col + (255,), width=width, joint="curve")
    if prog > 0.2:
        ang = math.radians(a1p); tx, ty = pts[-1]
        dirv = (-math.sin(ang), math.cos(ang)) if a1 > a0 else (math.sin(ang), -math.cos(ang))
        nx, ny = math.cos(ang), math.sin(ang)
        d.polygon([(tx + dirv[0] * 40, ty + dirv[1] * 40), (tx + nx * 28, ty + ny * 28), (tx - nx * 28, ty - ny * 28)], fill=col + (255,))

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, True)
    headline(img, "¿POR QUÉ TE DAN", "UN DULCE?", t)
    bill_tray(img, 720, 1420, 0.9, t)
    y, _ = drop_y(t, 0.0, 950, 1430, 0.45)
    candy(img, 740, y if y else 950, 0.85, math.sin(t * 3) * 14 - 8, CANDY_COLS[0], 0.6 + 0.4 * math.sin(t * 7))
    V.draw_princesa(img, 230, 1620, 0.62)
    if t > D * 0.57:
        p = ease_back(clamp((t - D * 0.57) / 0.3))
        heart(img, 160, 1180, 70 * clamp(p, 0, 1.1) * (1 + 0.08 * math.sin(t * 9)))
        if t > D * 0.72:
            d = ImageDraw.Draw(img); q = ease_out(clamp((t - D * 0.72) / 0.2))
            d.line((160 - 80 * q, 1100, 160 + 80 * q, 1260), fill=WHITE + (255,), width=20)
            d.line((160 - 80 * q, 1100, 160 + 80 * q, 1260), fill=RED + (255,), width=12)
        paste_rot(img, tag("NO ES SOLO AMABILIDAD", ease_back(clamp((t - D * 0.62) / 0.3)), fs=54), 560, 1010, -3)

def S_study(t, D, img):
    bg19(img, t, False, (120, 170, 255))
    p = ease_back(clamp(t / 0.35))
    if p > 0: paste_rot(img, tag("ESTUDIO EN RESTAURANTES", p, WHITE, NAVY, fs=58, red=False), W / 2, 870, -2)
    # frasco a la derecha arriba, bandeja con un dulce que cae
    c1 = 1.9
    tip_jar(img, 790, 1170, 0.8, clamp(0.25 + 0.12 * clamp((t - c1 - 0.6) / 0.8)), t)
    y, _ = drop_y(t, c1 - 0.3, 960, 1170, 0.45)
    if y: candy(img, 300, y, 0.75, -10 + 6 * math.sin(t * 4), CANDY_COLS[0], 0.5 + 0.5 * math.sin(t * 8))
    # monedas que caen al frasco
    for k in range(3):
        tk = c1 + 0.3 + k * 0.25
        if tk < t < tk + 0.5:
            coin(img, 790, lerp(880, 1150, (t - tk) / 0.5), 26, t * 12)
    c2 = 3.3
    bars(img, t, (clamp((t - c2) / 0.8), 0, 0), x0=110, base=1660)
    if t > c2 + 0.5:
        q = clamp(ease_back(clamp((t - c2 - 0.5) / 0.3)), 0, 1.1)
        text_c(img, "APENAS", 560, 1470, int(52 * q) + 1, WHITE, 5, NAVY)

def S_two(t, D, img):
    bg19(img, t, True, (255, 210, 120))
    for k in range(2):
        y, _ = drop_y(t, 0.05 + 0.25 * k, 860, 1040 + 30 * k, 0.45)
        if y: candy(img, 330 + 300 * k, y, 0.72, (k * 2 - 1) * 12 + 5 * math.sin(t * 5 + k), CANDY_COLS[k], 0.5 + 0.5 * math.sin(t * 8 + k))
    p2 = clamp((t - 0.85) / 0.9)
    bars(img, t, (1, p2, 0), x0=110, base=1660)
    if p2 > 0.9:
        for k in range(3):
            heart(img, 395 + 70 * math.sin(t * 2 + k * 2), 1200 - ((t * 120 + k * 90) % 260), 22, (255, 120, 160), 200)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3, c4 = 1.16, 3.76, 4.92
    if t < c2:
        q = clamp(ease_back(clamp(t / 0.3)), 0, 1.15)
        burst(img, W / 2, 1150, 0.95 * q, t, "¡Y LO PEOR!", YELLOW, RED)
        return
    # mesa con la bandeja
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((60, 1380, 620, 1420), radius=16, fill=(140, 90, 60, 255))
    bill_tray(img, 300, 1290, 0.42, t)
    candy(img, 300, 1250, 0.36, -8, CANDY_COLS[0])
    # mesero: se va, se detiene, se devuelve con otro dulce
    if t < c3:
        u = (t - c2) / (c3 - c2)
        x = lerp(620, 1250, clamp(u / 0.55)) if u < 0.62 else lerp(1250, 700, ease_out(clamp((u - 0.62) / 0.38)))
        back = u >= 0.62
    else:
        x, back = 700, True
    bob = abs(math.sin(t * 9)) * 14 if t < c3 else 0
    person(img, x, 1120 - bob, 0.34, mouth="smile" if back else "o", look=(-1 if back else 1, 0), jacket=WHITE, apron=True, curly=False)
    if back:
        candy(img, x - 150, 1210 - bob, 0.5, 15 + 8 * math.sin(t * 6), CANDY_COLS[2], 0.7 + 0.3 * math.sin(t * 9))
    if t > c3 - 0.1:
        q = clamp(ease_back(clamp((t - c3 + 0.1) / 0.3)), 0, 1.1)
        heart(img, 560, 960, 62 * q * (1 + 0.12 * abs(math.sin(t * 7))))
        paste_rot(img, tag("SOLO PARA TI", q, PINK, WHITE, fs=60), 360, 860, -4)
    if t > c4:
        lay = Image.new("RGBA", img.size, (11, 30, 63, int(150 * clamp((t - c4) / 0.25)))); img.alpha_composite(lay)
        bars(img, t, (1, 1, clamp((t - c4) / 0.8)), x0=110, base=1700, hot=2)
        if t > c4 + 0.6: burst(img, 560, 1060, 0.55 * clamp(ease_back(clamp((t - c4 - 0.6) / 0.3)), 0, 1.1), t, "+21%", YELLOW, RED)

def S_recip(t, D, img):
    bg19(img, t, False, MINT)
    q = clamp(ease_back(clamp(t / 0.35)), 0, 1.1)
    text_c(img, "RECIPROCIDAD", W / 2, 880, int(96 * q) + 1, YELLOW, 9, NAVY)
    cx, cy, r = 440, 1300, 260
    prog = ease_out(clamp((t - 0.4) / 1.2))
    arc_arrow(img, cx, cy, r, 200, 340, WHITE, prog)
    prog2 = ease_out(clamp((t - 1.9) / 1.2))
    if prog2 > 0: arc_arrow(img, cx, cy, r, 20, 160, YELLOW, prog2)
    # personas en los extremos
    person_icon_big(img, cx - r - 10, cy + 40, (120, 200, 255))
    person_icon_big(img, cx + r + 10, cy + 40, (255, 190, 120))
    # regalo viaja arriba (izq -> der), moneda vuelve abajo (der -> izq)
    ga = 200 + 140 * clamp((t - 0.5) / 1.4)
    gift(img, cx + r * math.cos(math.radians(ga)), cy + r * math.sin(math.radians(ga)) - 10, 0.55, 8 * math.sin(t * 5))
    if t > 1.9:
        ca = 20 + 140 * clamp((t - 2.0) / 1.4)
        coin(img, cx + r * math.cos(math.radians(ca)), cy + r * math.sin(math.radians(ca)), 46, t * 8)
    if t > 3.4:
        q2 = clamp(ease_back(clamp((t - 3.4) / 0.3)), 0, 1.1)
        paste_rot(img, tag("LO DEVUELVES", q2, GREEN, fs=62), 440, 1720, 3)

def person_icon_big(img, cx, cy, col):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 48, cy - 150, cx + 48, cy - 54), fill=col + (255,), outline=NAVY + (255,), width=5)
    d.rounded_rectangle((cx - 72, cy - 40, cx + 72, cy + 110), radius=46, fill=col + (255,), outline=NAVY + (255,), width=5)

def card(img, cx, cy, p, title, kind, t):
    if p <= 0: return
    s = clamp(ease_back(p), 0, 1.1)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 150 * s, cy - 190 * s, cx + 150 * s, cy + 190 * s), radius=int(36 * s) + 1, fill=(255, 255, 255, 45), outline=(255, 255, 255, 210), width=5)
    img.alpha_composite(lay)
    if kind == "small":
        candy(img, cx, cy - 40 * s, 0.5 * s, 10 * math.sin(t * 4), CANDY_COLS[1], 0.6 + 0.4 * math.sin(t * 8))
    elif kind == "personal":
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx - 95 * s, cy - 110 * s, cx + 95 * s, cy + 20 * s), radius=int(12 * s) + 1, fill=(255, 248, 225, 255))
        text_c(img, "¡Gracias!", cx, cy - 60 * s, int(38 * s) + 1, NAVY)
        heart(img, cx + 55 * s, cy - 10 * s, 18 * s * (1 + 0.15 * abs(math.sin(t * 7))))
    else:
        jump = abs(math.sin(t * 5)) * 30 * s
        gift(img, cx, cy - 30 * s - jump, 0.6 * s, 6 * math.sin(t * 9))
        d = ImageDraw.Draw(img)
        for k in range(8):
            a = k / 8 * 2 * math.pi + t * 2; rr = (90 + 20 * math.sin(t * 6 + k)) * s
            d.ellipse((cx + math.cos(a) * rr - 8, cy - 60 * s + math.sin(a) * rr - 8, cx + math.cos(a) * rr + 8, cy - 60 * s + math.sin(a) * rr + 8), fill=CANDY_COLS[k % 3] + (255,))
    text_c(img, title, cx, cy + 130 * s, int(40 * s) + 1, YELLOW, 5, NAVY)

def S_tip(t, D, img):
    bg19(img, t, False)
    if t < 1.5:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1150, int(84 * clamp(ease_back(clamp(t / 0.3)), 0, 1.1)) + 1, WHITE, 7, NAVY)
        return
    card(img, 200, 1180, clamp((t - 1.5) / 0.4), "PEQUEÑO", "small", t)
    card(img, 540, 1180, clamp((t - 3.3) / 0.4), "PERSONAL", "personal", t)
    card(img, 880, 1180, clamp((t - 3.8) / 0.4), "SORPRESA", "surprise", t)

def S_end(t, D, img):
    bg19(img, t, True)
    bill_tray(img, 720, 1420, 0.9, t)
    candy(img, 740, 1430 - abs(math.sin(t * 4)) * 25, 0.85, math.sin(t * 3) * 14 - 8, CANDY_COLS[0], 0.6 + 0.4 * math.sin(t * 7))
    V.draw_princesa(img, 240, 1540, 0.7)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Te ha pasado?", W / 2, 780, int(84 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

SEGS = [
    ("candy_hook", ["¿Por qué *te dan*", "un ^dulce^ con la cuenta?", "No es solo *amabilidad*."]),
    ("think", ["En un *estudio* en restaurantes,", "un dulce subió las *propinas*", "apenas ^tres por ciento^."]),
    ("two", ["*Dos* dulces:", "^catorce por ciento^."]),
    ("peor", ["Y lo ^PEOR^:", "si el mesero *se iba* y volvía", "con otro dulce *solo para ti*…", "¡^veintiuno por ciento^!"]),
    ("recip", ["Se llama ^reciprocidad^:", "si recibes algo *inesperado*,", "sientes que debes *devolverlo*."]),
    ("candy_tip", ["¿Tienes un *negocio*?", "Regala algo ^pequeño, personal^", "y *por sorpresa*."]),
    ("end", ["¿Te ha *pasado*?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "un", "No"], ["En", "un", "apenas"], ["Dos", "catorce"], ["Y", "si", "con", "¡veintiuno"],
         ["Se", "si", "sientes"], ["¿Tienes", "Regala", "y"], ["¿Te", "Comenta", "y"]]
SCN = {"candy_hook": S_hook, "think": S_study, "two": S_two, "peor": S_peor, "recip": S_recip, "candy_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"candy_hook", "two", "peor", "recip"})
    V.MAIN = {"candy_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
