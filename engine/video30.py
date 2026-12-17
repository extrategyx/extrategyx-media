"""Video #30: ¿Cómo hacer que un cliente vuelva a comprar? Uso: python3 video30.py plan|sheet|render ...
Fuente: Dixon, Freeman y Toman (2010), "Stop Trying to Delight Your Customers", Harvard Business Review 88(7/8): más de 75.000 personas que
usaron el servicio al cliente de empresas. De quienes reportaron poco esfuerzo, el 94 % dijo que pensaba volver a comprar; de quienes tuvieron
dificultad para resolver su problema, el 81 % dijo que pensaba hablar mal. Son intenciones declaradas, no compras medidas.
Mejora visual vs #29: **mundo 3D en maqueta con cámara que orbita** (clase `Iso`: bloques con luz por cara, sombras proyectadas y orden de
profundidad): laberinto de verdad cuyas paredes suben y se hunden, muñequitos 3D (`peep()`), tienda y regalo 3D, confeti que gira en el aire."""
import math, sys, random, json
from PIL import Image, ImageDraw
import numpy as np
import render as R
import render2 as V
from scenes import *
from video3 import paw
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, burst  # noqa
from video19 import tag  # noqa
from video22 import whip, xmark, check  # noqa
from video24 import shake, _coeffs  # noqa
from video28 import bg28, pop, spring, put  # noqa
from video29 import card3d  # noqa
import video8 as V8

TEAL = (30, 170, 190); INK = (26, 34, 60); VIOLET = (150, 110, 235)
FLOOR = (36, 84, 142); FLOOR2 = (42, 94, 154); SHADE = (22, 56, 104); WALL = (112, 214, 226); WALLR = (246, 104, 110)
SS = 2

# ---------- motor de maqueta 3D ----------
def mul(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c)
class Iso:
    """Maqueta 3D ortográfica con cámara que orbita. x a la derecha, y hacia la cámara, z arriba (unidades = casillas)."""
    def __init__(s, cx, cy, k, yaw=25, pitch=46, ox=0.0, oy=0.0):
        s.cx, s.cy, s.k, s.ya, s.p, s.ox, s.oy = cx, cy, k, math.radians(yaw), math.radians(pitch), ox, oy; s.it = []
    def dep(s, x, y): return (x - s.ox) * math.sin(s.ya) + (y - s.oy) * math.cos(s.ya)
    def P(s, x, y, z=0):
        xr = (x - s.ox) * math.cos(s.ya) - (y - s.oy) * math.sin(s.ya)
        return (s.cx + xr * s.k) * SS, (s.cy + (s.dep(x, y) * math.sin(s.p) - z * math.cos(s.p)) * s.k) * SS
    def add(s, depth, fn): s.it.append((depth, len(s.it), fn))
    def _box(s, d, x0, y0, x1, y1, z0, z1, col, top=None):
        for nx, ny, a, b in ((1, 0, (x1, y0), (x1, y1)), (-1, 0, (x0, y0), (x0, y1)), (0, 1, (x0, y1), (x1, y1)), (0, -1, (x0, y0), (x1, y0))):
            if nx * math.sin(s.ya) + ny * math.cos(s.ya) <= 0: continue
            l = .62 + .2 * max(0, ny) - .12 * max(0, nx) + .05 * max(0, -nx)
            d.polygon([s.P(*a, z0), s.P(*b, z0), s.P(*b, z1), s.P(*a, z1)], fill=mul(col, l) + (255,))
        d.polygon([s.P(x0, y0, z1), s.P(x1, y0, z1), s.P(x1, y1, z1), s.P(x0, y1, z1)], fill=(top or col) + (255,))
    def box(s, x0, y0, x1, y1, z0, z1, col, top=None, depth=None):
        s.add(s.dep((x0 + x1) / 2, (y0 + y1) / 2) if depth is None else depth, lambda L, d: s._box(d, x0, y0, x1, y1, z0, z1, col, top))
    def flat(s, pts, col, depth=-1e8): s.add(depth, lambda L, d: d.polygon([s.P(*p) for p in pts], fill=col + (255,)))
    def shadow(s, x0, y0, x1, y1, h):
        a, b = .55 * h, .38 * h; s.flat([(x0, y1, .01), (x0, y0, .01), (x1, y0, .01), (x1 + a, y0 + b, .01), (x1 + a, y1 + b, .01), (x0 + a, y1 + b, .01)], SHADE)
    def disc(s, x, y, r, col=SHADE, depth=-9e7):
        def f(L, d): a, b = s.P(x, y, .02); r1 = r * s.k * SS; d.ellipse((a - r1, b - r1 * math.sin(s.p), a + r1, b + r1 * math.sin(s.p)), fill=col + (255,))
        s.add(depth, f)
    def sprite(s, im, x, y, z, h, depth=None, ang=0):
        """im apoyado en (x, y, z); h = alto en casillas."""
        def f(L, d):
            k = h * s.k * SS / im.height; q = _scaled(im, max(2, int(im.width * k)), max(2, int(im.height * k)))
            if ang: q = q.rotate(ang, Image.BICUBIC, expand=True)
            a, b = s.P(x, y, z); put(L, q, a - q.width / 2, b - q.height)
        s.add(s.dep(x, y) + .02 if depth is None else depth, f)
    def quad(s, lay, pts, depth):
        """Pega una imagen sobre 4 puntos 3D (arriba-izq, arriba-der, abajo-der, abajo-izq)."""
        def f(L, d):
            q = [s.P(*p) for p in pts]; x0, y0 = int(min(p[0] for p in q)), int(min(p[1] for p in q)); x1, y1 = int(max(p[0] for p in q)) + 1, int(max(p[1] for p in q)) + 1
            if x1 - x0 < 6 or y1 - y0 < 6: return
            c = _coeffs([(0, 0), (lay.width, 0), (lay.width, lay.height), (0, lay.height)], [(a - x0, b - y0) for a, b in q]); put(L, lay.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, c, Image.BILINEAR), x0, y0)
        s.add(depth, f)
    def render(s, img):
        L = img.resize((W * SS, H * SS), Image.NEAREST); d = ImageDraw.Draw(L)
        for _, _, fn in sorted(s.it, key=lambda v: v[:2]): fn(L, d)
        img.paste(L.reduce(SS)); img.putalpha(255)

_SC = {}
def _scaled(im, w, h):
    w, h = max(2, w // 2 * 2), max(2, h // 2 * 2); key = (id(im), w, h)
    if key not in _SC:
        if len(_SC) > 900: _SC.clear()
        _SC[key] = im.resize((w, h), Image.LANCZOS)
    return _SC[key]

_PP = {}
def peep(col, mood="ok"):
    """Muñequito redondo con luz y carita. mood: ok | feliz | bravo | triste."""
    key = (col, mood)
    if key in _PP: return _PP[key]
    w, h = 360, 480; y, x = np.mgrid[0:h, 0:w].astype(np.float32); m = Image.new("L", (w * 2, h * 2), 0); d = ImageDraw.Draw(m)
    d.ellipse((190, 10, 530, 350), fill=255); d.rounded_rectangle((110, 300, 610, 950), radius=240, fill=255); d.rectangle((110, 720, 610, 800), fill=255); m = m.resize((w, h), Image.LANCZOS)
    l = 1.12 - .5 * np.clip((x - 90) / 250, 0, 1) ** 1.5 - .22 * (y / h); l += .3 * np.exp(-(((x - 135) / 40) ** 2 + ((y - 50) / 34) ** 2)); l[175:] -= .16 * np.exp(-((y[175:] - 175) / 16) ** 2)
    rgb = np.clip(np.array(col)[None, None] * l[..., None], 0, 255); im = Image.fromarray(np.dstack([rgb, np.array(m)]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
    for s in (-1, 1):
        ex = 180 + s * 36; d.ellipse((ex - 17, 74, ex + 17, 114), fill=WHITE + (255,)); d.ellipse((ex - 9, 84, ex + 11, 110), fill=INK + (255,))
        if mood == "bravo": d.line((ex - s * 20, 76, ex + s * 22, 58), fill=INK + (255,), width=11)
    if mood == "feliz": d.chord((148, 104, 212, 156), 0, 180, fill=(120, 26, 50, 255))
    elif mood in ("bravo", "triste"): d.arc((154, 130, 206, 172), 190, 350, fill=INK + (255,), width=9)
    else: d.arc((160, 112, 200, 142), 15, 165, fill=INK + (255,), width=8)
    _PP[key] = im; return im
PCOL = [YELLOW, (255, 138, 61), PINK, (120, 200, 250), VIOLET, (250, 250, 255)]

_LB = {}
def label(txt, col, tc, w, h, fs):
    key = (txt, col, w)
    if key not in _LB: im = Image.new("RGBA", (w, h), col + (255,)); text_c(im, txt, w / 2, h / 2, fs, tc); _LB[key] = im
    return _LB[key]

def shop3d(I, x, y, s=1.0, open_=0.0):
    """Tienda 3D (frente hacia +y). (x, y) = centro de la base."""
    a, b, h = 2.5 * s, 1.3 * s, 2.7 * s; dp = I.dep(x, y); yf = y + b; I.shadow(x - a, y - b, x + a, yf, h * .8)
    def f(L, d):
        I._box(d, x - a, y - b, x + a, yf, 0, h, (246, 240, 226), (222, 214, 196)); F = lambda u0, v0, u1, v1, c: d.polygon([I.P(x + u0 * s, yf, v0 * s), I.P(x + u1 * s, yf, v0 * s), I.P(x + u1 * s, yf, v1 * s), I.P(x + u0 * s, yf, v1 * s)], fill=c + (255,))
        F(-.62, 0, .62, 1.62, (96, 58, 40)); F(-.52, 0, .52, 1.52, tuple(int(lerp(p, q, open_)) for p, q in zip((86, 160, 220), (255, 226, 130))))
        for u in (-2.15, 1.0): F(u - .08, .6, u + 1.23, 1.62, (96, 58, 40)); F(u, .68, u + 1.15, 1.54, (150, 214, 250)); F(u + .12, .8, u + .3, 1.45, (206, 238, 255))
        n = 10
        for k in range(n):  # toldo en pendiente
            u0, u1 = -2.75 + 5.5 * k / n, -2.75 + 5.5 * (k + 1) / n; c = RED if k % 2 == 0 else WHITE
            d.polygon([I.P(x + u0 * s, yf, 2.25 * s), I.P(x + u1 * s, yf, 2.25 * s), I.P(x + u1 * s, yf + .5 * s, 1.86 * s), I.P(x + u0 * s, yf + .5 * s, 1.86 * s)], fill=c + (255,)); d.polygon([I.P(x + u0 * s, yf + .5 * s, 1.86 * s), I.P(x + u1 * s, yf + .5 * s, 1.86 * s), I.P(x + u1 * s, yf + .5 * s, 1.66 * s), I.P(x + u0 * s, yf + .5 * s, 1.66 * s)], fill=mul(c, .8) + (255,))
        I._box(d, x - 1.9 * s, yf - .3 * s, x + 1.9 * s, yf, h, h + 1.0 * s, YELLOW, (255, 232, 150))
    I.add(dp, f); I.quad(label("TU NEGOCIO", (222, 178, 40), NAVY, 760, 200, 116), [(x - 1.9 * s, yf, h + 1.0 * s), (x + 1.9 * s, yf, h + 1.0 * s), (x + 1.9 * s, yf, h), (x - 1.9 * s, yf, h)], dp + .001)

# ---------- laberinto ----------
N = 11
def _maze(seed=30):
    g = random.Random(seed); w = [[1] * N for _ in range(N)]; st = [(1, 1)]; w[1][1] = 0
    while st:
        x, y = st[-1]; o = [(dx, dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)) if 0 < x + dx < N and 0 < y + dy < N and w[y + dy][x + dx]]
        if not o: st.pop(); continue
        dx, dy = g.choice(o); w[y + dy // 2][x + dx // 2] = 0; w[y + dy][x + dx] = 0; st.append((x + dx, y + dy))
    w[0][5] = 0; w[N - 1][5] = 0; return w
MZ = _maze()
def _route():
    """Recorrido torpe: entra y va probando callejones (DFS con retrocesos)."""
    out = []; seen = set()
    def go(x, y):
        seen.add((x, y)); out.append((x + .5, y + .5))
        for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
            a, b = x + dx, y + dy
            if 0 <= a < N and 0 < b < N and not MZ[b][a] and (a, b) not in seen: go(a, b); out.append((x + .5, y + .5))
    go(5, N - 1); return out
RT = _route()
def along(p, pts):
    p = clamp(p, 0, len(pts) - 1.001); i = int(p); u = p - i; return lerp(pts[i][0], pts[i + 1][0], u), lerp(pts[i][1], pts[i + 1][1], u)

def maze(I, hf, col=WALL, path=0.0):
    """hf(x, y) = alto de cada pared (0 = hundida)."""
    I.box(-1, -5, N + 1, N + 2.4, -1.0, 0, FLOOR, depth=-1e9)
    for y in range(-5, N + 2):
        for x in range(-1, N + 1):
            if (x + y) % 2: I.flat([(x, y, 0), (x + 1, y, 0), (x + 1, y + 1, 0), (x, y + 1, 0)], FLOOR2, -9.9e8)
    if path > 0:
        y1 = N + 1.6; y0 = lerp(y1, -1.6, path); I.flat([(5, y0, .01), (6, y0, .01), (6, y1, .01), (5, y1, .01)], YELLOW, -8e7)
        for k in range(int(y0) + 1, int(y1)):
            if k % 2: I.flat([(5.2, k + .7, .02), (5.5, k + .3, .02), (5.8, k + .7, .02), (5.8, k + .95, .02), (5.5, k + .55, .02), (5.2, k + .95, .02)], (214, 160, 20), -7e7)
    for y in range(N):
        for x in range(N):
            if MZ[y][x]:
                h = hf(x, y)
                if h > .03: I.shadow(x, y, x + 1, y + 1, h); I.box(x, y, x + 1, y + 1, 0, h, col)

# ---------- regalo y confeti ----------
def confetti(img, t, cx, cy, n=90, T=2.0, front=False, power=1.0):
    d = ImageDraw.Draw(img)
    for k in range(n):
        if (k % 3 == 0) != front: continue
        g = random.Random(k * 13 + 5); u = ((t + 1.1) / T + g.random()) % 1; a = math.radians(-90 + g.uniform(-52, 52)); v = g.uniform(700, 1350) * power
        x = cx + math.cos(a) * v * u * .95 + 26 * math.sin(t * 6 + k); y = cy + math.sin(a) * v * 1.55 * u + 1500 * u * u * power; s = g.uniform(15, 30) * clamp(u / .08) * clamp((1 - u) / .1) * (1.5 if front else 1)
        if s < 2 or y > H + 40: continue
        p, q = t * g.uniform(5, 11) + k, t * g.uniform(3, 8) + k * 2; co, si = math.cos(q), math.sin(q); f = math.cos(p); c = (YELLOW, RED, PINK, TEAL, WHITE, GREEN, (255, 138, 61))[k % 7]; L = .7 + .3 * abs(f)
        d.polygon([(x + (px * co - py * f * si) * s, y + (px * si + py * f * co) * s) for px, py in ((-1, -.6), (1, -.6), (1, .6), (-1, .6))], fill=mul(c, L) + (255,))

def gift3d(img, t, cx, cy, k, bounce=1.0):
    """Regalo 3D que se abre a saltos; el confeti sale de adentro."""
    yaw = 28 + 14 * math.sin(t * 2.1); hop = abs(math.sin(t * 4.4 + .9)); lift = (.75 + .95 * hop) * bounce; sq = 1 - .06 * math.cos(t * 8.8 + 1.8)
    I = Iso(cx, cy, k, yaw, 36); a, h = 1.7, 2.5 * sq; I.disc(.35, .25, 2.75, (8, 30, 62))
    def rib(d, r, z0, z1, g):
        for q in ([(-g, r), (g, r)], [(r, -g), (r, g)]):
            l = .84 if q[0][1] == r else .6; d.polygon([I.P(*q[0], z0), I.P(*q[1], z0), I.P(*q[1], z1), I.P(*q[0], z1)], fill=mul(YELLOW, l + .08) + (255,))
    def base(L, d): I._box(d, -a, -a, a, a, 0, h, (236, 60, 78), (96, 14, 34)); rib(d, a, 0, h, .34)
    I.add(0, base); I.render(img); confetti(img, t, cx, cy - h * k * math.cos(I.p) - 10, front=False)
    J = Iso(cx + 9 * math.sin(t * 9), cy, k, yaw + 5 * math.sin(t * 5), 36); b = 1.9; z = h + lift; P_ = J.P
    def lid(L, d):
        J._box(d, -b, -b, b, b, z, z + .72, (250, 92, 106), (255, 112, 124))
        for q in ([(-.36, b), (.36, b)], [(b, -.36), (b, .36)]): d.polygon([P_(*q[0], z), P_(*q[1], z), P_(*q[1], z + .72), P_(*q[0], z + .72)], fill=mul(YELLOW, .9) + (255,))
        for q in ([(-.36, -b), (.36, -b), (.36, b), (-.36, b)], [(-b, -.36), (b, -.36), (b, .36), (-b, .36)]): d.polygon([P_(*p, z + .72) for p in q], fill=YELLOW + (255,))
        x, y = P_(0, 0, z + .85); r = k * SS
        for s in (-1, 1): d.ellipse((x + s * .62 * r - .62 * r, y - .78 * r, x + s * .62 * r + .62 * r, y + .16 * r), fill=(255, 224, 110, 255), outline=(206, 150, 20, 255), width=int(.12 * r)); d.ellipse((x + s * .62 * r - .26 * r, y - .5 * r, x + s * .62 * r + .26 * r, y - .12 * r), fill=(206, 150, 20, 255))
        d.ellipse((x - .3 * r, y - .52 * r, x + .3 * r, y + .12 * r), fill=YELLOW + (255,), outline=(206, 150, 20, 255), width=int(.08 * r))
    J.add(0, lid); J.render(img); confetti(img, t, cx, cy - h * k * .8, front=True)

_GF = None
def mini_gift():
    global _GF
    if _GF is None:
        _GF = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(_GF); d.rounded_rectangle((40, 120, 260, 296), radius=14, fill=RED + (255,)); d.rounded_rectangle((24, 84, 276, 146), radius=14, fill=(252, 96, 108, 255)); d.rectangle((128, 84, 172, 296), fill=YELLOW + (255,))
        for s in (0, 1): d.ellipse((66 + s * 88, 22, 146 + s * 88, 92), outline=YELLOW + (255,), width=20)
    return _GF

# ---------- escenas ----------
def S_hook(t, D, img):
    bg28(img, t, True, (255, 190, 110)); gift3d(img, t, 600, 1660, 150)
    t0 = at("clientes!", "gift_hook") - .1
    if t > t0:
        q = pop(t, t0, .22); d = ImageDraw.Draw(img); e = 205 * q
        for a in (-1, 1): d.line((600 - e, 1500 - a * e, 600 + e, 1500 + a * e), fill=WHITE + (255,), width=78)
        xmark(img, 600, 1500, 190, q); shake(img, t, t0 + .06, 22)
    headline(img, "¡NO SORPRENDAS", "A TUS CLIENTES!", t, y=700); V.draw_princesa(img, 180, 1660, 0.5)

def maze_cam(t, y0=0.0, k=53, w=1.0): return Iso(W / 2 + 10, 1330 + y0, k, 24 + 9 * math.sin(t * w + .4), 47, N / 2, N / 2 - 1.6)

def S_maze(t, D, img):
    c2 = at("volver.", "maze"); bg28(img, t, True, (255, 120, 120)); I = maze_cam(t)
    maze(I, lambda x, y: 1.35 * clamp(ease_back(clamp((t + .16 - .018 * (x + (N - y))) / .26)), 0, 1.12)); shop3d(I, N / 2, -3.0)
    x, y = along(1 + t * 11.5, RT); I.disc(x, y, .42); z = .16 * abs(math.sin(t * 16)); I.sprite(peep(YELLOW, "triste"), x, y, z + .3, 2.5, I.dep(x, y) + .6); I.sprite(mini_gift(), x, y, z + 2.65, 1.25, I.dep(x, y) + .61)
    I.render(img)
    a, b = I.P(x, y, 4.5); a, b = a / SS, b / SS
    for k in range(3): u = (t * 1.6 + k / 3) % 1; text_c(img, "?", a + (k - 1) * 58 + 10 * math.sin(t * 6 + k), b - 70 * u, int(76 * math.sin(math.pi * clamp(u * .9 + .08))) + 8, YELLOW, 7, NAVY)
    paste_rot(img, tag("NO VOLVIÓ" if t > c2 else "¿Y EL CAMINO?", pop(t, c2) if t > c2 else max(.6, pop(t, 0)), RED if t > c2 else BLUE, fs=88), W / 2, 800, -3)
    if t > c2: shake(img, t, c2 + .05, 16)

def S_study(t, D, img):
    c2, c3 = at("setenta", "study"), at("lo", "study"); bg28(img, t, False, (80, 190, 220)); I = Iso(W / 2, 1270, 92, 32 + 5 * math.sin(t * .8), 42); sp = t * 2.3; m = int(sp); fr = sp - m
    for j in range(-9, 13):
        for i in range(-9, 10):
            x, y = i * 1.25, (j + fr) * 1.25; px, py = I.P(x, y); px, py = px / SS, py / SS
            if not (-90 < px < W + 90 and 900 < py < H + 190): continue
            n = (i * 7 + (j - m) * 13) % 97; q = clamp((py - 900) / 110); q *= clamp(ease_back(clamp((t + .45 - .03 * (n % 9)) / .3)), 0, 1.1)
            if q < .08: continue
            I.disc(x + .12, y + .08, .42 * q, (10, 44, 84)); I.sprite(peep(PCOL[n % 6], "feliz" if n % 4 == 0 else "ok"), x, y, .12 * abs(math.sin(t * 7 + n)), 1.62 * q)
    I.render(img)
    n = 75000 * ease_out(clamp((t + .1) / (c2 + .95))); y = 900; d = ImageDraw.Draw(img); d.rounded_rectangle((110, y - 135, W - 110, y + 140), radius=56, fill=(10, 22, 52, 255), outline=YELLOW + (255,), width=8)
    text_c(img, "{:,}".format(int(n)).replace(",", "."), W / 2, y - 30, 168, YELLOW, 4, NAVY); text_c(img, "clientes encuestados", W / 2, y + 88, 52, WHITE)
    if t > c3 - .1: q = pop(t, c3 - .1, .2); d = ImageDraw.Draw(img); d.rounded_rectangle((60, 1660, 735, 1800), radius=34, fill=WHITE + (255,)); text_c(img, "Harvard Business Review", 397, 1706, int(45 * q) + 1, NAVY); text_c(img, "Dixon, Freeman y Toman, 2010", 397, 1762, int(37 * q) + 1, (80, 96, 130))

def S_easy(t, D, img):
    c2, c3 = at("todo", "easy"), at("fácil.", "easy"); bg28(img, t, True, (90, 230, 160)); I = maze_cam(t + 2.2); s0 = .1
    maze(I, lambda x, y: 1.35 * (1 - ease_out(clamp((t - s0 - .045 * abs(x - 5) - .03 * (N - y)) / .3))), path=ease_out(clamp((t - s0 - .1) / .5)))
    u = clamp((t - c2 + .15) / (D - c2 - .1)); e = u * u * (3 - 2 * u); shop3d(I, N / 2, -3.0, 1.0, clamp((e - .5) / .3))
    for k in range(7):
        v = clamp(e * 1.2 - .13 * k); y = lerp(N + 1.4 + .9 * min(k, 1), -1.2, v); x = 5.5
        if v < .995 and (k < 2 or v > 0): I.disc(x, y, .42, (204, 158, 30)); I.sprite(peep(PCOL[(k + 1) % 6] if k else (255, 138, 61), "feliz"), x, y, .5 * abs(math.sin(t * 11 + k)), 2.3)
    I.render(img)
    paste_rot(img, tag("FÁCIL" if t > c3 - .05 else "SIN VUELTAS", pop(t, c3 - .05) if t > c3 - .05 else max(.6, pop(t, 0)), GREEN, fs=100), W / 2, 800, -3)
    if t > c3: check(img, 870, 1010, 92, pop(t, c3))

def S_ninety(t, D, img):
    c2, c3, c4 = at("noventa", "ninety"), at("pensaban", "ninety"), at("volver", "ninety"); bg28(img, t, True, (90, 230, 160)); I = Iso(W / 2 - 10, 1445, 64, 34 + 8 * math.sin(t * .9), 48, 4.5, 4.5)
    I.box(-.8, -.8, 9.8, 9.8, -.9, 0, FLOOR, depth=-1e9); cnt = 0; OUT = {7, 23, 48, 61, 76, 92}
    for j in range(10):
        for i in range(10):
            k = j * 10 + i; w = t - c2 + .25 - .048 * (i + j) * .95; on = k not in OUT and w > 0; cnt += on; z = 0.0
            if on and w < .4: z = 1.5 * math.sin(math.pi * w / .4)
            elif on: z = .14 * abs(math.sin(t * 8 + i + j))
            I.flat([(i - .46, j - .46, 0), (i + .46, j - .46, 0), (i + .46, j + .46, 0), (i - .46, j + .46, 0)], (34, 150, 96) if on else FLOOR2, -9e8)
            I.disc(i + .08, j + .05, .34 * (1 - .25 * z), (20, 104, 70) if on else SHADE); I.sprite(peep((70, 220, 130) if on else (160, 174, 200), "feliz" if on else "ok"), i, j, z, 1.42)
    I.render(img)
    if t < c2 - .12: paste_rot(img, tag("POCO ESFUERZO", max(.6, pop(t, 0)), BLUE, fs=92), W / 2, 820, -3)
    else:
        z = pop(t, c2 - .12, .25); text_c(img, "%d de 100" % cnt, W / 2, 800, int(170 * max(.3, z)), YELLOW, 14, NAVY)
        if t > c3: paste_rot(img, tag("VOLVERÍAN A COMPRAR", pop(t, c3), GREEN, fs=62), W / 2, 950, -2)

_BB = None
def grawl():
    global _BB
    if _BB is None:
        _BB = Image.new("RGBA", (420, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(_BB); d.rounded_rectangle((8, 8, 412, 224), radius=80, fill=WHITE + (255,), outline=RED + (255,), width=12); d.polygon([(170, 214), (250, 214), (206, 292)], fill=WHITE + (255,)); d.line((170, 219, 206, 290, 250, 219), fill=RED + (255,), width=12, joint="curve"); text_c(_BB, "#%&!", 210, 112, 124, RED)
    return _BB

def S_peor(t, D, img):
    c2, c3, c4, c5 = at("¡a", "peor"), at("difícil,", "peor"), at("ocho", "peor"), at("mal!", "peor"); bg28(img, t, True, (255, 100, 100))
    if t < c2 - .04: burst(img, W / 2, 1180, 1.25 * max(.6, pop(t, 0.0, m=1.15)), t, "¡Y LO PEOR!", YELLOW, RED); return
    u = t - c2 + .04
    if t < c4 - .08:
        I = maze_cam(u * 1.3 + .5, 20, 55); g = lambda x, y: .5 + 1.5 * clamp(ease_back(clamp((t - c3 + .5 - .02 * (x + y)) / .35)), 0, 1.1); maze(I, g, WALLR); shop3d(I, N / 2, -3.0)
        for k in range(4):
            x, y = along(4 + 17 * k + u * 6, RT); I.disc(x, y, .42); I.sprite(peep(PCOL[k], "triste"), x, y, .35 + .16 * abs(math.sin(t * 13 + k)), 2.0, I.dep(x, y) + .6)
        I.render(img); paste_rot(img, tag("¡DIFÍCIL!" if t > c3 - .05 else "SIN SALIDA", pop(t, c3 - .05) if t > c3 - .05 else max(.6, pop(u, 0)), RED, fs=100), W / 2, 800, -3)
        shake(img, t, c3, 18); return
    I = Iso(W / 2, 1490, 168, 20 + 6 * math.sin(t * 1.2), 42, 2, .55); I.box(-.75, -.75, 4.75, 2.0, -.5, 0, (120, 34, 60), (150, 44, 74), depth=-1e9); n = 0
    for j in range(2):
        for i in range(5):
            k = j * 5 + i; w = t - c4 + .1 - .085 * k; bad = k not in (4, 5) and w > 0; n += bad; z = .22 * math.sin(math.pi * clamp(w / .25)) if bad else 0; y = j * 1.35; sx = .03 * math.sin(t * 45 + k) if bad else 0
            I.disc(i + .07, y + .05, .36, (104, 26, 50)); I.sprite(peep((240, 66, 78) if bad else (120, 200, 250), "bravo" if bad else "ok"), i + sx, y, z, 1.3)
            v = t - c5 + .32 - .05 * k
            if bad and v > 0: I.sprite(grawl(), i + .1, y, 1.4 + .05 * math.sin(t * 12 + k), .55 * clamp(ease_back(clamp(v / .22)), .05, 1.1), I.dep(i, y) + .4, 5 * math.sin(t * 14 + k * 2))
    I.render(img); text_c(img, "%d de 10" % n, W / 2, 800, 170, YELLOW, 14, NAVY)
    if t > c5 - .05: paste_rot(img, tag("HABLARÍAN MAL", pop(t, c5 - .05), RED, fs=76), W / 2, 950, -2); shake(img, t, c5, 20)

_ID = None
def idcard():
    """Documento genérico (no imita un documento real)."""
    global _ID
    if _ID is None:
        _ID = Image.new("RGBA", (820, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(_ID); d.rounded_rectangle((0, 0, 819, 519), radius=46, fill=(250, 246, 232, 255)); d.rounded_rectangle((0, 0, 819, 130), radius=46, fill=TEAL + (255,)); d.rectangle((0, 70, 819, 130), fill=TEAL + (255,)); text_c(_ID, "CÉDULA", 410, 64, 88, WHITE)
        d.rounded_rectangle((44, 170, 284, 470), radius=24, fill=(190, 222, 240, 255)); p = peep((255, 138, 61), "feliz").resize((218, 290), Image.LANCZOS); _ID.alpha_composite(p.crop((0, 0, 218, 264)), (55, 206))
        text_c(_ID, "N.º 1 2 3 …", 550, 218, 70, INK)
        for k, w in enumerate((420, 340, 250)): d.rounded_rectangle((330, 292 + k * 62, 330 + w, 324 + k * 62), radius=16, fill=(196, 204, 220, 255))
    return _ID

def S_tip(t, D, img):
    c2, c3, c4, c5, c6, c7 = at("Quita", "tip"), at("precio", "tip"), at("un", "tip", 1), at("y", "tip"), at("la", "tip", 1), at("dos", "tip")
    bg28(img, t, t < c2, (90, 210, 225))
    if t < c3 - .04:
        I = Iso(W / 2 - 30, 1370, 74, 17 + 8 * math.sin(t * 1.3), 44, 0, 2.2); I.box(-3.6, -2.6, 3.6, 8.2, -.8, 0, FLOOR, depth=-1e9); I.flat([(-.8, 1.3, 0), (.8, 1.3, 0), (.8, 7.8, 0), (-.8, 7.8, 0)], FLOOR2); shop3d(I, 0, -.6, 1.15, clamp((t - c2 - .6) / .3)); cols = (RED, (255, 138, 61), VIOLET); left = 3
        for k in range(3):
            y = 2.0 + k * 1.55; u = t - c2 - .02 - .2 * (2 - k); z = 0 if t > .12 * k else 0
            if u < .34:
                q = clamp(u / .34); left -= u > .15; h = .95; zz = 5 * q * q + 0; sh = 1 - q
                if sh > .05: I.shadow(-1.2, y, 1.2, y + .55, h * sh); I.box(-1.2 * sh - .1, y, 1.2 * sh + .1, y + .55, zz, zz + h * (.4 + .6 * sh), cols[k])
                if q < .2: I.quad(label("PASO %d" % (3 - k), mul(cols[k], .82), WHITE, 500, 200, 118), [(-1.2, y + .55, h), (1.2, y + .55, h), (1.2, y + .55, 0), (-1.2, y + .55, 0)], I.dep(0, y + .275) + .01)
            else: left -= 1
        e = ease_out(clamp((t - c2 - .55) / .5)); y = lerp(7.1, 1.7, e); I.disc(0, y, .5); I.sprite(peep(YELLOW, "feliz" if e > 0 else "triste"), 0, y, .45 * abs(math.sin(t * 11)) * (0 < e < 1), 1.9); I.render(img)
        if t < c2: text_c(img, "¿TU NEGOCIO?", W / 2, 800, int(98 * max(.6, pop(t, 0.0))) + 1, WHITE, 9, NAVY)
        else: paste_rot(img, tag("QUITA PASOS", pop(t, c2), RED, fs=100), W / 2, 800, -3)
        return
    if t < c4 - .04:
        u = t - c3 + .04; I = Iso(W / 2 - 40, 1640, 112, 18 + 10 * math.sin(t * 1.5), 34); I.box(-3.4, -2, 3.4, 2.6, -.6, 0, FLOOR, depth=-1e9); shop3d(I, 0, -.3, 1.15, 1); I.disc(-2.2, 2.0, .45); I.sprite(peep(PINK, "feliz"), -2.2, 2.0, .2 * abs(math.sin(t * 9)), 1.8); I.render(img)
        a = 16 * math.exp(-2.2 * u) * math.sin(u * 13); y = lerp(700, 1130, min(1.06, spring(u, 0))); ImageDraw.Draw(img).line((570, 600, 570, y - 130), fill=(220, 228, 240, 255), width=8); paste_rot(img, price_tag("$50.000", 1.16, fs=120, w=690), 570, y, a)
        paste_rot(img, tag("1. PRECIO VISIBLE", max(.6, pop(u, 0)), BLUE, fs=78), W / 2, 800, -3); return
    if t < c5 - .04:
        u = t - c4 + .04; m = ease_out(clamp((u - .22) / .28)); cs = ((250, 92, 150), (120, 110, 240), (40, 160, 235)); 
        for k in range(3):
            a = -math.pi / 2 + k * 2.094 + u * 1.6; r = 290 * (1 - m); x, y = W / 2 - 30 + r * math.cos(a), 1350 + r * math.sin(a)
            if m < .9: chat_icon(img, x, y, .98, cs[k], t + k)
        if u > .3: chat_icon(img, W / 2 - 30, 1350, 1.75 * pop(u, .28, .25), GREEN, t, True)
        paste_rot(img, tag("2. UN SOLO CHAT", max(.6, pop(u, 0)), BLUE, fs=84), W / 2, 800, -3); return
    u = t - c5 + .04; q = max(.7, pop(u, 0))
    card3d(img, idcard(), 500, 1180, 1.0 * q, 24 * math.sin(t * 2.6), 8, -4)
    if t > c6: v = ease_out(clamp((t - c6) / .3)); card3d(img, idcard(), lerp(1300, 560, v), lerp(1500, 1500, v), .94, 20 * math.sin(t * 2.6 + 1), 6, lerp(30, 6, v))
    if t > c7 - .05: text_c(img, "x2", 880, 1290, int(190 * pop(t, c7 - .05)) + 1, YELLOW, 14, NAVY); d = ImageDraw.Draw(img); e = 200 * pop(t, c7 + .12); [d.line((560 - e, 1500 - s * e, 560 + e, 1500 + s * e), fill=WHITE + (255,), width=72) for s in (-1, 1) if e > 5]; xmark(img, 560, 1500, 186, pop(t, c7 + .12)); shake(img, t, c7 + .18, 22)
    paste_rot(img, tag("3. UNA SOLA VEZ", max(.6, pop(u, 0)), BLUE, fs=84), W / 2, 800, -3)

def chat_icon(img, cx, cy, s, col, t, one=False):
    if s < .1: return
    k = 2; lay = Image.new("RGBA", (int(330 * s * k), int(310 * s * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); S = lambda v: v * s * k
    d.rounded_rectangle((S(22), S(26), S(318), S(236)), radius=int(S(80)), fill=(0, 20, 50, 110)); d.polygon([(S(70), S(200)), (S(150), S(214)), (S(66), S(296))], fill=mul(col, .85) + (255,)); d.rounded_rectangle((S(12), S(12), S(308), S(222)), radius=int(S(80)), fill=col + (255,)); d.rounded_rectangle((S(40), S(26), S(280), S(60)), radius=int(S(17)), fill=mul(col, 1.18) + (255,))
    if one: text_c(lay, "1", S(160), S(122), int(S(150)), WHITE)
    else:
        for j in range(3): y = 120 - 14 * max(0, math.sin(t * 9 - j * .8)); d.ellipse((S(80 + j * 62), S(y - 18), S(116 + j * 62), S(y + 18)), fill=WHITE + (255,))
    paste_rot(img, lay.resize((lay.width // k, lay.height // k), Image.LANCZOS), cx, cy, 5 * math.sin(t * 3))

def S_end(t, D, img):
    c2, c3 = at("repetirla?", "end"), at("Comenta", "end")
    if t < c3 - .05:
        bg28(img, t, True, (90, 210, 225)); n = 0
        for k in range(6):
            t0 = -.3 + .2 * k if k < 2 else .12 + .24 * (k - 1); q = spring(t, t0)
            if q < .03: continue
            n += 1; g = random.Random(k + 3); v = ease_out(clamp((t - t0) / .25)); card3d(img, idcard(), 600 + g.uniform(-70, 70), lerp(2100, 1620 - 84 * k, v), .74, 12 * math.sin(t * 2 + k), 34, g.uniform(-13, 13))
        V.draw_princesa(img, 190, 1500, 0.5); 
        paste_rot(img, tag("¿CUÁNTAS VECES?", max(.6, pop(t, 0)), RED, fs=84), W / 2, 760, -3); z = 1 + .25 * (1 - clamp((t * 4) % 1)) * (t < 1.4); text_c(img, "x%d" % n, 860, 985, int(180 * z), YELLOW, 15, NAVY); return
    bg28(img, t, True, (255, 190, 110)); gift3d(img, t - D, 600, 1490, 128); text_c(img, "¿CUÁNTAS VECES?", W / 2, 720, int(96 * max(.6, pop(t, c3 - .05))), YELLOW, 10, NAVY)
    V.draw_princesa(img, 180, 1480, 0.5); comment_pill(img, t, D, c3 / D, y=1735); text_c(img, "EXTRATEGYX", W / 2, 1858, 34, (255, 255, 255, 190))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); img.putalpha(255); whip(img, t, direction=direction)
    return g

from segs30 import SEGS, FIRST  # noqa: E402
_PLAN = None
def at(word, scene, n=0):
    """Segundo (dentro de la escena) en que se dice `word` (n = repetición): cualquier palabra hablada, no solo inicios de chunk."""
    global _PLAN
    if _PLAN is None: _PLAN = json.load(open("plan30.json")); _PLAN["txt"] = [w["text"] for w in json.load(open("in/words30.json"))]
    sg = _PLAN["segs"][[s for s, _ in SEGS].index(scene)]
    return [a for w, (a, b) in zip(_PLAN["txt"], _PLAN["words"]) if w == word and sg["start"] <= a + .001 < sg["end"]][n] - sg["start"]

_raw = {"gift_hook": S_hook, "maze": S_maze, "study": S_study, "easy": S_easy, "ninety": S_ninety, "peor": S_peor, "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "gift_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((22, 66, 126), (9, 26, 62)) for k in SCN})
    R.IMPACT.update({"gift_hook", "peor"})
    V.MAIN = {"gift_hook", "maze", "easy", "ninety", "peor", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
