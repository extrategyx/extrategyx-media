"""Video #21: ¿Se puede crear una página web con IA? (Lindgaard et al. 2006, Behaviour & Information Technology 25(2);
Fogg et al. 2003, Stanford Web Credibility). Uso: python3 video21.py plan|sheet|render ...
Mejora visual vs #20: primer "push-in" de cámara (la escena entera se acerca poco a poco) y destellos tipo flash de foto
cuando las páginas pasan a 50 ms; página web que se arma bloque a bloque (cada bloque cae y encaja con un destello) guiada
por una chispa de IA; esqueleto de carga con brillo que recorre ("skeleton shimmer") que se vuelve una página profesional;
URL que se escribe letra a letra con cursor; ojo que parpadea. Final = misma página y chispa del inicio (loop)."""
import math, sys, os, json
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag, heart  # noqa
from video15 import stopwatch
import video8 as V8

PURPLE = (150, 90, 230); TEAL = (40, 190, 180); MAGENTA = (240, 60, 200); LIME = (170, 240, 40)
GREY = (205, 210, 225)

# ---------- piezas ----------
# bloques de la página (x, y, w, h, tipo) sobre un lienzo de 700x900
BLOCKS = [(0, 70, 700, 70, "nav"), (40, 165, 620, 290, "hero"), (40, 480, 520, 44, "h1"), (40, 540, 400, 30, "txt"),
          (40, 595, 260, 78, "btn"), (40, 705, 190, 160, "card"), (255, 705, 190, 160, "card"), (470, 705, 190, 160, "card")]

def spark(img, cx, cy, r, t, col=YELLOW):
    """Chispa de IA: estrella de 4 puntas que late y gira un poco, con brillo."""
    if r < 3: return
    glow(img, cx, cy, int(r * 2.2), col, 90)
    d = ImageDraw.Draw(img); rr = r * (1 + 0.12 * math.sin(t * 9)); a0 = 0.15 * math.sin(t * 3)
    pts = []
    for k in range(8):
        a = a0 + k * math.pi / 4; L = rr if k % 2 == 0 else rr * 0.28
        pts.append((cx + math.cos(a) * L, cy + math.sin(a) * L))
    d.polygon(pts, fill=col + (255,), outline=WHITE + (255,))
    d.ellipse((cx + rr * 0.55, cy - rr * 0.85, cx + rr * 0.85, cy - rr * 0.55), fill=WHITE + (255,))

def browser(img, cx, cy, s, t, prog=1.0, style="pro", skel=0.0, url="tunegocio.com", typed=1.0, ang=0):
    """Ventana de navegador. prog 0..1 = cuántos bloques ya cayeron y encajaron (cada uno con destello).
    style 'pro' = limpio; 'fea' = desalineado y con colores chillones. skel 0..1 = esqueleto gris con brillo que recorre."""
    S = lambda v: v * s
    w, h = int(S(700)) + 4, int(S(900)) + 4
    lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((16, 22, w + 16, h + 22), radius=int(S(30)) + 1, fill=(0, 0, 0, 90))
    d.rounded_rectangle((0, 0, w, h), radius=int(S(30)) + 1, fill=(250, 251, 255, 255) if style == "pro" else (255, 250, 210, 255),
                        outline=(20, 25, 45, 255), width=max(2, int(S(5))))
    d.rounded_rectangle((0, 0, w, S(60)), radius=int(S(30)) + 1, fill=(40, 46, 70, 255))
    d.rectangle((0, S(34), w, S(60)), fill=(40, 46, 70, 255))
    for k, c in enumerate(((230, 57, 70), (255, 190, 60), (90, 200, 120))):
        d.ellipse((S(24) + k * S(34), S(20), S(46) + k * S(34), S(42)), fill=c + (255,))
    d.rounded_rectangle((S(140), S(14), S(660), S(48)), radius=int(S(17)) + 1, fill=(250, 250, 255, 255))
    nch = int(len(url) * clamp(typed)); f = font(max(8, int(S(24))))
    d.text((S(160), S(15)), url[:nch], font=f, fill=NAVY + (255,))
    if typed < 1 or (t * 2) % 1 < 0.5:
        cx_ = S(162) + f.getlength(url[:nch]); d.line((cx_, S(19), cx_, S(44)), fill=NAVY + (255,), width=max(1, int(S(3))))
    n = len(BLOCKS); fea = style == "fea"
    for i, (x, y, bw, bh, kind) in enumerate(BLOCKS):
        q = clamp(prog * n - i)
        if q <= 0: continue
        e = ease_out(clamp(q / 0.7)); dy = -S(260) * (1 - e)
        if fea:
            x += [0, 30, -25, 40, 120, -20, 10, 35][i]; y += [0, -10, 15, -8, 20, 25, -15, 30][i]
        X0, Y0, X1, Y1 = S(x), S(y) + dy, S(x + bw), S(y + bh) + dy
        if skel > 0.5:
            d.rounded_rectangle((X0, Y0, X1, Y1), radius=int(S(14)) + 1, fill=GREY + (255,))
            continue
        if kind == "nav":
            d.rectangle((X0 + 2, Y0, X1 - 2, Y1), fill=(MAGENTA if fea else NAVY) + (255,))
            d.ellipse((X0 + S(30), Y0 + S(18), X0 + S(64), Y0 + S(52)), fill=YELLOW + (255,))
            for k in range(3):
                d.rounded_rectangle((X1 - S(300) + k * S(95), Y0 + S(28), X1 - S(225) + k * S(95), Y0 + S(42)), radius=4, fill=(255, 255, 255, 200))
        elif kind == "hero":
            top = LIME if fea else (120, 170, 255); bot = (255, 120, 40) if fea else (60, 100, 220)
            for yy in range(int(Y0), int(Y1)):
                u = (yy - Y0) / max(1, Y1 - Y0); d.line((X0, yy, X1, yy), fill=tuple(int(lerp(top[c], bot[c], u)) for c in range(3)) + (255,))
            d.ellipse((X1 - S(170), Y0 + S(40), X1 - S(90), Y0 + S(120)), fill=(255, 230, 120, 255))
            d.polygon([(X0, Y1), (X0 + S(200), Y0 + S(120)), (X0 + S(360), Y1)], fill=(40, 70, 150, 255) if not fea else (120, 40, 160, 255))
            d.polygon([(X0 + S(220), Y1), (X0 + S(420), Y0 + S(160)), (X1, Y1)], fill=(30, 55, 120, 255) if not fea else (40, 160, 60, 255))
            if fea: text_c(lay, "¡¡OFERTA!!", (X0 + X1) / 2, (Y0 + Y1) / 2 - S(40), int(S(60)) + 1, (255, 255, 0), max(1, int(S(4))), (255, 0, 0))
        elif kind == "h1":
            d.rounded_rectangle((X0, Y0, X1, Y1), radius=int(S(10)) + 1, fill=((255, 0, 140) if fea else NAVY) + (255,))
        elif kind == "txt":
            d.rounded_rectangle((X0, Y0, X1, Y1), radius=int(S(8)) + 1, fill=(160, 170, 190, 255))
        elif kind == "btn":
            d.rounded_rectangle((X0, Y0, X1, Y1), radius=int(S(39)) + 1, fill=((0, 220, 255) if fea else YELLOW) + (255,))
            text_c(lay, "CONTACTO", (X0 + X1) / 2, (Y0 + Y1) / 2, int(S(30)) + 1, (255, 0, 0) if fea else NAVY)
        elif kind == "card":
            col = [(255, 120, 40), LIME, MAGENTA][(i - 5) % 3] if fea else (232, 238, 252)
            d.rounded_rectangle((X0, Y0, X1, Y1), radius=int(S(18)) + 1, fill=col + (255,), outline=(200, 210, 235, 255), width=max(1, int(S(3))))
            d.ellipse(((X0 + X1) / 2 - S(32), Y0 + S(22), (X0 + X1) / 2 + S(32), Y0 + S(86)), fill=(TEAL if not fea else (90, 0, 90)) + (255,))
            d.rounded_rectangle((X0 + S(30), Y0 + S(104), X1 - S(30), Y0 + S(122)), radius=4, fill=(150, 160, 185, 255))
        if 0.6 < q < 1.0 and not fea:  # destello al encajar
            a = int(255 * (1 - (q - 0.6) / 0.4))
            d.rounded_rectangle((X0 - S(6), Y0 - S(6), X1 + S(6), Y1 + S(6)), radius=int(S(16)) + 1, outline=YELLOW + (a,), width=max(2, int(S(8))))
    if 0 < skel <= 1.0 and skel > 0.5:  # brillo que recorre el esqueleto
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        x = lerp(-w * 0.3, w * 1.3, (t * 0.9) % 1)
        sd.polygon([(x, S(60)), (x + S(120), S(60)), (x - S(80), h), (x - S(200), h)], fill=(255, 255, 255, 120))
        m = Image.new("L", lay.size, 0); md = ImageDraw.Draw(m)
        for (x0, y0, bw, bh, _k) in BLOCKS: md.rounded_rectangle((S(x0), S(y0), S(x0 + bw), S(y0 + bh)), radius=int(S(14)) + 1, fill=255)
        from PIL import ImageChops
        sh.putalpha(ImageChops.multiply(sh.split()[3], m)); lay.alpha_composite(sh)
    paste_rot(img, lay, cx, cy, ang)

def eye(img, cx, cy, r, t, blink_at=None):
    """Ojo que mira y parpadea (blink_at: tiempos de parpadeo)."""
    d = ImageDraw.Draw(img); op = 1.0
    for b in (blink_at or []):
        if b < t < b + 0.18: op = abs((t - b) / 0.09 - 1)
    hh = r * 0.62 * max(0.06, op)
    d.ellipse((cx - r, cy - hh, cx + r, cy + hh), fill=WHITE + (255,), outline=NAVY + (255,), width=max(3, int(r * 0.07)))
    if op > 0.3:
        lx = cx + r * 0.25 * math.sin(t * 2.5)
        d.ellipse((lx - r * 0.38, cy - min(hh, r * 0.38), lx + r * 0.38, cy + min(hh, r * 0.38)), fill=(60, 120, 220, 255))
        d.ellipse((lx - r * 0.18, cy - min(hh, r * 0.18), lx + r * 0.18, cy + min(hh, r * 0.18)), fill=NAVY + (255,))
        d.ellipse((lx + r * 0.05, cy - r * 0.22, lx + r * 0.17, cy - r * 0.1), fill=WHITE + (255,))

def bubble(img, cx, cy, q, good):
    if q <= 0: return
    s = clamp(ease_back(q), 0, 1.15); d = ImageDraw.Draw(img); r = 62 * s
    col = GREEN if good else RED
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (255,), outline=WHITE + (255,), width=6)
    d.polygon([(cx - 18 * s, cy + r - 6), (cx + 10 * s, cy + r - 6), (cx - 22 * s, cy + r + 30 * s)], fill=col + (255,))
    if good:
        d.line((cx - 26 * s, cy, cx - 6 * s, cy + 22 * s, cx + 30 * s, cy - 22 * s), fill=WHITE + (255,), width=int(12 * s) + 1, joint="curve")
    else:
        d.line((cx - 24 * s, cy - 24 * s, cx + 24 * s, cy + 24 * s), fill=WHITE + (255,), width=int(12 * s) + 1)
        d.line((cx - 24 * s, cy + 24 * s, cx + 24 * s, cy - 24 * s), fill=WHITE + (255,), width=int(12 * s) + 1)

def shield(img, cx, cy, s, fill_p, ok=0.0):
    """Escudo de confianza que se llena de abajo arriba; al final muestra un check."""
    S = lambda v: v * s
    w, h = int(S(300)) + 4, int(S(360)) + 4
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    shape = [(w / 2, 2), (w - 2, S(50)), (w - S(20), S(210)), (w / 2, h - 2), (S(20), S(210)), (2, S(50))]
    d.polygon(shape, fill=(255, 255, 255, 230), outline=NAVY + (255,))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(shape, fill=255)
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); fy = h * (1 - clamp(fill_p))
    col = tuple(int(lerp(a, b, clamp(fill_p))) for a, b in zip(RED, GREEN))
    ImageDraw.Draw(fl).rectangle((0, fy, w, h), fill=col + (255,))
    from PIL import ImageChops
    fl.putalpha(ImageChops.multiply(fl.split()[3], m)); lay.alpha_composite(fl)
    d = ImageDraw.Draw(lay); d.polygon(shape, outline=NAVY + (255,), width=max(3, int(S(10))))
    if ok > 0:
        q = clamp(ease_back(ok), 0, 1.1)
        d.line((w / 2 - S(70) * q, h * 0.48, w / 2 - S(15) * q, h * 0.48 + S(55) * q, w / 2 + S(80) * q, h * 0.48 - S(60) * q), fill=WHITE + (255,), width=int(S(26)) + 1, joint="curve")
    else:
        text_c(lay, "?", w / 2, h * 0.45, int(S(150)) + 1, NAVY)
    paste_rot(img, lay, cx, cy)

def loupe(img, cx, cy, r):
    d = ImageDraw.Draw(img)
    d.line((cx + r * 0.7, cy + r * 0.7, cx + r * 1.6, cy + r * 1.6), fill=(120, 80, 50, 255), width=int(r * 0.32))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(200, 230, 255, 70), outline=NAVY + (255,), width=int(r * 0.16))
    d.arc((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), 200, 260, fill=WHITE + (220,), width=int(r * 0.1))

def building(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(110), cy - S(260), cx + S(110), cy), fill=(70, 110, 200, 255), outline=NAVY + (255,), width=max(2, int(S(6))))
    for r in range(5):
        for c in range(3):
            x = cx - S(75) + c * S(60); y = cy - S(230) + r * S(42)
            d.rectangle((x, y, x + S(30), y + S(24)), fill=(255, 230, 140, 255))
    d.rectangle((cx - S(25), cy - S(55), cx + S(25), cy), fill=NAVY + (255,))

def push_in(img, lay, t, D, amt=0.10):
    """Push-in de cámara: la capa se escala lentamente desde el centro (de 1.0 a 1+amt)."""
    z = 1 + amt * ease_out(clamp(t / max(0.1, D)))
    big = lay.resize((int(W * z), int(H * z)))
    img.alpha_composite(big.crop((int((big.width - W) / 2), int((big.height - H) / 2 + 60 * (z - 1) * 4),
                                  int((big.width - W) / 2) + W, int((big.height - H) / 2 + 60 * (z - 1) * 4) + H)))

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, True)
    headline(img, "¿SE PUEDE CREAR", "UNA WEB CON IA?", t, y=780)
    prog = 0.35 + 0.65 * clamp(t / D)
    browser(img, 650, 1360, 0.6, t, prog, skel=0.0, typed=clamp(t / 1.2))
    sx = 650 + 230 * math.cos(t * 2.2); sy = 1250 + 170 * math.sin(t * 2.9)
    spark(img, sx, sy, 58, t)
    V.draw_princesa(img, 230, 1620, 0.62)

def S_build(t, D, img):
    bg19(img, t, True, (255, 220, 120))
    prog = ease_out(clamp(t / (D * 0.85)))
    browser(img, W / 2, 1300, 0.78, t, prog, typed=1.0)
    k = min(len(BLOCKS) - 1, int(prog * len(BLOCKS)))
    bx, by, bw, bh, _ = BLOCKS[k]
    spark(img, W / 2 - 0.78 * 350 + 0.78 * (bx + bw / 2), 1300 - 0.78 * 450 + 0.78 * (by + bh / 2) - 40, 54, t)
    mins = 3 * clamp(t / (D * 0.85))
    paste_rot(img, tag("¡EN %d MINUTOS!" % max(1, math.ceil(mins)), pop(t, 0.05), GREEN, fs=60), W / 2, 830, -2)

def S_think(t, D, img):
    bg19(img, t, False)
    c2 = 0.89
    browser(img, 400, 1330, 0.6, t, 1.0)
    q1 = pop(t, 0.0)
    paste_rot(img, tag("HACERLA: FÁCIL", q1, GREEN, fs=56), W / 2, 830, -2)
    if t > c2:
        q = pop(t, c2)
        text_c(img, "?", 830, 1180 - 30 * abs(math.sin(t * 6)), int(260 * q) + 1, RED, 12, WHITE)
        paste_rot(img, tag("¿LO DIFÍCIL?", q, fs=60), 560, 1010, 3)

def S_flash(t, D, img):
    bg19(img, t, True, (180, 220, 255))
    c2, c3 = 0.62, 1.62
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    paste_rot(lay, tag("ESTUDIO EN CANADÁ", pop(t, 0.0), WHITE, NAVY, fs=54, red=False), W / 2, 830, -2)
    if t < c2:
        browser(lay, W / 2, 1330, 0.68, t, 1.0)
    else:
        # páginas que pasan como fotos: cada 0,22 s otra página + flash blanco
        k = int((t - c2) / 0.22); u = ((t - c2) / 0.22) % 1
        styles = ["pro", "fea", "pro", "fea", "pro", "fea", "pro", "fea", "pro", "fea", "pro", "fea"]
        browser(lay, W / 2 + (k % 2) * 30 - 15, 1330, 0.68, t, 1.0, styles[k % len(styles)], typed=1.0, ang=(-3 if k % 2 else 3))
        if u < 0.35:
            fl = Image.new("RGBA", img.size, (255, 255, 255, int(150 * (1 - u / 0.35)))); lay.alpha_composite(fl)
    if t > c3:
        q = pop(t, c3)
        ms = 50 * clamp((t - c3) / 0.7)
        dd = ImageDraw.Draw(lay)
        dd.rounded_rectangle((W / 2 - 330 * q, 1060 - 110 * q, W / 2 + 330 * q, 1060 + 110 * q), radius=int(40 * q) + 1, fill=(11, 30, 63, 235), outline=YELLOW + (255,), width=8)
        text_c(lay, "%d ms" % round(ms), W / 2, 1060, int(150 * q) + 1, YELLOW, 8, NAVY)
        eye(lay, W / 2, 1640, 120 * q, t, [c3 + 0.75, c3 + 1.6])
    push_in(img, lay, t, D, 0.08)

def S_judge(t, D, img):
    bg19(img, t, False)
    c2 = 1.47
    browser(img, W / 2, 1080, 0.55, t, 1.0)
    good = [True, False, True, True, False]
    for k in range(5):
        x = 110 + k * 150; y = 1650
        person_icon(img, x, y, 1.3, [(120, 200, 255), (255, 190, 120), (200, 160, 255), (120, 230, 200), (255, 150, 170)][k])
        bubble(img, x, y - 190, clamp((t - 0.15 - k * 0.22) / 0.3), good[k])
    if t > c2:
        paste_rot(img, tag("¡YA DECIDIERON!", pop(t, c2), fs=60), W / 2, 790, -3)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3, c4, c5 = 1.16, 2.04, 3.62, 4.93
    if t < c2:
        burst(img, W / 2, 1150, 0.95 * pop(t, 0.0, m=1.15), t, "¡Y LO PEOR!", YELLOW, RED)
        return
    paste_rot(img, tag("UNIVERSIDAD DE STANFORD", pop(t, c2), WHITE, NAVY, fs=46, red=False), W / 2, 820, -2)
    if t < c4:
        browser(img, W / 2, 1300, 0.62, t, 1.0)
        if t > c3:  # lupa que recorre la página
            u = t - c3
            loupe(img, W / 2 - 150 + 300 * (0.5 + 0.5 * math.sin(u * 2.4)), 1180 + 160 * math.sin(u * 1.7), 110)
            for k in range(4):
                person_icon(img, 170 + k * 120, 1760, 0.9 * pop(t, c3 + k * 0.12), WHITE)
    else:
        u = t - c4
        building(img, 330, 1600, 1.1 * pop(t, c4))
        fillp = 0.25 + 0.2 * math.sin(u * 5) if t < c5 else 0.25
        shield(img, 700, 1330, 1.0 * pop(t, c4 + 0.1), fillp, 0.0)
        if t > c5:
            paste_rot(img, tag("¿CONFIABLE?", pop(t, c5), fs=64), W / 2, 1040, 3)

def S_design(t, D, img):
    bg19(img, t, True, (255, 210, 120))
    browser(img, 290, 1330, 0.46, t, 1.0, "fea", typed=1.0, ang=-4)
    browser(img, 790, 1330, 0.46, t, 1.0, "pro", typed=1.0, ang=4)
    q = pop(t, 0.35)
    if q > 0:
        bubble(img, 290, 1060, q, False); bubble(img, 790, 1060, q, True)
    p = pop(t, 0.05, m=1.15)
    text_c(img, "DISEÑO", W / 2, 840, int(150 * p * (1 + 0.04 * math.sin(t * 9))) + 1, YELLOW, 12, NAVY)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2, c3, c4, c5, c6 = 1.35, 2.12, 3.35, 4.2, 5.2
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1150, int(84 * pop(t, 0.0)) + 1, WHITE, 7, NAVY)
        return
    if t < c4:
        spark(img, 330, 1220, 120 * pop(t, c2), t)
        text_c(img, "IA", 330, 1430, int(90 * pop(t, c2)) + 1, YELLOW, 7, NAVY)
        if t > c3:
            q = pop(t, c3); d = ImageDraw.Draw(img); x, y = 760, 1220
            d.polygon([(x - 40 * q, y - 150 * q), (x + 70 * q, y - 150 * q), (x + 10 * q, y - 20 * q), (x + 80 * q, y - 20 * q),
                       (x - 60 * q, y + 170 * q), (x - 10 * q, y + 20 * q), (x - 80 * q, y + 20 * q)], fill=YELLOW + (255,), outline=NAVY + (255,))
            text_c(img, "RÁPIDO", x, 1430, int(80 * q) + 1, WHITE, 7, NAVY)
        return
    # esqueleto con brillo → página profesional
    skel = 1.0 if t < c5 else 0.0
    sw = clamp((t - c5) / 0.35)
    browser(img, W / 2, 1290, 0.72, t, 1.0, skel=skel, typed=1.0)
    if 0 < sw < 1:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); x = lerp(310, 770, sw)
        ImageDraw.Draw(lay).rectangle((x - 22, 990, x + 22, 1600), fill=(255, 255, 255, 170)); img.alpha_composite(lay)
    if t > c5:
        paste_rot(img, tag("PROFESIONAL", pop(t, c5 + 0.2), GREEN, fs=62), W / 2, 830, -2)
    if t > c6:
        secs = 1.0 * clamp((t - c6) / 0.6)
        stopwatch(img, 230, 1560, 120 * pop(t, c6), secs, 3.0, False)
        text_c(img, "1 s", 230, 1745, int(64 * pop(t, c6)) + 1, YELLOW, 6, NAVY)

def S_end(t, D, img):
    bg19(img, t, True)
    browser(img, 680, 1300, 0.6, t, 1.0, typed=1.0)
    sx = 680 + 230 * math.cos(t * 2.2); sy = 1190 + 170 * math.sin(t * 2.9)
    spark(img, sx, sy, 58, t)
    V.draw_princesa(img, 210, 1440, 0.58)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Ya tienes web?", W / 2, 780, int(84 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

from segs21 import SEGS, FIRST  # noqa: E402
SCN = {"web_hook": S_hook, "build": S_build, "think": S_think, "flash": S_flash, "judge": S_judge, "peor": S_peor,
       "design": S_design, "web_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"web_hook", "build", "flash", "peor", "design"})
    V.MAIN = {"web_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
