"""Video #18: ¿La inteligencia artificial sirve para tu negocio? (estudio Harvard/BCG, "frontera irregular"). Uso: python3 video18.py plan|sheet|render ...
Mejora visual vs #17: chip de IA con pulsos de luz que viajan por los circuitos, 758 consultores que aparecen en oleada,
tarjetas de resultados con contador e ícono animado (checks que se apilan, cronómetro, estrellas), y una "frontera irregular"
que se dibuja en vivo y parte la pantalla en zona verde (la IA domina) y roja (no domina): la tarea que cruza se pone roja.
Zona x>750, y>1400 libre en escenas con Princesa en la esquina."""
import math, sys
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
import video8 as V8

GREY = (170, 180, 205); CYAN = (90, 220, 255); CHIP = (28, 44, 92)

def tag(txt, q, color=RED, txtcol=WHITE, fs=78, red=True):
    """Etiqueta grande con ancho según el texto (en el #17 las etiquetas quedaban pequeñas)."""
    sc = 0.95 * clamp(q, 0.05, 1.1)
    w = int(font(fs).getlength(txt)) + 140
    return price_tag(txt, sc, color=color, txtcol=txtcol, w=w, h=150, fs=fs, red=red)

def chip_ai(img, cx, cy, s, t, power=1.0):
    """Chip de IA con patas y circuitos; pulsos de luz viajan por las pistas."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    glow(img, cx, cy, int(S(260)), CYAN, int(70 * power))
    traces = []
    for k in range(4):
        off = (k - 1.5) * S(60)
        traces += [((cx + off, cy - S(110)), (cx + off, cy - S(200)), (cx + off + S(50) * (1 if k % 2 else -1), cy - S(250))),
                   ((cx + off, cy + S(110)), (cx + off, cy + S(200)), (cx + off + S(50) * (-1 if k % 2 else 1), cy + S(250))),
                   ((cx - S(110), cy + off), (cx - S(200), cy + off), (cx - S(250), cy + off + S(50) * (1 if k % 2 else -1))),
                   ((cx + S(110), cy + off), (cx + S(200), cy + off), (cx + S(250), cy + off + S(50) * (-1 if k % 2 else 1)))]
    for i, tr in enumerate(traces):
        d.line(tr, fill=(120, 170, 255, 200), width=max(2, int(S(7))), joint="curve")
        ex, ey = tr[-1]; d.ellipse((ex - S(11), ey - S(11), ex + S(11), ey + S(11)), outline=(120, 170, 255, 230), width=max(2, int(S(5))))
        # pulso viajando
        if power > 0.05:
            q = (t * 0.9 + i * 0.37) % 1.0
            (x0, y0), (x1, y1), (x2, y2) = tr
            if q < 0.5: px, py = lerp(x0, x1, q * 2), lerp(y0, y1, q * 2)
            else: px, py = lerp(x1, x2, (q - 0.5) * 2), lerp(y1, y2, (q - 0.5) * 2)
            r = S(10) * power
            d.ellipse((px - r * 1.8, py - r * 1.8, px + r * 1.8, py + r * 1.8), fill=CYAN + (int(80 * power),))
            d.ellipse((px - r, py - r, px + r, py + r), fill=WHITE + (int(255 * power),))
    d.rounded_rectangle((cx - S(130), cy - S(130), cx + S(130), cy + S(130)), radius=int(S(30)) + 1, fill=CHIP + (255,), outline=CYAN + (255,), width=max(3, int(S(8))))
    d.rounded_rectangle((cx - S(95), cy - S(95), cx + S(95), cy + S(95)), radius=int(S(18)) + 1, outline=(120, 170, 255, 160), width=max(2, int(S(4))))
    pul = 1 + 0.05 * math.sin(t * 6) * power
    text_c(img, "IA", cx, cy, int(S(120) * pul) + 1, WHITE, max(2, int(S(6))), NAVY)

def storefront(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(150), cy - S(120), cx + S(150), cy + S(120)), fill=(245, 240, 230, 255))
    for k in range(6):
        col = RED if k % 2 == 0 else WHITE
        d.polygon([(cx - S(170) + k * S(56.6), cy - S(170)), (cx - S(170) + (k + 1) * S(56.6), cy - S(170)),
                   (cx - S(170) + (k + 1) * S(56.6), cy - S(110)), (cx - S(170) + k * S(56.6), cy - S(110))], fill=col + (255,))
    d.rectangle((cx - S(120), cy - S(80), cx - S(10), cy + S(40)), fill=(150, 200, 255, 255))
    d.rectangle((cx + S(30), cy - S(80), cx + S(120), cy + S(120)), fill=(110, 70, 45, 255))
    d.ellipse((cx + S(98), cy + S(10), cx + S(110), cy + S(22)), fill=GOLD + (255,))

def stopwatch(img, cx, cy, s, ang):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(14), cy - S(78), cx + S(14), cy - S(58)), fill=WHITE + (255,))
    d.ellipse((cx - S(58), cy - S(58), cx + S(58), cy + S(58)), fill=WHITE + (255,), outline=NAVY + (255,), width=max(2, int(S(6))))
    d.line((cx, cy, cx + math.sin(ang) * S(44), cy - math.cos(ang) * S(44)), fill=RED + (255,), width=max(2, int(S(8))))
    d.ellipse((cx - S(7), cy - S(7), cx + S(7), cy + S(7)), fill=NAVY + (255,))

def star(img, cx, cy, r, col, a=255):
    d = ImageDraw.Draw(img); pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    d.polygon(pts, fill=col + (a,))

def check_badge(img, cx, cy, s, col=GREEN):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 34 * s, cy - 34 * s, cx + 34 * s, cy + 34 * s), fill=col + (255,))
    d.line((cx - 16 * s, cy, cx - 3 * s, cy + 14 * s, cx + 18 * s, cy - 14 * s), fill=WHITE + (255,), width=max(3, int(9 * s)), joint="curve")

def x_badge(img, cx, cy, s):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - 34 * s, cy - 34 * s, cx + 34 * s, cy + 34 * s), fill=RED + (255,))
    d.line((cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s), fill=WHITE + (255,), width=max(3, int(9 * s)))
    d.line((cx - 14 * s, cy + 14 * s, cx + 14 * s, cy - 14 * s), fill=WHITE + (255,), width=max(3, int(9 * s)))

# ---------------- escenas ----------------
def S_hook(t, D, img):
    brand_bg(img, t, True, CYAN)
    headline(img, "¿LA IA SIRVE", "PARA TU NEGOCIO?", t)
    storefront(img, 760, 1560, 0.95)
    chip_ai(img, 760, 1110, 0.95, t, clamp(0.4 + t / 1.5))
    V.draw_princesa(img, 250, 1600, 0.66)
    if t > D * 0.56:
        paste_rot(img, tag("SÍ…", ease_back(clamp((t - D * 0.56) / 0.3)), GREEN, fs=96), 300, 1060, -6)
    if t > D * 0.74:
        paste_rot(img, tag("NO PARA TODO", ease_back(clamp((t - D * 0.74) / 0.3))), 560, 1810, 4)

def S_study(t, D, img):
    brand_bg(img, t, False, (120, 170, 255))
    p = ease_back(clamp(t / 0.35))
    if p > 0: paste_rot(img, tag("HARVARD + BCG", p, WHITE, NAVY, fs=84, red=False), W / 2, 880, -3)
    cols, rows = 14, 7
    n = cols * rows * clamp((t - D * 0.35) / (D * 0.5))
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            k = clamp(n - i)
            if k <= 0: continue
            x = 115 + c * 65; y = 1060 + r * 50 - 30 * (1 - ease_out(k))
            person_icon(img, x, y, 0.38, (YELLOW if (i % 9 == 0) else WHITE))
    val = int(round(758 * ease_out(clamp((t - D * 0.35) / (D * 0.5)))))
    if t > D * 0.32:
        q = clamp(ease_back(clamp((t - D * 0.32) / 0.3)), 0, 1.12)
        text_c(img, str(val), 400, 1530, int(150 * q) + 1, YELLOW, 10, NAVY)
        text_c(img, "CONSULTORES", 400, 1650, int(48 * q) + 1, WHITE, 5, NAVY)

def stat_row(img, y, p, t, kind, val, label):
    if p <= 0: return
    s = clamp(ease_back(p), 0, 1.1)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0 = 70 - 400 * (1 - ease_out(p))
    d.rounded_rectangle((x0, y - 105, x0 + 640, y + 105), radius=40, fill=(255, 255, 255, 40), outline=(255, 255, 255, 200), width=5)
    img.alpha_composite(lay)
    ix = x0 + 115
    if kind == "check":
        for k in range(3):
            if p > 0.2 + 0.25 * k: check_badge(img, ix, y + 55 - k * 55, 0.8)
    elif kind == "watch":
        stopwatch(img, ix, y + 10, 1.1, t * 9)
    else:
        for k in range(3):
            kk = clamp((p - 0.2 * k) / 0.4)
            if kk > 0: star(img, ix - 55 + k * 55, y + 10 - 12 * math.sin(k * 1.4 + t * 5), 30 * ease_back(kk), GOLD)
    cnt = int(round(val * ease_out(clamp(p / 0.8))))
    text_c(img, ("+%d%%" if kind != "watch" else "%d%%") % cnt, x0 + 360, y - 25, int(96 * s) + 1, YELLOW, 8, NAVY)
    text_c(img, label, x0 + 360, y + 60, int(40 * s) + 1, WHITE, 4, NAVY)

def S_gains(t, D, img):
    brand_bg(img, t, True, (120, 230, 160))
    chip_ai(img, 930, 900, 0.42, t, 1.0)
    stat_row(img, 950, clamp((t - D * 0.14) / 0.6), t, "check", 12, "TAREAS")
    stat_row(img, 1180, clamp((t - D * 0.39) / 0.6), t, "watch", 25, "MÁS RÁPIDO")
    stat_row(img, 1410, clamp((t - D * 0.66) / 0.6), t, "stars", 40, "CALIDAD")

def frontier_pts(prog):
    xs = [40, 150, 230, 330, 400, 520, 600, 690, 790, 880, 960, 1040]
    ys = [1150, 1010, 1240, 1060, 1300, 1120, 980, 1260, 1080, 1210, 1020, 1140]
    n = len(xs); upto = prog * (n - 1)
    pts = [(xs[i], ys[i]) for i in range(int(upto) + 1)]
    if int(upto) < n - 1:
        f = upto - int(upto); i = int(upto)
        pts.append((lerp(xs[i], xs[i + 1], f), lerp(ys[i], ys[i + 1], f)))
    return pts

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 110, 110))
    prog = ease_out(clamp(t / (D * 0.3)))
    full = frontier_pts(1.0)
    # zonas (aparecen cuando la línea termina)
    za = clamp((t - D * 0.25) / 0.4)
    if za > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon([(40, 860)] + full + [(1040, 860)], fill=GREEN + (int(70 * za),))
        d.polygon([(40, 1420)] + full + [(1040, 1420)], fill=RED + (int(70 * za),))
        img.alpha_composite(lay)
        text_c(img, "LA IA DOMINA", 300, 920, int(44 * clamp(ease_back(za), 0, 1.1)) + 1, WHITE, 5, NAVY)
        text_c(img, "NO DOMINA", 300, 1380, int(44 * clamp(ease_back(za), 0, 1.1)) + 1, WHITE, 5, NAVY)
        for k, (x, y) in enumerate([(620, 930), (820, 960), (480, 1000)]):
            check_badge(img, x, y + 5 * math.sin(t * 4 + k), 0.7)
    pts = frontier_pts(prog)
    if len(pts) > 1:
        d = ImageDraw.Draw(img)
        d.line(pts, fill=NAVY + (255,), width=22, joint="curve"); d.line(pts, fill=YELLOW + (255,), width=12, joint="curve")
        hx, hy = pts[-1]
        if prog < 1: d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=WHITE + (255,))
    # tarea que cruza la frontera
    kt = clamp((t - D * 0.3) / (D * 0.2))
    if kt > 0:
        ty = lerp(900, 1330, ease_out(kt)); tx = 560
        crossed = ty > 1180
        if crossed: x_badge(img, tx, ty, 1.0 + 0.1 * math.sin(t * 20))
        else: check_badge(img, tx, ty, 1.0, GREY)
    if t > D * 0.44:
        q = clamp(ease_back(clamp((t - D * 0.44) / 0.3)), 0, 1.1)
        cnt = int(round(19 * ease_out(clamp((t - D * 0.44) / 0.7))))
        text_c(img, "-%d" % cnt, 330, 1560, int(150 * q) + 1, RED, 10, WHITE)
        text_c(img, "PUNTOS", 330, 1680, int(48 * q) + 1, WHITE, 5, NAVY)
    if t > D * 0.78:
        paste_rot(img, tag("CONFIARON DEMASIADO", ease_back(clamp((t - D * 0.78) / 0.3)), fs=56), 380, 1800, -3)

def doc(img, cx, cy, s, ang=0, a=255):
    lay = Image.new("RGBA", (int(160 * s) + 4, int(200 * s) + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((2, 2, 160 * s, 200 * s), radius=int(16 * s) + 1, fill=(250, 250, 255, a), outline=NAVY + (a,), width=max(2, int(4 * s)))
    for k in range(5):
        d.rounded_rectangle((22 * s, (36 + k * 30) * s, (138 - (40 if k == 4 else 0)) * s, (48 + k * 30) * s), radius=4, fill=(150, 170, 210, a))
    paste_rot(img, lay, cx, cy, ang)

def magnifier(img, cx, cy, s):
    d = ImageDraw.Draw(img)
    d.line((cx + 50 * s, cy + 50 * s, cx + 120 * s, cy + 120 * s), fill=(120, 80, 50, 255), width=int(26 * s))
    d.ellipse((cx - 80 * s, cy - 80 * s, cx + 80 * s, cy + 80 * s), fill=(200, 235, 255, 120), outline=WHITE + (255,), width=int(14 * s))

def S_tip(t, D, img):
    brand_bg(img, t, False)
    cut = D * 0.22
    # izquierda: IA -> borradores e ideas
    qa = clamp(ease_back(clamp((t - cut) / 0.35)), 0, 1.1)
    if qa > 0:
        chip_ai(img, 280, 1000, 0.42 * qa, t, 1.0)
        for k in range(3):
            kk = ease_out(clamp((t - cut - 0.2 - 0.18 * k) / 0.5))
            if kk > 0: doc(img, lerp(280, 170 + k * 110, kk), lerp(1000, 1330 - k * 20, kk), 0.62, (k - 1) * 10)
        text_c(img, "BORRADORES", 280, 1520, int(46 * qa) + 1, YELLOW, 5, NAVY)
        text_c(img, "E IDEAS", 280, 1580, int(46 * qa) + 1, YELLOW, 5, NAVY)
    else:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1150, int(80 * clamp(ease_back(clamp(t / 0.3)), 0, 1.1)) + 1, WHITE, 7, NAVY)
    # derecha: TÚ revisas lo importante
    tb = D * 0.67
    qb = clamp(ease_back(clamp((t - tb) / 0.35)), 0, 1.1)
    if qb > 0:
        doc(img, 760, 1050, 0.95, 4)
        mx = 760 + 60 * math.sin(t * 3); my = 1040 + 30 * math.cos(t * 3)
        magnifier(img, mx, my, 0.9 * qb)
        if t > tb + 0.5: check_badge(img, 870, 1180, 1.2)
        text_c(img, "TÚ DECIDES", 760, 1300, int(50 * qb) + 1, WHITE, 5, NAVY)

def S_end(t, D, img):
    brand_bg(img, t, True, CYAN)
    storefront(img, 760, 1560, 0.95)
    chip_ai(img, 760, 1110, 0.95, t, 1.0)
    V.draw_princesa(img, 250, 1520, 0.72)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Para qué usas la IA?", W / 2, 760, int(76 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1790); text_c(img, "EXTRATEGYX", W / 2, 1890, 34, (255, 255, 255, 170))

SEGS = [
    ("ai_hook", ["¿La *inteligencia artificial*", "^sirve^ para tu negocio?", "Sí… pero *no para todo*."]),
    ("think", ["*Harvard* y *BCG* lo probaron", "con ^setecientos cincuenta y ocho^ consultores."]),
    ("gains", ["Con *IA* hicieron", "^doce por ciento^ más tareas,", "^veinticinco por ciento^ más rápido", "y con ^cuarenta por ciento^ más calidad."]),
    ("peor", ["Y lo ^PEOR^:", "en la tarea que *la IA no domina*,", "acertaron ^diecinueve puntos^ menos.", "*Confiaron* demasiado."]),
    ("ai_tip", ["¿Tienes un *negocio*?", "Usa la IA para ^borradores e ideas^,", "y *revisa tú* lo importante."]),
    ("end", ["¿Para qué *usas* la ^IA^?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿La", "sirve", "Sí…"], ["Harvard", "con"], ["Con", "doce", "veinticinco", "y"],
         ["Y", "en", "acertaron", "Confiaron"], ["¿Tienes", "Usa", "y"], ["¿Para", "Comenta", "y"]]
SCN = {"ai_hook": S_hook, "think": S_study, "gains": S_gains, "peor": S_peor, "ai_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"ai_hook", "gains", "peor", "ai_tip"})
    V.MAIN = {"ai_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
