"""Video #26: ¿Por qué 5 estrellas venden menos? (reseñas). Uso: python3 video26.py plan|sheet|render ...
Fuentes: Spiegel Research Center, Northwestern University (2017, "How Online Reviews Influence Sales"): la probabilidad de compra
suele llegar a su punto más alto entre 4,0 y 4,7 estrellas y baja al acercarse a 5,0 ("too good to be true"). Google, Ayuda del Perfil
de Negocio (answer/3474122) y política de contribuciones de Maps (answer/7400114): ofrecer bienes o descuentos a cambio de reseñas
está prohibido y esas reseñas se retiran; sí se puede pedir reseñas con un enlace o código QR.
Mejora visual vs #25: **estrellas 3D facetadas** (10 caras con luz que cambia, canto dorado y bordes suavizados) que giran de verdad, y
**montaña rusa de datos**: la curva de compra se dibuja en vivo mientras una estrella la recorre con estela, llega a la zona verde
4,0–4,7 y se despeña cerca del 5,0. Además: reseña que se desintegra en partículas. Final = mismos dos locales del inicio (loop)."""
import math, sys, random
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag, heart  # noqa
from video20 import qr  # noqa
from video22 import store, whip, xmark, check  # noqa
from video24 import shake  # noqa
import video8 as V8

PEOPLE = [(255, 170, 90), (120, 210, 230), (255, 120, 170), (120, 220, 140), (180, 130, 250), (255, 210, 63)]
GREY = (150, 158, 185)

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

# ---------- estrella 3D facetada ----------
_SC = {}
def _star_sprite(r, ang, pal):
    key = (r, ang, pal)
    if key in _SC: return _SC[key]
    k = 3; n = int(r * 2.5) * k; c = n / 2; a0 = math.radians(ang); co = math.cos(a0); si = math.sin(a0)
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R0 = r * k
    base = {"gold": (255, 200, 50), "grey": (165, 172, 196), "red": (235, 80, 80), "green": (90, 210, 120)}[pal]
    sh = lambda f: tuple(int(clamp(v * f, 0, 255)) for v in base) + (255,)
    pts = []
    for j in range(10):
        b = -math.pi / 2 + j * math.pi / 5; rr = R0 if j % 2 == 0 else R0 * 0.47
        pts.append((math.cos(b) * rr, math.sin(b) * rr))
    thick = R0 * 0.22
    proj = lambda p, z: (c + p[0] * co + z * si, c + p[1])
    # canto
    steps = max(8, int(2 * thick))
    for q in range(steps + 1):
        z = -thick + 2 * thick * q / steps
        if co < 0: z = -z
        d.polygon([proj(p, z * (1 if co >= 0 else 1)) for p in pts], fill=sh(0.62))
    zf = thick if co >= 0 else -thick
    apex = proj((0, 0), zf * 1.9)
    for j in range(10):
        p1, p2 = pts[j], pts[(j + 1) % 10]
        mid = math.atan2(p1[1] + p2[1], p1[0] + p2[0])
        light = 0.98 + 0.26 * math.cos(mid + math.pi * 0.7 + a0) + (0.07 if j % 2 else -0.07)
        d.polygon([proj(p1, zf), proj(p2, zf), apex], fill=sh(light))
    im = im.resize((n // k, n // k), Image.LANCZOS); _SC[key] = im
    return im

def star3(img, cx, cy, r, ang=0.0, pal="gold", glint=0.0):
    r = int(r)
    if r < 4: return
    im = _star_sprite(r, int(ang / 6) * 6 % 360, pal)
    img.alpha_composite(im, (max(0, int(cx - im.width / 2)), max(0, int(cy - im.height / 2)))) if cx - im.width / 2 < W and cy - im.height / 2 < H else None
    if glint > 0:
        d = ImageDraw.Draw(img); x, y = cx + r * 0.35, cy - r * 0.45; g = r * 0.5 * glint
        d.polygon([(x, y - g), (x + g * .18, y - g * .18), (x + g, y), (x + g * .18, y + g * .18), (x, y + g), (x - g * .18, y + g * .18), (x - g, y), (x - g * .18, y - g * .18)], fill=WHITE + (255,))

def row(img, cx, cy, r, n_on, pal="gold", n=5, q=1.0, t=0.0):
    """Fila de estrellas; n_on puede ser decimal (4,6 = la última a medias)."""
    for k in range(n):
        x = cx + (k - (n - 1) / 2) * r * 2.25; qq = clamp(q * n - k)
        if qq <= 0: continue
        rr = r * clamp(ease_back(qq), 0, 1.15)
        star3(img, x, cy, rr, 0, "grey")
        f = clamp(n_on - k)
        if f > 0 and rr >= 4:
            im = _star_sprite(int(rr), 0, pal); w = max(1, int(im.width * (0.1 + 0.8 * f if f < 1 else 1)))
            img.alpha_composite(im.crop((0, 0, w, im.height)), (int(x - im.width / 2), int(cy - im.height / 2)))

def card(img, cx, cy, w, h, q, stars, pal="gold", lines=2, reply=False, ang=0, col=WHITE):
    """Tarjeta de reseña con avatar, estrellas y renglones."""
    if q <= 0.05: return
    s = q; lay = Image.new("RGBA", (int(w * s) + 24, int(h * s) + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((12, 16, 12 + w * s, 20 + h * s), radius=int(30 * s) + 1, fill=(0, 0, 0, 80))
    d.rounded_rectangle((8, 8, 8 + w * s, 8 + h * s), radius=int(30 * s) + 1, fill=col + (255,))
    ax, ay = 8 + 62 * s, 8 + 62 * s
    d.ellipse((ax - 36 * s, ay - 36 * s, ax + 36 * s, ay + 36 * s), fill=(150, 175, 235, 255))
    d.ellipse((ax - 13 * s, ay - 22 * s, ax + 13 * s, ay + 4 * s), fill=WHITE + (255,))
    d.pieslice((ax - 24 * s, ay + 6 * s, ax + 24 * s, ay + 50 * s), 180, 360, fill=WHITE + (255,))
    if s > 0.3: row(lay, 8 + 235 * s, ay, 24 * s, stars, pal)
    for k in range(lines):
        y = 8 + (125 + 34 * k) * s
        d.rounded_rectangle((8 + 30 * s, y, 8 + (w - 40 - 110 * (k % 2)) * s, y + 16 * s), radius=int(8 * s) + 1, fill=(205, 212, 230, 255))
    paste_rot(img, lay, cx, cy, ang)

# ---------- dos locales (inicio y final) ----------
def locals_scene(img, t, y0=1560):
    d = ImageDraw.Draw(img)
    d.rectangle((0, y0, W, H), fill=(52, 58, 104, 255)); d.rectangle((0, y0 - 8, W, y0 + 12), fill=(160, 168, 205, 255))
    for k in range(6):
        x = (k * 230 + 60) % 1300 - 80
        d.polygon([(x, y0 + 190), (x + 120, y0 + 190), (x + 100, y0 + 206), (x - 20, y0 + 206)], fill=(220, 225, 245, 120))
    store(img, 270, y0, 0.98, t); store(img, 800, y0, 0.98, t)
    # letreros con nota
    for cx, txt, col, tc in ((270, "5,0", YELLOW, NAVY), (800, "4,6", GREEN, WHITE)):
        b = 8 * math.sin(t * 4 + cx)
        paste_rot(img, tag(txt, 0.95, col, tc, fs=96), cx, y0 - 390 + b, -4 if cx < 500 else 4)
    # fila de clientes en el 4,6: avanzan hacia la puerta
    for k in range(6):
        u = (t * 0.28 + k / 6 + 0.08) % 1.0
        x = lerp(1120, 800, u) if k % 2 else lerp(450, 800, u)
        s = 1.0 * (1 - 0.35 * clamp((u - 0.8) / 0.2))
        person_icon(img, x, y0 - 30 + 34 * (1 - u) + 5 * abs(math.sin(t * 11 + k)), s, PEOPLE[k])

def S_hook(t, D, img):
    bg19(img, t, False)
    locals_scene(img, t)
    for k in range(5):  # estrellas 3D que giran en ola
        star3(img, W / 2 + (k - 2) * 178, 1030 + 14 * math.sin(t * 5 + k), 82, (t * 150 + k * 24 + 330) % 360, "gold", max(0, math.sin(t * 5 - k)) * 0.9)
    headline(img, "¿5 ESTRELLAS", "VENDEN MENOS?", t, y=705)
    V.draw_princesa(img, 205, 1705, 0.5)

def S_think(t, D, img):
    bg19(img, t, True, (255, 200, 120))
    V.draw_princesa(img, W / 2, 1560, 0.85)
    for k, (x, y, a) in enumerate([(300, 850, -5), (790, 900, 5), (290, 1090, 4)]):
        card(img, x, y + 8 * math.sin(t * 3 + k), 440, 205, pop(t, k * 0.14), 5, ang=a)
    c2 = 0.97
    if t > c2: paste_rot(img, tag("¿SERÁ VERDAD?", pop(t, c2), RED, fs=76), W / 2 + 40, 1000, -7)

def S_study(t, D, img):
    bg19(img, t, True, (140, 180, 255))
    d = ImageDraw.Draw(img); cx, base = 480, 1600
    d.rectangle((cx - 400, base, cx + 400, base + 34), fill=(205, 212, 235, 255)); d.rectangle((cx - 360, base - 30, cx + 360, base), fill=(228, 233, 248, 255))
    for k in range(5):  # columnas que suben
        p = ease_out(clamp((t - 0.04 * k) / 0.35)); x = cx - 290 + k * 145; h = 360 * p
        d.rectangle((x - 34, base - 30 - h, x + 34, base - 30), fill=(245, 247, 255, 255))
        for j in (-16, 0, 16): d.line((x + j, base - 30 - h + 8, x + j, base - 36), fill=(200, 207, 230, 255), width=5)
    ry = base - 390 - 260 * (1 - ease_out(clamp((t - 0.2) / 0.35)))
    if t > 0.15:
        d.rectangle((cx - 370, ry - 44, cx + 370, ry), fill=(228, 233, 248, 255))
        d.polygon([(cx - 400, ry - 44), (cx + 400, ry - 44), (cx, ry - 210)], fill=(245, 247, 255, 255), outline=(190, 198, 225, 255))
        star3(img, cx, ry - 100, 46, (t * 160) % 360)
    q = pop(t, 0.45)
    if q > 0: paste_rot(img, tag("NORTHWESTERN", q, (110, 70, 190), fs=66), cx, 880, -3)
    if t > 1.65:  # lupa que "mide" los datos
        q = pop(t, 1.65); x, y = 480 + 120 * math.sin(t * 5), 1370; r = 130 * q
        d = ImageDraw.Draw(img)
        d.line((x + r * .7, y + r * .7, x + r * 1.7, y + r * 1.7), fill=(90, 60, 50, 255), width=int(36 * q) + 1)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 225, 255, 255), outline=YELLOW + (255,), width=int(18 * q) + 1)
        for k in range(4):
            h = r * (0.4 + 0.25 * k) * (1 if k < 3 else 0.75); bx = x - r * .62 + k * r * .33
            d.rectangle((bx, y + r * .5 - h, bx + r * .24, y + r * .5), fill=(GREEN if k == 2 else BLUE) + (255,))

# ---------- montaña rusa de datos ----------
GX0, GX1, GY0, GY1 = 120, 960, 1010, 1640   # 3,0 → 5,0 · arriba → abajo
def gx(v): return lerp(GX0, GX1, (v - 3.0) / 2.0)
def cy_(v):
    """Curva ilustrativa: sube, meseta 4,0–4,7 y baja hacia 5,0."""
    if v <= 4.3: u = clamp((v - 3.0) / 1.3); h = 0.12 + 0.88 * (u * u * (3 - 2 * u)) ** 0.8
    else: u = clamp((v - 4.3) / 0.7); h = 1 - 0.55 * u ** 4
    return lerp(GY1, GY0 + 40, h)

def coaster(img, v, t, spin, pal="gold", green=1.0, fall=0.0):
    d = ImageDraw.Draw(img)
    if green > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        x0 = gx(4.0); x1 = lerp(x0, gx(4.7), clamp(green))
        ld.rounded_rectangle((x0, GY0 - 60, x1, GY1 + 20), radius=18, fill=(90, 220, 130, 85), outline=(120, 240, 160, 230), width=5)
        img.alpha_composite(lay); d = ImageDraw.Draw(img)
    d.line((GX0 - 30, GY1 + 20, GX1 + 40, GY1 + 20), fill=WHITE + (255,), width=7)
    for val in (3, 4, 5):
        x = gx(val); d.line((x, GY1 + 8, x, GY1 + 34), fill=WHITE + (255,), width=7)
        text_c(img, "%d,0" % val, x, GY1 + 72, 48, YELLOW if val == 5 else WHITE, 5, NAVY)
    text_c(img, "Curva ilustrativa · Spiegel Research Center, Northwestern", W / 2, GY1 + 150, 30, (205, 212, 240, 255))
    # soportes y riel
    vs = [3.0 + 0.02 * k for k in range(int((v - 3.0) / 0.02) + 1)] + [v]
    for k, a in enumerate(vs):
        if k % 6 == 0: d.line((gx(a), cy_(a), gx(a), GY1 + 18), fill=(110, 125, 200, 255), width=6)
    pts = [(gx(a), cy_(a)) for a in vs]
    if len(pts) > 1:
        d.line([(x, y + 12) for x, y in pts], fill=(70, 80, 160, 255), width=12, joint="curve")
        d.line(pts, fill=WHITE + (255,), width=14, joint="curve")
        tail = pts[-14:]
        for k in range(len(tail) - 1): d.line((tail[k], tail[k + 1]), fill=YELLOW + (255,), width=6 + k)
    sx, sy = pts[-1]; star3(img, sx, sy - 66, 74, spin, pal, 0.8 if fall == 0 else 0)
    return sx, sy

def S_curve(t, D, img):
    bg19(img, t, True, (120, 255, 180))
    c2, c3 = 1.04, 1.89
    v = 3.0 + 1.0 * ease_out(clamp(t / c2)) if t < c2 else lerp(4.0, 4.7, clamp((t - c2) / 1.9))
    coaster(img, max(3.02, v), t, (t * 260) % 360, "gold", clamp((t - c2 + 0.05) / 0.5))
    if t < c2: paste_rot(img, tag("COMPRAS", pop(t, 0.1), BLUE, fs=64), 330, 900, -4)
    elif t < c3: paste_rot(img, tag("4,0", pop(t, c2), GREEN, fs=110), W / 2, 830, -4)
    else:
        paste_rot(img, tag("4,0 a 4,7", pop(t, c3), GREEN, fs=110), W / 2, 830, -3)

def S_drop(t, D, img):
    c2, c3 = 1.12, 2.28
    if t < c3:
        bg19(img, t, True, (255, 110, 110))
        u = clamp((t - 0.1) / 1.5); v = lerp(4.7, 5.0, u * u * (3 - 2 * u))
        coaster(img, v, t, (t * 420) % 360, "gold" if t < c2 else "red", 1.0, fall=1)
        if t > c2:
            paste_rot(img, tag("BAJA", pop(t, c2), RED, fs=110), 420, 830, -5)
            d = ImageDraw.Draw(img); q = pop(t, c2 + 0.1); y = 830 + 14 * math.sin(t * 10)
            d.polygon([(735 - 28 * q, y - 70 * q), (735 + 28 * q, y - 70 * q), (735 + 28 * q, y), (735 + 66 * q, y), (735, y + 75 * q), (735 - 66 * q, y), (735 - 28 * q, y)], fill=RED + (255,), outline=WHITE + (255,))
        else: paste_rot(img, tag("5,0", pop(t, 0.2), YELLOW, NAVY, fs=110), 420, 830, 4)
        return
    # estrella enorme: por delante perfecta, por detrás "?"
    bg19(img, t, True, (255, 210, 90))
    tt = t - c3; ang = 900 * ease_out(clamp(tt / 1.5)) * 0.6; face = math.cos(math.radians(ang)) >= 0
    star3(img, 470, 1270, 330 * pop(t, c3, 0.25), ang, "gold" if face else "grey", 0.5 if face else 0)
    if abs(math.cos(math.radians(ang))) > 0.55: text_c(img, "5,0" if face else "¿?", 470, 1290, 170, NAVY if face else RED, 6, WHITE)
    if tt > 0.4: paste_rot(img, tag("SOSPECHOSO", pop(t, c3 + 0.4), RED, fs=70), 470, 860, -5)

def dessert(img, cx, cy, s):
    """Copa de postre genérica."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(10), cy + S(60), cx + S(10), cy + S(140)), fill=(200, 225, 255, 255)); d.ellipse((cx - S(70), cy + S(125), cx + S(70), cy + S(155)), fill=(200, 225, 255, 255))
    for x, y, c in ((-50, -50, (255, 160, 190)), (50, -50, (255, 245, 220)), (0, -105, (150, 95, 60))):
        d.ellipse((cx + S(x - 62), cy + S(y - 62), cx + S(x + 62), cy + S(y + 62)), fill=c + (255,)); d.ellipse((cx + S(x - 36), cy + S(y - 42), cx + S(x - 10), cy + S(y - 20)), fill=(255, 255, 255, 170))
    d.polygon([(cx - S(130), cy - S(30)), (cx + S(130), cy - S(30)), (cx + S(50), cy + S(75)), (cx - S(50), cy + S(75))], fill=(175, 215, 255, 255), outline=WHITE + (255,))
    d.ellipse((cx - S(24), cy - S(200), cx + S(24), cy - S(152)), fill=(225, 35, 60, 255)); d.line((cx, cy - S(200), cx + S(22), cy - S(235)), fill=(70, 160, 80, 255), width=int(S(7)) + 1)

random.seed(26)
DUST = [(random.random(), random.random(), random.uniform(-1, 1), random.uniform(0.3, 1), random.randint(7, 17)) for _ in range(420)]
def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3, c4, c5 = 1.08, 1.89, 3.16, 4.2
    if t < c2:
        burst(img, W / 2, 1150, 0.95 * pop(t, 0.0, m=1.15), t, "¡Y LO PEOR!", YELLOW, RED); return
    d = ImageDraw.Draw(img)
    if t < c5:
        u = ease_out(clamp((t - c3) / 0.5)); x = lerp(470, 270, u)
        dessert(img, x, 1290, lerp(1.35, 0.95, u) * pop(t, c2, 0.25))
        if t < c3: paste_rot(img, tag("GRATIS", pop(t, c2 + 0.15), PINK, fs=80), 470, 880, -4)
        if t > c3:
            card(img, 660, 1270, 400, 205, pop(t, c3 + 0.1), 5, ang=4)
            q = pop(t, c3 + 0.3); y = 1480 + 5 * math.sin(t * 9)
            for s, yy in ((1, y - 24), (-1, y + 34)):
                d.line((470 - 110 * q, yy, 470 + 110 * q, yy), fill=YELLOW + (255,), width=16)
                xx = 470 + s * 120 * q; d.polygon([(xx + s * 34, yy), (xx - s * 14, yy - 32), (xx - s * 14, yy + 32)], fill=YELLOW + (255,))
        if t > c4:
            k = clamp((t - c4) / 0.18); r = lerp(640, 340, ease_out(k)); cx, cy = 470, 1290
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (255,), width=46)
            a = math.radians(45); d.line((cx - math.cos(a) * r * .9, cy - math.sin(a) * r * .9, cx + math.cos(a) * r * .9, cy + math.sin(a) * r * .9), fill=RED + (255,), width=46)
            paste_rot(img, tag("PROHIBIDO", pop(t, c4 + 0.05), RED, fs=92), 480, 840, -4)
            shake(img, t, c4 + 0.15)
        return
    # la reseña se desintegra
    p = clamp((t - c5 - 0.55) / 0.85); cx, cy, w, h = 470, 1250, 620, 320
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); card(lay, cx, cy, 440, 205, 1.45 * pop(t, c5, 0.22, 1.0), 5)
    edge = lerp(cx - 350, cx + 350, p)
    if p > 0: lay.paste((0, 0, 0, 0), (0, 0, int(edge), H))
    img.alpha_composite(lay); d = ImageDraw.Draw(img)
    for (a, b, vx, vy, sz) in DUST:
        x0 = cx - w / 2 + a * w; age = (edge - x0) / 700 * 0.85 if p > 0 else -1
        if p >= 1: age = (t - c5 - 0.55) - (x0 - cx + 350) / 700 * 0.85
        if age <= 0 or age > 0.7: continue
        k = 1 - age / 0.7; x = x0 - 260 * age + vx * 90 * age; y = cy - h / 2 + b * h - 330 * vy * age
        col = WHITE if b > 0.4 else GOLD; s = sz * k
        d.rectangle((x - s, y - s, x + s, y + s), fill=col + (255,))
    paste_rot(img, tag("RESEÑA BORRADA", pop(t, c5 + 0.5), RED, fs=66) if t > c5 + 0.5 else tag("GOOGLE", pop(t, c5), BLUE, fs=80), 480, 880, -3)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2, c3, c4 = 1.31, 2.43, 3.85
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 960, int(84 * pop(t, 0.0)) + 1, WHITE, 7, NAVY)
        store(img, 470, 1600, 1.15, t); row(img, 470, 1150, 36, 4.6, q=clamp(t / 0.6)); return
    if t < c4:
        d = ImageDraw.Draw(img)
        # mesa con aviso de QR
        d.rounded_rectangle((60, 1590, 780, 1640), radius=20, fill=(150, 100, 62, 255)); d.rectangle((120, 1640, 170, 1860), fill=(120, 78, 48, 255))
        q = pop(t, c2)
        d.polygon([(330 - 230 * q, 1590), (330 + 230 * q, 1590), (330 + 200 * q, 1590 - 560 * q), (330 - 200 * q, 1590 - 560 * q)], fill=WHITE + (255,), outline=YELLOW + (255,))
        row(img, 330, 1095, 25, 5, q=clamp((t - c2) / 0.5)); text_c(img, "¿CÓMO TE FUE?", 330, 1165, 42, NAVY)
        qr(img, 330, 1385, 300, clamp((t - c2 - 0.3) / 0.9))
        if t > c3:  # celular que escanea
            u = ease_out(clamp((t - c3) / 0.35)); px = lerp(1250, 730, u); py = 1330
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((px - 130, py - 230, px + 130, py + 230), radius=36, fill=(20, 24, 40, 255)); d.rounded_rectangle((px - 114, py - 212, px + 114, py + 212), radius=24, fill=(240, 244, 255, 255))
            if t < c3 + 0.75:
                qr(img, px, py, 150); ly = py - 90 + 180 * abs(math.sin((t - c3) * 6)); ImageDraw.Draw(img).line((px - 100, ly, px + 100, ly), fill=RED + (255,), width=8)
            else:
                row(img, px, py - 60, 18, 5, q=clamp((t - c3 - 0.75) / 0.35)); check(img, px, py + 70, 56, pop(t, c3 + 0.95))
        paste_rot(img, tag("RESEÑAS REALES" if t < c3 else "CÓDIGO QR", pop(t, c2 if t < c3 else c3), GREEN, fs=66), W / 2, 850, -3)
        return
    # reseña mala + respuesta amable
    card(img, 400, 1060, 440, 205, 1.28 * pop(t, c4), 1, pal="red", ang=-2)
    q = pop(t, c4 + 0.55)
    if q > 0:
        d = ImageDraw.Draw(img); x0, y0, x1, y1 = 200, 1270, 200 + 520 * q, 1270 + 210 * q
        d.polygon([(x1 - 70, y1 - 30), (x1 + 50, y1 + 60), (x1 - 10, y1 - 70)], fill=GREEN + (255,)); d.rounded_rectangle((x0, y0, x1, y1), radius=40, fill=GREEN + (255,))
        text_c(img, "¡Gracias! Lo", (x0 + x1) / 2, y0 + 68 * q, int(54 * q) + 1, WHITE); text_c(img, "vamos a mejorar", (x0 + x1) / 2, y0 + 138 * q, int(54 * q) + 1, WHITE)
        heart(img, x0 + 10, y0 + 6, int(40 * q * (1 + .1 * math.sin(t * 9))) + 1)
    paste_rot(img, tag("RESPONDE SIEMPRE", pop(t, c4), YELLOW, NAVY, fs=62), W / 2, 820, -3)

def S_end(t, D, img):
    c2, c3, c4 = 1.32, 1.94, 2.94
    bg19(img, t, False)
    if t < c4:
        V.draw_princesa(img, W / 2, 1560, 0.85)
        if t > c2: paste_rot(img, tag("BUENAS", pop(t, c2), GREEN, fs=66), 290, 840, -4)
        if t > c3: paste_rot(img, tag("MALAS", pop(t, c3), RED, fs=66), 790, 840, 4)
        card(img, 280, 1060 - 18 * abs(math.sin((t - c2) * 7)) * (c2 < t < c3), 440, 205, pop(t, 0.05), 5, ang=-4)
        card(img, 800, 1060 - 18 * abs(math.sin((t - c3) * 7)) * (t > c3), 440, 205, pop(t, 0.2), 1, pal="red", ang=4)
        return
    locals_scene(img, t)
    for k in range(5): star3(img, W / 2 + (k - 2) * 178, 1030 + 14 * math.sin(t * 5 + k), 82, (t * 150 + k * 24) % 360, "gold", max(0, math.sin(t * 5 - k)) * 0.9)
    text_c(img, "¿BUENAS O MALAS?", W / 2, 740, int(88 * pop(t, c4)) + 1, YELLOW, 9, NAVY)
    V.draw_princesa(img, 205, 1480, 0.5)
    comment_pill(img, t, D, c4 / D, y=1755); text_c(img, "EXTRATEGYX", W / 2, 1880, 34, (255, 255, 255, 170))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); whip(img, t, direction=direction)
    return g

from segs26 import SEGS, FIRST  # noqa: E402
_raw = {"stars_hook": S_hook, "think": S_think, "study": S_study, "curve": S_curve, "drop": S_drop, "peor": S_peor, "tip": S_tip, "end": S_end}
SCN = {k: (f if k in ("stars_hook", "drop") else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"stars_hook", "peor"})
    V.MAIN = {"stars_hook", "think", "end", "curve", "drop"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
