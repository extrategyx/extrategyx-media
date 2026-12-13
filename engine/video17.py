"""Video #17: ¿Más opciones venden más? (paradoja de la elección, estudio de las mermeladas). Uso: python3 video17.py plan|sheet|render ...
Mejora visual vs #16: frascos de mermelada que caen con rebote y "squash" (se aplastan al tocar la mesa) y se apilan uno a uno,
multitud de compradores que llega y se va (solo uno compra), cerebro mareado con frascos en órbita y batería que se descarga.
Zona x>750, y>1400 libre en escenas con Princesa en la esquina."""
import math, sys
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video14 import red_tag
from video16 import plan_card
import video8 as V8

GREY = (170, 180, 205); WOOD = (150, 95, 55); WOOD_D = (105, 62, 35)
JAMS = [(200, 30, 60), (245, 140, 30), (120, 40, 120), (60, 70, 170), (250, 190, 60), (110, 170, 60)]

def jar(img, cx, cy, s, col, lid=RED, squash=0.0, alpha=255):
    """Frasco de mermelada con tapa de cuadritos. squash>0 lo aplasta (al caer)."""
    sx = 1 + 0.18 * squash; sy = 1 - 0.18 * squash
    w, h = 120 * s * sx, 150 * s * sy
    lay = Image.new("RGBA", (int(w) + 8, int(h + 40 * s * sy) + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    top = 34 * s * sy
    d.rounded_rectangle((2, top, w + 2, top + h), radius=int(26 * s) + 1, fill=(230, 240, 255, int(alpha * 0.55)), outline=(255, 255, 255, alpha), width=max(2, int(4 * s)))
    d.rounded_rectangle((8 * s, top + 26 * s * sy, w - 4 * s, top + h - 6 * s), radius=int(20 * s) + 1, fill=col + (alpha,))
    d.rounded_rectangle((18 * s, top + 60 * s * sy, w - 14 * s, top + 108 * s * sy), radius=int(8 * s) + 1, fill=(250, 244, 228, alpha))
    d.ellipse((w / 2 - 12 * s, top + 72 * s * sy, w / 2 + 12 * s, top + 96 * s * sy), fill=col + (alpha,))
    d.line((22 * s, top + 40 * s * sy, 22 * s, top + h - 30 * s), fill=(255, 255, 255, int(alpha * 0.6)), width=max(2, int(7 * s)))
    lw = w + 10 * s; lx = (w + 4 - lw) / 2
    d.rounded_rectangle((lx, 2, lx + lw, top + 4), radius=int(10 * s) + 1, fill=WHITE + (alpha,))
    n = 6; cw = lw / n
    for i in range(n):
        for j in range(2):
            if (i + j) % 2 == 0:
                d.rectangle((lx + i * cw, 2 + j * (top + 2) / 2, lx + (i + 1) * cw, 2 + (j + 1) * (top + 2) / 2), fill=lid + (alpha,))
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy + 75 * s - lay.height)))

def drop_jar(img, cx, cy, s, col, q):
    """Frasco que cae desde arriba, rebota y se aplasta al tocar (q 0..1)."""
    if q <= 0: return
    if q < 0.55:
        y = lerp(cy - 520, cy, (q / 0.55) ** 2); sq = 0.0
    else:
        k = (q - 0.55) / 0.45
        y = cy - 40 * abs(math.sin(k * math.pi * 1.5)) * (1 - k); sq = math.sin(k * math.pi * 3) * (1 - k) * 1.2 if k < 0.66 else 0.0
    jar(img, cx, y, s, col, squash=max(0.0, sq))

def table(img, cx, y, w):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + 34), radius=10, fill=WOOD + (255,))
    d.rectangle((cx - w / 2 + 16, y + 34, cx + w / 2 - 16, y + 46), fill=WOOD_D + (255,))
    for lx in (cx - w / 2 + 40, cx + w / 2 - 40):
        d.rectangle((lx - 10, y + 46, lx + 10, y + 150), fill=WOOD_D + (255,))

def grid_pos(n_cols, n_rows, cx, y_bottom, dx, dy):
    out = []
    for r in range(n_rows):
        for c in range(n_cols):
            out.append((cx + (c - (n_cols - 1) / 2) * dx, y_bottom - (n_rows - 1 - r) * dy))
    return out

def jar_wall(img, t, D, pos, s, t0, span, alpha=255):
    for i, (x, y) in enumerate(pos):
        q = clamp((t - t0 - span * i / max(1, len(pos))) / 0.45)
        if alpha < 255:
            jar(img, x, y, s, JAMS[i % 6], alpha=alpha)
        else:
            drop_jar(img, x, y, s, JAMS[i % 6], q)

def battery(img, cx, cy, level):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - 60, cy - 170, cx + 60, cy + 170), radius=24, fill=(255, 255, 255, 40), outline=WHITE + (230,), width=7)
    d.rounded_rectangle((cx - 26, cy - 196, cx + 26, cy - 170), radius=8, fill=WHITE + (230,))
    c = GREEN if level > 0.55 else (YELLOW if level > 0.25 else RED)
    top = cy + 150 - 300 * level
    if level > 0.02: d.rounded_rectangle((cx - 44, top, cx + 44, cy + 150), radius=16, fill=c + (255,))
    text_c(img, "%d%%" % int(round(level * 100)), cx, cy + 230, 50, WHITE, 5, NAVY)

def basket(img, cx, cy, s, full=False):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.arc((cx - S(60), cy - S(110), cx + S(60), cy + S(10)), 180, 360, fill=WHITE + (255,), width=max(3, int(S(12))))
    d.polygon([(cx - S(90), cy - S(40)), (cx + S(90), cy - S(40)), (cx + S(70), cy + S(60)), (cx - S(70), cy + S(60))], fill=RED + (255,))
    for k in range(-2, 3): d.line((cx + k * S(28), cy - S(30), cx + k * S(22), cy + S(52)), fill=(170, 30, 45, 255), width=max(2, int(S(5))))
    if full: jar(img, cx, cy - S(70), 0.45 * s, JAMS[0])

def bar(img, x, ybase, hmax, p, col, val):
    d = ImageDraw.Draw(img); h = hmax * ease_out(p)
    if h > 4: d.rounded_rectangle((x - 105, ybase - h, x + 105, ybase), radius=30, fill=col + (255,))
    if p > 0: text_c(img, val, x, ybase - h - 62, 84, WHITE, 7, NAVY)

# ---------------- escenas ----------------
WALL24 = grid_pos(6, 4, 640, 1400, 108, 132)

def S_hook(t, D, img):
    brand_bg(img, t, True, (255, 120, 150))
    table(img, 640, 1475, 720)
    jar_wall(img, t, D, WALL24, 0.72, -1.0, D * 0.5)
    headline(img, "¿MÁS OPCIONES", "VENDEN MÁS?", t)
    V.draw_princesa(img, 230, 1590, 0.66)
    if t > D * 0.72:
        paste_rot(img, red_tag("¡NO!", ease_back(clamp((t - D * 0.72) / 0.3)), 360, 140), 760, 1660, -6)

def S_study(t, D, img):
    brand_bg(img, t, False, (255, 170, 120))
    # mesa de 24 (izquierda) y de 6 (derecha)
    table(img, 290, 1290, 470); table(img, 790, 1290, 330)
    left = grid_pos(6, 4, 290, 1235, 70, 88); right = grid_pos(3, 2, 790, 1235, 98, 122)
    n_left = 24 * clamp((t - D * 0.18) / (D * 0.45))
    for i, (x, y) in enumerate(left):
        drop_jar(img, x, y, 0.46, JAMS[i % 6], clamp((n_left - i) / 2.5))
    n_right = 6 * clamp((t - D * 0.68) / (D * 0.18))
    for i, (x, y) in enumerate(right):
        drop_jar(img, x, y, 0.66, JAMS[i % 6], clamp((n_right - i) / 1.5))
    if t > D * 0.15: counter_c(img, 290, 830, int(round(n_left)), "MERMELADAS", ease_back(clamp((t - D * 0.15) / 0.3)))
    if t > D * 0.66: counter_c(img, 790, 830, int(round(n_right)), "SOLO", ease_back(clamp((t - D * 0.66) / 0.3)), RED)
    if t < D * 0.18:
        p = ease_back(clamp(t / 0.3))
        if p > 0: paste_rot(img, price_tag("SUPERMERCADO", 0.2 + 0.24 * clamp(p, 0, 1.1), color=WHITE, txtcol=NAVY, w=760, fs=84), W / 2, 1000, -3)

def counter_c(img, cx, cy, val, label, p, col=YELLOW):
    s = clamp(p, 0, 1.15)
    if s <= 0: return
    text_c(img, label, cx, cy - 80 * s, int(40 * s) + 1, WHITE, 4, NAVY)
    text_c(img, str(val), cx, cy + 30 * s, int(150 * s) + 1, col, 10, NAVY)

SHIRTS = [(255, 255, 255), (255, 200, 150), (170, 210, 255), (255, 170, 200), (200, 235, 180)]
CROWD = [(130, 1440), (215, 1470), (300, 1440), (385, 1475), (470, 1445), (555, 1470), (175, 1560), (265, 1590), (355, 1560), (445, 1590)]

def S_crowd(t, D, img):
    brand_bg(img, t, True, (255, 200, 120))
    table(img, 330, 1180, 470)
    for i, (x, y) in enumerate(grid_pos(6, 4, 330, 1125, 70, 88)): jar(img, x, y, 0.46, JAMS[i % 6])
    split = D * 0.5
    for i, (x, y) in enumerate(CROWD):
        k = ease_out(clamp((t - i * 0.07) / 0.6))
        sx = -120 if i % 2 == 0 else 1200
        px = lerp(sx, x, k) + 4 * math.sin(t * 9 + i)
        col = SHIRTS[i % len(SHIRTS)]
        if t > split:
            g = clamp((t - split - 0.1 * i) / 0.4)
            if i == 3:
                col = GREEN
            else:
                col = tuple(int(lerp(c, g2, g)) for c, g2 in zip(SHIRTS[i % len(SHIRTS)], (95, 105, 135)))
                px += (-1 if i < 3 or i in (6, 7) else 1) * 900 * ease_out(clamp((t - split - 0.5 - 0.06 * i) / 0.8))
        person_icon(img, px, y, 1.15, col)
        if i == 3 and t > split + 0.3: basket(img, px + 70, y + 30, 0.55, True)
    if t > split:
        q = ease_back(clamp((t - split) / 0.35))
        counter_c(img, 790, 900, "%d%%" % int(round(3 * ease_out(clamp((t - split) / 0.8)))), "COMPRÓ", q, RED)
    else:
        q = ease_back(clamp(t / 0.35))
        counter_c(img, 790, 900, "60%", "SE DETUVO", q, WHITE)

def S_buy(t, D, img):
    brand_bg(img, t, True, (140, 230, 140))
    pa = clamp((t - D * 0.02) / (D * 0.5))
    bar(img, 270, 1500, 90, pa, GREY, "%d%%" % int(round(3 * ease_out(pa))))
    bar(img, 640, 1500, 560, pa, GREEN, "%d%%" % int(round(30 * ease_out(pa))))
    text_c(img, "24 FRASCOS", 270, 1570, 44, WHITE, 4, NAVY); text_c(img, "6 FRASCOS", 640, 1570, 44, WHITE, 4, NAVY)
    text_c(img, "COMPRARON", 270, 960, 48, WHITE, 5, NAVY)
    basket(img, 270, 1500 - 90 * ease_out(pa) - 190, 0.6, False)
    basket(img, 640, 1500 - 560 * ease_out(pa) - 190, 0.6, pa > 0.5)
    if t > D * 0.68:
        q = clamp(ease_back(clamp((t - D * 0.68) / 0.3)), 0, 1.1)
        burst(img, 830, 1080, 0.62 * q, t, "×10", YELLOW, RED)

ORBIT = 12

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 110, 110))
    spd = 1.2 + 3.5 * clamp(t / D)
    tired = clamp((t - D * 0.25) / (D * 0.6))
    for i in range(ORBIT):
        a = i / ORBIT * 2 * math.pi + t * spd
        x = 450 + math.cos(a) * 330; y = 1130 + math.sin(a) * 210
        fall = ease_out(clamp((t - D * 0.72 - 0.03 * i) / 0.5))
        if math.sin(a) < 0: jar(img, x, y + fall * 700, 0.42, JAMS[i % 6])
    brain(img, 450, 1110, 0.62, math.sin(t * (4 + 10 * tired)), t)
    for i in range(ORBIT):
        a = i / ORBIT * 2 * math.pi + t * spd
        x = 450 + math.cos(a) * 330; y = 1130 + math.sin(a) * 210
        fall = ease_out(clamp((t - D * 0.72 - 0.03 * i) / 0.5))
        if math.sin(a) >= 0: jar(img, x, y + fall * 700, 0.42, JAMS[i % 6])
    if tired > 0.3:
        for k in range(3):
            zz = (t * 0.8 + k / 3) % 1
            text_c(img, "z", 560 + 60 * zz + 30 * k, 930 - 160 * zz, int(40 + 40 * zz), WHITE, 4, NAVY)
    battery(img, 920, 1080, 1 - 0.95 * tired)
    if t > D * 0.7:
        q = ease_back(clamp((t - D * 0.7) / 0.3))
        paste_rot(img, red_tag("NO DECIDO", q, 560, 110), 450, 1500, -4)

def mini_card(img, cx, cy, s, a=255):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - 60 * s, cy - 75 * s, cx + 60 * s, cy + 75 * s), radius=int(16 * s) + 1, fill=(255, 255, 255, int(a * 0.25)), outline=(255, 255, 255, a), width=3)
    d.rounded_rectangle((cx - 36 * s, cy - 40 * s, cx + 36 * s, cy - 24 * s), radius=6, fill=(255, 255, 255, a))
    d.rounded_rectangle((cx - 28 * s, cy + 10 * s, cx + 28 * s, cy + 22 * s), radius=6, fill=YELLOW + (a,))

def S_tip(t, D, img):
    brand_bg(img, t, False)
    cut = D * 0.32
    if t < cut + 0.35:
        k = ease_out(clamp((t - cut) / 0.35))
        for i, (x, y) in enumerate(grid_pos(5, 4, 540, 1430, 165, 190)):
            p = ease_back(clamp((t - 0.03 * i) / 0.25))
            if p <= 0: continue
            x2 = lerp(x, 540, k); y2 = lerp(y, 1120, k)
            mini_card(img, x2, y2, clamp(p, 0, 1.1) * (1 - 0.7 * k))
        text_c(img, "20 OPCIONES", W / 2, 800, 60, WHITE, 6, NAVY)
        return
    plan_card(img, 230, 1120, ease_back(clamp((t - cut) / 0.3)), "BÁSICO", "$", GREY)
    plan_card(img, 540, 1120, ease_back(clamp((t - cut - 0.15) / 0.3)), "ESTÁNDAR", "$$", WHITE, badge=True)
    plan_card(img, 850, 1120, ease_back(clamp((t - cut - 0.3) / 0.3)), "PREMIUM", "$$$", GOLD)
    if t > D * 0.78:
        q = clamp(ease_back(clamp((t - D * 0.78) / 0.3)), 0, 1.1)
        text_c(img, "20", 540, 800, int(110 * q) + 1, GREY, 8, NAVY)
        d = ImageDraw.Draw(img)
        d.line((540 - 110 * q, 800 - 70 * q, 540 + 110 * q, 800 + 70 * q), fill=RED + (255,), width=18)
        d.line((540 - 110 * q, 800 + 70 * q, 540 + 110 * q, 800 - 70 * q), fill=RED + (255,), width=18)
    else:
        text_c(img, "SOLO 3", W / 2, 800, int(80 * clamp(ease_back(clamp((t - cut) / 0.3)), 0, 1.1)) + 1, YELLOW, 7, NAVY)

def S_end(t, D, img):
    brand_bg(img, t, True, (255, 120, 150))
    table(img, 700, 1395, 520)
    for i, (x, y) in enumerate(grid_pos(4, 3, 700, 1320, 112, 135)):
        jar(img, x, y + (8 * math.sin(t * 6 + i) if t > D * 0.6 else 0), 0.7, JAMS[i % 6])
    V.draw_princesa(img, 240, 1500, 0.72)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Cuántas opciones tiene tu menú?", W / 2, 760, int(52 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.45, y=1740); text_c(img, "EXTRATEGYX", W / 2, 1860, 34, (255, 255, 255, 170))

SEGS = [
    ("jam_hook", ["¿Más *opciones*", "^venden más^?", "Pues *no*."]),
    ("think", ["Un *supermercado* puso", "una mesa con ^veinticuatro^ mermeladas", "y otra con *solo seis*."]),
    ("crowd", ["La de veinticuatro *atrajo más gente*…", "pero solo el ^tres por ciento^ compró."]),
    ("buy", ["Con *seis*, compró", "el ^treinta por ciento^.", "¡Diez veces *más*!"]),
    ("peor", ["Y lo ^PEOR^:", "con *tantas opciones*,", "el cerebro *se cansa*", "y prefiere ^no decidir^."]),
    ("jam_tip", ["¿Tienes un *negocio*?", "Muestra ^tres opciones^ claras,", "no *veinte*."]),
    ("end", ["¿Cuántas *opciones*", "tiene tu ^menú^?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Más", "venden", "Pues"], ["Un", "una", "y"], ["La", "pero"], ["Con", "el", "¡Diez"],
         ["Y", "con", "el", "y"], ["¿Tienes", "Muestra", "no"], ["¿Cuántas", "tiene", "Comenta", "y"]]
SCN = {"jam_hook": S_hook, "think": S_study, "crowd": S_crowd, "buy": S_buy, "peor": S_peor, "jam_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"jam_hook", "crowd", "buy", "peor", "jam_tip"})
    V.MAIN = {"jam_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
