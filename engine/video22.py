"""Video #22: ¿Por qué el D1 es tan barato? (modelo hard discount). Uso: python3 video22.py plan|sheet|render ...
Fuentes: Forbes Colombia (17 may 2022): bodegas de no más de 250 m², estanterías con cajas a medio abrir, precios hasta 20 %
por debajo de la competencia. La República (6 oct 2025): más del 80 % de las ventas de D1 son marcas propias (~90 marcas).
NielsenIQ citado por Forbes Colombia (25 ago 2026): las cadenas de descuento duro concentran el 20,4 % de las ventas del retail.
Mejora visual vs #21: **transición "whip pan"** (barrido de cámara con desenfoque de movimiento horizontal al entrar a cada
escena) y **estelas de movimiento** en los objetos que vuelan (monedas y lujos que salen disparados); carrito de mercado con
ruedas que giran; cajas que caen con "squash"; dona 0→80 % con contador; tienda que se encoge; etiqueta que se tacha.
Final = mismo carrito del inicio (loop). No se dibuja el logo de la marca: solo se nombra en texto."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag, drop_y  # noqa
import video8 as V8

CARD = (196, 140, 82); CARD_D = (160, 108, 58); CARD_L = (222, 172, 112)
PROD = [(230, 57, 70), (60, 140, 230), (255, 190, 60), (90, 200, 120), (240, 110, 160), (150, 90, 230)]

def ptag(txt, sc, color=(255, 248, 235), fs=110, strike=0.0):
    return price_tag(txt, sc, color=color, w=int(font(fs).getlength(txt)) + 140, h=int(fs * 1.9), fs=fs, strike=strike)

def pop(t, t0, d=0.3, m=1.1): return clamp(ease_back(clamp((t - t0) / d)), 0, m)

# ---------- piezas ----------
def cart(img, cx, cy, s, t, n_items=5, roll=0.0):
    """Carrito de mercado con productos que rebotan; roll = distancia recorrida (gira las ruedas)."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    # productos dentro (detrás de la rejilla)
    for k in range(n_items):
        bx = cx - S(150) + k * S(70); by = cy - S(120) - S(14) * abs(math.sin(t * 6 + k))
        col = PROD[k % len(PROD)]
        if k % 2 == 0:
            d.rounded_rectangle((bx - S(32), by - S(90), bx + S(32), by + S(40)), radius=int(S(10)) + 1, fill=col + (255,), outline=NAVY + (255,), width=max(2, int(S(4))))
            d.rectangle((bx - S(32), by - S(40), bx + S(32), by - S(10)), fill=(255, 255, 255, 230))
        else:
            d.rounded_rectangle((bx - S(28), by - S(60), bx + S(28), by + S(40)), radius=int(S(26)) + 1, fill=col + (255,), outline=NAVY + (255,), width=max(2, int(S(4))))
            d.ellipse((bx - S(14), by - S(30), bx + S(14), by - S(2)), fill=(255, 255, 255, 220))
    # canasta
    basket = [(cx - S(230), cy - S(140)), (cx + S(230), cy - S(140)), (cx + S(180), cy + S(60)), (cx - S(190), cy + S(60))]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon(basket, fill=(200, 215, 240, 90))
    img.alpha_composite(lay)
    w = max(3, int(S(9)))
    for k in range(7):
        u = k / 6; x0 = lerp(cx - S(230), cx + S(230), u); x1 = lerp(cx - S(190), cx + S(180), u)
        d.line((x0, cy - S(140), x1, cy + S(60)), fill=(220, 228, 245, 255), width=max(2, int(S(5))))
    for k in range(3):
        u = k / 2; y = lerp(cy - S(140), cy + S(60), u)
        d.line((lerp(cx - S(230), cx - S(190), u), y, lerp(cx + S(230), cx + S(180), u), y), fill=(220, 228, 245, 255), width=max(2, int(S(5))))
    d.line(basket + [basket[0]], fill=(235, 240, 255, 255), width=w)
    # manija y chasis
    d.line((cx + S(230), cy - S(140), cx + S(300), cy - S(230), cx + S(360), cy - S(230)), fill=(235, 240, 255, 255), width=w, joint="curve")
    d.rounded_rectangle((cx + S(340), cy - S(248), cx + S(400), cy - S(212)), radius=int(S(16)) + 1, fill=RED + (255,))
    d.line((cx - S(190), cy + S(60), cx - S(170), cy + S(130), cx + S(170), cy + S(130)), fill=(235, 240, 255, 255), width=w)
    for wx in (cx - S(150), cx + S(140)):
        r = S(30); d.ellipse((wx - r, cy + S(130), wx + r, cy + S(130) + 2 * r), fill=(40, 46, 70, 255), outline=(235, 240, 255, 255), width=max(2, int(S(5))))
        a = roll / max(1, r)
        ccx, ccy = wx, cy + S(130) + r
        d.line((ccx - math.cos(a) * r * 0.8, ccy - math.sin(a) * r * 0.8, ccx + math.cos(a) * r * 0.8, ccy + math.sin(a) * r * 0.8), fill=(235, 240, 255, 255), width=max(2, int(S(5))))

def cbox(img, cx, cy, s, ang=0, open_p=1.0, k=0, squash=0.0, label=None):
    """Caja de cartón medio abierta con productos asomándose (así van en la estantería)."""
    S = lambda v: v * s
    w, h = int(S(260)) + 4, int(S(300)) + 4
    lay = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 10, 10 + S(80)
    for j in range(3):  # productos que asoman
        px = ox + S(45) + j * S(75); col = PROD[(k + j) % len(PROD)]
        d.rounded_rectangle((px - S(28), oy - S(70) * open_p, px + S(28), oy + S(60)), radius=int(S(12)) + 1, fill=col + (255,), outline=NAVY + (255,), width=max(2, int(S(4))))
        d.rectangle((px - S(28), oy - S(40) * open_p, px + S(28), oy - S(20) * open_p), fill=(255, 255, 255, 220))
    d.rectangle((ox, oy, ox + S(240), oy + S(190)), fill=CARD + (255,), outline=CARD_D + (255,), width=max(2, int(S(5))))
    d.polygon([(ox, oy + S(70)), (ox + S(240), oy + S(70)), (ox + S(240), oy + S(100)), (ox, oy + S(100))], fill=CARD_D + (255,))
    d.polygon([(ox, oy), (ox - S(10), oy - S(40) * open_p), (ox + S(70), oy - S(30) * open_p), (ox + S(60), oy)], fill=CARD_L + (255,))
    d.polygon([(ox + S(240), oy), (ox + S(250), oy - S(40) * open_p), (ox + S(170), oy - S(30) * open_p), (ox + S(180), oy)], fill=CARD_L + (255,))
    if label:
        text_c(lay, label, ox + S(120), oy + S(145), int(S(34)) + 1, NAVY)
    if squash > 0:
        lay = lay.resize((int(lay.width * (1 + 0.18 * squash)), max(1, int(lay.height * (1 - 0.18 * squash)))))
    paste_rot(img, lay, cx, cy + (S(30) * squash), ang)

def store(img, cx, cy, s, t, big=False):
    """Fachada genérica: supermercado grande (con letrero, luces y parqueadero) o tienda pequeña tipo bodega."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    if big:
        d.rectangle((cx - S(420), cy - S(360), cx + S(420), cy), fill=(230, 236, 250, 255), outline=NAVY + (255,), width=max(3, int(S(8))))
        d.rectangle((cx - S(420), cy - S(420), cx + S(420), cy - S(360)), fill=(120, 80, 200, 255))
        for k in range(9):
            x = cx - S(380) + k * S(95)
            d.ellipse((x, cy - S(405), x + S(26), cy - S(379)), fill=(255, 240, 150, int(160 + 95 * math.sin(t * 8 + k))))
        for k in range(6):
            x = cx - S(370) + k * S(130)
            d.rectangle((x, cy - S(300), x + S(100), cy - S(160)), fill=(150, 200, 255, 255), outline=NAVY + (255,), width=max(2, int(S(4))))
        d.rectangle((cx - S(90), cy - S(140), cx + S(90), cy), fill=(110, 170, 240, 255), outline=NAVY + (255,), width=max(2, int(S(5))))
        text_c(img, "SÚPER", cx, cy - S(470), int(S(70)) + 1, YELLOW, max(2, int(S(5))), NAVY)
    else:
        d.rectangle((cx - S(200), cy - S(260), cx + S(200), cy), fill=(236, 240, 250, 255), outline=NAVY + (255,), width=max(3, int(S(8))))
        for k in range(8):  # toldo de rayas
            col = RED if k % 2 == 0 else WHITE
            x0 = cx - S(220) + k * S(55)
            d.polygon([(x0, cy - S(300)), (x0 + S(55), cy - S(300)), (x0 + S(55), cy - S(230)), (x0, cy - S(230))], fill=col + (255,))
            d.pieslice((x0, cy - S(258), x0 + S(55), cy - S(203)), 0, 180, fill=col + (255,))
        d.rectangle((cx - S(60), cy - S(150), cx + S(60), cy), fill=(110, 170, 240, 255), outline=NAVY + (255,), width=max(2, int(S(5))))
        d.rectangle((cx - S(180), cy - S(170), cx - S(90), cy - S(70)), fill=(150, 200, 255, 255), outline=NAVY + (255,), width=max(2, int(S(4))))
        d.rectangle((cx + S(90), cy - S(170), cx + S(180), cy - S(70)), fill=(150, 200, 255, 255), outline=NAVY + (255,), width=max(2, int(S(4))))

def trail_coin(img, x, y, r, spin, vx, vy, n=5):
    """Moneda con estela de movimiento (copias translúcidas detrás de la trayectoria)."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(n, 0, -1):
        a = int(110 * (1 - k / (n + 1)))
        tx, ty = x - vx * k * 0.018, y - vy * k * 0.018
        ld.ellipse((tx - r, ty - r, tx + r, ty + r), fill=(255, 210, 63, a))
    img.alpha_composite(lay)
    coin(img, x, y, r, spin)

def donut(img, cx, cy, r, p, t):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 72, 120, 255))
    if p > 0: d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=YELLOW + (255,))
    ri = r * 0.58; d.ellipse((cx - ri, cy - ri, cx + ri, cy + ri), fill=(18, 28, 72, 255))
    text_c(img, "%d%%" % round(80 * p / 0.8 if p <= 0.8 else 80), cx, cy - 10, int(r * 0.42) + 1, YELLOW, 6, NAVY)

def trash(img, cx, cy, s, lid=0.0):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.polygon([(cx - S(110), cy - S(120)), (cx + S(110), cy - S(120)), (cx + S(85), cy + S(150)), (cx - S(85), cy + S(150))], fill=(120, 135, 170, 255), outline=NAVY + (255,))
    for k in (-1, 0, 1): d.line((cx + k * S(45), cy - S(90), cx + k * S(36), cy + S(125)), fill=(90, 100, 135, 255), width=max(2, int(S(8))))
    lay = Image.new("RGBA", (int(S(260)) + 4, int(S(60)) + 4), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((2, int(S(22)), int(S(258)), int(S(52))), radius=8, fill=(150, 165, 200, 255), outline=NAVY + (255,), width=3)
    ld.rectangle((int(S(105)), 2, int(S(155)), int(S(24))), fill=(150, 165, 200, 255), outline=NAVY + (255,), width=3)
    paste_rot(img, lay, cx - S(40) * lid, cy - S(140) - S(50) * lid, 35 * lid)

def lamp(img, cx, cy, s):
    """Candelabro de lujo (lo que no pagas)."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.line((cx, cy - S(70), cx, cy - S(20)), fill=GOLD + (255,), width=max(2, int(S(6))))
    d.arc((cx - S(80), cy - S(60), cx + S(80), cy + S(40)), 0, 180, fill=GOLD + (255,), width=max(3, int(S(10))))
    for k in (-1, 0, 1):
        x = cx + k * S(70); d.rectangle((x - S(8), cy - S(10), x + S(8), cy + S(10)), fill=WHITE + (255,))
        d.polygon([(x, cy - S(40)), (x - S(10), cy - S(14)), (x + S(10), cy - S(14))], fill=(255, 200, 60, 255))
    glow(img, cx, cy - S(20), int(S(90)) + 1, (255, 220, 120), 80)

def music_note(img, cx, cy, s, col=WHITE):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.ellipse((cx - S(40), cy + S(20), cx + S(10), cy + S(60)), fill=col + (255,))
    d.rectangle((cx + S(2), cy - S(80), cx + S(12), cy + S(40)), fill=col + (255,))
    d.polygon([(cx + S(12), cy - S(80)), (cx + S(60), cy - S(50)), (cx + S(60), cy - S(30)), (cx + S(12), cy - S(60))], fill=col + (255,))

def gift_bag(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(60), cy - S(50), cx + S(60), cy + S(80)), fill=PINK + (255,), outline=NAVY + (255,), width=max(2, int(S(5))))
    d.arc((cx - S(35), cy - S(95), cx + S(35), cy - S(5)), 180, 360, fill=NAVY + (255,), width=max(2, int(S(7))))
    pts = [(cx + S(26) * (1 if k % 2 == 0 else 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5), cy + S(15) + S(26) * (1 if k % 2 == 0 else 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=YELLOW + (255,))

def xmark(img, cx, cy, r, q):
    if q <= 0: return
    d = ImageDraw.Draw(img); rr = r * clamp(q, 0, 1.1)
    d.line((cx - rr, cy - rr, cx + rr, cy + rr), fill=RED + (255,), width=int(r * 0.22) + 1)
    d.line((cx - rr, cy + rr, cx + rr, cy - rr), fill=RED + (255,), width=int(r * 0.22) + 1)

def check(img, cx, cy, r, q):
    if q <= 0: return
    d = ImageDraw.Draw(img); rr = r * clamp(q, 0, 1.1)
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=GREEN + (255,), outline=WHITE + (255,), width=5)
    d.line((cx - rr * 0.45, cy, cx - rr * 0.1, cy + rr * 0.38, cx + rr * 0.5, cy - rr * 0.35), fill=WHITE + (255,), width=int(rr * 0.2) + 1, joint="curve")

def whip(img, t, dur=0.22, amt=300, direction=1):
    """Whip pan: barrido de cámara con desenfoque horizontal al entrar a la escena (nuevo en el #22)."""
    if t >= dur: return img
    u = 1 - ease_out(t / dur); dx = int(direction * amt * u); k = int(4 + 70 * u)
    a = np.asarray(img).astype(np.float32)
    a = np.roll(a, dx, axis=1)
    c = np.cumsum(np.pad(a, ((0, 0), (k, k), (0, 0)), mode="edge"), axis=1)
    b = (c[:, 2 * k:, :] - c[:, :-2 * k, :]) / (2 * k)
    b = b[:, :a.shape[1], :]
    out = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8), "RGBA")
    img.paste(out); return img

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, True)
    headline(img, "¿POR QUÉ EL D1", "ES TAN BARATO?", t, y=780)
    x = 640 + 40 * math.sin(t * 3)
    cart(img, x, 1450, 0.82, t, 5, roll=t * 400)
    # etiqueta de precio que se balancea y se tacha (visible desde el frame 0)
    q = max(0.75, pop(t, 0.0))
    ang = 14 * math.sin(t * 4)
    paste_rot(img, ptag("$10.000", 0.7 * q, fs=110, strike=clamp((t - 0.6) / 0.4)), 820, 1080 + 20 * math.sin(t * 5), ang)
    V.draw_princesa(img, 210, 1640, 0.6)

def S_strip(t, D, img):
    bg19(img, t, True, (255, 200, 120))
    c2 = 0.6
    # lujos que salen disparados con estela y X roja
    items = [(lamp, 260, 1120), (music_note, 800, 1120), (gift_bag, 260, 1440), (None, 620, 1440)]
    for k, (fn, x0, y0) in enumerate(items):
        tk = 0.85 + k * 0.3
        if t < tk:
            x, y = x0, y0 + 10 * math.sin(t * 5 + k)
        else:
            u = t - tk; vx = (-1 if x0 < W / 2 else 1) * 1800; vy = -900 + 2600 * u
            x, y = x0 + vx * u, y0 + (-900 * u + 1300 * u * u)
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for j in range(1, 5):
                ld.ellipse((x - vx * 0.012 * j - 40, y - 40 - (vy * 0.012 * j), x - vx * 0.012 * j + 40, y + 40 - vy * 0.012 * j), fill=(255, 255, 255, 60 - j * 12))
            img.alpha_composite(lay)
        if fn: fn(img, x, y, 1.4)
        else:
            d = ImageDraw.Draw(img)  # anuncio de TV
            d.rounded_rectangle((x - 110, y - 80, x + 110, y + 80), radius=16, fill=(30, 40, 80, 255), outline=WHITE + (255,), width=8)
            text_c(img, "ADS", x, y, 60, YELLOW)
        if t < tk + 0.05: xmark(img, x, y, 70, pop(t, tk - 0.25, 0.2))
    paste_rot(img, tag("SIN LUJOS", pop(t, 0.05), RED, fs=70), W / 2, 840, -3)

def S_boxes(t, D, img):
    bg19(img, t, False, (255, 210, 140))
    d = ImageDraw.Draw(img)
    for sy in (1260, 1620):  # estantería
        d.rectangle((70, sy, W - 70, sy + 26), fill=(150, 160, 190, 255), outline=NAVY + (255,), width=4)
    d.rectangle((70, 980, 92, 1720), fill=(150, 160, 190, 255)); d.rectangle((W - 92, 980, W - 70, 1720), fill=(150, 160, 190, 255))
    for k in range(6):
        row = k // 3; col = k % 3; t0 = 0.05 + k * 0.17
        x = 230 + col * 310; y1 = (1260 if row == 0 else 1620) - 120
        if t < t0: continue
        y, _ = drop_y(t, t0, y1 - 700, y1, 0.42)
        if y is None: continue
        sq = max(0.0, 1 - abs(t - t0 - 0.42) / 0.12) if t > t0 + 0.3 else 0.0
        cbox(img, x, y, 0.9, 0, clamp((t - t0) / 0.5), k, sq)
    paste_rot(img, tag("DIRECTO DE LA CAJA", pop(t, 0.1), WHITE, NAVY, fs=56, red=False), W / 2, 830, -2)

def S_small(t, D, img):
    bg19(img, t, True, (180, 220, 255))
    u = ease_out(clamp(t / 0.55))
    if u < 0.5:
        store(img, W / 2, 1600, 1.0 - 0.5 * u, t, big=True)
    else:
        store(img, W / 2, 1600, 0.9 + 0.08 * pop(t, 0.28), t, big=False)
        for k in range(3):  # empleados pocos: se ven por la puerta
            person_icon(img, 470 + k * 70, 1560, 0.7, [(120, 200, 255), (255, 190, 120), (200, 160, 255)][k])
    q = pop(t, 0.35)
    if q > 0:
        paste_rot(img, tag("≤ 250 m²", q, GREEN, fs=78), W / 2, 1010, 3)

def S_brand(t, D, img):
    bg19(img, t, True, (255, 220, 120))
    c2, c3 = 1.68, 2.44
    p = 0.8 * ease_out(clamp(t / 1.3))
    donut(img, W / 2, 1300, 300, p, t)
    if t > c3:
        q = pop(t, c3)
        for k in range(3):
            x = 190 + k * 250; y = 1750
            d = ImageDraw.Draw(img); col = PROD[k]
            d.rounded_rectangle((x - 80 * q, y - 110 * q, x + 80 * q, y + 110 * q), radius=int(16 * q) + 1, fill=col + (255,), outline=NAVY + (255,), width=5)
            d.rectangle((x - 80 * q, y - 26 * q, x + 80 * q, y + 26 * q), fill=(255, 255, 255, 235))
            text_c(img, "PROPIA", x, y, int(34 * q) + 1, NAVY)
    paste_rot(img, tag("MARCA PROPIA", pop(t, c2 - 0.6), RED, fs=64), W / 2, 870, -2)

def S_price(t, D, img):
    bg19(img, t, True, (140, 255, 170))
    c2 = 1.12
    paste_rot(img, ptag("$10.000", 0.95 * pop(t, 0.0), fs=120, strike=clamp((t - c2) / 0.35)), W / 2 - 170, 1100, -6)
    if t > c2:
        q = pop(t, c2 + 0.1)
        val = 10000 - 2000 * ease_out(clamp((t - c2) / 0.8))
        paste_rot(img, ptag("$%s" % format(int(round(val / 100) * 100), ",").replace(",", "."), 0.95 * q, color=YELLOW, fs=120), W / 2 + 40, 1460, 5)
        d = ImageDraw.Draw(img); ax = 160
        d.polygon([(ax - 50, 1300), (ax + 50, 1300), (ax + 50, 1450), (ax + 95, 1450), (ax, 1560), (ax - 95, 1450), (ax - 50, 1450)], fill=GREEN + (255,), outline=WHITE + (255,))
        text_c(img, "-20%", W / 2, 1780, int(130 * q) + 1, GREEN, 9, NAVY)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3, c4, c5 = 0.88, 2.36, 3.74, 5.2
    if t < c2:
        burst(img, W / 2, 1150, 0.95 * pop(t, 0.0, m=1.15), t, "¡Y LO PEOR!", YELLOW, RED)
        return
    if t < c3:
        store(img, 300, 1560, 0.58, t, big=True); store(img, 790, 1360, 0.6, t, big=False)
        text_c(img, "VS", W / 2 + 20, 1110, int(110 * pop(t, c2 + 0.2)) + 1, YELLOW, 8, NAVY)
        paste_rot(img, tag("LA COMPETENCIA", pop(t, c2), WHITE, NAVY, fs=56, red=False), W / 2, 840, -2)
        return
    # 5 monedas: una vuela con estela hacia la tienda pequeña
    store(img, 520, 1760, 0.62, t, big=False)
    for k in range(5):
        x0, y0 = 180 + k * 180, 1130
        if k == 4 and t > c4:
            u = clamp((t - c4) / 0.6); e = ease_out(u)
            x = lerp(x0, 520, e); y = lerp(y0, 1620, e) - 260 * math.sin(math.pi * e)
            if u < 1: trail_coin(img, x, y, 80, t * 6, -900, 900)
        else:
            q = pop(t, c3 + k * 0.1)
            if q > 0.2: coin(img, x0, y0 + 12 * math.sin(t * 5 + k), 80 * q, t * 3 + k)
    if t > c4 + 0.6:
        text_c(img, "1 DE CADA 5", W / 2, 1360, int(96 * pop(t, c4 + 0.6)) + 1, YELLOW, 8, NAVY)
    if t > c5:
        paste_rot(img, tag("20,4% DEL RETAIL", pop(t, c5), RED, fs=56), W / 2, 930, -3)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2, c3 = 1.4, 2.6
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1150, int(84 * pop(t, 0.0)) + 1, WHITE, 7, NAVY)
        return
    trash(img, 560, 1560, 1.0, lid=clamp((t - c2) / 0.3))
    keep = [("PRECIO", 1080), ("CALIDAD", 1240)]
    for k, (txt, y) in enumerate(keep):
        q = pop(t, c2 + 0.1 + k * 0.15)
        paste_rot(img, tag(txt, q, GREEN, fs=54), 300, y, -2)
        check(img, 520, y, 40, q)
    junk = [lamp, music_note, gift_bag]
    for k, fn in enumerate(junk):
        t0 = c3 + k * 0.28
        if t < t0: fn(img, 140 + k * 120, 1760, 0.8); continue
        u = clamp((t - t0) / 0.4); e = ease_out(u)
        x = lerp(140 + k * 120, 560, e); y = lerp(1760, 1400, e) - 180 * math.sin(math.pi * e)
        if u < 1: fn(img, x, y, 0.8 * (1 - 0.5 * e))

def S_end(t, D, img):
    bg19(img, t, True)
    x = 640 + 40 * math.sin(t * 3)
    cart(img, x, 1330, 0.66, t, 5, roll=t * 400)
    V.draw_princesa(img, 200, 1440, 0.58)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿CUÁL ES EL TUYO?", W / 2, 780, int(84 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

def with_whip(fn, direction):
    def g(t, D, img):
        fn(t, D, img); whip(img, t, direction=direction)
    return g

from segs22 import SEGS, FIRST  # noqa: E402
_raw = {"d1_hook": S_hook, "strip": S_strip, "boxes": S_boxes, "small": S_small, "brand": S_brand, "price": S_price,
        "peor": S_peor, "tip": S_tip, "end": S_end}
SCN = {k: (f if k == "d1_hook" else with_whip(f, 1 if i % 2 else -1)) for i, (k, f) in enumerate(_raw.items())}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"d1_hook", "boxes", "price", "peor"})
    V.MAIN = {"d1_hook", "end", "boxes"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
