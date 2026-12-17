"""Video #31: ¿Por qué las crispetas del cine son tan caras? Uso: python3 video31.py plan|sheet|render ...
Fuente: Gil y Hartmann (Stanford GSB, 2008/2009), datos de una cadena de cines en España: la comida era cerca del 20 % de los ingresos brutos y
alrededor del 40 % de la ganancia; la boleta se reparte con la distribuidora y la comida se la queda toda el cine. Comida cara = boleta más barata
para atraer a más gente (por eso "podría costar más": es una deducción del estudio, no una cifra).
Mejora visual vs #30: **crispetas con relieve real** (`kernel()`: superficie con luz calculada por píxel) que saltan hacia la cámara con
profundidad y desenfoque, y **balde cilíndrico 3D que gira** (`bucket()`); boleta que se rasga (`ticket()`), tubos que se llenan grano a grano."""
import math, sys, random, json
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import render as R
import render2 as V
from scenes import *
from video3 import paw
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, burst  # noqa
from video19 import tag  # noqa
from video22 import whip, xmark, check  # noqa
from video24 import shake  # noqa
from video27 import coin3 as _coin3  # noqa
from video28 import bg28, pop, spring, put  # noqa
from video29 import card3d  # noqa
from video30 import Iso, SS, mul, label, peep, shop3d, PCOL, _scaled, FLOOR, FLOOR2, TEAL, INK, VIOLET
import video8 as V8

def coin3(img, x, y, r, ang=0.0, tilt=1.0): r >= 5 and _coin3(img, x, y, r, ang, tilt)

# ---------- crispeta con relieve ----------
def gblur(a, sg):
    k = np.exp(-.5 * (np.arange(-int(3 * sg), int(3 * sg) + 1) / sg) ** 2); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, a)
    return a
_K = {}
def kernel(i):
    """Crispeta con volumen: unión de esferas, normales por gradiente y luz arriba a la izquierda."""
    i %= 7
    if i in _K: return _K[i]
    n = 260; y, x = np.mgrid[0:n, 0:n].astype(np.float32); g = random.Random(i * 31 + 4); z = np.zeros((n, n), np.float32); m = np.zeros((n, n), np.float32)
    bl = [(130 + g.uniform(-8, 8), 130 + g.uniform(-8, 8), 62)]
    a0 = g.uniform(0, 6.28); k = g.choice((4, 5, 5))
    for j in range(k): a = a0 + j * 2 * math.pi / k + g.uniform(-.25, .25); r = g.uniform(36, 54); d = g.uniform(48, 64); bl.append((130 + d * math.cos(a), 130 + d * math.sin(a), r))
    for j in range(4): a = g.uniform(0, 6.28); d = g.uniform(10, 46); bl.append((130 + d * math.cos(a), 130 + d * math.sin(a), g.uniform(20, 30)))
    for q, (cx, cy, r) in enumerate(bl):
        h = r * r - (x - cx) ** 2 - (y - cy) ** 2; b = np.sqrt(np.clip(h, 0, None)) + (34 if q > k else 0) * (h > 0); z = np.maximum(z, b); m = np.maximum(m, np.clip(h / (2 * r) + .5, 0, 1))
    zb = gblur(z, 2.2); gy, gx = np.gradient(zb); nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    l = np.clip((gx * .5 + gy * .62 + .62) * nz, -.25, 1.1)
    low = gblur(z, 15); cre = np.clip((low - zb) / 16, 0, 1)[..., None]
    c = np.array((255, 246, 218), np.float32) * (1 - cre) + np.array((240, 176, 70), np.float32) * cre; c = c * (.66 + .42 * l)[..., None]
    _K[i] = Image.fromarray(np.dstack([np.clip(c, 0, 255), m * 255]).astype(np.uint8), "RGBA"); return _K[i]
_KR = {}
def popc(img, x, y, r, ang=0, i=0, blur=0):
    """Dibuja una crispeta de radio r."""
    if r < 3 or x < -r * 2 or x > W + r * 2 or y < -r * 2 or y > H + r * 2: return
    a = int(ang / 15) % 24; s = max(6, int(r * 2.5) // 4 * 4); key = (i % 7, a, s, blur)
    if key not in _KR:
        if len(_KR) > 2500: _KR.clear()
        im = kernel(i).rotate(a * 15, Image.BICUBIC); im = im.resize((s, s), Image.LANCZOS); _KR[key] = im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
    im = _KR[key]; put(img, im, x - s / 2, y - s / 2)

# ---------- balde 3D ----------
_B = {}
BW, BH, EL = 560, 660, 78
def _body(q, col):
    """Cara curva del balde: 14 rayas que giran, con luz de cilindro. q = 0..23 (un ciclo de raya)."""
    key = (q, col)
    if key in _B: return _B[key]
    h = BH + EL + 10; y, x = np.mgrid[0:h, 0:BW].astype(np.float32); c = BW / 2; v = y.copy(); u = x * 0
    for _ in range(3): hw = (c - 4) * (1 - .25 * np.clip(v / BH, 0, 1)); u = np.clip((x - c) / hw, -1.2, 1.2); v = y - EL * np.sqrt(np.clip(1 - u * u, 0, 1)) * (1 - .12 * np.clip(y / BH, 0, 1))
    th = np.arcsin(np.clip(u, -1, 1)); st = (np.floor((th + q / 24 * (2 * math.pi / 7)) / (math.pi / 7)) % 2)[..., None]
    rgb = np.where(st > 0, np.array(col, np.float32), np.array((255, 250, 240), np.float32)); l = .5 + .58 * np.clip(np.cos(th + .5), 0, 1) + .22 * np.exp(-((th + .62) / .13) ** 2); l *= 1 - .18 * np.clip(v / BH, 0, 1); l[(v > 0) & (v < 22)] *= 1.12
    a = np.clip((1 - np.abs(u)) * c / 1.5, 0, 1) * np.clip(v + .5, 0, 1) * np.clip(BH - v + .5, 0, 1)
    _B[key] = Image.fromarray(np.dstack([np.clip(rgb * l[..., None], 0, 255), a * 255]).astype(np.uint8), "RGBA"); return _B[key]
def bucket(img, cx, cy, s, t, spin=1.0, heap=1.0, jig=1.0, col=(226, 44, 62), badge=True):
    """Balde con borde, montaña de crispetas y sello de patita. (cx, cy) = centro del borde superior."""
    if s < .05: return
    w, e = BW * s, EL * s; d = ImageDraw.Draw(img)
    b = _scaled(_body(int(t * spin * 24) % 24, col), int(BW * s), int((BH + EL + 10) * s))
    sh = Image.new("RGBA", (int(w * 1.5), int(w * .34)), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(0, 10, 30, 95)); put(img, sh, cx - w * .62, cy + (BH - 20) * s - w * .06)
    d.ellipse((cx - w / 2, cy - e, cx + w / 2, cy + e), fill=mul(col, .45) + (255,), outline=(255, 250, 240, 255), width=max(2, int(9 * s)))
    if heap > 0:
        g = random.Random(5); it = []
        for k in range(64): a = g.uniform(0, 6.283); r = math.sqrt(g.random()); it.append((math.sin(a) * r, math.cos(a) * r, (1 - r * r) * 1.0, k))
        for yy, xx, zz, k in sorted(it): j = jig * 9 * max(0, math.sin(t * 13 + k * 1.7)); popc(img, cx + xx * w * .425, cy + yy * e * .74 - (zz * 175 * heap + 22 + j) * s, 50 * s, k * 47 + 6 * jig * math.sin(t * 9 + k), k)
    put(img, b, cx - b.width / 2, cy)
    if badge: yy = cy + BH * .53 * s; r = 128 * s; d = ImageDraw.Draw(img); d.ellipse((cx - r, yy - r, cx + r, yy + r), fill=YELLOW + (255,), outline=WHITE + (255,), width=max(2, int(11 * s))); paw(img, cx, yy + 8 * s, 1.28 * s, NAVY)

def erupt(img, t, cx, cy, n=46, T=1.5, front=False, power=1.0, r0=44):
    """Crispetas que saltan; 1 de cada 6 viene hacia la cámara (crece y se desenfoca)."""
    for k in range(n):
        near = k % 6 == 0
        if near != front: continue
        g = random.Random(k * 17 + 3); u = ((t + 1.0) / T + g.random()) % 1; a = math.radians(-90 + g.uniform(-34, 34)); v = g.uniform(900, 1500) * power
        x = cx + g.uniform(-110, 110) + math.cos(a) * v * u * (1.5 if near else 1); y = cy + math.sin(a) * v * 1.35 * u + 1650 * u * u * power
        if near: r = r0 * (1 + 3.1 * u * u); popc(img, x, y, r * clamp(u / .06), t * 260 * (1 if k % 2 else -1) + k * 40, k, int(5 * max(0, u - .45) / .55 * 2))
        elif not (u > .5 and abs(x - cx) < 250 * power and y > cy): popc(img, x, y, r0 * g.uniform(.8, 1.25) * clamp(u / .05), t * g.uniform(200, 420) * (1 if k % 2 else -1) + k * 40, k)

# ---------- boleta ----------
_T = {}
def ticket(col=YELLOW):
    if col in _T: return _T[col]
    w, h = 900, 430; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=col + (255,)); d.rounded_rectangle((26, 26, w - 27, h - 27), radius=22, outline=mul(col, .74) + (255,), width=7)
    for k in range(8): y = 27 + k * 54; d.ellipse((-19, y - 17, 17, y + 17), fill=(0, 0, 0, 0)); d.ellipse((w - 17, y - 17, w + 19, y + 17), fill=(0, 0, 0, 0))
    text_c(im, "BOLETA", 385, 180, 148, NAVY); text_c(im, "CINE · 1 PERSONA", 385, 308, 52, mul(col, .42))
    for k in range(11): d.rectangle((692, 46 + k * 32, 698, 64 + k * 32), fill=mul(col, .6) + (255,))
    g = random.Random(2); y = 64
    while y < h - 70: q = g.choice((6, 10, 16)); d.rectangle((740, y, 838, y + q), fill=NAVY + (255,)); y += q + g.choice((6, 9))
    _T[col] = im; return im
def halves():
    if "h" not in _T:
        im = ticket(); w, h = im.size; g = random.Random(9); z = [(450 + g.uniform(-26, 26), k * h / 12) for k in range(13)]; out = []
        for s in (0, 1): m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(z + ([(0, h), (0, 0)] if s == 0 else [(w, h), (w, 0)]), fill=255); q = Image.new("RGBA", im.size, (0, 0, 0, 0)); q.paste(im, (0, 0), m); out.append(q)
        _T["h"] = out
    return _T["h"]

# ---------- edificios ----------
def cine3d(I, x, y, s=1.0, t=0.0, col=(120, 44, 110)):
    a, b, h = 2.3 * s, 1.4 * s, 2.5 * s; dp = I.dep(x, y); yf = y + b; I.shadow(x - a, y - b, x + a, yf, h * .8)
    def f(L, d):
        I._box(d, x - a, y - b, x + a, yf, 0, h, col, mul(col, 1.25)); F = lambda u0, v0, u1, v1, c: d.polygon([I.P(x + u * s, yf, v * s) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], fill=c + (255,))
        F(-1.1, 0, 1.1, 1.35, (255, 214, 120)); F(-.05, 0, .05, 1.35, (110, 60, 30))
        for u in (-2.0, 1.35): F(u, .3, u + .65, 1.35, (250, 250, 255)); F(u + .07, .37, u + .58, 1.28, TEAL if u < 0 else RED)
        I._box(d, x - 2.5 * s, yf - .1 * s, x + 2.5 * s, yf + .7 * s, 1.55 * s, 2.75 * s, (236, 60, 78), (250, 110, 120))
    I.add(dp, f); z0, z1, yy = 1.7 * s, 2.6 * s, yf + .7 * s; I.quad(label("CINE", (255, 250, 236), RED, 560, 130, 116), [(x - 2.1 * s, yy, z1), (x + 2.1 * s, yy, z1), (x + 2.1 * s, yy, z0), (x - 2.1 * s, yy, z0)], dp + .001)
    def bulbs(L, d):
        for k in range(13):
            for z in (1.63, 2.67): a_, b_ = I.P(x + (-2.4 + .4 * k) * s, yy, z * s); r = .1 * s * I.k * SS; d.ellipse((a_ - r, b_ - r, a_ + r, b_ + r), fill=(YELLOW if (k + int(t * 9)) % 3 else (255, 255, 255)) + (255,))
    I.add(dp + .002, bulbs)
def distri3d(I, x, y, s=1.0):
    a, b, h = 1.9 * s, 1.4 * s, 3.4 * s; dp = I.dep(x, y); yf = y + b; I.shadow(x - a, y - b, x + a, yf, h * .7)
    def f(L, d):
        I._box(d, x - a, y - b, x + a, yf, 0, h, (92, 128, 176), (140, 176, 220))
        for r in range(3):
            for c in range(4): u = x + (-1.6 + .86 * c) * s; z = (.35 + .78 * r) * s; d.polygon([I.P(u, yf, z), I.P(u + .6 * s, yf, z), I.P(u + .6 * s, yf, z + .52 * s), I.P(u, yf, z + .52 * s)], fill=((255, 226, 130) if (r * 3 + c) % 4 else (170, 220, 250)) + (255,))
        I._box(d, x - 2.35 * s, yf - .1 * s, x + 2.35 * s, yf + .35 * s, 2.62 * s, 3.55 * s, (30, 62, 130), (70, 110, 190))
    I.add(dp, f); yy = yf + .35 * s; I.quad(label("DISTRIBUIDORA", (30, 62, 130), WHITE, 860, 180, 96), [(x - 2.3 * s, yy, 3.5 * s), (x + 2.3 * s, yy, 3.5 * s), (x + 2.3 * s, yy, 2.67 * s), (x - 2.3 * s, yy, 2.67 * s)], dp + .001)
def ipos(I, *p): a, b = I.P(*p); return a / SS, b / SS
def stream(img, t, t0, p0, p1, n=12, T=.55, arc=260, r=40):
    """Chorro de monedas en arco de p0 a p1 desde t0."""
    for k in range(n):
        u = (t - t0) / T - k / n
        if u < 0: continue
        u %= 1; x = lerp(p0[0], p1[0], u); y = lerp(p0[1], p1[1], u) - arc * math.sin(math.pi * u); coin3(img, x, y, r * clamp(u / .1) * clamp((1 - u) / .06 + .3), 0, abs(math.cos(t * 7 + k)))

# ---------- escenas ----------
def dollars(): return price_tag("$$$", 1.0, color=YELLOW, fs=150, w=520)
def S_hook(t, D, img):
    bg28(img, t, True, (255, 170, 90)); c2 = at("caras?", "pop_hook"); x, y = 620, 1270 + 14 * math.sin(t * 9)
    erupt(img, t, x, y - 60, front=False); bucket(img, x, y, .98 + .02 * math.sin(t * 9 + 1), t, .8, badge=False)
    z = 1 + .28 * pop(t, c2, .2) if t > c2 else 1; paste_rot(img, price_tag("$$$", .74 * z, color=YELLOW, fs=165, w=520), 640, 1590, 9 * math.sin(t * 4))
    erupt(img, t, x, y - 60, front=True); V.draw_princesa(img, 195, 1650, 0.52); headline(img, "¿CRISPETAS", "TAN CARAS?", t, y=700)
    if t > c2: shake(img, t, c2 + .03, 16)

_CB = None
def cob():
    global _CB
    if _CB is None:
        w, h = 420, 900; y, x = np.mgrid[0:h, 0:w].astype(np.float32); cx = w / 2; hw = 150 * np.sqrt(np.clip(1 - ((y - 430) / 430) ** 2, 0, 1)) ** .7 + .01; u = np.clip((x - cx) / hw, -1, 1); th = np.arcsin(u)
        a = th / math.pi * 10; b = y / 44 + .5 * (np.floor(a) % 2); fa, fb = a - np.floor(a) - .5, b - np.floor(b) - .5; r = np.sqrt((fa * 1.9) ** 2 + (fb * 1.9) ** 2); l = (.55 + .5 * np.cos(th + .5)) * np.clip(1.14 - .5 * r ** 2.4, .45, 1.2); hi = np.exp(-(((fa + .17) / .12) ** 2 + ((fb + .2) / .12) ** 2)) * .5 * np.cos(th)
        rgb = np.array((255, 206, 54), np.float32)[None, None] * l[..., None] + 255 * hi[..., None]; m = np.clip((1 - np.abs((x - cx) / hw)) * hw / 1.5, 0, 1) * (y < 860); im = Image.new("RGBA", (w + 160, h + 60), (0, 0, 0, 0)); im.alpha_composite(Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8), "RGBA"), (80, 0)); d = ImageDraw.Draw(im); c = 290
        for s, g in ((-1, (70, 160, 70)), (1, (96, 190, 84))): pts = [(c, 950)] + [(c + s * (30 + 235 * math.sin(math.pi * q / 14) ** .8 * (1 - .15 * q / 14)), 950 - 560 * q / 14) for q in range(15)] + [(c + s * 60, 640), (c, 860)]; d.polygon(pts, fill=g + (255,)); d.line([(c + s * 20, 930), (c + s * 175, 700), (c + s * 150, 520)], fill=mul(g, .8) + (255,), width=7, joint="curve")
        _CB = im
    return _CB
def S_corn(t, D, img):
    c2, c3, c4 = at("maíz…", "corn"), at("¡es", "corn"), at("boleta!", "corn"); bg28(img, t, True, (255, 190, 80))
    if t < c3 - .05:
        paste_rot(img, _scaled(cob(), int(580 * .95), int(960 * .95)), 520, 1370, 9 * math.sin(t * 3.2))
        for k in range(10): g = random.Random(k); a = t * 1.5 + k * .628; popc(img, 520 + 400 * math.cos(a), 1370 + 190 * math.sin(a * 2) + 330 * math.sin(a), 42 + 10 * math.sin(a), t * 200 + k * 30, k)
        paste_rot(img, tag("¿EL MAÍZ?" if t < c2 + .18 else "¡NO!", max(.6, pop(t, 0)) if t < c2 + .18 else pop(t, c2 + .18), BLUE if t < c2 + .18 else RED, fs=100), W / 2, 800, -3)
        if t > c2 + .1: q = pop(t, c2 + .1, .2); d = ImageDraw.Draw(img); e = 290 * q; [d.line((520 - e, 1380 - s * e, 520 + e, 1380 + s * e), fill=WHITE + (255,), width=92) for s in (-1, 1)]; xmark(img, 520, 1380, 268 * q, 1); shake(img, t, c2 + .16, 20)
        return
    u = t - c3 + .05; rays(img, W / 2, 1300, 14, -t * .5, (255, 220, 120), 60); img.putalpha(255); n = 3 * (1 - ease_out(clamp(u / .62)))
    card3d(img, ticket(), W / 2, 1300, 1.02 * clamp(.45 + u * 2.2, 0, 1), 360 * n * .34 + 16 * math.sin(t * 2.4), 10 * math.sin(t * 1.7), -7 + 3 * math.sin(t * 2))
    for k in range(9): a = k * .7 + t * 1.3; r = 430 + 60 * math.sin(t * 4 + k); x, y = W / 2 + r * math.cos(a), 1300 + r * .95 * math.sin(a); q = 26 * abs(math.sin(t * 5 + k * 1.3)); ImageDraw.Draw(img).polygon([(x, y - q * 1.6), (x + q * .4, y), (x, y + q * 1.6), (x - q * .4, y)], fill=WHITE + (255,))
    if t > c4 - .05: paste_rot(img, tag("¡TU BOLETA!", pop(t, c4 - .05), GREEN, fs=104), W / 2, 810, -3); shake(img, t, c4, 18)

def two(t, w=1.0): I = Iso(W / 2, 1480, 92, 14 + 7 * math.sin(t * w + .3), 34, 0, 0); I.box(-5.4, -2.4, 5.4, 4.6, -1, 0, FLOOR, depth=-1e9); [I.flat([(x, y, 0), (x + 1.08, y, 0), (x + 1.08, y + 1, 0), (x, y + 1, 0)], FLOOR2, -9.9e8) for j, y in enumerate((-2.4, -1.4, -.4, .6, 1.6, 2.6, 3.6)) for i in range(10) if (i + j) % 2 for x in (-5.4 + 1.08 * i,)]; return I
def S_split(t, D, img):
    c2, c3, c4 = at("reparte", "split"), at("con", "split"), at("distribuidora.", "split"); bg28(img, t, True, (80, 190, 220)); I = two(t); cine3d(I, -2.65, -.2, .98, t); q = spring(t, c3 - .28)
    if q > .05: distri3d(I, 2.75, -.2, 1.0 * clamp(q, .05, 1.2))
    I.render(img); A, B = ipos(I, -2.65, .4, 2.9), ipos(I, 2.75, .4, 3.6); tx, ty = W / 2, 850
    if t < c2: stream(img, t, .05, (tx, ty + 90), A, 10, .5, 60)
    else: stream(img, t, c2, (tx - 120, ty + 90), A, 8, .5, 90); stream(img, t, c2 + .12, (tx + 120, ty + 90), B, 8, .5, 90)
    if t < c3 - .28: x, y = ipos(I, 2.75, .2, 1.2); text_c(img, "?", x, y + 14 * math.sin(t * 8), 230 + int(14 * math.sin(t * 10)), WHITE, 12, NAVY)
    if t < c2: card3d(img, ticket(), tx, ty, .66 * max(.7, pop(t, 0)), 10 * math.sin(t * 4), 0, 3 * math.sin(t * 5), False)
    else:
        e = ease_out(clamp((t - c2) / .3)); L, R_ = halves(); card3d(img, L, tx - 105 * e, ty + 8 * e, .66, 8, 0, 11 * e, False); card3d(img, R_, tx + 105 * e, ty + 8 * e, .66, -8, 0, -11 * e, False); shake(img, t, c2 + .02, 18)

def S_keep(t, D, img):
    c2, c3, c4 = at("crispetas,", "keep"), at("¡se", "keep"), at("toda!", "keep"); bg28(img, t, True, (90, 230, 160)); I = Iso(345, 1560, 106, 24 + 7 * math.sin(t * 1.4), 32); I.box(-3.1, -2.2, 3.1, 2.9, -.7, 0, FLOOR, depth=-1e9); b = 1 + .05 * abs(math.sin(t * 12)) * (t > c3); cine3d(I, 0, -.2, 1.08 * b, t); I.render(img)
    bx, by = 835, 1120; A = ipos(I, 0, .6, 3.2); erupt(img, t, bx, by - 30, 24, 1.3, False, .55, 30); bucket(img, bx, by, .68, t, .8, badge=True); stream(img, t, .1 if t < c3 else .1, (bx - 40, by - 110), A, 16 if t > c3 else 8, .5, 210, 46)
    if t > c4 - .06: text_c(img, "100%", W / 2, 800, int(210 * pop(t, c4 - .06)) + 1, YELLOW, 15, NAVY); paste_rot(img, tag("PARA EL CINE", pop(t, c4 + .06), GREEN, fs=70), W / 2, 950, -2); shake(img, t, c4, 20)
    else: paste_rot(img, tag("¿Y ESTA PLATA?" if t < c3 else "¡NO SE REPARTE!", max(.6, pop(t, 0)) if t < c3 else pop(t, c3), BLUE if t < c3 else RED, fs=84), W / 2, 800, -3)

CC = [(120, 44, 110), (40, 96, 170), (30, 130, 120), (150, 70, 40), (84, 60, 160), (170, 50, 80)]
def S_chain(t, D, img):
    c2 = at("una", "chain"); bg28(img, t, False, (80, 190, 220)); I = Iso(W / 2 + 10, 1250, 64, 30 + 7 * math.sin(t * 1.1), 46, 0, 1.4); I.box(-6.6, -4.8, 6.6, 9.2, -1, 0, FLOOR, depth=-1e9)
    for k in range(6):
        q = spring(t, -.25 + .13 * k)
        if q > .05: cine3d(I, -3.1 + 6.2 * (k % 2), -2.6 + 4.1 * (k // 2), .98 * clamp(q, .05, 1.25), t + k, CC[k])
    for k in range(16):
        g = random.Random(k); s = 1 if k % 2 else -1; y = ((t * 2.2 * g.uniform(.8, 1.3) + g.uniform(0, 14)) % 14) - 4.8; y = y if s > 0 else 4.4 - y; x = g.uniform(-.45, .45)
        if -4.6 < y < 9: I.disc(x, y, .25); I.sprite(peep(PCOL[k % 6], "feliz" if k % 3 == 0 else "ok"), x, y, .15 * abs(math.sin(t * 11 + k)), 1.15)
    I.render(img); q = max(.7, pop(t, 0, .2)); d = ImageDraw.Draw(img); d.rounded_rectangle((W / 2 - 400 * q, 800 - 95 * q, W / 2 + 400 * q, 800 + 95 * q), radius=44, fill=WHITE + (255,), outline=YELLOW + (255,), width=8); text_c(img, "Universidad de Stanford", W / 2, 776, int(58 * q) + 1, NAVY); text_c(img, "Gil y Hartmann · cines en España", W / 2, 842, int(40 * q) + 1, (80, 96, 130))

JC, JR = 5, 15
def jar(img, cx, base, t, t0, pct, name, col, on):
    """Tubo que se llena grano a grano hasta pct (100 % = tubo lleno)."""
    w, h = 340, 800; x0, y0 = cx - w / 2, base - h; lay = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle((20, 20, w + 20, h + 20), radius=54, fill=(170, 220, 255, 46)); put(img, lay, x0 - 20, y0 - 20)
    n = int(round(JC * JR * pct / 100)); g = random.Random(cx); got = 0; order = []
    for k in range(n):
        r, c = divmod(k, JC); x = cx - w / 2 + 38 + (w - 76) * (c + .5 * (r % 2) * .5 + .12) / (JC - .55); y = base - 40 - r * (h - 26) / JR; u = (t - t0 - .5 * k / n) / .22
        if u <= 0: continue
        got += u >= 1; e = clamp(u); yy = lerp(y0 - 120, y, e * e) - 16 * math.sin(math.pi * clamp((u - 1) / .8)); order.append((x, yy, k))
    for x, yy, k in order: popc(img, x + g.uniform(-5, 5), yy, 39, k * 53, k)
    top = Image.new("RGBA", lay.size, (0, 0, 0, 0)); d = ImageDraw.Draw(top); d.rounded_rectangle((20, 20, w + 20, h + 20), radius=54, outline=(225, 245, 255, 255), width=9); d.rounded_rectangle((46, 62, 70, h - 60), radius=12, fill=(255, 255, 255, 110))
    for k in range(1, 5): y = 20 + h - h * k / 5; d.line((w - 34, y, w + 12, y), fill=(225, 245, 255, 200), width=6)
    put(img, top, x0 - 20, y0 - 20); d = ImageDraw.Draw(img); d.rounded_rectangle((cx - 205, base + 22, cx + 205, base + 122), radius=34, fill=(col if on else (60, 84, 124)) + (255,)); text_c(img, name, cx, base + 70, 58, WHITE)
    if on: v = pct * clamp((t - t0) / .62); yy = base - h * pct / 100 * clamp((t - t0) / .62) - 105; text_c(img, "%d%%" % round(v), cx, yy, int(150 * max(.5, pop(t, t0, .22))), YELLOW if pct < 30 else WHITE, 14, NAVY if pct < 30 else RED)
def S_jars(t, D, img):
    c2, c3, c4, c5 = at("veinte", "jars"), at("ventas,", "jars"), at("¡y", "jars"), at("cuarenta", "jars"); bg28(img, t, t > c5, (255, 190, 110) if t > c5 else (80, 190, 220))
    jar(img, 290, 1660, t, c2 - .1, 20, "VENTAS", (40, 110, 210), t > c2 - .1); jar(img, 790, 1660, t, c5 - .1, 40, "GANANCIA", (30, 160, 96), t > c5 - .1)
    if t < c2: bucket(img, 290, 880 - 300 * ease_out(clamp((t - c2 + .25) / .25)) , .34, t, 1, badge=False)
    paste_rot(img, tag("LA COMIDA DEL CINE" if t < c5 + .1 else "¡EL DOBLE!", max(.6, pop(t, 0)) if t < c5 + .1 else max(.5, pop(t, c5 + .1)), BLUE if t < c5 + .1 else RED, fs=66 if t < c5 + .1 else 104), W / 2, 735, -2)
    if t > c5: shake(img, t, c5 + .1, 18)

def S_peor(t, D, img):
    c2, c3, c4, c5 = at("¡con", "peor"), at("baratas,", "peor"), at("boleta", "peor"), at("más!", "peor"); bg28(img, t, True, (255, 100, 100))
    if t < c2 - .04: burst(img, W / 2, 1180, 1.25 * max(.6, pop(t, 0.0, m=1.15)), t, "¡Y LO PEOR!", YELLOW, RED); return
    u = t - c2 + .04; e = spring(t, c3) if t > c3 else 0; e2 = spring(t, c5 - .1) if t > c5 - .1 else 0; a = math.radians(-5 * math.sin(u * 5) * (1 - clamp(e)) - 11 * e - 7 * e2); px, py = W / 2, 1520; co, si = math.cos(a), math.sin(a); Q = lambda x, y: (px + x * co - y * si, py + x * si + y * co)
    d = ImageDraw.Draw(img); d.polygon([(px, py - 10), (px - 130, 1790), (px + 130, 1790)], fill=(44, 92, 168, 255)); d.polygon([(px, py - 10), (px + 130, 1790), (px + 30, 1790)], fill=(28, 62, 124, 255)); d.rounded_rectangle((px - 330, 1785, px + 330, 1826), radius=20, fill=(20, 46, 96, 255))
    d.polygon([Q(-480, -8), Q(480, -8), Q(480, 34), Q(-480, 34)], fill=(206, 146, 70, 255)); d.polygon([Q(-480, -26), Q(480, -26), Q(480, -6), Q(-480, -6)], fill=(250, 200, 120, 255)); d.ellipse((px - 34, py - 30, px + 34, py + 38), fill=YELLOW + (255,), outline=NAVY + (255,), width=6)
    x, y = Q(-315, -26); bucket(img, x, y - BH * .47, .47, t, .6, badge=False); fl = t > c3; paste_rot(img, price_tag("BARATAS" if fl else "$$$", .62 * (pop(t, c3) if fl else 1), color=GREEN if fl else YELLOW, txtcol=WHITE if fl else NAVY, fs=110 if fl else 150, w=640 if fl else 470, h=230), x, y - 150, math.degrees(-a))
    x, y = Q(300, -26); s = .5 + .07 * clamp(e2, 0, 1.2); card3d(img, ticket(RED if e2 > .3 else YELLOW), x - 45, y - 135 - 60 * clamp(e2), s, 10 * math.sin(t * 4), 0, math.degrees(a) * .6)
    if t > c4 - .05:
        for k in range(3): v = (t * 1.8 + k / 3) % 1; yy = y - 290 - 60 * clamp(e2) - 130 * v; w = 62 * math.sin(math.pi * v) + 4; d = ImageDraw.Draw(img); d.polygon([(x, yy - w), (x + w, yy + w * .3), (x + w * .42, yy + w * .3), (x + w * .42, yy + w), (x - w * .42, yy + w), (x - w * .42, yy + w * .3), (x - w, yy + w * .3)], fill=RED + (255,), outline=WHITE + (255,))
    tx = ("¿BOLETA MÁS CARA?", RED, c5) if t > c5 - .05 else ("¿Y SI BAJAN?", BLUE, c2); paste_rot(img, tag(tx[0], max(.6, pop(t, tx[2] - .05)), tx[1], fs=76), W / 2, 790, -3)
    if t > c5: shake(img, t, c5, 22)
    elif fl: shake(img, t, c3 + .05, 14)

_CK = {}
def coffee():
    if "c" not in _CK:
        im = Image.new("RGBA", (560, 440), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((20, 350, 480, 436), fill=(214, 222, 236, 255)); d.ellipse((60, 356, 440, 412), fill=(244, 248, 255, 255)); d.arc((370, 130, 530, 300), -100, 110, fill=(236, 242, 252, 255), width=34)
        y, x = np.mgrid[0:310, 0:360].astype(np.float32); hw = 178 * (1 - .42 * np.clip((y - 60) / 240, 0, 1) ** 2.4); u = (x - 180) / hw; l = .66 + .42 * np.cos(np.clip(u, -1, 1) * 1.4 + .5); m = np.clip((1 - abs(u)) * 90, 0, 1) * (y > 40) * (y < 300 - 18 * u * u * -1 - 18); im.alpha_composite(Image.fromarray(np.dstack([np.clip(np.array((250, 250, 255))[None, None] * l[..., None], 0, 255), m * 255]).astype(np.uint8), "RGBA"), (70, 80)); d = ImageDraw.Draw(im); d.ellipse((72, 76, 428, 166), fill=(240, 244, 255, 255)); d.ellipse((92, 88, 408, 158), fill=(92, 52, 30, 255)); d.ellipse((120, 96, 330, 136), fill=(128, 78, 46, 255)); _CK["c"] = im
    return _CK["c"]
def cake():
    if "k" not in _CK:
        im = Image.new("RGBA", (560, 440), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((20, 340, 540, 436), fill=(214, 222, 236, 255)); d.ellipse((60, 346, 500, 414), fill=(244, 248, 255, 255)); P = [(90, 190), (470, 120), (470, 320), (90, 380)]; lr = lambda a, b, u: (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
        for u0, u1, c in ((0, .16, (250, 130, 160)), (.16, .46, (150, 88, 52)), (.46, .58, (255, 240, 220)), (.58, .9, (150, 88, 52)), (.9, 1, (118, 66, 38))): d.polygon([lr(P[0], P[3], u0), lr(P[1], P[2], u0), lr(P[1], P[2], u1), lr(P[0], P[3], u1)], fill=c + (255,))
        d.polygon([(90, 190), (470, 120), (330, 78)], fill=(255, 168, 190, 255)); [d.ellipse((110 + k * 62, 186 - k * 11.5, 172 + k * 62, 244 - k * 11.5 - 8 * (k % 2)), fill=(250, 130, 160, 255)) for k in range(6)]; d.ellipse((290, 20, 372, 104), fill=RED + (255,)); d.ellipse((306, 34, 330, 56), fill=(255, 190, 196, 255)); d.arc((330, -30, 420, 60), 110, 210, fill=(70, 150, 70, 255), width=8); _CK["k"] = im
    return _CK["k"]
def S_tip(t, D, img):
    c2, c3, c4, c5, c6 = at("Baja", "tip"), at("atrae,", "tip"), at("y", "tip"), at("antojo", "tip"), at("lado.", "tip"); bg28(img, t, t < c2, (90, 210, 225))
    if t < c2 - .04:
        I = Iso(W / 2, 1480, 106, 22 + 14 * math.sin(t * 1.6), 40); I.box(-4, -2.4, 4, 4, -.8, 0, FLOOR, depth=-1e9); shop3d(I, 0, -.4, 1.2, 1)
        for k in range(3): x = -2.4 + 2.4 * k; I.disc(x, 2.9, .4); I.sprite(peep(PCOL[k + 1], "feliz"), x, 2.9, .3 * abs(math.sin(t * 9 + k)), 1.6)
        I.render(img); text_c(img, "¿TU NEGOCIO?", W / 2, 800, int(98 * max(.6, pop(t, 0.0))) + 1, WHITE, 9, NAVY); return
    v = ease_out(clamp((t - c4 + .05) / .3)); d = ImageDraw.Draw(img); d.rounded_rectangle((-60, 1560, W + 60, 1660), radius=20, fill=(190, 126, 66, 255)); d.rectangle((-60, 1600, W + 60, H), fill=(126, 76, 42, 255)); [d.rectangle((k * 180 - 8, 1612, k * 180 + 2, H), fill=(102, 60, 34, 255)) for k in range(7)]
    cx = lerp(W / 2, 280, v); s = lerp(1.25, .86, v)
    for k in range(3): q = [(cx - 70 * s + k * 50 * s + 20 * math.sin(t * 4 + j * .7 + k), 1575 - 385 * s - j * 12 * s) for j in range(12)]; d.line(q, fill=(230, 240, 255, 255), width=int(13 * s), joint="curve")
    c = coffee(); put(img, _scaled(c, int(c.width * s), int(c.height * s)), cx - 250 * s, 1600 - 430 * s)
    low = t > c2 + .18; paste_rot(img, price_tag("$" if low else "$$$", .62 * s * (pop(t, c2 + .18) if low else max(.7, pop(t, c2 - .04))), color=GREEN if low else YELLOW, txtcol=WHITE if low else NAVY, fs=170, w=330 if low else 470), cx, 1685, 5 * math.sin(t * 5))
    if t < c4 - .05:
        e = ease_out(clamp((t - c3 + .25) / .4))
        for k in range(6): sd = -1 if k % 2 else 1; x = W / 2 + sd * lerp(700, 330 + 100 * (k // 2), clamp(e * 1.3 - .1 * (k // 2))); p = _scaled(peep(PCOL[k], "feliz"), 180, 240); put(img, p, x - 90, 1330 - 30 * abs(math.sin(t * 11 + k)) + 60 * (k // 2) - 60)
        paste_rot(img, tag("1. LO QUE ATRAE: BARATO", max(.6, pop(t, c2 - .04)), BLUE, fs=58), W / 2, 800, -3)
    else:
        x = lerp(1400, 790, v); b = 1 + .08 * math.sin(math.pi * clamp((t - c5) / .25)); k_ = cake(); put(img, _scaled(k_, int(k_.width * .86 * b), int(k_.height * .86 * b)), x - 240 * b, 1600 - 378 * b); text_c(img, "+", 540, 1270, int(180 * max(.05, pop(t, c4 + .1))), WHITE, 12, NAVY)
        if t > c5 - .1:
            for k in range(14): g = random.Random(k); u = ((t - c5 + .1) / .9 - k / 14); w = u % 1; u >= 0 and coin3(img, 790 + g.uniform(-230, 230) * w, 1260 - 560 * w * (1 - w) * 1.6 + 120 * w * w - 40, 44 * clamp(w / .1) * clamp((1 - w) / .15), 0, abs(math.cos(t * 8 + k)))
        if t > c5 - .02: paste_rot(img, price_tag("$$$", .56 * max(.3, pop(t, c5 - .05)), color=YELLOW, fs=170, w=470), 790, 1685, -5 * math.sin(t * 5))
        paste_rot(img, tag("2. EL ANTOJO: GANANCIA", max(.6, pop(t, c4 - .05)), GREEN, fs=60), W / 2, 800, -3)

def purse(img, cx, cy, s, t, op):
    """Bolso del que se asoman crispetas (op = cuánto se asoman)."""
    d = ImageDraw.Draw(img); S = lambda v: v * s; d.arc((cx - S(150), cy - S(330), cx + S(150), cy + S(80)), 180, 360, fill=(110, 60, 150, 255), width=int(S(30)))
    for k in range(12): g = random.Random(k); popc(img, cx + S(-165 + 30 * k), cy + S(20 - (70 + 50 * math.sin(k * 2.1)) * op - 12 * abs(math.sin(t * 10 + k))), S(54), k * 50 + 8 * math.sin(t * 8 + k), k)
    d.polygon([(cx - S(210), cy), (cx + S(210), cy), (cx + S(265), cy + S(350)), (cx - S(265), cy + S(350))], fill=(150, 84, 200, 255)); d.polygon([(cx + S(60), cy), (cx + S(210), cy), (cx + S(265), cy + S(350)), (cx + S(100), cy + S(350))], fill=(126, 66, 176, 255)); d.rounded_rectangle((cx - S(222), cy - S(14), cx + S(222), cy + S(34)), radius=int(S(22)), fill=(184, 120, 230, 255)); d.rounded_rectangle((cx - S(46), cy + S(8), cx + S(46), cy + S(92)), radius=int(S(18)), fill=YELLOW + (255,))
    for q in (-1, 1): ex = cx + S(78) * q; ey = cy + S(185); d.ellipse((ex - S(40), ey - S(40), ex + S(40), ey + S(40)), fill=WHITE + (255,)); o = S(16) * math.sin(t * 5); d.ellipse((ex - S(19) + o, ey - S(19), ex + S(19) + o, ey + S(19)), fill=INK + (255,))
def S_end(t, D, img):
    c2, c3, c4 = at("o", "end"), at("escondidas?", "end"), at("Comenta", "end")
    if t < c4 - .05:
        bg28(img, t, True, (255, 190, 110)); a = t < c2 - .03; q1 = 1.0 if a else .84; bucket(img, 290, 1150, .66 * q1 * max(.8, pop(t, 0)), t, .8); q2 = pop(t, c2 - .03)
        if q2 > .05: purse(img, 790, 1240, 1.0 * q2, t, clamp((t - c3 + .1) / .25)); text_c(img, "¿ESCONDIDAS?", 785, 1720, int(58 * q2) + 1, WHITE, 8, NAVY); text_c(img, "VS", 535, 1400, int(110 * q2) + 1, YELLOW, 12, NAVY)
        text_c(img, "¿COMPRADAS?", 290, 1720, 58, WHITE, 8, NAVY); paste_rot(img, tag("¿TÚ QUÉ HACES?", max(.6, pop(t, 0)), RED, fs=88), W / 2, 800, -3)
        if t > c3: shake(img, t, c3 + .02, 16)
        return
    x, y, T = 620, 1160, t - D; bg28(img, t, True, (255, 170, 90)); erupt(img, T, x, y - 60, front=False); bucket(img, x, y + 14 * math.sin(T * 9), .84, T, .8); erupt(img, T, x, y - 60, front=True)
    headline(img, "¿COMPRADAS", "O ESCONDIDAS?", t, y=690); V.draw_princesa(img, 180, 1470, 0.5); comment_pill(img, t, D, c4 / D, y=1735); text_c(img, "EXTRATEGYX", W / 2, 1858, 34, (255, 255, 255, 190))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); img.putalpha(255); whip(img, t, direction=direction)
    return g

from segs31 import SEGS, FIRST  # noqa: E402
_PLAN = None
def at(word, scene, n=0):
    """Segundo (dentro de la escena) en que se dice `word` (n = repetición)."""
    global _PLAN
    if _PLAN is None: _PLAN = json.load(open("plan31.json")); _PLAN["txt"] = [w["text"] for w in json.load(open("in/words31.json"))]
    sg = _PLAN["segs"][[s for s, _ in SEGS].index(scene)]
    return [a for w, (a, b) in zip(_PLAN["txt"], _PLAN["words"]) if w == word and sg["start"] <= a + .001 < sg["end"]][n] - sg["start"]

_raw = {"pop_hook": S_hook, "corn": S_corn, "split": S_split, "keep": S_keep, "chain": S_chain, "jars": S_jars, "peor": S_peor, "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "pop_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((22, 66, 126), (9, 26, 62)) for k in SCN})
    R.IMPACT.update({"pop_hook", "peor"})
    V.MAIN = set(SCN)
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    if sys.argv[1] == "look":   # look plan salida.jpg escena:t ... (fotogramas sueltos)
        setup(); P = json.load(open(sys.argv[2])); V.WORDS[:] = [tuple(w) for w in P["words"]]; ims = []
        for a in sys.argv[4:]:
            nm, tt = a.split(":"); i = [s for s, _ in SEGS].index(nm); sg = P["segs"][i]; D = sg["end"] - sg["start"]; tt = min(float(tt), D - .03); c = sg["chunks"] + [sg["end"]]
            V.STATE["T"] = sg["start"] + tt; ims.append(V.frame(nm, tt, D, SEGS[i][1], [(c[k] - sg["start"], c[k + 1] - sg["start"]) for k in range(len(c) - 1)]).resize((360, 640)))
        sh = Image.new("RGB", (360 * min(6, len(ims)), 640 * ((len(ims) + 5) // 6))); [sh.paste(m, (360 * (k % 6), 640 * (k // 6))) for k, m in enumerate(ims)]; sh.save(sys.argv[3], quality=88); sys.exit()
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
