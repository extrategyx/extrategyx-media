"""Video #24: ¿Por qué tu negocio no sale en Google Maps? (Perfil de Negocio de Google). Uso: python3 video24.py plan|sheet|render ...
Fuente: Google, Ayuda del Perfil de Negocio (support.google.com/business/answer/10515606): con un Perfil de Negocio completo en
Búsqueda y Maps, los clientes tienen 2,7 veces más probabilidad de considerar el negocio confiable y 70 % más probabilidad de visitarlo
(y 50 % más de considerar comprarle). El perfil es gratis.
Mejora visual vs #23: **mapa en perspectiva 3D** (vista cenital inclinada con transformación de perspectiva, que se desliza y se
acerca poco a poco) con **pines que caen con sombra que se encoge y onda al aterrizar**; los pines quedan de pie sobre el mapa
inclinado. Perfil que se llena casilla a casilla con barra 0→100 %, contador 1,0→2,7x, personas que entran a la tienda con
contador +70 %, **reja metálica que baja** sobre la tienda (con sacudida) y buscador que escribe letra a letra.
Final = mismo mapa del inicio con el "?" (loop). Se mantiene el whip pan del #22. No se dibuja el logo de Google (solo texto)."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag  # noqa
from video22 import store, whip, ptag, check, xmark  # noqa
import video8 as V8

PIN_COLS = [(230, 57, 70), (60, 160, 240), (90, 200, 120), (255, 150, 60), (180, 110, 240), (240, 110, 160)]

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

# ---------- mapa en perspectiva ----------
MS = 1600
def _build_map():
    m = Image.new("RGBA", (MS, MS), (24, 40, 100, 255)); d = ImageDraw.Draw(m)
    # manzanas
    for i in range(0, MS, 200):
        for j in range(0, MS, 200):
            k = (i // 200 * 7 + j // 200 * 3) % 9
            col = (34, 96, 92) if k == 0 else (40, 58, 128) if k % 2 else (46, 66, 140)
            d.rounded_rectangle((i + 22, j + 22, i + 178, j + 178), radius=14, fill=col + (255,))
            if k in (3, 5):  # edificios dentro
                d.rectangle((i + 50, j + 50, i + 110, j + 120), fill=(60, 82, 160, 255))
    # río
    pts = [(x, 1000 + 140 * math.sin(x / 260)) for x in range(-20, MS + 40, 40)]
    d.line(pts, fill=(40, 120, 210, 255), width=70, joint="curve")
    # avenidas
    for x in range(0, MS + 1, 200): d.line((x, 0, x, MS), fill=(90, 116, 190, 255), width=16)
    for y in range(0, MS + 1, 200): d.line((0, y, MS, y), fill=(90, 116, 190, 255), width=16)
    d.line((0, 0, MS, MS * 0.7), fill=(255, 210, 63, 255), width=26)  # avenida principal
    return m
MAP = _build_map()

def _coeffs(src, dst):
    """Coeficientes de homografía que llevan puntos dst -> src (formato de PIL)."""
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float))

def _apply(c, x, y):
    den = c[6] * x + c[7] * y + 1
    return (c[0] * x + c[1] * y + c[2]) / den, (c[3] * x + c[4] * y + c[5]) / den

DST = [(190, 0), (890, 0), (1330, 1), (-250, 1)]  # se escala con top/bottom

class Cam:
    """Cámara sobre el mapa: ventana (cx, cy, half) -> trapecio entre y_top y y_bot."""
    def __init__(self, cx, cy, half, y_top=960, y_bot=1920):
        self.src = [(cx - half, cy - half), (cx + half, cy - half), (cx + half, cy + half), (cx - half, cy + half)]
        self.dst = [(DST[0][0], y_top), (DST[1][0], y_top), (DST[2][0], y_bot), (DST[3][0], y_bot)]
        self.inv = _coeffs(self.src, self.dst)   # dst -> src
        self.fwd = _coeffs(self.dst, self.src)   # src -> dst
        self.y_top, self.y_bot = y_top, y_bot
    def draw(self, img):
        warped = MAP.transform(img.size, Image.PERSPECTIVE, tuple(self.inv), Image.BICUBIC, fillcolor=(0, 0, 0, 0))
        # desvanecer el horizonte
        mask = Image.new("L", (1, img.size[1]), 0)
        for y in range(img.size[1]):
            mask.putpixel((0, y), int(255 * clamp((y - self.y_top) / 160)))
        mask = mask.resize(img.size)
        a = np.minimum(np.asarray(warped.getchannel("A")), np.asarray(mask))
        warped.putalpha(Image.fromarray(a))
        img.alpha_composite(warped)
    def pt(self, x, y): return _apply(self.fwd, x, y)
    def scale_at(self, y):  # tamaño aparente según profundidad
        return lerp(0.55, 1.15, clamp((y - self.y_top) / (self.y_bot - self.y_top)))

def pin(img, x, y, s, col, drop=1.0, t=0.0, label=None, ring=0.0):
    """Pin de mapa que cae (drop 0→1) con sombra que se encoge y onda al aterrizar."""
    d = ImageDraw.Draw(img)
    hgt = (1 - ease_out(clamp(drop))) * 700 * s
    sh = 0.35 + 0.65 * clamp(drop)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse((x - 40 * s * sh, y - 12 * s * sh, x + 40 * s * sh, y + 12 * s * sh), fill=(0, 0, 0, int(110 * sh)))
    if 0 < ring < 1:
        r = 40 * s + 160 * s * ring
        ld.ellipse((x - r, y - r * 0.32, x + r, y + r * 0.32), outline=col + (int(230 * (1 - ring)),), width=max(3, int(8 * s)))
    img.alpha_composite(lay)
    if drop <= 0: return
    yy = y - hgt; R0 = 48 * s
    d.polygon([(x - R0 * 0.82, yy - R0 * 1.45), (x + R0 * 0.82, yy - R0 * 1.45), (x, yy)], fill=col + (255,))
    d.ellipse((x - R0, yy - R0 * 2.55, x + R0, yy - R0 * 0.55), fill=col + (255,), outline=(255, 255, 255, 255), width=max(2, int(5 * s)))
    d.ellipse((x - R0 * 0.38, yy - R0 * 1.93, x + R0 * 0.38, yy - R0 * 1.17), fill=(255, 255, 255, 255))
    if label:
        text_c(img, label, x, yy - R0 * 3.2, int(40 * s) + 1, WHITE, 5, NAVY)

def drop_at(t, t0, dur=0.45):
    u = clamp((t - t0) / dur)
    if u >= 1:  # rebote pequeño al aterrizar
        b = math.exp(-(t - t0 - dur) * 9) * math.sin((t - t0 - dur) * 30) * 0.05
        return 1 - abs(b)
    return u * u

OTHERS = [(560, 520), (900, 600), (700, 860), (1060, 900), (520, 1060), (980, 1180)]
HOME = (800, 780)

def map_scene(img, t, cam, t_pins=-9.0, home_drop=None, q_mark=True):
    cam.draw(img)
    pts = []
    for k, (mx, my) in enumerate(OTHERS):
        x, y = cam.pt(mx, my)
        pts.append((y, k, x))
    for y, k, x in sorted(pts):
        s = cam.scale_at(y) * 0.95
        dp = 1.0 if t_pins < -5 else drop_at(t, t_pins + k * 0.12)
        ring = clamp((t - t_pins - k * 0.12 - 0.45) / 0.5) if t_pins > -5 else 0
        pin(img, x, y + 4 * math.sin(t * 3 + k), s, PIN_COLS[k % 6], dp, t, ring=ring)
    hx, hy = cam.pt(*HOME); s = cam.scale_at(hy)
    if q_mark and (home_drop is None or home_drop < 0.05):
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        pr = 1 + 0.12 * math.sin(t * 6)
        r = 70 * s * pr
        ld.ellipse((hx - r, hy - r * 0.45, hx + r, hy + r * 0.45), outline=(255, 255, 255, 200), width=6)
        img.alpha_composite(lay)
        text_c(img, "?", hx, hy - 70 * s, int(110 * s * pr) + 1, YELLOW, 7, NAVY)
    if home_drop is not None and home_drop > 0:
        pin(img, hx, hy, s * 1.45, YELLOW, home_drop, t, ring=0)
    return hx, hy, s

# ---------- piezas ----------
def phone_card(img, cx, cy, w, h):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - w / 2 - 18, cy - h / 2 - 18, cx + w / 2 + 18, cy + h / 2 + 18), radius=60, fill=(20, 24, 40, 255))
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=46, fill=(246, 248, 255, 255))
    d.rounded_rectangle((cx - 70, cy - h / 2 + 14, cx + 70, cy - h / 2 + 34), radius=10, fill=(20, 24, 40, 255))

def stars(img, x, y, n, r, q=1.0, col=YELLOW):
    d = ImageDraw.Draw(img)
    for k in range(n):
        qq = clamp(q * n - k)
        if qq <= 0: continue
        cx = x + k * r * 2.3; rr = r * clamp(ease_back(qq), 0, 1.15)
        pts = []
        for j in range(10):
            a = -math.pi / 2 + j * math.pi / 5; rad = rr if j % 2 == 0 else rr * 0.45
            pts.append((cx + math.cos(a) * rad, y + math.sin(a) * rad))
        d.polygon(pts, fill=col + (255,), outline=(200, 150, 30, 255))

def icon(d, kind, x, y, s, col):
    if kind == "foto":
        d.rounded_rectangle((x - 30 * s, y - 22 * s, x + 30 * s, y + 22 * s), radius=8, fill=col + (255,))
        d.polygon([(x - 24 * s, y + 16 * s), (x - 6 * s, y - 6 * s), (x + 8 * s, y + 8 * s), (x + 14 * s, y), (x + 24 * s, y + 16 * s)], fill=(255, 255, 255, 255))
        d.ellipse((x + 8 * s, y - 16 * s, x + 18 * s, y - 6 * s), fill=YELLOW + (255,))
    elif kind == "hora":
        d.ellipse((x - 26 * s, y - 26 * s, x + 26 * s, y + 26 * s), fill=col + (255,))
        d.line((x, y, x, y - 16 * s), fill=WHITE + (255,), width=5); d.line((x, y, x + 12 * s, y + 6 * s), fill=WHITE + (255,), width=5)
    elif kind == "tel":
        d.rounded_rectangle((x - 16 * s, y - 28 * s, x + 16 * s, y + 28 * s), radius=6, fill=col + (255,))
        d.rectangle((x - 10 * s, y - 20 * s, x + 10 * s, y + 14 * s), fill=WHITE + (255,))
    else:  # dirección
        d.ellipse((x - 20 * s, y - 30 * s, x + 20 * s, y + 10 * s), fill=col + (255,))
        d.polygon([(x - 16 * s, y), (x + 16 * s, y), (x, y + 30 * s)], fill=col + (255,))
        d.ellipse((x - 7 * s, y - 17 * s, x + 7 * s, y - 3 * s), fill=WHITE + (255,))

ROWS = [("foto", "Fotos"), ("hora", "Horario"), ("tel", "Teléfono"), ("dir", "Dirección")]

def profile(img, cx, cy, t, t0, step=0.22, empty=False):
    w, h = 560, 900
    phone_card(img, cx, cy, w, h)
    d = ImageDraw.Draw(img)
    top = cy - h / 2 + 60
    # foto de portada
    if empty:
        d.rounded_rectangle((cx - w / 2 + 24, top, cx + w / 2 - 24, top + 220), radius=24, fill=(200, 204, 215, 255))
        icon(d, "foto", cx, top + 110, 1.8, (160, 165, 180))
        d.line((cx - 70, top + 60, cx + 70, top + 160), fill=RED + (255,), width=10)
    else:
        d.rounded_rectangle((cx - w / 2 + 24, top, cx + w / 2 - 24, top + 220), radius=24, fill=(120, 190, 250, 255))
        store(img, cx, top + 210, 0.42, t, big=False)
    d.text((cx - w / 2 + 40, top + 250), "TU NEGOCIO", font=font(48), fill=NAVY + (255,))
    stars(img, cx - w / 2 + 62, top + 345, 5, 22, 0 if empty else clamp((t - t0) / 0.6), (200, 204, 215) if empty else YELLOW)
    for k, (kind, lab) in enumerate(ROWS):
        y = top + 430 + k * 92
        d.line((cx - w / 2 + 30, y - 42, cx + w / 2 - 30, y - 42), fill=(220, 224, 235, 255), width=2)
        icon(d, kind, cx - w / 2 + 75, y, 1.0, (160, 165, 180) if empty else BLUE)
        d.text((cx - w / 2 + 130, y), lab, font=font(40), fill=((150, 155, 170) if empty else NAVY) + (255,), anchor="lm")
        if empty:
            xmark(img, cx + w / 2 - 70, y, 24, pop(t, t0 + k * step))
        else:
            check(img, cx + w / 2 - 70, y, 30, pop(t, t0 + k * step))
    return top

def shutter(img, x0, y0, x1, y1, p):
    """Reja metálica enrollable que baja (p 0→1)."""
    if p <= 0: return
    d = ImageDraw.Draw(img); yb = lerp(y0, y1, clamp(p))
    d.rectangle((x0 - 14, y0 - 40, x1 + 14, y0), fill=(110, 116, 135, 255), outline=NAVY + (255,), width=4)
    d.rectangle((x0, y0, x1, yb), fill=(150, 156, 172, 255))
    y = y0 + 6
    while y < yb - 4:
        d.line((x0, y, x1, y), fill=(115, 120, 140, 255), width=6); y += 26
    d.rectangle((x0, yb - 18, x1, yb), fill=(95, 100, 120, 255))
    d.rounded_rectangle(((x0 + x1) / 2 - 40, yb - 16, (x0 + x1) / 2 + 40, yb - 4), radius=5, fill=(60, 64, 80, 255))

def shake(img, t, t0, amp=26, dur=0.35):
    u = (t - t0) / dur
    if u < 0 or u > 1: return img
    dx = int(amp * (1 - u) * math.sin(u * 40)); dy = int(amp * 0.6 * (1 - u) * math.cos(u * 33))
    a = np.roll(np.roll(np.asarray(img), dx, axis=1), dy, axis=0)
    img.paste(Image.fromarray(a, "RGBA")); return img

def search_bar(img, cx, cy, w, txt, n, t):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((cx - w / 2, cy - 70, cx + w / 2, cy + 70), radius=70, fill=(255, 255, 255, 255), outline=(200, 210, 235, 255), width=4)
    d.ellipse((cx - w / 2 + 40, cy - 30, cx - w / 2 + 92, cy + 22), outline=BLUE + (255,), width=8)
    d.line((cx - w / 2 + 84, cy + 16, cx - w / 2 + 106, cy + 38), fill=BLUE + (255,), width=10)
    s = txt[:n]
    d.text((cx - w / 2 + 130, cy), s, font=font(54), fill=NAVY + (255,), anchor="lm")
    if int(t * 3) % 2 == 0:
        x = cx - w / 2 + 134 + font(54).getlength(s)
        d.rectangle((x, cy - 34, x + 6, cy + 34), fill=BLUE + (255,))

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, False)
    cam = Cam(800 - 40 * t, 820 - 30 * t, 560 - 18 * t)
    map_scene(img, t, cam)
    headline(img, "¿NO SALES EN", "GOOGLE MAPS?", t, y=700)
    V.draw_princesa(img, 230, 1645, 0.6)

def S_you(t, D, img):
    bg19(img, t, False)
    c2 = 1.56; c3 = 2.45
    cam = Cam(800, 800, 470 - 25 * t, y_top=1000)
    hx, hy, s = map_scene(img, t, cam, home_drop=drop_at(t, c2 - 0.25, 0.4))
    if t > c2 - 0.25 + 0.4:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        r = 60 + 320 * clamp((t - c2 - 0.15) / 0.6)
        ld.ellipse((hx - r, hy - r * 0.35, hx + r, hy + r * 0.35), outline=YELLOW + (int(255 * (1 - clamp((t - c2 - 0.15) / 0.6))),), width=10)
        img.alpha_composite(lay)
    if t < c3:
        paste_rot(img, tag("TÚ LO PONES", pop(t, c2), YELLOW, NAVY, fs=70), W / 2, 870, -3)
    else:
        paste_rot(img, tag("GRATIS  $0", pop(t, c3), GREEN, fs=84), W / 2, 870, 3)

def S_profile(t, D, img):
    bg19(img, t, True, (140, 255, 200))
    top = profile(img, 470, 1330, t, 0.15, step=0.2)
    p = ease_out(clamp((t - 0.15) / 1.0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((170, 700, 770, 750), radius=25, fill=(40, 50, 110, 255))
    d.rounded_rectangle((170, 700, 170 + 600 * p, 750), radius=25, fill=GREEN + (255,))
    text_c(img, "PERFIL %d%%" % round(100 * p), 470, 805, 54, WHITE, 5, NAVY)

def S_trust(t, D, img):
    bg19(img, t, True, (255, 220, 120))
    c2, c3 = 0.86, 3.28
    d = ImageDraw.Draw(img)
    # dos barras: sin perfil (1x) vs completo (2,7x)
    p = ease_out(clamp((t - c2) / 1.6))
    base = 1700
    d.rounded_rectangle((140, base - 200, 400, base), radius=18, fill=(120, 140, 200, 255), outline=WHITE + (255,), width=5)
    text_c(img, "1x", 270, base - 260, 80, WHITE, 6, NAVY)
    text_c(img, "SIN PERFIL", 270, base + 55, 40, WHITE, 5, NAVY)
    hh = 200 + 340 * p
    d.rounded_rectangle((470, base - hh, 730, base), radius=18, fill=YELLOW + (255,), outline=WHITE + (255,), width=5)
    val = 1.0 + 1.7 * p
    text_c(img, ("%.1fx" % val).replace(".", ","), 600, base - hh - 80, 110, YELLOW, 8, NAVY)
    text_c(img, "COMPLETO", 600, base + 55, 40, WHITE, 5, NAVY)
    if p >= 0.99:
        for k in range(8):  # destellos
            a = k / 8 * 2 * math.pi + t * 2; r = 150 + 30 * math.sin(t * 8 + k)
            d.line((600 + math.cos(a) * r * 0.6, base - hh - 80 + math.sin(a) * r * 0.6, 600 + math.cos(a) * r, base - hh - 80 + math.sin(a) * r), fill=(255, 240, 160, 230), width=8)
    # escudo de confianza
    q = pop(t, 0.1)
    if q > 0:
        sx, sy, sr = 520, 880, 110 * q
        d.polygon([(sx - sr, sy - sr * 0.8), (sx, sy - sr * 1.1), (sx + sr, sy - sr * 0.8), (sx + sr * 0.85, sy + sr * 0.3), (sx, sy + sr * 1.1), (sx - sr * 0.85, sy + sr * 0.3)], fill=GREEN + (255,), outline=WHITE + (255,))
        d.line((sx - sr * 0.4, sy, sx - sr * 0.08, sy + sr * 0.35, sx + sr * 0.45, sy - sr * 0.35), fill=WHITE + (255,), width=int(18 * q) + 1, joint="curve")
    if t > c3: paste_rot(img, tag("CONFIABLE", pop(t, c3), GREEN, fs=56), 270, 1250, -4)

def S_visit(t, D, img):
    bg19(img, t, True, (140, 255, 170))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1620, W, H), fill=(60, 66, 100, 255)); d.rectangle((0, 1610, W, 1630), fill=(170, 175, 190, 255))
    store(img, 470, 1620, 0.95, t, big=False)
    pin(img, 470, 1290 - 10 * abs(math.sin(t * 4)), 1.2, YELLOW, 1.0, t)
    n_in = 0
    for k in range(7):  # personas que llegan y entran por la puerta
        t0 = 0.1 + k * 0.32; u = clamp((t - t0) / 0.9)
        if u <= 0: continue
        side = -1 if k % 2 == 0 else 1
        x = lerp(470 + side * 620, 470, ease_out(u)); y = 1600 + 6 * abs(math.sin(t * 12 + k))
        if u >= 1: n_in += 1; continue
        person_icon(img, x, y - 60, 1.3, PIN_COLS[k % 6])
    val = round(70 * ease_out(clamp(t / 2.2)))
    paste_rot(img, tag("+%d%%" % val, pop(t, 0.05), YELLOW, NAVY, fs=110), W / 2, 900, -3)
    text_c(img, "VISITAS", W / 2, 1060, int(52 * pop(t, 0.2)) + 1, WHITE, 5, NAVY)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3, c4 = 0.84, 2.78, 3.82
    if t < c2:
        burst(img, W / 2, 1150, 0.95 * pop(t, 0.0, m=1.15), t, "¡Y LO PEOR!", YELLOW, RED)
        return
    if t < c3:
        profile(img, 470, 1330, t, c2 + 0.3, step=0.25, empty=True)
        return
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1640, W, H), fill=(60, 66, 100, 255))
    store(img, 470, 1640, 1.2, t, big=False)
    p = ease_out(clamp((t - c4 + 0.15) / 0.5))
    shutter(img, 470 - 228, 1640 - 300, 470 + 228, 1640, p)
    if p >= 1:
        paste_rot(img, tag("CERRADO", pop(t, c4 + 0.35), RED, fs=70), 470, 1180, -6)
    shake(img, t, c4 + 0.35)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2, c3 = 1.28, 2.12
    q = pop(t, 0.0)
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1000, int(84 * q) + 1, WHITE, 7, NAVY)
        store(img, W / 2 - 60, 1600, 0.9, t, big=False)
        return
    n = int(clamp((t - c2) / 0.7) * 10)
    search_bar(img, 520, 900, 880, "tu negocio", n, t)
    cam = Cam(800, 800, 420, y_top=1080)
    map_scene(img, t, cam, t_pins=c3, home_drop=drop_at(t, c3 + 0.55, 0.4))

def S_end(t, D, img):
    bg19(img, t, False)
    cam = Cam(800 - 40 * (D - t), 820 - 30 * (D - t), 560 - 18 * min(D - t, 2))
    map_scene(img, t, cam)
    V.draw_princesa(img, 210, 1450, 0.58)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿YA SALES EN EL MAPA?", W / 2, 700, int(76 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); whip(img, t, direction=direction)
    return g

from segs24 import SEGS, FIRST  # noqa: E402
_raw = {"maps_hook": S_hook, "you": S_you, "profile": S_profile, "trust": S_trust, "visit": S_visit, "peor": S_peor,
        "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "maps_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"maps_hook", "trust", "peor"})
    V.MAIN = {"maps_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
