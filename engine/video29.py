"""Video #29: ¿Por qué la chocolatina Jet trae láminas? Uso: python3 video29.py plan|sheet|render ...
Fuentes: El Universal (24 oct 2012, cita a la gerente de Mercadeo): desde 1962 se entregaron más de 3.100 millones de láminas y más de
12 millones de álbumes. Nunes y Drèze (2006), "The Endowed Progress Effect", Journal of Consumer Research 32(4), 504-512: 300 clientes
de un lavadero de carros; tarjeta de 8 sellos vacía = 19 % la completó; tarjeta de 10 con 2 ya puestos = 34 %, con el mismo esfuerzo.
Mejora visual vs #28: **álbum 3D con hojas que se doblan al pasar** (`Book`: hoja curva por tiras en perspectiva, con sombra) y láminas
ilustradas propias con **brillo holográfico** (`sticker()`), que vuelan y se pegan. Además: alfombra infinita de láminas en perspectiva y
autolavado con rodillos. Sin logo, empaque ni láminas de la marca."""
import math, sys, random, colorsys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import render as R
import render2 as V
from scenes import *
from video3 import paw
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, burst  # noqa
from video19 import tag, gift  # noqa
from video22 import store, whip, xmark, check  # noqa
from video24 import shake, _coeffs  # noqa
from video28 import bg28, pop, spring, put  # noqa
import video8 as V8

TEAL = (30, 170, 190); CREAM = (252, 246, 228); CHOC = (112, 62, 34); CHOC_L = (150, 90, 52); INK = (26, 34, 60)

# ---------- láminas ----------
KINDS = ["mariposa", "tucan", "rana", "ballena", "cohete", "tortuga", "planeta", "pez", "colibri"]
SKY = {"mariposa": (126, 211, 140), "tucan": (255, 196, 92), "rana": (120, 200, 240), "ballena": (70, 130, 220), "cohete": (64, 52, 130),
       "tortuga": (110, 215, 205), "planeta": (40, 40, 96), "pez": (60, 170, 215), "colibri": (250, 160, 180)}
SW, SH = 300, 380
_ST = {}
def _art(kind):
    k = 2; im = Image.new("RGBA", (SW * k, SH * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda *v: tuple(x * k for x in v)
    d.rounded_rectangle(P(0, 0, SW - 1, SH - 1), radius=26 * k, fill=WHITE + (255,)); c = SKY[kind]
    d.rounded_rectangle(P(16, 16, SW - 16, SH - 62), radius=16 * k, fill=c + (255,)); lt = tuple(min(255, v + 32) for v in c)
    d.ellipse(P(60, 70, 240, 250), fill=lt + (255,))
    E = lambda x, y, rx, ry, f, o=None: d.ellipse(P(x - rx, y - ry, x + rx, y + ry), fill=f + (255,), outline=(o + (255,)) if o else None, width=4 * k)
    G = lambda pts, f: d.polygon([(x * k, y * k) for x, y in pts], fill=f + (255,))
    def eye(x, y, r=11): E(x, y, r, r, WHITE); E(x + 2, y + 1, r * .55, r * .55, INK)
    if kind == "mariposa":
        for s in (-1, 1):
            E(150 + s * 52, 128, 48, 50, (255, 122, 60), INK); E(150 + s * 42, 206, 36, 36, (255, 196, 60), INK); E(150 + s * 56, 122, 18, 20, YELLOW); E(150 + s * 42, 206, 13, 13, RED)
            d.line(P(150, 96, 150 + s * 26, 58), fill=INK + (255,), width=5 * k); E(150 + s * 26, 58, 7, 7, INK)
        d.rounded_rectangle(P(140, 92, 160, 246), radius=10 * k, fill=INK + (255,))
    elif kind == "tucan":
        d.line(P(60, 262, 250, 250), fill=(120, 76, 40, 255), width=14 * k); G([(96, 220), (70, 290), (112, 286), (130, 230)], INK); E(128, 182, 50, 74, INK); E(146, 150, 34, 40, WHITE)
        G([(158, 106), (250, 118), (262, 160), (240, 172), (160, 150)], (255, 138, 40)); G([(236, 116), (250, 118), (262, 160), (240, 172)], RED); E(138, 112, 36, 34, INK); E(146, 110, 17, 17, TEAL); eye(146, 110, 10)
    elif kind == "rana":
        E(150, 262, 110, 24, (52, 150, 90)); 
        for s in (-1, 1): E(150 + s * 64, 226, 38, 26, (40, 160, 70)); E(150 + s * 36, 112, 27, 27, (70, 200, 90))
        E(150, 190, 72, 66, (70, 200, 90)); E(150, 214, 46, 36, (190, 240, 160))
        for s in (-1, 1): eye(150 + s * 36, 110, 17)
        d.arc(P(112, 130, 188, 190), 25, 155, fill=INK + (255,), width=6 * k)
    elif kind == "ballena":
        G([(60, 190), (22, 140), (70, 152), (92, 124), (96, 190)], (36, 66, 140)); d.pieslice(P(58, 96, 264, 286), 0, 360, fill=(36, 66, 140, 255)); d.chord(P(58, 96, 264, 286), 12, 168, fill=(206, 226, 250, 255)); eye(216, 172, 12)
        for s in (-1, 1): d.arc(P(176 + s * 18 - 20, 46, 176 + s * 18 + 20, 104), 180 if s < 0 else 270, 270 if s < 0 else 360, fill=WHITE + (255,), width=8 * k)
        d.line(P(176, 70, 176, 98), fill=WHITE + (255,), width=8 * k)
    elif kind == "cohete":
        for x, y in ((60, 60), (240, 90), (70, 220), (236, 230), (200, 50)): E(x, y, 5, 5, WHITE)
        G([(126, 238), (150, 292), (174, 238)], (255, 150, 40)); G([(138, 238), (150, 268), (162, 238)], YELLOW); G([(108, 178), (76, 240), (116, 226)], RED); G([(192, 178), (224, 240), (184, 226)], RED)
        G([(150, 46), (106, 130), (112, 238), (188, 238), (194, 130)], (236, 240, 250)); G([(150, 46), (121, 102), (179, 102)], RED); E(150, 152, 25, 25, (90, 180, 240), INK)
    elif kind == "tortuga":
        for x, y in ((84, 224), (196, 228), (80, 150), (190, 146)): E(x, y, 26, 18, (110, 190, 90))
        E(236, 178, 30, 24, (110, 190, 90)); eye(244, 172, 9); E(140, 186, 80, 62, (60, 120, 60), INK)
        for x, y in ((140, 186), (100, 176), (180, 176), (120, 216), (164, 216), (140, 148)): E(x, y, 17, 15, (150, 210, 100))
    elif kind == "planeta":
        for x, y in ((50, 60), (246, 70), (60, 250), (240, 250), (130, 44)): E(x, y, 5, 5, WHITE)
        d.ellipse(P(30, 140, 270, 206), outline=YELLOW + (255,), width=14 * k); E(150, 170, 68, 68, (255, 138, 61)); d.chord(P(82, 102, 218, 238), 200, 250, fill=(255, 180, 110, 255)); d.arc(P(30, 140, 270, 206), 8, 172, fill=YELLOW + (255,), width=14 * k)
    elif kind == "pez":
        G([(96, 172), (34, 118), (46, 172), (34, 226)], ORANGE); E(162, 172, 84, 56, ORANGE)
        for x in (126, 186): d.arc(P(x - 30, 114, x + 14, 230), 290, 70, fill=WHITE + (255,), width=15 * k)
        eye(216, 158, 13)
        for x, y, r in ((250, 100, 9), (262, 70, 6)): E(x, y, r, r, WHITE)
    else:
        G([(150, 150), (70, 52), (128, 78), (176, 140)], (30, 150, 130)); G([(156, 156), (116, 40), (168, 84), (184, 150)], (50, 190, 160)); G([(112, 226), (62, 282), (100, 278), (134, 236)], INK)
        E(140, 190, 34, 56, (40, 180, 110)); E(152, 206, 22, 36, (230, 250, 230)); E(172, 130, 28, 26, (40, 180, 110)); E(178, 148, 18, 12, (220, 40, 110)); d.line(P(196, 130, 268, 106), fill=INK + (255,), width=7 * k); eye(178, 126, 9)
    n = KINDS.index(kind) * 17 + 12; text_c(im, "N.º %d" % n, SW * k / 2, (SH - 32) * k, 30 * k, INK)
    return im.resize((SW, SH), Image.LANCZOS)

_HOLO = None
def sticker(kind, foil=None):
    """Lámina propia; foil 0–1 = posición del brillo holográfico (arcoíris que la recorre)."""
    global _HOLO
    if kind not in _ST: _ST[kind] = _art(kind)
    if foil is None: return _ST[kind]
    q = int((foil % 1) * 20); key = (kind, q)
    if key not in _ST:
        if _HOLO is None:
            y, x = np.mgrid[0:SH, 0:SW]; _HOLO = (x + y * .6) / (SW + SH * .6)
        u = _HOLO - lerp(-.35, 1.35, q / 20); a = np.clip(1 - np.abs(u) / .24, 0, 1) * 125
        hue = (_HOLO * 2.2 + q / 20) % 1; rgb = np.stack([np.clip(np.abs((hue * 6 + o) % 6 - 3) - 1, 0, 1) for o in (0, 4, 2)], -1) * 110 + 145
        im = _ST[kind].copy(); lay = Image.fromarray(np.dstack([rgb, np.minimum(a, np.array(im.getchannel("A")))]).astype(np.uint8), "RGBA"); im.alpha_composite(lay); _ST[key] = im
    return _ST[key]

def back_sticker():
    if "back" not in _ST:
        im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, SW - 1, SH - 1), radius=26, fill=(236, 226, 200, 255)); paw(im, SW / 2, SH / 2, 1.3, (214, 196, 156)); _ST["back"] = im
    return _ST["back"]

def card3d(img, lay, cx, cy, s, yaw=0, pitch=0, roll=0, shadow=True, F=1500):
    """Cualquier capa como tarjeta en perspectiva real (con sombra y reverso)."""
    ya, pi_, ro = (math.radians(v) for v in (yaw, pitch, roll)); w, h = lay.width / 2 * s, lay.height / 2 * s; q = []
    for x, y in ((-w, -h), (w, -h), (w, h), (-w, h)):
        z = -x * math.sin(ya); x = x * math.cos(ya); y, z = y * math.cos(pi_) - z * math.sin(pi_), y * math.sin(pi_) + z * math.cos(pi_)
        x, y = x * math.cos(ro) - y * math.sin(ro), x * math.sin(ro) + y * math.cos(ro); k = F / (F + z); q.append((cx + x * k, cy + y * k))
    x0, y0 = int(min(p[0] for p in q)) - 2, int(min(p[1] for p in q)) - 2; x1, y1 = int(max(p[0] for p in q)) + 3, int(max(p[1] for p in q)) + 3
    if x1 - x0 < 8 or y1 - y0 < 8 or x1 < 0 or x0 > W or y1 < 0 or y0 > H: return
    if s < .6: lay = lay.resize((max(4, int(lay.width * s * 1.15)), max(4, int(lay.height * s * 1.15))), Image.BILINEAR)
    src = [(0, 0), (lay.width, 0), (lay.width, lay.height), (0, lay.height)]
    try: c = _coeffs(src, [(a - x0, b - y0) for a, b in q])
    except np.linalg.LinAlgError: return
    o = lay.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, c, Image.BILINEAR)
    if shadow:
        sh = Image.new("RGBA", o.size, (0, 0, 0, 0)); sh.putalpha(o.getchannel("A").point(lambda v: int(v * .28))); put(img, sh, x0 + 10 * s + 4, y0 + 22 * s + 4)
    put(img, o, x0, y0)

def fly(img, kind, cx, cy, s, yaw, pitch, roll, foil):
    card3d(img, back_sticker() if math.cos(math.radians(yaw)) < 0 else sticker(kind, foil), cx, cy, s, yaw, pitch, roll)

# ---------- álbum 3D con hojas que se doblan ----------
PGW, PGH = 520, 760
_PG = {}
def page(idx, filled, hot=None):
    """Hoja con 4 casillas (2x2). filled = cuántas tiene; hot = casilla vacía que palpita (con «?»)."""
    key = (idx, filled, None if hot is None else int(hot * 6))
    if key in _PG: return _PG[key]
    im = Image.new("RGBA", (PGW, PGH), CREAM + (255,)); d = ImageDraw.Draw(im); col = (TEAL, (255, 138, 61), (150, 100, 220), PINK)[idx % 4]
    d.rectangle((0, 0, PGW, 62), fill=col + (255,)); text_c(im, ("ANIMALES", "AVENTURAS", "MAR Y CIELO", "SELVA")[idx % 4], PGW / 2, 31, 34, WHITE)
    for k in range(4):
        x, y = 22 + (k % 2) * 246, 82 + (k // 2) * 334; r = (x, y, x + 230, y + 291 + 24)
        if k < filled: st = sticker(KINDS[(idx * 4 + k) % 9]).resize((230, 291), Image.LANCZOS); im.alpha_composite(st, (x, y + 12)); continue
        h = hot if hot is not None else 0
        d.rounded_rectangle((x, y + 12, x + 230, y + 303), radius=20, fill=tuple(int(lerp(a, b, h)) for a, b in zip((234, 226, 204), YELLOW)) + (255,), outline=(RED if hot is not None else (196, 184, 152)) + (255,), width=7 if hot is not None else 4)
        text_c(im, "?", x + 115, y + 158, 150 if hot is not None else 110, RED if hot is not None else (206, 194, 164))
    g = Image.new("L", (PGW, 1), 0); g.putdata([int(70 * math.exp(-x / 34)) for x in range(PGW)]); g = g.resize((PGW, PGH)); lay = Image.new("RGBA", (PGW, PGH), (70, 50, 20, 0)); lay.putalpha(g if idx % 2 else g.transpose(Image.FLIP_LEFT_RIGHT)); im.alpha_composite(lay)
    _PG[key] = im; return im

class Book:
    """Álbum abierto visto desde arriba. Las hojas son superficies curvas hechas de tiras en perspectiva."""
    def __init__(s, cx, cy, sc=1.0, pitch=38, yaw=0.0, F=2100): s.cx, s.cy, s.sc, s.p, s.y, s.F = cx, cy, sc, math.radians(pitch), math.radians(yaw), F
    def proj(s, x, y, z):
        """x: desde el lomo, y: a lo alto de la hoja (-h/2..h/2), z: altura sobre la mesa."""
        x, y = x * math.cos(s.y) - y * math.sin(s.y), x * math.sin(s.y) + y * math.cos(s.y)
        yy = y * math.cos(s.p) - z * math.sin(s.p); zz = -y * math.sin(s.p) - z * math.cos(s.p); k = s.F / (s.F + zz) * s.sc
        return s.cx + x * k, s.cy + yy * k
    def curve(s, th, bend, n=20):
        """Perfil de la hoja (x, z) del lomo al borde: th = ángulo medio, bend = cuánto se dobla."""
        x = z = 0.0; out = [(0.0, 0.0)]; dl = PGW / n
        for k in range(n):
            a = th + bend * ((k + .5) / n - .5); x += math.cos(a) * dl; z += math.sin(a) * dl; out.append((x, max(0, z)))
        return out
    def sheet(s, img, tex, prof, left, shade=0.0):
        """Dibuja la textura sobre el perfil. left: la textura termina en el lomo (hoja izquierda)."""
        n = len(prof) - 1; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cw = PGW / n
        for k in range(n):
            (xa, za), (xb, zb) = prof[k], prof[k + 1]
            u0, u1 = (PGW - k * cw, PGW - (k + 1) * cw) if left else (k * cw, (k + 1) * cw)
            q = [s.proj(xa, -PGH / 2, za), s.proj(xb, -PGH / 2, zb), s.proj(xb, PGH / 2, zb), s.proj(xa, PGH / 2, za)]
            if abs(q[1][0] - q[0][0]) < .6 and abs(q[2][0] - q[3][0]) < .6: continue
            x0, y0 = int(min(p[0] for p in q)) - 1, int(min(p[1] for p in q)) - 1; x1, y1 = int(max(p[0] for p in q)) + 2, int(max(p[1] for p in q)) + 2
            c = _coeffs([(u0, 0), (u1, 0), (u1, PGH), (u0, PGH)], [(a - x0, b - y0) for a, b in q]); o = tex.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, c, Image.BILINEAR)
            m = Image.new("L", o.size, 0); ImageDraw.Draw(m).polygon([(a - x0, b - y0) for a, b in q], fill=255, outline=255)
            sl = math.atan2(zb - za, abs(xb - xa) + 1e-6); dk = clamp(shade * abs(math.sin(sl)) + .0, 0, .6)
            if dk > .02: o = Image.blend(o, Image.new("RGBA", o.size, (60, 46, 30, 255)), dk)
            o.putalpha(Image.fromarray(np.minimum(np.array(m), np.array(o.getchannel('A'))))); put(lay, o, x0, y0)
        img.alpha_composite(lay)
    def base(s, img, L, R_):
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); e = 26; h = PGH / 2 + e; w = PGW + e
        q = [s.proj(-w, -h, -20), s.proj(w, -h, -20), s.proj(w, h, -20), s.proj(-w, h, -20)]; ImageDraw.Draw(sh).polygon([(x + 14, y + 40) for x, y in q], fill=(0, 0, 0, 90)); img.alpha_composite(sh)
        d = ImageDraw.Draw(img); d.polygon([(x, y + 16) for x, y in q], fill=(120, 24, 40, 255)); d.polygon(q, fill=RED + (255,))
        for k in range(4):  # canto de hojas
            z = -16 + 4 * k; r = [s.proj(a * (PGW + 8 - 2 * k), b * (PGH / 2 + 8 - 2 * k), z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; d.polygon(r, fill=((226, 216, 190) if k % 2 else (206, 196, 168)) + (255,))
        s.sheet(img, L, [(-PGW * k / 10, 34 * math.sin(math.pi * k / 10) ** 1 * (1 - k / 10)) for k in range(11)], True, .5)
        s.sheet(img, R_, [(PGW * k / 10, 34 * math.sin(math.pi * k / 10) * (1 - k / 10)) for k in range(11)], False, .5)
    def flip(s, img, front, back, u):
        """Pasa una hoja de derecha a izquierda (u: 0→1) doblándose por el aire."""
        if u <= 0 or u >= 1: return
        e = u * u * (3 - 2 * u); th = math.pi * e; b = -1.5 * math.sin(math.pi * u); prof = s.curve(th, b)
        s.sheet(img, front if th + b * .0 < math.pi / 2 else back, prof, th >= math.pi / 2, .55)
    def slot(s, k, right=True):
        """Centro en pantalla de la casilla k (0–3)."""
        x = 22 + (k % 2) * 246 + 115; y = 82 + (k // 2) * 334 + 158; return s.proj(x if right else x - PGW, y - PGH / 2, 10)

# ---------- chocolatina y lluvia de láminas ----------
def bar(img, cx, cy, s, ang):
    """Chocolatina genérica con el empaque abierto."""
    w, h = 300, 560; lay = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ox, oy = 30, 30
    d.rounded_rectangle((ox + 12, oy + 18, ox + w + 12, oy + h + 18), radius=24, fill=(0, 0, 0, 70)); d.rounded_rectangle((ox, oy, ox + w, oy + h), radius=22, fill=CHOC + (255,))
    for r in range(5):
        for c in range(3):
            x, y = ox + 14 + c * 93, oy + 14 + r * 108; d.rounded_rectangle((x, y, x + 86, y + 100), radius=12, fill=CHOC_L + (255,)); d.rounded_rectangle((x + 10, y + 10, x + 86, y + 100), radius=10, fill=(130, 74, 42, 255)); d.line((x + 18, y + 18, x + 60, y + 18), fill=(196, 138, 92, 255), width=6)
    pts = [(ox - 14, oy + 250)] + [(ox - 14 + (w + 28) * k / 10, oy + 250 + (-26 if k % 2 else 14)) for k in range(1, 10)] + [(ox + w + 14, oy + 250), (ox + w + 14, oy + h + 14), (ox - 14, oy + h + 14)]
    d.polygon([(x, y - 22) for x, y in pts], fill=(214, 222, 236, 255)); d.polygon(pts, fill=(126, 66, 190, 255)); d.rectangle((ox - 14, oy + 330, ox + w + 14, oy + 345), fill=YELLOW + (255,)); d.rectangle((ox - 14, oy + 500, ox + w + 14, oy + 515), fill=YELLOW + (255,))
    text_c(lay, "CHOCO", ox + w / 2, oy + 392, 70, WHITE); text_c(lay, "LATINA", ox + w / 2, oy + 454, 62, YELLOW)
    if s != 1: lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    paste_rot(img, lay, cx, cy, ang)

def fountain(img, t, cx, cy, n=18, T=2.2):
    """Láminas que salen girando del empaque; el fotograma 0 ya está lleno."""
    L = []
    for k in range(n):
        g = random.Random(k * 7 + 3); u = ((t + 1.3) / T + k / n) % 1.0; a = math.radians(-90 + (g.uniform(10, 70)) * (1 if k % 2 else -1)); v = g.uniform(560, 1000)
        x = cx + math.cos(a) * v * u * 1.0; y = cy - 150 + math.sin(a) * v * 1.7 * u + 1250 * u * u; L.append((u, k, x, y, g))
    for u, k, x, y, g in sorted(L):
        q = clamp(u / .16) * clamp((1 - u) / .1) * clamp((y - 850) / 130)
        if q < .08: continue
        fly(img, KINDS[k % 9], x, y, lerp(.34, .74, u) * q, (58 * math.sin(t * 2.6 + k * 1.9) if k % 5 else 360 * u + 40), 24 * math.sin(t * 3 + k), 40 * math.sin(t * 1.6 + k), t * .7 + k * .13)

# ---------- escenas ----------
def S_hook(t, D, img):
    bg28(img, t, True, (150, 110, 240)); fountain(img, t, 560, 1480)
    q = 1 + .03 * math.sin(t * 7); bar(img, 560, 1570 + 10 * math.sin(t * 4), 1.0 * q, 7 * math.sin(t * 3.2))
    headline(img, "¿POR QUÉ TRAE", "LÁMINAS?", t, y=690); V.draw_princesa(img, 190, 1680, 0.5)

def S_album(t, D, img):
    c2, c3 = at("son", "album") - .08, at("que", "album")
    bg28(img, t, True, (255, 190, 110))
    if t < c2:
        q = max(.65, pop(t, 0)); gift(img, 480, 1300, 2.0 * q, 6 * math.sin(t * 7))
        if t > .62:
            d = ImageDraw.Draw(img); e = 246 * pop(t, .62)
            for a in (-1, 1): d.line((480 - e, 1290 - a * e, 480 + e, 1290 + a * e), fill=WHITE + (255,), width=84)
            xmark(img, 480, 1290, 230, pop(t, .62)); shake(img, t, .68, 18)
        return
    u = t - c2; B = Book(W / 2, 1330, .84 + .015 * u, 36, 3.5 * math.sin(u * 1.3)); t3 = c3 - c2
    F = .62; st = [0, .34]; n = sum(u >= s0 + F for s0 in st)
    last = u > t3 - .1; hot = .5 + .5 * math.sin(t * 11) if last else None
    Lp = page(n * 2, 4); n2 = sum(u >= s0 for s0 in st); f4 = 1 + sum(u > st[1] + F + .02 + .3 * k for k in range(2)); f4 = min(3, f4) if n2 == 2 else 4
    B.base(img, Lp, page(n2 * 2 + 1, f4, hot))
    for i in range(len(st) - 1, -1, -1):
        if 0 < (u - st[i]) / F < 1: B.flip(img, page(i * 2 + 1, 4), page(i * 2 + 2, 4), (u - st[i]) / F)
    for k in range(2):   # láminas que vuelan y se pegan
        a = (u - (st[1] + F + .02 + .3 * k) + .42) / .42
        if 0 < a < 1 and u > st[1] + .25: x, y = B.slot(k + 1); e = ease_out(a); fly(img, KINDS[(5 * 4 + k + 1) % 9], lerp(1150, x, e), lerp(760, y, e), lerp(1.0, .68, e), lerp(-300, 0, e), lerp(0, -30, e), lerp(50, 0, e), a)
    if last:
        x, y = B.slot(3); r = 132 + 12 * math.sin(t * 11); d = ImageDraw.Draw(img); d.ellipse((x - r, y - r * .95, x + r, y + r * .95), outline=RED + (255,), width=13)
        paste_rot(img, tag("¡FALTA UNA!", pop(t, c3 - .1), RED, fs=92), W / 2, 800, -3)
        if t < c3 + .3: shake(img, t, c3 - .05, 16)

_CARPET = None
def carpet(t):
    """Alfombra infinita de láminas que viene hacia la cámara."""
    global _CARPET
    if _CARPET is None:
        g = random.Random(5); cols, rows = 9, 9; _CARPET = Image.new("RGBA", (cols * 180, rows * 226 * 2), (14, 40, 84, 255))
        for r in range(rows):
            for c in range(cols):
                im = sticker(KINDS[(c * 4 + r * 5 + (r * r) % 3) % 9]).resize((164, 208), Image.LANCZOS)
                for j in (0, 1): _CARPET.alpha_composite(im, (c * 180 + 8, (r + j * rows) * 226 + 9))
    tw, th = _CARPET.width, _CARPET.height // 2; off = th - (t * 620) % th; y0 = 1010
    c = _coeffs([(0, off), (tw, off), (tw, off + 1500), (0, off + 1500)], [(W / 2 - 560, 0), (W / 2 + 560, 0), (W / 2 + 1900, H - y0), (W / 2 - 1900, H - y0)])
    o = _CARPET.transform((W, H - y0), Image.PERSPECTIVE, c, Image.BILINEAR); m = np.tile(np.clip(np.arange(H - y0) / 150, 0, 1)[:, None] * 255, (1, W)).astype(np.uint8); a = np.minimum(np.array(o.getchannel("A")), m); o.putalpha(Image.fromarray(a)); return o, y0

def S_millones(t, D, img):
    c2, c3 = at("entregó", "millones"), at("tres", "millones")
    bg28(img, t, True, (255, 210, 90)); o, y0 = carpet(t); img.alpha_composite(o, (0, y0))
    for k in range(7):
        g = random.Random(k + 40); u = (t * .55 + k / 7) % 1; fly(img, KINDS[(k * 2) % 9], W / 2 + g.uniform(-470, 470) * (.4 + u), lerp(1120, 1980, u), lerp(.2, .8, u) * clamp(u / .1), 55 * math.sin(t * 2.4 + k * 2), 20, 30 * math.sin(t * 2 + k), t + k * .2)
    n = 3100000000 * ease_out(clamp((t + .12) / (c3 + .55))); y = 1010; d = ImageDraw.Draw(img); d.rounded_rectangle((44, y - 118, W - 44, y + 130), radius=54, fill=(10, 22, 52, 255), outline=YELLOW + (255,), width=8)
    text_c(img, "{:,}".format(int(n)).replace(",", "."), W / 2, y - 20, 128, YELLOW, 4, NAVY); text_c(img, "láminas entregadas", W / 2, y + 84, 50, WHITE)
    paste_rot(img, tag("1962 – 2012", max(.6, pop(t, 0)), BLUE, fs=88), W / 2, 780, -3)
    d = ImageDraw.Draw(img); d.rounded_rectangle((60, 1806, 720, 1872), radius=30, fill=(10, 22, 52, 225)); text_c(img, "Fuente: El Universal, 2012", 390, 1838, 38, WHITE)

def foam(d, x, y, r, a=235): d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 250, 255, a)); d.ellipse((x - r * .5, y - r * .6, x - r * .05, y - r * .15), fill=(255, 255, 255, 255))
def car(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.ellipse((cx - S(330), cy + S(120), cx + S(330), cy + S(176)), fill=(6, 18, 44, 255))
    d.polygon([(cx - S(190), cy - S(20)), (cx - S(120), cy - S(140)), (cx + S(90), cy - S(140)), (cx + S(190), cy - S(20))], fill=(210, 40, 60, 255)); d.polygon([(cx - S(152), cy - S(24)), (cx - S(104), cy - S(116)), (cx - S(14), cy - S(116)), (cx - S(14), cy - S(24))], fill=(170, 220, 250, 255)); d.polygon([(cx + S(8), cy - S(24)), (cx + S(8), cy - S(116)), (cx + S(78), cy - S(116)), (cx + S(146), cy - S(24))], fill=(170, 220, 250, 255))
    d.rounded_rectangle((cx - S(310), cy - S(30), cx + S(310), cy + S(104)), radius=int(S(50)), fill=RED + (255,)); d.rounded_rectangle((cx - S(300), cy + S(62), cx + S(300), cy + S(84)), radius=8, fill=(170, 30, 50, 255)); d.ellipse((cx + S(256), cy - S(10), cx + S(304), cy + S(38)), fill=(255, 244, 190, 255))
    for k in (-1, 1):
        x, y = cx + k * S(180), cy + S(104); d.ellipse((x - S(66), y - S(66), x + S(66), y + S(66)), fill=(24, 28, 44, 255)); d.ellipse((x - S(34), y - S(34), x + S(34), y + S(34)), fill=(200, 208, 224, 255))
        for j in range(5): a = t * 5 + j * 2 * math.pi / 5; d.line((x, y, x + S(32) * math.cos(a), y + S(32) * math.sin(a)), fill=(110, 120, 150, 255), width=int(S(8)))

def roller(img, x, y0, y1, r, t, col):
    d = ImageDraw.Draw(img); d.rectangle((x - 12, y0 - 40, x + 12, y1 + 20), fill=(190, 200, 220, 255)); n = 16
    for k in range(n):
        y = lerp(y0, y1, k / (n - 1)); w = r * (.86 + .14 * math.sin(t * 22 + k * 1.7)); d.rounded_rectangle((x - w, y - 24, x + w, y + 24), radius=22, fill=(col if k % 2 else tuple(min(255, v + 45) for v in col)) + (255,))
        q = (t * 5 + k * .37) % 2 - 1; d.ellipse((x + w * q * .9 - 9, y - 9, x + w * q * .9 + 9, y + 9), fill=WHITE + (255,))

def S_wash(t, D, img):
    c2, c3 = at("un", "wash"), at("regaló", "wash")
    bg28(img, t, True, (110, 210, 255)); d = ImageDraw.Draw(img); d.rectangle((0, 1640, W, H), fill=(26, 58, 100, 255)); d.rounded_rectangle((60, 900, 1020, 980), radius=26, fill=YELLOW + (255,)); text_c(img, "LAVADERO", 540, 938, 60, NAVY); d.rectangle((80, 980, 120, 1650), fill=(200, 160, 30, 255)); d.rectangle((960, 980, 1000, 1650), fill=(200, 160, 30, 255))
    x = lerp(-260, 1400, clamp((t + .55) / (c3 + 1.5))); x = min(x, 470 + 30 * t); roller(img, 800, 1060, 1580, 78, t, (50, 130, 230)); car(img, x, 1500, 1.15, t)
    d = ImageDraw.Draw(img)
    for k in range(46):
        g = random.Random(k); fx = x + g.uniform(-360, 340); fy = 1500 + g.uniform(-190, 120) - 12 * math.sin(t * 4 + k); foam(d, fx, fy, g.uniform(14, 46) * clamp(t * 2.2 + .55) * (1 + .1 * math.sin(t * 6 + k)))
    roller(img, 215, 1060, 1580, 78, -t, (235, 80, 120)); d = ImageDraw.Draw(img)
    for k in range(40): g = random.Random(k + 9); u = (t * 1.5 + g.random()) % 1; px, py = g.uniform(130, 950), lerp(985, 1640, u); d.line((px, py, px - 6, py + 34), fill=(190, 232, 255, 255), width=6)
    if t > c3 - .05:
        for k in range(3): q = spring(t, c3 + .12 * k); q > .05 and card3d(img, loyalty(8 if k % 2 else 10, 0), 300 + 210 * k, 1300 + 60 * (k % 2), .52 * q, 25 * math.sin(t * 3 + k), 10, -14 + 14 * k)
        paste_rot(img, tag("300 CLIENTES", pop(t, c3), RED, fs=88), W / 2, 780, -3)
    else: paste_rot(img, tag("ESTUDIO REAL", max(.6, pop(t, 0)), BLUE, fs=88), W / 2, 780, -3)
    d = ImageDraw.Draw(img); d.rounded_rectangle((50, 1790, 740, 1872), radius=30, fill=WHITE + (255,)); text_c(img, "Nunes y Drèze, 2006 · EE. UU.", 395, 1830, 40, NAVY)

_LC = {}
def loyalty(n, filled, hl=0, title="LAVADA GRATIS"):
    """Tarjeta de sellos: n casillas, filled con patita; hl = resalta las vacías en amarillo."""
    key = (n, filled, hl, title)
    if key in _LC: return _LC[key]
    k = 2; w, h = 820, 470; im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=44 * k, fill=WHITE + (255,)); d.rounded_rectangle((0, 0, w * k - 1, 112 * k), radius=44 * k, fill=BLUE + (255,)); d.rectangle((0, 60 * k, w * k, 112 * k), fill=BLUE + (255,)); text_c(im, title, w * k / 2, 56 * k, 60 * k, WHITE)
    c = n // 2; r = 66
    for i in range(n):
        x, y = w * ((i % c) + .5) / c * .94 + w * .03, 204 + 160 * (i // c); b = ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k)
        if i < filled: d.ellipse(b, fill=RED + (255,)); paw(im, x * k, (y + 6) * k, .62 * k, WHITE)
        else: d.ellipse(b, fill=(YELLOW if hl else (236, 240, 250)) + (255,), outline=(150, 164, 196, 255), width=5 * k); text_c(im, str(i + 1 - (filled if hl else 0)), x * k, y * k, 62 * k, NAVY if hl else (166, 178, 206))
    im = im.resize((w, h), Image.LANCZOS); _LC[key] = im; return im
def slot_xy(n, i): c = n // 2; return 820 * ((i % c) + .5) / c * .94 + 820 * .03 - 410, 204 + 160 * (i // c) - 235

def stamp(img, x, y, u):
    """Sello de madera que golpea (u: 0 arriba → 1 golpe → 2 se va)."""
    if not 0 < u < 2: return
    up = (1 - u) ** 2 * 420 if u < 1 else ease_out(u - 1) * 520; y -= up; d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - 74, y - 62, x + 74, y - 6), radius=16, fill=(176, 108, 54, 255)); d.rectangle((x - 70, y - 12, x + 70, y + 4), fill=RED + (255,)); d.polygon([(x - 34, y - 60), (x + 34, y - 60), (x + 22, y - 170), (x - 22, y - 170)], fill=(206, 136, 76, 255)); d.ellipse((x - 50, y - 250, x + 50, y - 150), fill=(224, 156, 92, 255)); d.ellipse((x - 28, y - 236, x - 2, y - 208), fill=(250, 208, 160, 255))

def S_cards(t, D, img):
    c2, c3, c4 = at("ocho", "cards"), at("Otras,", "cards"), at("dos", "cards", True)
    bg28(img, t, True); q = max(.7, pop(t, 0)); a = ease_out(clamp((t - c3 + .05) / .3)); sway = 9 * math.sin(t * 2.2)
    card3d(img, loyalty(8, 0, 1 if c2 <= t < c3 else 0), lerp(540, 430, a), lerp(1230, 930, a), lerp(1.16, .82, a) * q, sway, 8, -3)
    if t > c2 and a < .1: paste_rot(img, tag("8 SELLOS", pop(t, c2), BLUE, fs=96), W / 2, 840, -3)
    if t > c3 - .05:
        e = spring(t, c3 - .05); h = [c4 + .02, c4 + .34]; f = sum(t >= v for v in h); cx, cy, s = 430, 1570, .86; card3d(img, loyalty(10, f), cx, cy + 600 * (1 - min(1, e)), s, 0, 0, 2)
        for i, v in enumerate(h): x, y = slot_xy(10, i); stamp(img, cx + x * s, cy + (y + 34) * s, (t - v) / .2 + 1)
        for v in h: shake(img, t, v, 20, .2)
        paste_rot(img, tag("¡2 DE REGALO!" if f else "10 SELLOS", pop(t, h[0] if f else c3), RED if f else BLUE, fs=80), 450, 1250, -3)

def S_peor(t, D, img):
    c2, c3 = at("¡a", "peor"), at("ocho!", "peor")
    bg28(img, t, True, (255, 100, 100))
    if t < c2 - .03: burst(img, W / 2, 1180, 1.25 * max(.6, pop(t, 0.0, m=1.15)), t, "¡Y LO PEOR!", YELLOW, RED); return
    for k, (n, f) in enumerate(((8, 0), (10, 2))):
        q = pop(t, c2 - .03 + .1 * k, .25); y = 900 + 630 * k
        if q > .05: card3d(img, loyalty(n, f, 1), 400, y, .86 * q, 9 * math.sin(t * 2 + k), 5, -2 + 4 * k)
    if t > c3 - .06:
        for k in (0, 1): z = int(230 * lerp(1.5, 1, ease_out((t - c3 + .06) / .2))); text_c(img, "8", 905, 980 + 430 * k, z, YELLOW, 16, NAVY)
        text_c(img, "=", 905, 1195, 150, WHITE, 12, NAVY); shake(img, t, c3, 22); paste_rot(img, tag("FALTAN LOS MISMOS", pop(t, c3), RED, fs=76), 400, 1212, -3)

def tower(img, x, base, pct, full, col, f, n):
    """Torre de tarjetas completadas: 1 tarjeta = 1 de cada 100 clientes."""
    d = ImageDraw.Draw(img); m = int(pct)
    for k in range(m):
        y = base - k * 18; o = 7 * math.sin(k * 2.1); d.rounded_rectangle((x - 140 + o, y - 18, x + 140 + o, y + 4), radius=8, fill=tuple(int(v * .62) for v in col) + (255,)); d.rounded_rectangle((x - 140 + o, y - 22, x + 140 + o, y - 4), radius=8, fill=(col if k % 2 else tuple(min(255, v + 28) for v in col)) + (255,))
    return base - m * 18

def S_result(t, D, img):
    c2, c3, c4, c5 = at("completó", "result"), at("diecinueve", "result"), at("y", "result"), at("¡el", "result")
    bg28(img, t, True, (90, 230, 160) if t > c4 else (80, 140, 255)); base = 1590; a = ease_out(clamp((t - c4) / .3))
    for x, n, f, lab in ((260, 8, 0, "VACÍA"), (575, 10, 2, "EMPEZADA")):
        if n == 10 and t < c4 - .05: continue
        q = max(.6, pop(t, 0)) if n == 8 else pop(t, c4 - .05); z = 1 - ease_out(clamp((t - c2 + .45) / .4)) if n == 8 else 0; card3d(img, loyalty(n, f), lerp(x, 450, z), lerp(base + 100, 1210, z), lerp(.36, .95, z) * q, 6 * math.sin(t * 2), 0, 0); text_c(img, lab, lerp(x, 450, z), lerp(base + 222, 1500, z), int(lerp(46, 90, z)), WHITE, 6, NAVY)
    p1 = 19 * ease_out(clamp((t - c2 + .1) / (c3 - c2 + .35))); y = tower(img, 260, base - 4, p1, 19, (110, 130, 170), 0, 8)
    if p1 > .5: text_c(img, "%d%%" % round(p1), 260, y - 78, 132, WHITE, 10, NAVY)
    if t > c4:
        p2 = 34 * ease_out(clamp((t - c4 - .1) / (c5 - c4 + .35))); y = tower(img, 575, base - 4, p2, 34, YELLOW, 2, 10)
        if p2 > .5: text_c(img, "%d%%" % round(p2), 575, y - 84, int(150 * (1 + .12 * max(0, math.sin((t - c5) * 8)) * (t > c5))), YELLOW, 12, NAVY)
        if t > c5: shake(img, t, c5 + .25, 18); 
    if t < c4: text_c(img, "¿Cuántos la llenaron?", W / 2, 800, int(70 * max(.6, pop(t, 0))), YELLOW, 8, NAVY)

def S_tip(t, D, img):
    c2, c3 = at("Regala", "tip"), at("primeros", "tip")
    bg28(img, t, False, (90, 210, 225))
    if t < c2 - .04: text_c(img, "¿TU NEGOCIO?", W / 2, 900, int(92 * max(.6, pop(t, 0.0))) + 1, WHITE, 8, NAVY); store(img, 450, 1620, 1.55, t); return
    h = [c2 + .22, c3 + .06]; f = sum(t >= v for v in h); cx, cy, s = 540, 1290, 1.12; card3d(img, loyalty(10, f, 0, "TU NEGOCIO"), cx, cy, s * pop(t, c2 - .12), 0, 0, 0)
    for i, v in enumerate(h): x, y = slot_xy(10, i); stamp(img, cx + x * s, cy + (y + 34) * s, (t - v) / .2 + 1)
    for v in h: shake(img, t, v, 24, .22)
    paste_rot(img, tag("REGALA 2", pop(t, c2), RED, fs=104), W / 2, 840, -3)
    if t > h[1] + .15: paste_rot(img, tag("¡YA EMPEZÓ!", pop(t, h[1] + .15), GREEN, fs=84), 400, 1690, -3)

def S_end(t, D, img):
    c2, c3, c4 = at("nunca", "end"), at("Comenta", "end"), at("y", "end")
    if t < c3 - .05:
        bg28(img, t, True, (255, 190, 110)); B = Book(W / 2, 1240, .86, 34, 3 * math.sin(t * 1.5)); B.base(img, page(6, 4), page(5, 3, .5 + .5 * math.sin(t * 11)))
        B.flip(img, page(3, 4), page(6, 4), (t + .2) / .6); x, y = B.slot(3)
        if t > c2 - .1:
            for k in range(3):  # candidatas que intentan entrar
                u = t - c2 - .14 * k + .12; q = pop(u, 0); q > .05 and fly(img, ("tucan", "cohete", "ballena")[k], 230 + 300 * k, 1690 + 14 * math.sin(t * 4 + k), .62 * q, 30 * math.sin(t * 3 + k * 2), 8, -8 + 8 * k, t * .8 + k * .3)
        paste_rot(img, tag("¿CUÁL TE FALTÓ?", max(.6, pop(t, 0)), RED, fs=84), W / 2, 790, -3); return
    bg28(img, t, True, (150, 110, 240)); fountain(img, t - D, 560, 1370); bar(img, 560, 1440 + 10 * math.sin(t * 4), .94, 7 * math.sin(t * 3.2))
    text_c(img, "¿CUÁL TE FALTÓ?", W / 2, 720, int(92 * max(.6, pop(t, c3 - .05))), YELLOW, 10, NAVY); V.draw_princesa(img, 190, 1480, 0.5)
    comment_pill(img, t, D, c3 / D, y=1735); text_c(img, "EXTRATEGYX", W / 2, 1858, 34, (255, 255, 255, 190))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); img.putalpha(255); whip(img, t, direction=direction)
    return g

from segs29 import SEGS, FIRST  # noqa: E402
_PLAN = None
def at(word, scene, anyword=False):
    """Segundo (dentro de la escena) en que se dice `word`. anyword: busca cualquier palabra hablada en la escena, no solo inicios de chunk."""
    global _PLAN
    if _PLAN is None:
        import json; _PLAN = json.load(open("plan29.json"))
    i = [s for s, _ in SEGS].index(scene); sg = _PLAN["segs"][i]
    if anyword: return next(a for w, a, b in _PLAN["named"] if w == word and a >= sg["start"]) - sg["start"]
    return sg["chunks"][FIRST[i].index(word)] - sg["start"]

_raw = {"jet_hook": S_hook, "album": S_album, "millones": S_millones, "wash": S_wash, "cards": S_cards, "peor": S_peor, "result": S_result, "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "jet_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((22, 66, 126), (9, 26, 62)) for k in SCN})
    R.IMPACT.update({"jet_hook", "peor"})
    V.MAIN = {"jet_hook", "album", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
