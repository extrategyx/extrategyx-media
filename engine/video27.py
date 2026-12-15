"""Video #27: ¿Cómo gana plata Nequi, si es gratis? Uso: python3 video27.py plan|sheet|render ...
Fuentes: La República (31 ago 2026, entrevista a Andrés Vásquez, CEO): 29–29,5 millones de clientes, foco en el crédito, punto de
equilibrio alcanzado en septiembre de 2025. La República (10 nov 2026, Grupo Cibest): cartera de $2,469 billones al cierre del tercer
trimestre de 2026. El Colombiano (7 may 2023): ingresos = comisiones por servicios + intereses del crédito; no cobra cuota de manejo.
Valora Analitik (28 mar 2026): cumple 10 años (nació en 2016). 2016 → sep 2025 = nueve años sin ganancias.
Mejora visual vs #26: **monedas con física real** (simulación con gravedad, rebote, choques y rodamiento: `coin_sim()`): salen del celular
como fuente y se apilan en el piso sin atravesarse. Además: contador de billones tipo odómetro. Final = misma fuente (loop).
Sin logo ni colores de la marca (solo el nombre en texto)."""
import math, sys, random
from PIL import Image, ImageDraw
import numpy as np
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag, gift  # noqa
from video20 import bill  # noqa
from video22 import store, whip, xmark, check  # noqa
from video24 import shake  # noqa
import video8 as V8

PEOPLE = [(255, 170, 90), (120, 210, 230), (255, 120, 170), (120, 220, 140), (180, 130, 250), (255, 210, 63)]
TEAL = (36, 190, 190)

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

def put(img, lay, x, y):
    """alpha_composite que admite posiciones fuera del cuadro."""
    x, y = int(x), int(y); sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(lay.width, W - x), min(lay.height, H - y)
    if ex > sx and ey > sy: img.alpha_composite(lay.crop((sx, sy, ex, ey)), (x + sx, y + sy))

# ---------- monedas con física ----------
_CS = {}
def coin3(img, x, y, r, ang=0.0, tilt=1.0):
    """Moneda con canto y signo $, girada `ang` grados y vista de lado según `tilt` (1 = de frente)."""
    key = (int(r), int(ang / 8) % 45, int(tilt * 12))
    if key not in _CS:
        k = 3; n = int(r * 2.3) * k; c = n / 2; rr = r * k
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((c - rr, c - rr, c + rr, c + rr), fill=(176, 122, 22, 255))
        d.ellipse((c - rr * .93, c - rr * .93, c + rr * .93, c + rr * .93), fill=(255, 205, 66, 255))
        d.ellipse((c - rr * .74, c - rr * .74, c + rr * .74, c + rr * .74), fill=(236, 172, 40, 255))
        text_c(im, "$", c, c, int(rr * 1.05), (255, 232, 150, 255), int(rr * .05) + 1, (160, 108, 16))
        im = im.rotate(-key[1] * 8, resample=Image.BICUBIC)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)   # brillo fijo (la luz no gira con la moneda)
        sd.arc((c - rr * .84, c - rr * .84, c + rr * .84, c + rr * .84), 195, 265, fill=(255, 255, 255, 220), width=int(rr * .1))
        im.alpha_composite(sh); tl = max(0.16, key[2] / 12)
        im = im.resize((max(4, int(n / k * tl)), n // k), Image.LANCZOS)
        if tl < 0.9:  # canto visible cuando está de lado
            e = int(r * 0.2 * (1 - tl)) + 2; out = Image.new("RGBA", (im.width + e, im.height), (0, 0, 0, 0))
            dark = Image.new("RGBA", im.size, (150, 100, 16, 255)); dark.putalpha(im.getchannel("A"))
            for q in range(e, 0, -1): out.alpha_composite(dark, (q, 0))
            out.alpha_composite(im, (0, 0)); im = out
        _CS[key] = im
    im = _CS[key]; put(img, im, x - im.width / 2, y - im.height / 2)

def coin_sim(n, dur, emit, r=46, floor=1850, seed=27, x0=0, x1=W):
    """Simula n monedas: emit(k, rng) → (t de salida, x, y, vx, vy). Devuelve lista por fotograma de (x, y, ángulo, tilt)."""
    rng = random.Random(seed); E = [emit(k, rng) for k in range(n)]; te = np.array([e[0] for e in E])
    p = np.array([e[1:3] for e in E], float); v = np.array([e[3:5] for e in E], float)
    ang = np.array([rng.uniform(0, 360) for _ in E]); hit = np.full(n, -1.0); frames = []; SUB = 6; dt = 1 / 30 / SUB
    phase = np.array([rng.uniform(0, 6) for _ in E]); spin = np.array([rng.uniform(9, 15) for _ in E])
    for f in range(int(dur * 30) + 2):
        for s in range(SUB):
            T = f / 30 + s * dt; on = te <= T
            if not on.any(): continue
            v[on, 1] += 2600 * dt; old = p.copy(); p[on] += v[on] * dt
            idx = np.where(on)[0]
            touched = np.zeros(len(idx), bool)
            for it in range(5):
                q = p[idx]; dx = q[:, None, :] - q[None, :, :]; dist = np.sqrt((dx ** 2).sum(2)) + 1e-6
                ov = np.clip(2 * r - dist, 0, None); np.fill_diagonal(ov, 0)
                falling = v[idx, 1] < -50          # las que van subiendo no chocan entre sí
                ov[falling, :] = 0; ov[:, falling] = 0
                touch = ov.sum(1) > 0; touched |= touch
                p[idx] += 0.42 * (dx / dist[..., None] * ov[..., None]).sum(1)
                fl = p[idx, 1] > floor - r; p[idx, 1] = np.minimum(p[idx, 1], floor - r)
                p[idx, 0] = np.clip(p[idx, 0], x0 + r, x1 - r)
                for m in idx[touch | fl]:
                    if hit[m] < 0: hit[m] = T
            nv = (p - old) / dt
            wall = on & ((p[:, 0] <= x0 + r + .5) | (p[:, 0] >= x1 - r - .5)) & (np.abs(v[:, 0]) > 20); wv = -0.55 * v[:, 0]
            fl = on & (p[:, 1] >= floor - r - 0.5)
            bounce = fl & (v[:, 1] > 260); up = -0.32 * v[:, 1]
            v[on] = nv[on] * 0.995; v[bounce, 1] = up[bounce]; v[wall, 0] = wv[wall]
            tc = np.zeros(n, bool); tc[idx] = touched; tc &= ~bounce   # choque inelástico: no inyecta energía
            v[tc, 1] = np.maximum(v[tc, 1], -90); v[tc] *= 0.97
            v[fl, 0] *= 0.985; slow = on & (hit >= 0); v[slow] *= 0.992
            sp = np.hypot(v[:, 0], v[:, 1]); lim = 2300; big = sp > lim; v[big] *= (lim / sp[big])[:, None]
            ang[on] += np.degrees(v[on, 0] * dt / r)
        T = f / 30; row = []
        for k in range(n):
            if te[k] > T: continue
            air = abs(math.cos(phase[k] + spin[k] * (T - te[k])))
            u = 0 if hit[k] < 0 else clamp((T - hit[k]) / 0.18)
            row.append((p[k, 0], p[k, 1], ang[k], lerp(air, 1.0, u)))
        frames.append(row)
    return frames

_SIM = {}
PH = (600, 1245)   # celular del gancho
def fountain(t0=1.5):
    """Fuente de monedas que sale por arriba del celular (arranca con 1,5 s ya simulados: el fotograma 0 está lleno)."""
    if "f" not in _SIM:
        def emit(k, g):
            side = 1 if k % 2 else -1
            return (k * 0.085, PH[0] + g.uniform(-60, 60), PH[1] - 240, side * g.uniform(90, 400), -g.uniform(520, 860))
        _SIM["f"] = coin_sim(62, 7.5, emit)
    return _SIM["f"]

def draw_coins(img, fr, r=46):
    for (x, y, a, tl) in fr:
        q = clamp((y - 560) / 110)   # no tapan el subtítulo: aparecen creciendo por debajo de él
        if q > 0.15: coin3(img, x, y, r * q, a, tl)

def app_phone(img, cx, cy, s, ang=0, label="SALDO", val="$0", sub="GRATIS", col=TEAL, pulse=0.0):
    """Celular con una app de billetera genérica."""
    k = 1; w, h = int(330 * s), int(600 * s); S = lambda v: v * s
    lay = Image.new("RGBA", (w + 30, h + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((14, 20, w + 26, h + 30), radius=int(S(52)), fill=(0, 0, 0, 90))
    d.rounded_rectangle((4, 4, w + 4, h + 4), radius=int(S(52)), fill=(18, 20, 34, 255), outline=(120, 130, 170, 255), width=max(2, int(S(5))))
    d.rounded_rectangle((4 + S(18), 4 + S(18), w + 4 - S(18), h + 4 - S(18)), radius=int(S(38)), fill=(246, 249, 255, 255))
    d.rounded_rectangle((4 + S(18), 4 + S(18), w + 4 - S(18), 4 + S(270)), radius=int(S(38)), fill=col + (255,))
    d.rectangle((4 + S(18), 4 + S(200), w + 4 - S(18), 4 + S(270)), fill=col + (255,))
    d.rounded_rectangle((w / 2 - S(45), S(34), w / 2 + S(55), S(54)), radius=int(S(10)), fill=(18, 20, 34, 255))
    m = w / 2 + 4
    text_c(lay, label, m, S(100), int(S(36)) + 1, WHITE); text_c(lay, val, m, S(180), int(S(86 * (1 + .06 * pulse))) + 1, WHITE)
    for j in range(2):
        for i in range(3):
            x, y = 4 + S(75 + 90 * i), S(330 + 92 * j); c = PEOPLE[(i + 3 * j) % 6]
            d.rounded_rectangle((x - S(32), y - S(32), x + S(32), y + S(32)), radius=int(S(18)), fill=c + (255,))
            d.ellipse((x - S(12), y - S(12), x + S(12), y + S(12)), fill=WHITE + (255,))
    d.rounded_rectangle((4 + S(45), S(492), w + 4 - S(45), S(560)), radius=int(S(34)), fill=YELLOW + (255,))
    text_c(lay, sub, m, S(526), int(S(38)) + 1, NAVY)
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    put(img, lay, cx - lay.width / 2, cy - lay.height / 2)

def coin_scene(img, t):
    fr = fountain(); f = min(len(fr) - 1, int((t + 1.5) * 30))
    glow(img, PH[0], PH[1] - 240, 260, (255, 210, 63), 130)
    air = [c for c in fr[f] if c[1] < PH[1] + 350]; rest = [c for c in fr[f] if c[1] >= PH[1] + 350]
    draw_coins(img, air)
    app_phone(img, PH[0], PH[1] + 25 + 6 * math.sin(t * 5), 1.0, 3 * math.sin(t * 3), pulse=math.sin(t * 9))
    ImageDraw.Draw(img).rectangle((0, 1850, W, H), fill=(34, 40, 96, 255))
    draw_coins(img, rest)

# ---------- escenas ----------
def S_hook(t, D, img):
    bg19(img, t, True, (255, 200, 90))
    coin_scene(img, t)
    headline(img, "¿CÓMO GANA", "PLATA NEQUI?", t, y=690)
    V.draw_princesa(img, 205, 1650, 0.5)

def hat(img, cx, cy, s):
    """Sombrero de mago boca arriba."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.polygon([(cx - S(130), cy), (cx + S(130), cy), (cx + S(105), cy + S(250)), (cx - S(105), cy + S(250))], fill=(30, 26, 48, 255))
    d.ellipse((cx - S(105), cy + S(222), cx + S(105), cy + S(278)), fill=(30, 26, 48, 255))
    d.polygon([(cx - S(127), cy + S(30)), (cx + S(127), cy + S(30)), (cx + S(120), cy + S(90)), (cx - S(120), cy + S(90))], fill=RED + (255,))
    d.ellipse((cx - S(200), cy - S(42), cx + S(200), cy + S(42)), fill=(52, 46, 80, 255), outline=(110, 100, 160, 255), width=max(2, int(S(6))))
    d.ellipse((cx - S(128), cy - S(24), cx + S(128), cy + S(24)), fill=(10, 8, 20, 255))

def sparkle(img, x, y, r, col=WHITE):
    if r < 2: return
    ImageDraw.Draw(img).polygon([(x, y - r), (x + r * .2, y - r * .2), (x + r, y), (x + r * .2, y + r * .2), (x, y + r), (x - r * .2, y + r * .2), (x - r, y), (x - r * .2, y - r * .2)], fill=col + (255,))

def contract(img, cx, cy, q, ang=0, sign=1.0):
    if q < 0.05: return
    S = lambda v: v * q; w, h = int(S(440)), int(S(560)); lay = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((12, 16, w + 14, h + 18), radius=int(S(26)) + 1, fill=(0, 0, 0, 80)); d.rounded_rectangle((2, 2, w, h), radius=int(S(26)) + 1, fill=(255, 252, 242, 255))
    d.rounded_rectangle((2, 2, w, S(110)), radius=int(S(26)) + 1, fill=BLUE + (255,)); text_c(lay, "PRÉSTAMO", w / 2, S(56), int(S(58)) + 1, WHITE)
    for k in range(4): d.rounded_rectangle((S(45), S(150 + 46 * k), w - S(45 + 80 * (k % 2)), S(168 + 46 * k)), radius=int(S(8)) + 1, fill=(200, 208, 228, 255))
    d.line((S(60), S(480), w - S(60), S(480)), fill=(120, 130, 160, 255), width=int(S(5)) + 1)
    pts = [(S(90 + 2.6 * k), S(445 + 26 * math.sin(k * .22) * (1 - k / 140))) for k in range(int(100 * clamp(sign)) + 1)]
    if len(pts) > 1: d.line(pts, fill=(30, 60, 170, 255), width=int(S(9)) + 1, joint="curve")
    paste_rot(img, lay, cx, cy, ang)

def S_magic(t, D, img):
    c2, c3 = at("el", "magic"), at("está", "magic")
    bg19(img, t, True, (190, 120, 255))
    if t < c3:
        x = 735; y = 1380; V.draw_princesa(img, 300, 1600, 0.68)
        for k in range(9):  # monedas y chispas que "salen" del sombrero
            u = (t * 0.9 + k / 9) % 1; a = -math.pi / 2 + (k % 5 - 2) * 0.3
            px, py = x + math.cos(a) * 420 * u, y - 30 + math.sin(a) * 470 * u + 160 * u * u
            (coin3(img, px, py, 34, k * 40 + t * 200, abs(math.cos(t * 9 + k))) if k % 2 else sparkle(img, px, py, 34 * (1 - u) + 8, YELLOW))
        hat(img, x, y, 1.0)
        a = math.sin(t * 7) * 18; d = ImageDraw.Draw(img); wx, wy = 560, 1190
        ex, ey = wx + 150 * math.cos(math.radians(-50 + a)), wy + 150 * math.sin(math.radians(-50 + a))
        d.line((wx, wy, ex, ey), fill=(24, 20, 40, 255), width=22); d.line((lerp(wx, ex, .8), lerp(wy, ey, .8), ex, ey), fill=WHITE + (255,), width=22); sparkle(img, ex, ey, 34 + 12 * math.sin(t * 20), YELLOW)
        if t > 0.36: xmark(img, x, y + 60, 240, pop(t, 0.36)); paste_rot(img, tag("¿MAGIA?", pop(t, 0.36), RED, fs=84), W / 2, 850, -5); shake(img, t, 0.45, 18)
        return
    for k in range(7):  # billetes que caen detrás del contrato
        u = ((t - c3) * 0.7 + k / 7) % 1; bill(img, 110 + k * 145, lerp(760, 1980, u), 0.5, 30 * math.sin(t * 3 + k * 2))
    contract(img, W / 2, 1330, 1.18 * pop(t, c3, 0.25), -3, (t - c3 - 0.25) / 0.6)
    if t > c3 + 0.7: check(img, 790, 1620, 95, pop(t, c3 + 0.7))
    paste_rot(img, tag("EL NEGOCIO GRANDE", pop(t, c3), GREEN, fs=68), W / 2, 845, -3)

def S_free(t, D, img):
    c2, c3, c4 = at("tienen", "free"), at("y", "free"), at("cuota", "free")
    bg19(img, t, True, (120, 220, 255))
    n = 29.5 * ease_out(clamp((t + 0.12) / 1.15))
    for k in range(30):  # 1 persona = 1 millón
        i, j = k % 6, k // 6; x, y = 165 + i * 150, 1090 + j * 152; q = clamp(n - k)
        person_icon(img, x, y, 0.95, (64, 74, 130))
        if q > 0:
            b = pop(q, 0, 1.0); hop = 10 * abs(math.sin(t * 8 + k * .7)) if t > c2 else 0
            lay = Image.new("RGBA", (130, 170), (0, 0, 0, 0)); person_icon(lay, 65, 95, 0.95 * max(.3, b), PEOPLE[(k * 5 + j) % 6])
            if q < 1: lay.paste((0, 0, 0, 0), (int(130 * .5 + 1), 0, 130, 170)) if k == 29 else None
            put(img, lay, x - 65, y - 95 - hop)
    text_c(img, ("CASI 30 MILLONES" if n > 29.3 else "%d MILLONES" % max(1, round(n))), W / 2, 830, 92, YELLOW, 9, NAVY)
    text_c(img, "1 persona = 1 millón", W / 2, 925, 40, (215, 222, 250, 255))
    if t > c3:
        q = pop(t, c3, .25); lay = Image.new("RGBA", img.size, (8, 14, 44, int(150 * clamp((t - c3) / .2)))); img.alpha_composite(lay)
        paste_rot(img, tag("CUOTA DE MANEJO", q, BLUE, fs=80), W / 2, 1230, -3)
        if t > c4: text_c(img, "$0", W / 2, 1465, int(300 * lerp(1.7, 1, ease_out(clamp((t - c4) / .18)))), YELLOW, 14, NAVY); shake(img, t, c4 + .15)

def S_lend(t, D, img):
    c2, c3, c4 = at("les", "lend"), at("y", "lend"), at("intereses.", "lend")
    bg19(img, t, True, (120, 255, 190) if t < c3 else (255, 170, 90))
    d = ImageDraw.Draw(img); px, py, qx, qy = 235, 1330, 660, 1400
    d.ellipse((qx - 130, 1545, qx + 130, 1585), fill=(20, 26, 74, 255))
    for k in range(4):  # otras personas: a ellas no les presta
        person_icon(img, 470 + k * 135, 1080, 0.8, (84, 94, 150))
    app_phone(img, px, py + 6 * math.sin(t * 4), 1.0, 4, "PRÉSTAMO" if t > c2 else "SALDO", "$$$" if t > c2 else "$0", "APROBADO" if t > c2 else "GRATIS", pulse=math.sin(t * 9))
    person_icon(img, qx, qy - 10 * abs(math.sin(t * 9)) * (t > c2 + .4), 2.3, PEOPLE[0])
    if c2 < t < c3:
        u = clamp((t - c2) / 0.45); uu = u * u * (3 - 2 * u)
        bill(img, lerp(px + 60, qx, uu), lerp(py, qy + 40, uu) - 260 * math.sin(math.pi * uu), 0.75, 360 * uu)
        paste_rot(img, tag("TE PRESTA", pop(t, c2), GREEN, fs=84), 470, 850, -4)
    elif t >= c3:
        u = clamp((t - c3 - .05) / 0.55); uu = u * u * (3 - 2 * u); bx, by = lerp(qx, px + 40, uu), lerp(qy + 40, py - 20, uu) - 260 * math.sin(math.pi * uu)
        bill(img, bx, by, 0.75, -360 * uu)
        for k in range(5):  # los intereses van detrás
            u = clamp((t - c3 - .3 - .11 * k) / 0.5)
            if 0 < u < 1: uu = u * u * (3 - 2 * u); coin3(img, lerp(qx, px, uu), lerp(qy, py - 60, uu) - 320 * math.sin(math.pi * uu), 50, 300 * uu, abs(math.cos(8 * u)))
        n = sum(1 for k in range(5) if t > c3 + .8 + .11 * k)
        for k in range(n): coin3(img, px - 100 + k * 50, py + 60 - 8 * (k % 2), 42)
        paste_rot(img, tag("VUELVE CON MÁS" if t < c4 else "+ INTERESES", pop(t, c3 if t < c4 else c4), YELLOW if t < c4 else RED, NAVY if t < c4 else WHITE, fs=70 if t < c4 else 92), 480, 850, -4)

def odometer(img, cx, cy, target, p, fs=96):
    """Contador tipo odómetro: cada dígito gira y frena en orden, de izquierda a derecha."""
    f = font(fs); cw = f.getlength("0") + 8; dw = f.getlength(".") + 4; ws = [cw if c.isdigit() or c == "$" else dw for c in target]; tw = sum(ws); x = cx - tw / 2; hh = int(fs * 1.5)
    d = ImageDraw.Draw(img); d.rounded_rectangle((cx - tw / 2 - 26, cy - hh / 2 - 12, cx + tw / 2 + 26, cy + hh / 2 + 12), radius=30, fill=(12, 18, 50, 255), outline=YELLOW + (255,), width=6)
    k = 0; nd = sum(c.isdigit() for c in target)
    for c, w in zip(target, ws):
        if c.isdigit():
            u = clamp((p - 0.45 * k / nd) / 0.5); off = (1 - ease_out(u)) * (14 + k); v = int(c) + off; lay = Image.new("RGBA", (int(w), hh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((2, 0, w - 3, hh), radius=12, fill=(34, 48, 110, 255))
            fr = v - math.floor(v)
            for q in (0, 1): text_c(lay, str(int(math.floor(v) + q) % 10), w / 2, hh / 2 + (fr - q) * hh, fs, YELLOW if k == 0 else WHITE)
            put(img, lay, x, cy - hh / 2); k += 1
        else: text_c(img, c, x + w / 2, cy if c == "$" else cy + fs * .32, fs, YELLOW if c == "$" else WHITE)
        x += w

def S_bill(t, D, img):
    c2, c3 = at("dos", "billions"), at("de", "billions")
    bg19(img, t, True, (255, 200, 80))
    if "b" not in _SIM: _SIM["b"] = coin_sim(95, 4.2, lambda k, g: (k * 0.028, g.uniform(60, 1020), -60 - g.uniform(0, 200), g.uniform(-60, 60), 900), r=54, seed=5)
    fr = _SIM["b"]; ImageDraw.Draw(img).rectangle((0, 1850, W, H), fill=(34, 40, 96, 255))
    draw_coins(img, fr[min(len(fr) - 1, int((t + .75) * 30))], 54)
    odometer(img, W / 2, 1070, "$2.000.000.000.000", (t + .1) / 1.25, 78)
    if t > c2: paste_rot(img, tag("+ 2 BILLONES", pop(t, c2), RED, fs=104), W / 2, 845, -4); shake(img, t, c2 + .1, 20)
    ImageDraw.Draw(img).rounded_rectangle((W / 2 - 415, 1168, W / 2 + 415, 1226), radius=29, fill=(12, 18, 50, 255))
    text_c(img, "Cartera de créditos a sept. 2026 · La República", W / 2, 1195, 33, (222, 228, 250, 255), 4, NAVY)

def S_peor(t, D, img):
    c2, c3 = at("¡duró", "peor"), at("sin", "peor")
    bg19(img, t, True, (255, 110, 110))
    if t < c2: burst(img, W / 2, 1150, 0.95 * max(.5, pop(t, 0.0, m=1.15)), t, "¡Y LO PEOR!", YELLOW, RED); return
    d = ImageDraw.Draw(img)
    for k in range(9):  # 2016 … 2024: hojas de calendario que se voltean
        q = pop(t, c2 + .09 * k, .22)
        if q <= .05: continue
        x, y = 180 + (k % 3) * 235, 1090 + (k // 3) * 235; w, h = 104, 104 * min(1, q)
        d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=20, fill=WHITE + (255,)); d.rounded_rectangle((x - w, y - h, x + w, y - h + 52 * min(1, q)), radius=20, fill=RED + (255,))
        for s in (-48, 48): d.ellipse((x + s - 10, y - h - 8, x + s + 10, y - h + 14), fill=(60, 66, 96, 255))
        if q > .8: text_c(img, str(2016 + k), x, y - h + 28, 42, WHITE); xmark(img, x, y + 26, 48, pop(t, c2 + .09 * k + .12))
    n = min(9, 1 + int((t - c2) / .09))
    paste_rot(img, tag("%d AÑO%s" % (n, "S" if n > 1 else ""), pop(t, c2), YELLOW, NAVY, fs=104), 415, 845, -4)
    c5 = c3 + .95
    if c3 + .1 < t < c5: paste_rot(img, tag("SIN GANANCIAS", pop(t, c3 + .1, .18), RED, fs=86), 420, 1300, -9); shake(img, t, c3 + .22)
    if t > c5:
        q = pop(t, c5, .25); d = ImageDraw.Draw(img); x, y = 415, 1295
        d.rounded_rectangle((x - 310 * q, y - 190 * q, x + 310 * q, y + 190 * q), radius=44, fill=GREEN + (255,), outline=WHITE + (255,), width=10)
        text_c(img, "2025", x - 40 * q, y - 60 * q, int(140 * q) + 1, WHITE); check(img, x + 205 * q, y - 62 * q, 56, q); text_c(img, "¡por fin en equilibrio!", x, y + 85 * q, int(48 * q) + 1, WHITE)

def S_tip(t, D, img):
    c2, c3, c4, c5 = (at(w, "tip") for w in ("Regala", "que", "y", "un")); d = ImageDraw.Draw(img)
    bg19(img, t, False)
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 960, int(84 * max(.5, pop(t, 0.0))) + 1, WHITE, 7, NAVY); store(img, 440, 1640, 1.45, t); return
    if t < c3:
        glow(img, 430, 1330, 420, (255, 210, 63), 120); y = 1330 - 26 * abs(math.sin((t - c2) * 7)); gift(img, 430, y, 2.3 * pop(t, c2), 5 * math.sin(t * 9))
        for k in range(6): a = k * 1.05 + t * 2; sparkle(img, 430 + 330 * math.cos(a), 1320 + 300 * math.sin(a), 26 + 12 * math.sin(t * 12 + k), YELLOW)
        paste_rot(img, tag("GRATIS Y ÚTIL", pop(t, c2), GREEN, fs=86), W / 2, 850, -4); return
    # embudo: entra mucha gente gratis, sale plata del problema grande
    cx = 440; top, neck, out = 1130, 1440, 1560
    for k in range(13):
        u = ((t - c3) * 0.95 + k / 13) % 1; sx = cx + (k % 7 - 3) * 112
        x = lerp(sx, cx + (k % 3 - 1) * 26, clamp((u - .25) / .75)); person_icon(img, x, lerp(940, neck - 40, u), lerp(.82, .4, u), PEOPLE[k % 6])
    d.polygon([(cx - 390, top), (cx + 390, top), (cx + 70, neck), (cx + 70, out), (cx - 70, out), (cx - 70, neck)], fill=(70, 120, 230, 255))
    d.polygon([(cx - 390, top), (cx - 300, top), (cx - 30, neck), (cx - 30, out), (cx - 70, out), (cx - 70, neck)], fill=(120, 165, 250, 255))
    d.rounded_rectangle((cx - 412, top - 26, cx + 412, top + 26), radius=26, fill=(160, 195, 255, 255))
    text_c(img, "GRATIS", cx + 10, top + 105, 82, WHITE, 5, NAVY)
    if t > c4:
        for k in range(5):
            u = ((t - c4) * 1.1 + k / 5) % 1
            if (t - c4) * 1.1 + k / 5 > 1 or k == 4: coin3(img, cx + (k - 2) * 50 * u, out + 20 + 270 * u, 52, 200 * u, abs(math.cos(6 * u + k)))
    txt, col, tc, t1 = ("LA USAN MUCHO", BLUE, WHITE, c3) if t < c4 else (("AHÍ SÍ COBRA", YELLOW, NAVY, c4) if t < c5 else ("PROBLEMA GRANDE = $$", RED, WHITE, c5))
    paste_rot(img, tag(txt, pop(t, t1), col, tc, fs=80 if t < c5 else 68), W / 2, 830, -3)

def S_end(t, D, img):
    c2, c3 = at("más", "end"), at("Comenta", "end")
    bg19(img, t, t < c3, (255, 200, 90))
    if t < c3:
        V.draw_princesa(img, W / 2, 1600, 0.85)
        for k, (txt, col, x, y, t1) in enumerate((("¿PAGAR?", GREEN, 290, 800, .05), ("¿RECIBIR?", BLUE, 770, 890, .35), ("¿AHORRAR?", PINK, 330, 1050, .7))):
            if t > t1 or k == 0: paste_rot(img, tag(txt, max(.4 if k == 0 else 0.05, pop(t, t1)), col, fs=70), x, y + 8 * math.sin(t * 5 + k * 2), (-4, 4, -3)[k])
        return
    coin_scene(img, t - c3 + 1.2)
    text_c(img, "¿PARA QUÉ LA USAS?", W / 2, 740, int(82 * max(.6, pop(t, c3))), YELLOW, 9, NAVY)
    V.draw_princesa(img, 205, 1450, 0.5)
    comment_pill(img, t, D, c3 / D, y=1720); text_c(img, "EXTRATEGYX", W / 2, 1885, 34, (255, 255, 255, 190))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); whip(img, t, direction=direction)
    return g

from segs27 import SEGS, FIRST  # noqa: E402
_PLAN = None
def at(word, scene):
    """Segundo (dentro de la escena) en que se dice `word`, leído del plan: sin tiempos a mano."""
    global _PLAN
    if _PLAN is None:
        import json; _PLAN = json.load(open("plan27.json"))["segs"]
    i = [s for s, _ in SEGS].index(scene); return _PLAN[i]["chunks"][FIRST[i].index(word)] - _PLAN[i]["start"]

_raw = {"coins_hook": S_hook, "magic": S_magic, "free": S_free, "lend": S_lend, "billions": S_bill, "peor": S_peor, "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "coins_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"coins_hook", "peor"})
    V.MAIN = {"coins_hook", "magic", "free", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
