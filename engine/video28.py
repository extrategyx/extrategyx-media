"""Video #28: ¿Por qué tus clientes te dejan en visto? Uso: python3 video28.py plan|sheet|render ...
Fuente: Oldroyd, McElheran y Elkington (2011), "The Short Life of Online Sales Leads", Harvard Business Review 89(3): 1,25 millones de
contactos de 42 empresas de EE. UU.; quien intentó contactar en la primera hora tuvo casi 7 veces más probabilidad de una conversación
útil con quien decide que quien lo intentó una hora después. Auditoría aparte: de 2.241 empresas, el 23 % nunca respondió.
Mejora visual vs #27: **celular en 3D real** (`phone3d()`: proyección en perspectiva con canto, sombra y reflejo que se mueve) con un chat
vivo adentro (burbujas con resorte, chulitos azules, «escribiendo…»). Además: túnel de mensajes hacia la cámara y cielo que pasa de día a
noche detrás del reloj. Estrena el fondo del bloque #28–#36 (azul petróleo). Sin logos."""
import math, sys, random
from PIL import Image, ImageDraw
import numpy as np
import render as R
import render2 as V
from scenes import *
from video3 import paw
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, burst  # noqa
from video19 import tag  # noqa
from video22 import store, whip, xmark, check  # noqa
from video24 import shake, _coeffs  # noqa
import video8 as V8

TICK = (36, 150, 245)
TEAL = (30, 170, 190)
INK = (26, 34, 60)

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)
def spring(t, t0):
    """Resorte amortiguado: pasa de 0 a 1 con dos rebotes."""
    x = t - t0
    return 0.0 if x <= 0 else max(0.0, 1 - math.exp(-8 * x) * math.cos(19 * x))

def put(img, lay, x, y):
    x, y = int(x), int(y); sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(lay.width, img.width - x), min(lay.height, img.height - y)
    if ex > sx and ey > sy: img.alpha_composite(lay.crop((sx, sy, ex, ey)), (x + sx, y + sy))

def bg28(img, t, rays_on=True, col=(60, 190, 215)):
    """Bloque #28–#36: azul noche con un toque petróleo (cambio sutil cada 9 videos)."""
    if rays_on: rays(img, W / 2, 1150, 16, t * 0.15, (40, 130, 200), 45)
    glow(img, W / 2, 1150, 600, col, 95); particles(img, t); img.putalpha(255)   # sin puntos negros

# ---------- chat ----------
def ticks(d, x, y, s, col, n=2):
    for k in range(n):
        o = k * 13 * s
        d.line((x + o, y, x + o + 9 * s, y + 10 * s, x + o + 27 * s, y - 13 * s), fill=col + (255,), width=max(2, int(5 * s)), joint="curve")

_B = {}
def bubble(txt, mine, hour="", tk=0, fs=40):
    """Burbuja de chat. tk: 0 sin chulitos, 1 gris, 2 azul. txt puede ser '…k' (escribiendo, fase k) o '#paw'."""
    key = (txt, mine, hour, tk, fs)
    if key in _B: return _B[key]
    f = font(fs); typing = txt.startswith("…"); lines = [""] if typing or txt == "#paw" else txt.split("\n")
    tw = 120 if typing else (150 if txt == "#paw" else max(f.getlength(l) for l in lines))
    extra = font(26).getlength(hour) + (60 if tk else 10) if hour else 0
    w = int(max(tw, extra) + 56); h = int(len(lines) * fs * 1.22 + 34 + (34 if hour else 0)) + (70 if txt == "#paw" else 0) + (10 if typing else 0)
    im = Image.new("RGBA", (w + 34, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0 = 4 if mine else 24
    col = (206, 232, 255) if mine else WHITE
    d.rounded_rectangle((x0 + 3, 8, x0 + w + 3, h + 10), radius=30, fill=(20, 40, 80, 40)); d.rounded_rectangle((x0, 2, x0 + w, h + 4), radius=30, fill=col + (255,))
    tx = x0 + w - 6 if mine else x0 + 6
    d.polygon([(tx, h - 34), (tx + (28 if mine else -28), h + 4), (tx - (44 if mine else -44), h + 4)], fill=col + (255,))
    if typing:
        ph = int(txt[1:])
        for k in range(3):
            q = 7 * math.sin(ph / 12 * 2 * math.pi - k * 0.9); cx = x0 + w / 2 + (k - 1) * 36
            d.ellipse((cx - 11, h / 2 - 8 - q, cx + 11, h / 2 + 14 - q), fill=(110, 130, 165, 255))
    elif txt == "#paw": paw(im, x0 + w / 2, 72, 0.72, PINK)
    else:
        for k, l in enumerate(lines): d.text((x0 + 28, 14 + k * fs * 1.22), l, font=f, fill=INK + (255,))
    if hour:
        hx = x0 + w - 24 - font(26).getlength(hour) - (54 if tk else 0); d.text((hx, h - 38), hour, font=font(26), fill=(105, 122, 155, 255))
        if tk: ticks(d, x0 + w - 68, h - 20, 1.0, TICK if tk == 2 else (150, 160, 180))
    _B[key] = im; return im

PW, PH = 600, 1120
def chat(t, msgs, name="Cliente", status="en línea", scroll=0.0, av=PINK, fs=48):
    """Pantalla del celular. msgs: (t0, mine, texto, hora, tk) apiladas de arriba a abajo; cada una entra con resorte."""
    im = Image.new("RGBA", (PW, PH), (226, 236, 246, 255)); d = ImageDraw.Draw(im)
    for k in range(40):  # textura suave
        x, y = (k * 137) % PW, (k * 211) % PH; d.ellipse((x, y, x + 12, y + 12), fill=(214, 226, 240, 255))
    y = 190 - scroll
    for (t0, mine, txt, hour, tk) in msgs:
        b = bubble(txt, mine, hour, tk, fs); q = spring(t, t0)
        if q > 0.03:
            bb = b if 0.995 < q < 1.005 else b.resize((max(2, int(b.width * q)), max(2, int(b.height * q))), Image.BILINEAR)
            put(im, bb, (PW - 14 - bb.width) if mine else 14, y + b.height - bb.height)
        y += (b.height + 16) * clamp((t - t0) / 0.18 + (1 if t0 < 0 else 0))
    d.rectangle((0, 0, PW, 160), fill=TEAL + (255,)); d.ellipse((34, 52, 124, 142), fill=WHITE + (255,)); d.ellipse((62, 64, 96, 98), fill=av + (255,)); d.pieslice((46, 98, 112, 170), 180, 360, fill=av + (255,))
    d.text((146, 48), name, font=font(44), fill=WHITE); d.text((146, 102), status, font=font(28), fill=(214, 246, 250))
    d.rounded_rectangle((18, PH - 96, PW - 112, PH - 20), radius=38, fill=WHITE + (255,)); d.text((46, PH - 80), "Mensaje", font=font(32), fill=(160, 172, 195))
    d.ellipse((PW - 96, PH - 98, PW - 16, PH - 18), fill=TEAL + (255,)); d.polygon([(PW - 70, PH - 78), (PW - 34, PH - 58), (PW - 70, PH - 38)], fill=WHITE + (255,))
    return im

def phone3d(img, screen, cx, cy, s, yaw=0.0, pitch=0.0, roll=0.0, sheen=None, dim=0.0):
    """Celular en perspectiva real: yaw/pitch/roll en grados. Canto metálico, sombra y reflejo que recorre el vidrio."""
    B = 22; w, h = PW + 2 * B, PH + 2 * B
    face = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(face)
    d.rounded_rectangle((4, 4, w + 3, h + 3), radius=84, fill=(14, 18, 34, 255), outline=(96, 112, 150, 255), width=5)
    m = Image.new("L", (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=62, fill=255)
    scr = screen.copy()
    if sheen is not None:
        sh = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh); x = lerp(-700, PW + 500, sheen % 1)
        sd.polygon([(x, 0), (x + 170, 0), (x - 230, PH), (x - 400, PH)], fill=(255, 255, 255, 46)); sd.polygon([(x + 210, 0), (x + 250, 0), (x - 150, PH), (x - 190, PH)], fill=(255, 255, 255, 36)); scr.alpha_composite(sh)
    if dim > 0: scr.alpha_composite(Image.new("RGBA", (PW, PH), (16, 20, 38, int(255 * dim))))
    face.paste(scr, (4 + B, 4 + B), m); d.rounded_rectangle((w / 2 - 70, 4 + B + 12, w / 2 + 78, 4 + B + 40), radius=14, fill=(14, 18, 34, 255))
    ya, pi_, ro = (math.radians(v) for v in (yaw, pitch, roll)); F = 2300
    def proj(x, y, z):
        x, z = x * math.cos(ya) + z * math.sin(ya), -x * math.sin(ya) + z * math.cos(ya)
        y, z = y * math.cos(pi_) - z * math.sin(pi_), y * math.sin(pi_) + z * math.cos(pi_)
        x, y = x * math.cos(ro) - y * math.sin(ro), x * math.sin(ro) + y * math.cos(ro)
        k = F / (F + z) * s; return cx + x * k, cy + y * k
    hw, hh = face.width / 2, face.height / 2; cs = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]; src = [(0, 0), (face.width, 0), (face.width, face.height), (0, face.height)]
    def warp(lay, z, ox=0, oy=0):
        q = [proj(x, y, z) for x, y in cs]; q = [(a + ox, b + oy) for a, b in q]
        x0, y0 = int(min(p[0] for p in q)) - 2, int(min(p[1] for p in q)) - 2; x1, y1 = int(max(p[0] for p in q)) + 3, int(max(p[1] for p in q)) + 3
        c = _coeffs(src, [(a - x0, b - y0) for a, b in q]); put(img, lay.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, c, Image.BICUBIC), x0, y0)
    al = face.getchannel("A"); solid = lambda c, a=1.0: Image.merge("RGBA", [Image.new("L", face.size, v) for v in c] + [al.point(lambda v: int(v * a))])
    warp(solid((0, 0, 0), .28), 60, 26, 40)
    n = max(3, int(54 * s * max(abs(math.sin(ya)), abs(math.sin(pi_))) / 1.5))
    for k in range(n, 0, -1):
        u = k / n; g = int(lerp(150, 70, u)); warp(solid((g, g + 12, g + 40)), 54 * u)
    warp(face, 0)

MSG_HOOK = [(-9, False, "Hola, ¿cuánto vale?", "10:02 a. m.", 0), (-9, False, "¿Sigues ahí?", "10:40 a. m.", 0), (-9, True, "Perdón la demora.\nVale $50.000", "4:47 p. m.", 2)]
def visto_phone(img, t, cx=590, cy=1440, s=0.86, extra=(), status="visto 4:48 p. m."):
    phone3d(img, chat(t, MSG_HOOK + list(extra), status=status), cx, cy + 8 * math.sin(t * 3), s, 24 * math.cos(t * 1.5 + .3), 7 * math.sin(t * 1.9), 3 * math.sin(t * 1.3), sheen=t * .45 + .25)

def big_ticks(img, cx, cy, s, ang):
    lay = Image.new("RGBA", (int(330 * s) + 4, int(230 * s) + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for col, w in (((255, 255, 255), 58), (TICK, 34)):
        for k in (0, 1):
            o = 82 * k; p = [(s * (45 + o), s * 125), (s * (92 + o), s * 178), (s * (190 + o), s * 52)]
            d.line(p, fill=col + (255,), width=int(w * s), joint="curve")
            for x, y in (p[0], p[2]): d.ellipse((x - w * s / 2, y - w * s / 2, x + w * s / 2, y + w * s / 2), fill=col + (255,))
    paste_rot(img, lay, cx, cy, ang)

# ---------- escenas ----------
def S_hook(t, D, img):
    bg28(img, t, True)
    visto_phone(img, t)
    q = 1.0 + 0.16 * abs(math.sin(t * 4.2)); big_ticks(img, 850, 1660, 1.15 * q, 8 * math.sin(t * 5))
    headline(img, "¿POR QUÉ TE", "DEJAN EN VISTO?", t, y=690)
    V.draw_princesa(img, 190, 1650, 0.5)

def clockface(img, cx, cy, r, mins, col=YELLOW, arc=None, txt=None):
    """Reloj de pared: mins = minutos transcurridos desde las 10. arc = (minutos, color) marca la zona recorrida."""
    d = ImageDraw.Draw(img)
    sh = Image.new("RGBA", (int(2 * r + 60), int(2 * r + 60)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((30, 30, 2 * r + 30, 2 * r + 30), fill=(0, 0, 0, 80)); put(img, sh, cx - r - 20, cy - r - 4); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE + (255,), outline=col + (255,), width=int(r * .1))
    if arc and arc[0] > 0: d.pieslice((cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8), -90, -90 + min(360, arc[0] * 6), fill=tuple(int(lerp(255, c, .55)) for c in arc[1]) + (255,))
    for k in range(12):
        a = math.radians(k * 30); d.line((cx + math.cos(a) * r * .7, cy + math.sin(a) * r * .7, cx + math.cos(a) * r * .83, cy + math.sin(a) * r * .83), fill=NAVY + (255,), width=max(3, int(r * .04)))
    for ang, L, w in ((300 + mins * .5, .45, .085), (mins * 6, .68, .055)):
        a = math.radians(ang - 90); x, y = cx + math.cos(a) * r * L, cy + math.sin(a) * r * L; d.line((cx, cy, x, y), fill=NAVY + (255,), width=int(r * w) + 1); e = r * w / 2; d.ellipse((x - e, y - e, x + e, y + e), fill=NAVY + (255,))
    d.ellipse((cx - r * .08, cy - r * .08, cx + r * .08, cy + r * .08), fill=RED + (255,))

def S_delay(t, D, img):
    c2 = at("la", "delay") - .12
    if t < c2:
        bg28(img, t, True, (255, 190, 90)); V.draw_princesa(img, 300, 1600, 0.7)
        a = 10 * math.sin(t * 6); paste_rot(img, price_tag("$50.000", 0.98 * max(.6, pop(t, 0)), fs=118, w=680), 650, 1150, a)
        if t > .55: xmark(img, 670, 1170, 190, pop(t, .55)); shake(img, t, .62, 18)
        return
    u = clamp((t - c2) / 1.15); e = u * u * (3 - 2 * u)   # cielo: el día se vuelve noche detrás del reloj
    day, dusk, night = np.array([86, 170, 235]), np.array([240, 130, 90]), np.array([16, 26, 74]); c = day + (dusk - day) * clamp(e * 2) if e < .5 else dusk + (night - dusk) * clamp(e * 2 - 1)
    sky = vgrad(tuple(int(v * .55) for v in c), tuple(int(v) for v in c)).convert("RGBA"); img.paste(sky, (0, 0)); d = ImageDraw.Draw(img)
    for k in range(40):
        if e > .6: r = 2 + k % 3; x, y = (k * 271) % W, 600 + (k * 173) % 800; d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230, int(255 * clamp((e - .6) / .3))))
    a = math.pi * (1 - clamp(e / .62)); sx, sy = W / 2 + 470 * math.cos(a), 1500 - 720 * math.sin(a); glow(img, int(sx), int(sy), 220, (255, 220, 110), 150)
    if e < .62: ImageDraw.Draw(img).ellipse((sx - 80, sy - 80, sx + 80, sy + 80), fill=YELLOW + (255,))
    if e > .5:
        k = clamp((e - .5) / .5); mx, my = lerp(1180, 955, k), lerp(1350, 1010, k); d = ImageDraw.Draw(img); d.ellipse((mx - 74, my - 74, mx + 74, my + 74), fill=(245, 245, 225, 255)); d.ellipse((mx - 34, my - 88, mx + 100, my + 46), fill=tuple(int(v * .75) for v in c) + (255,))
    d = ImageDraw.Draw(img); d.rectangle((0, 1780, W, H), fill=(18, 34, 64, 255))
    clockface(img, W / 2, 1270, 330, 405 * e, RED)
    hrs = int(405 * e) // 60
    paste_rot(img, tag("%d HORA%s DESPUÉS" % (max(1, hrs), "" if hrs < 2 else "S"), max(.7, pop(t, c2)), RED, fs=84), W / 2, 820, -3)
    V.draw_princesa(img, 860, 1690, 0.45)

_TUN = [(random.Random(k).uniform(0, 2 * math.pi), random.Random(k + 99).uniform(.35, 1.0), k / 110, k % 4) for k in range(110)]
_MB = {}
def mini(col, w, side):
    key = (col, int(w / 6), side)
    if key not in _MB:
        w = key[1] * 6 + 8; h = int(w * .62); im = Image.new("RGBA", (w + 4, int(h * 1.3) + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((2, 2, w, h), radius=int(h * .34) + 1, fill=col + (255,)); x = w * (.2 if side else .8); d.polygon([(x - w * .12, h - 2), (x + w * .12, h - 2), (x + (-.12 if side else .12) * w, h * 1.28)], fill=col + (255,))
        for k in range(2): d.rounded_rectangle((w * .18, h * (.28 + .24 * k), w * (.82 - .22 * k), h * (.4 + .24 * k)), radius=max(1, int(h * .05)), fill=(255, 255, 255, 235) if col != WHITE else (170, 190, 215, 255))
        _MB[key] = im
    return _MB[key]

def S_study(t, D, img):
    c2, c3 = at("un", "study"), at("lo", "study")
    bg28(img, t, True); cx, cy = W / 2, 1270; L = []
    for a, r, z0, c in _TUN:   # túnel: mensajes que vienen hacia la cámara
        z = (z0 - t * .55) % 1.0; k = 1 / (0.12 + 1.9 * z); L.append((z, cx + math.cos(a + t * .15) * 330 * r * k, cy + math.sin(a + t * .15) * 380 * r * k, 62 * k, c))
    for z, x, y, w, c in sorted(L, reverse=True):
        if y < 620 + w * .5 or w < 12: continue
        im = mini((WHITE, TEAL, YELLOW, PINK)[c], min(w, 330), c % 2); q = clamp((1 - z) / .25) * clamp(z / .06)
        if q < .98: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * q)))
        put(img, im, x - im.width / 2, y - im.height / 2)
    n = 1250000 * ease_out(clamp((t + .1) / (c2 + .75))); d = ImageDraw.Draw(img); d.rounded_rectangle((90, cy - 130, W - 90, cy + 150), radius=56, fill=(10, 22, 52, 255), outline=YELLOW + (255,), width=8)
    text_c(img, "{:,}".format(int(n)).replace(",", "."), cx, cy - 25, 150, YELLOW, 4, NAVY); text_c(img, "personas interesadas", cx, cy + 92, 52, WHITE)
    paste_rot(img, tag("42 EMPRESAS", max(.5, pop(t, 0)), BLUE, fs=80), W / 2, 880, -3)
    if t > c3 - .1: d = ImageDraw.Draw(img); q = pop(t, c3 - .1, .2); d.rounded_rectangle((70, 1480, 70 + 650, 1480 + 118), radius=30, fill=WHITE + (255,)); text_c(img, "Harvard Business Review", 395, 1520, 42, NAVY); text_c(img, "Oldroyd y otros, 2011 · EE. UU.", 395, 1568, 32, (80, 96, 130))

def chatstack(img, x, base, n, t, t0, col, w=176, step=.09):
    """Columna de burbujas que caen con resorte; n puede ser decimal (la última queda a medias)."""
    for k in range(math.ceil(n)):
        q = 1 if t0 < -5 else spring(t, t0 + step * k)
        if q <= .03: continue
        im = mini(col, w * min(1.15, q), k % 2); f = min(1, n - k)
        if f < 1: im = im.copy(); a = np.array(im); a[:, int(im.width * f):, 3] = a[:, int(im.width * f):, 3] // 5; im = Image.fromarray(a, "RGBA")
        put(img, im, x + (-16, 16)[k % 2] * (n > 1) - im.width / 2, base - 74 - k * 100 - im.height / 2)

def S_seven(t, D, img):
    c2, c3, c4, c5, c6, c7 = (at(w, "seven") for w in ("multiplica", "casi", "la", "buena", "frente", "una"))
    if t < c2:
        bg28(img, t, True, (90, 230, 160)); m = 60 * ease_out(clamp((t + .05) / (c2 * .9))); clockface(img, 450, 1290, 320, m, GREEN, arc=(m, GREEN))
        paste_rot(img, tag("ANTES DE 1 HORA", max(.6, pop(t, 0)), GREEN, fs=86), W / 2, 830, -3)
        if t > c2 * .75: check(img, 690, 1060, 92, pop(t, c2 * .75)); return
        return
    if t < c5 or t >= c6:
        back = t >= c6; bg28(img, t, True, (255, 110, 110) if back else (90, 230, 160)); d = ImageDraw.Draw(img); base = 1690
        for x, lab, c in ((285, "1.ª HORA", GREEN), (610, "2.ª HORA", RED)):
            d.rounded_rectangle((x - 145, base, x + 145, base + 84), radius=30, fill=c + (255,)); text_c(img, lab, x, base + 38, 46, WHITE)
        chatstack(img, 285, base, 6.8, t, -9 if back else c2, (66, 92, 140) if back else YELLOW); chatstack(img, 610, base, 1, t, c6 if back else c2, WHITE)
        if not back:
            if t > c3: q = pop(t, c3, .25); text_c(img, "casi x7", 705, 1180, int(158 * lerp(1.5, 1, ease_out((t - c3) / .2))) + 1, YELLOW, 14, NAVY); shake(img, t, c3 + .1, 18)
            if t > c4: paste_rot(img, tag("MÁS POSIBILIDAD", pop(t, c4), BLUE, fs=80), W / 2, 815, -3)
        else:
            y = 1240
            clockface(img, 640, y, 165, 60 + 60 * ease_out(clamp((t - c6) / .8)), RED, arc=(60 * ease_out(clamp((t - c6) / .8)), RED))
            paste_rot(img, tag("UNA HORA DESPUÉS" if t > c7 else "¿Y SI TARDAS?", pop(t, c7 if t > c7 else c6), RED, fs=80), W / 2, 815, -3)
            if t > c7 + .3: text_c(img, "solo x1", 640, 1480, int(96 * pop(t, c7 + .3)) + 1, WHITE, 8, NAVY)
        return
    bg28(img, t, True, (90, 230, 160)); u = t - c5
    ms = [(-9, False, "Hola, ¿cuánto vale?", "10:02 a. m.", 0), (.02, True, "¡Hola! $50.000\n¿Te lo envío hoy?", "10:06 a. m.", 2), (.34, False, "¡Sí, por favor!", "10:07 a. m.", 0), (.66, True, "¡Listo!", "10:08 a. m.", 2)]
    phone3d(img, chat(u, ms, status="en línea"), 440, 1420, .88, lerp(-30, -12, ease_out(u / .9)), 5, -2, sheen=u * .8)
    paste_rot(img, tag("¡CONVERSACIÓN!", pop(t, c5), GREEN, fs=84), W / 2, 800, -3)

def S_peor(t, D, img):
    c2, c3, c4 = at("¡casi", "peor"), at("empresas", "peor"), at("nunca", "peor")
    bg28(img, t, True, (255, 100, 100))
    if t < c2 - .03: burst(img, W / 2, 1180, 1.25 * max(.6, pop(t, 0.0, m=1.15)), t, "¡Y LO PEOR!", YELLOW, RED); return
    for k, (x, y) in enumerate(((235, 1120), (560, 1120), (235, 1580), (560, 1580))):
        q = pop(t, c2 + .08 * k, .25)
        if q < .05: continue
        bad = k == 3; u = t - c2 - .08 * k; ph = 0
        if not bad: ms = [(-9, False, "¿Hola?", "", 0), (.3, True, "¡Hola!", "", 0)]
        else: ms = [(-9, False, "¿Hola?", "", 0), (c3 - c2, False, "¿Alguien?", "", 0)]
        yaw = 16 * math.sin(t * 1.6 + k); dim = .55 * clamp((t - c4) / .3) if bad else 0; drop = 0; rr = 0
        if bad and t > c4: rr = -9 * ease_out((t - c4) / .3)
        phone3d(img, chat(u, ms, name="Empresa %d" % (k + 1), status="en línea" if not bad else "últ. vez ayer", av=(TEAL, YELLOW, PINK, (120, 130, 150))[k], fs=100), x, y, .36 * q, yaw, 0, rr, dim=dim)
        if bad and t > c4: xmark(img, x, y, 130, pop(t, c4))
        elif not bad and u > .5: check(img, x + 85, y + 130, 44, pop(u, .5))
    paste_rot(img, tag("NUNCA CONTESTÓ" if t > c4 else "1 DE CADA 4", pop(t, c4 if t > c4 else c2), RED, fs=84), W / 2, 800, -3)
    if t > c4: shake(img, t, c4 + .05)
    text_c(img, "23 % de 2.241 empresas de EE. UU.", 420, 1845, 36, (222, 232, 250, 255), 5, NAVY)

def toggle(img, cx, cy, s, q):
    d = ImageDraw.Draw(img); S = lambda v: v * s; col = tuple(int(lerp(a, b, q)) for a, b in zip((150, 160, 185), GREEN))
    d.rounded_rectangle((cx - S(150), cy - S(80), cx + S(150), cy + S(80)), radius=int(S(80)), fill=col + (255,), outline=WHITE + (255,), width=int(S(9))); x = cx + S(70) * (2 * q - 1); d.ellipse((x - S(62), cy - S(62), x + S(62), cy + S(62)), fill=WHITE + (255,))

def S_tip(t, D, img):
    c2, c3, c4, c5, c6 = (at(w, "tip") for w in ("Activa", "WhatsApp", "guarda", "y", "antes"))
    bg28(img, t, False, (90, 210, 225))
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 960, int(84 * max(.5, pop(t, 0.0))) + 1, WHITE, 7, NAVY); store(img, 420, 1640, 1.4, t)
        b = bubble("¿Hola?", False, "", 0, 60); q = spring(t, .2)
        if q > .05: put(img, b.resize((int(b.width * q) + 1, int(b.height * q) + 1)), 610, 1130)
        return
    if t < c4:
        u = t - c2; q = ease_out(clamp((u - .35) / .2))
        ms = [(-9, False, "Hola, ¿cuánto vale?", "9:30 p. m.", 0), (.62, True, "¡Hola! Te leímos.\nYa te vamos\na responder", "9:30 p. m.", 2)]
        phone3d(img, chat(u, ms, name="Tu negocio", status="saludo automático", av=BLUE), 350, 1450, .84, lerp(32, 14, ease_out(u)), 5, 2, sheen=u * .5)
        toggle(img, 815, 1150, .95 * pop(t, c2), q); text_c(img, "ACTIVO" if q > .5 else "APAGADO", 815, 1275, 48, GREEN if q > .5 else (200, 210, 230), 6, NAVY)
        paste_rot(img, tag("1. SALUDO", pop(t, c2), BLUE, fs=90), W / 2, 800, -3); return
    if t < c5:
        u = t - c4
        for k, (a, b) in enumerate((("/precio", "Vale $50.000"), ("/horario", "Lunes a sábado"), ("/envío", "Llega mañana"))):
            q = spring(t, c4 + .02 + .2 * k)
            if q <= .02: continue
            x = lerp(-700, 70, min(1.04, q)); y = 985 + 215 * k; d = ImageDraw.Draw(img); w = 800 if k < 2 else 660
            d.rounded_rectangle((x + 8, y + 12, x + w + 8, y + 182), radius=44, fill=(0, 0, 0, 80)); d.rounded_rectangle((x, y, x + w, y + 170), radius=44, fill=WHITE + (255,)); d.rounded_rectangle((x, y, x + 330, y + 170), radius=44, fill=(YELLOW, PINK, TEAL)[k] + (255,)); d.rectangle((x + 280, y, x + 330, y + 170), fill=(YELLOW, PINK, TEAL)[k] + (255,))
            text_c(img, a, x + 165, y + 82, 62, NAVY if k == 0 else WHITE); text_c(img, b, x + (330 + w) / 2, y + 82, 46 if k < 2 else 38, INK)
        paste_rot(img, tag("2. RESPUESTAS RÁPIDAS", pop(t, c4), YELLOW, NAVY, fs=70), W / 2, 820, -3); return
    u = t - c5; m = 60 * ease_out(clamp(u / 1.3)) * .75
    ms = [(-9, False, "Hola, ¿cuánto vale?", "10:02 a. m.", 0), (.15, True, "¡Hola, Ana!\nTe cuento…", "10:09 a. m.", 2), (.75, False, "¡Qué rápido!", "10:10 a. m.", 0)]
    phone3d(img, chat(u, ms, name="Ana", status="en línea"), 330, 1450, .84, lerp(-28, -10, ease_out(u)), 5, -2, sheen=u * .5)
    clockface(img, 800, 1170, 175, m, GREEN, arc=(m, GREEN))
    if t > c6: check(img, 925, 1030, 62, pop(t, c6))
    paste_rot(img, tag("3. ANTES DE 1 HORA" if t > c6 else "3. CONTESTA TÚ", pop(t, c6 if t > c6 else c5), GREEN, fs=78), W / 2, 800, -3)

def S_end(t, D, img):
    c2, c3, c4 = at("responder?", "end"), at("Comenta", "end"), at("y", "end")
    bg28(img, t, t < c3)
    if t < c3:
        V.draw_princesa(img, W / 2, 1620, 0.85)
        for k, (txt, col, x, y, t1) in enumerate((("¿5 MINUTOS?", GREEN, 320, 790, .02), ("¿5 HORAS?", BLUE, 740, 950, .4), ("¿MAÑANA?", RED, 330, 1110, .8))):
            if t > t1 or k == 0: paste_rot(img, tag(txt, max(.5 if k == 0 else .05, pop(t, t1)), col, fs=72), x, y + 8 * math.sin(t * 5 + k * 2), (-4, 4, -3)[k])
        return
    u = t - c3
    phone3d(img, chat(u, [(-9, True, "#paw", "10:02 a. m.", 2), (.2, False, "…%d" % (int(t * 14) % 12), "", 0) if t < c4 - .05 else (c4 - c3 - .05, False, "¡Guau!\nTe leí", "10:02 a. m.", 0)], fs=72, name="Princesa", status="escribiendo…" if t < c4 else "en línea", av=(110, 116, 125)), 590, 1330 + 8 * math.sin(t * 3), .8, 24 * math.cos(u * 1.5 + .3), 7 * math.sin(u * 1.9), 3 * math.sin(u * 1.3), sheen=u * .45 + .25)
    q = 1.0 + 0.16 * abs(math.sin(t * 4.2)); big_ticks(img, 870, 1480, .95 * q, 8 * math.sin(t * 5))
    text_c(img, "¿CUÁNTO TARDAS TÚ?", W / 2, 750, int(78 * max(.6, pop(t, c3))), YELLOW, 9, NAVY)
    V.draw_princesa(img, 200, 1430, 0.5)
    comment_pill(img, t, D, c3 / D, y=1740); text_c(img, "EXTRATEGYX", W / 2, 1885, 34, (255, 255, 255, 190))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); img.putalpha(255); whip(img, t, direction=direction)
    return g

from segs28 import SEGS, FIRST  # noqa: E402
_PLAN = None
def at(word, scene):
    """Segundo (dentro de la escena) en que se dice `word`, leído del plan: sin tiempos a mano."""
    global _PLAN
    if _PLAN is None:
        import json; _PLAN = json.load(open("plan28.json"))["segs"]
    i = [s for s, _ in SEGS].index(scene); return _PLAN[i]["chunks"][FIRST[i].index(word)] - _PLAN[i]["start"]

_raw = {"visto_hook": S_hook, "delay": S_delay, "study": S_study, "seven": S_seven, "peor": S_peor, "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "visto_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((22, 66, 126), (9, 26, 62)) for k in SCN})
    R.IMPACT.update({"visto_hook", "peor"})
    V.MAIN = {"visto_hook", "delay", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
