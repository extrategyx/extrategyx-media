"""Video #20: ¿Por qué gastas más cuando pagas con tarjeta? (Prelec y Simester 2001, Marketing Letters 12(1)). Uso: python3 video20.py plan|sheet|render ...
Mejora visual vs #19: primer "golpe de cámara" (sacudida de pantalla) cuando cae el martillo de la subasta; tarjeta con brillo
holográfico que la recorre; datáfono que se ilumina y dice APROBADO mientras sale un recibo cada vez más largo; "dolorímetro" con
aguja que oscila (efectivo en rojo vs tarjeta en verde); compradores que levantan la mano para pujar; sello AGOTADO que cae;
código QR que se dibuja módulo a módulo y celular que lo escanea. Final = mismo datáfono del inicio (loop)."""
import math, sys, random
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, comment_pill, PINK  # noqa
from video13 import GREEN, GOLD, burst, person_icon  # noqa
from video19 import bg19, tag, heart  # noqa
import video8 as V8

CASH = (70, 170, 100); CASH_D = (40, 120, 70); CARD1 = (40, 90, 200); CARD2 = (120, 70, 220)
ORANGE_B = (240, 130, 50)

def credit_card(img, cx, cy, s, ang=0, shine=0.0):
    """Tarjeta genérica (sin marca) con chip, número y brillo holográfico que la recorre (shine 0..1)."""
    S = lambda v: v * s
    w, h = int(S(520)) + 4, int(S(330)) + 4
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for y in range(h):  # degradado azul → violeta
        u = y / max(1, h - 1); c = tuple(int(lerp(CARD1[i], CARD2[i], u)) for i in range(3))
        d.line((0, y, w, y), fill=c + (255,))
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=int(S(34)) + 1, fill=255)
    # brillo diagonal
    if 0 < shine < 1:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        x = lerp(-w * 0.4, w * 1.3, shine)
        sd.polygon([(x, 0), (x + S(90), 0), (x - S(60), h), (x - S(150), h)], fill=(255, 255, 255, 120))
        lay.alpha_composite(sh)
    lay.putalpha(mask)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((S(50), S(105), S(135), S(170)), radius=int(S(12)) + 1, fill=GOLD + (255,), outline=(180, 130, 40, 255), width=max(1, int(S(3))))
    d.line((S(50), S(137), S(135), S(137)), fill=(180, 130, 40, 255), width=max(1, int(S(3))))
    for k in range(3):  # ondas sin contacto
        d.arc((S(150) + k * S(14), S(110) - k * S(6), S(190) + k * S(28), S(165) + k * S(6)), -50, 50, fill=(255, 255, 255, 200), width=max(1, int(S(5))))
    f = font(max(8, int(S(38))))
    d.text((S(50), S(210)), "••••  ••••  ••••  2026", font=f, fill=(255, 255, 255, 235))
    d.ellipse((w - S(150), h - S(95), w - S(85), h - S(35)), fill=(255, 210, 63, 220))
    d.ellipse((w - S(110), h - S(95), w - S(45), h - S(35)), fill=(230, 57, 70, 200))
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=int(S(34)) + 1, outline=(255, 255, 255, 150), width=max(1, int(S(4))))
    sh2 = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    ImageDraw.Draw(sh2).rounded_rectangle((18, 22, w + 12, h + 16), radius=int(S(34)) + 1, fill=(0, 0, 0, 80))
    sh2.alpha_composite(lay, (0, 0))
    paste_rot(img, sh2, cx, cy, ang)

def bill(img, cx, cy, s, ang=0):
    """Billete genérico verde con signo $."""
    S = lambda v: v * s
    w, h = int(S(380)) + 4, int(S(190)) + 4
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(S(14)) + 1, fill=CASH + (255,), outline=CASH_D + (255,), width=max(2, int(S(6))))
    d.rounded_rectangle((S(18), S(18), w - S(18), h - S(18)), radius=int(S(10)) + 1, outline=(200, 240, 210, 255), width=max(1, int(S(4))))
    d.ellipse((w / 2 - S(55), h / 2 - S(55), w / 2 + S(55), h / 2 + S(55)), fill=(200, 240, 210, 255))
    text_c(lay, "$", w / 2, h / 2, int(S(80)) + 1, CASH_D)
    paste_rot(img, lay, cx, cy, ang)

def pos(img, cx, cy, s, t, approved=0.0, label="APROBADO"):
    """Datáfono: cuerpo oscuro, pantalla que se vuelve verde con APROBADO, teclado."""
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.ellipse((cx - S(230), cy + S(330), cx + S(230), cy + S(390)), fill=(0, 0, 0, 70))
    d.rounded_rectangle((cx - S(200), cy - S(330), cx + S(200), cy + S(350)), radius=int(S(60)) + 1, fill=(40, 44, 60, 255), outline=(20, 22, 32, 255), width=max(2, int(S(6))))
    scr = tuple(int(lerp(a, b, approved)) for a, b in zip((70, 90, 130), (60, 190, 110)))
    d.rounded_rectangle((cx - S(150), cy - S(270), cx + S(150), cy - S(60)), radius=int(S(20)) + 1, fill=scr + (255,))
    if approved > 0.5:
        q = clamp(ease_back(clamp((approved - 0.5) * 2)), 0, 1.1)
        d.line((cx - S(50) * q, cy - S(185), cx - S(10) * q, cy - S(145), cx + S(60) * q, cy - S(225)), fill=WHITE + (255,), width=max(2, int(S(16))), joint="curve")
        text_c(img, label, cx, cy - S(95), int(S(36) * q) + 1, WHITE)
    else:
        for k in range(3):
            a = 0.4 + 0.6 * abs(math.sin(t * 6 - k * 0.7))
            d.ellipse((cx - S(60) + k * S(60) - S(14), cy - S(165) - S(14), cx - S(60) + k * S(60) + S(14), cy - S(165) + S(14)), fill=(255, 255, 255, int(255 * a)))
    for r in range(4):
        for c in range(3):
            x = cx - S(100) + c * S(100); y = cy + S(10) + r * S(78)
            col = (230, 57, 70) if (r == 3 and c == 0) else ((90, 200, 120) if (r == 3 and c == 2) else (90, 96, 120))
            d.rounded_rectangle((x - S(38), y - S(26), x + S(38), y + S(26)), radius=int(S(12)) + 1, fill=col + (255,))

def receipt(img, cx, ytop, ybot, s):
    """Recibo que sale (de ybot hacia arriba hasta ytop)."""
    if ybot - ytop < 4: return
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(120), ytop, cx + S(120), ybot), fill=(252, 250, 244, 255))
    zz = [(cx - S(120) + k * S(20), ytop - (S(10) if k % 2 else 0)) for k in range(13)]
    d.polygon(zz + [(cx + S(120), ytop + 2), (cx - S(120), ytop + 2)], fill=(252, 250, 244, 255))
    y = ytop + S(30)
    while y < ybot - S(10):
        d.line((cx - S(90), y, cx + S(40), y), fill=(170, 175, 195, 255), width=max(2, int(S(9))))
        d.line((cx + S(60), y, cx + S(95), y), fill=(230, 57, 70, 255), width=max(2, int(S(9))))
        y += S(36)

def gavel(img, cx, cy, s, ang):
    """Martillo de subasta; ang en grados (0 = cabeza abajo golpeando)."""
    S = lambda v: v * s
    w = int(S(520)) + 4
    lay = Image.new("RGBA", (w, w), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    m = w / 2
    d.rounded_rectangle((m - S(18), m - S(30), m + S(18), m + S(240)), radius=int(S(14)) + 1, fill=(150, 95, 55, 255), outline=(90, 55, 30, 255), width=max(1, int(S(4))))
    d.rounded_rectangle((m - S(130), m - S(110), m + S(130), m + S(10)), radius=int(S(26)) + 1, fill=(170, 110, 60, 255), outline=(90, 55, 30, 255), width=max(2, int(S(6))))
    d.rectangle((m - S(110), m - S(110), m - S(80), m + S(10)), fill=GOLD + (255,))
    d.rectangle((m + S(80), m - S(110), m + S(110), m + S(10)), fill=GOLD + (255,))
    paste_rot(img, lay, cx, cy, ang)

def ball(img, cx, cy, r, rot=0.0):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ORANGE_B + (255,), outline=(90, 40, 20, 255), width=max(2, int(r / 12)))
    w = max(2, int(r / 14))
    d.line((cx - r, cy, cx + r, cy), fill=(90, 40, 20, 255), width=w)
    d.line((cx, cy - r, cx, cy + r), fill=(90, 40, 20, 255), width=w)
    off = r * 0.55 * math.cos(rot)
    d.arc((cx - r - off, cy - r, cx + r * 0.2 - off, cy + r), -70, 70, fill=(90, 40, 20, 255), width=w)
    d.arc((cx - r * 0.2 + off, cy - r, cx + r + off, cy + r), 110, 250, fill=(90, 40, 20, 255), width=w)

def ticket(img, cx, cy, s, ang, t):
    S = lambda v: v * s
    w, h = int(S(560)) + 4, int(S(280)) + 4
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(S(26)) + 1, fill=(255, 248, 225, 255), outline=NAVY + (255,), width=max(2, int(S(6))))
    for k in range(9):
        d.ellipse((S(400) - S(8), S(20) + k * S(30) - S(6), S(400) + S(8), S(20) + k * S(30) + S(6)), fill=NAVY + (140,))
    ball(lay, S(200), S(140), S(70), t * 3)
    text_c(lay, "BOLETA", S(480), S(95), int(S(36)) + 1, NAVY)
    text_c(lay, "VIP", S(480), S(160), int(S(52)) + 1, RED)
    paste_rot(img, lay, cx, cy, ang)

def stamp(img, cx, cy, q, txt="AGOTADO", ang=-14):
    if q <= 0: return
    s = clamp(q, 0, 1.2); sc = 1 + 1.2 * (1 - clamp(q))
    f = font(int(86 * sc) + 1); tw = int(f.getlength(txt)) + 60
    lay = Image.new("RGBA", (tw + 30, int(170 * sc) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(240 * clamp(s))
    d.rounded_rectangle((10, 10, lay.width - 10, lay.height - 10), radius=20, outline=RED + (a,), width=int(12 * sc) + 1)
    bb = d.textbbox((0, 0), txt, font=f)
    d.text(((lay.width - bb[2] - bb[0]) / 2, (lay.height - bb[3] - bb[1]) / 2), txt, font=f, fill=RED + (a,))
    paste_rot(img, lay, cx, cy, ang)

def gauge(img, cx, cy, r, val, ghost=None, t=0.0):
    """Dolorímetro: semicírculo verde→rojo con aguja (val 0..1)."""
    d = ImageDraw.Draw(img)
    d.pieslice((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), 180, 360, fill=(255, 255, 255, 235))
    n = 30
    for k in range(n):
        u = k / n; col = (int(lerp(90, 230, u)), int(lerp(200, 57, u)), int(lerp(120, 70, u)))
        d.pieslice((cx - r, cy - r, cx + r, cy + r), 180 + 180 * u, 180 + 180 * (u + 1 / n) + 0.5, fill=col + (255,))
    d.pieslice((cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62), 180, 360, fill=(255, 255, 255, 255))
    if ghost is not None:
        a = math.radians(180 + 180 * ghost)
        d.line((cx, cy, cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95), fill=(230, 57, 70, 120), width=16)
    a = math.radians(180 + 180 * clamp(val))
    d.line((cx, cy, cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92), fill=NAVY + (255,), width=20)
    d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=NAVY + (255,))

QR_BITS = [[random.Random(20 * 1000 + i * 31 + j).random() < 0.5 for j in range(21)] for i in range(21)]
def qr(img, cx, cy, size, prog=1.0):
    """Código QR decorativo (aleatorio, no apunta a nada) que se dibuja módulo a módulo."""
    d = ImageDraw.Draw(img); m = size / 21; x0, y0 = cx - size / 2, cy - size / 2
    d.rectangle((x0 - m, y0 - m, x0 + size + m, y0 + size + m), fill=WHITE + (255,))
    def finder(fx, fy):
        d.rectangle((x0 + fx * m, y0 + fy * m, x0 + (fx + 7) * m, y0 + (fy + 7) * m), fill=NAVY + (255,))
        d.rectangle((x0 + (fx + 1) * m, y0 + (fy + 1) * m, x0 + (fx + 6) * m, y0 + (fy + 6) * m), fill=WHITE + (255,))
        d.rectangle((x0 + (fx + 2) * m, y0 + (fy + 2) * m, x0 + (fx + 5) * m, y0 + (fy + 5) * m), fill=NAVY + (255,))
    k = 0; lim = int(prog * 21 * 21)
    for i in range(21):
        for j in range(21):
            k += 1
            if k > lim: break
            if (i < 8 and j < 8) or (i < 8 and j > 12) or (i > 12 and j < 8): continue
            if QR_BITS[i][j]: d.rectangle((x0 + j * m, y0 + i * m, x0 + (j + 1) * m - 1, y0 + (i + 1) * m - 1), fill=NAVY + (255,))
    if prog > 0.05:
        finder(0, 0); finder(14, 0); finder(0, 14)

def phone(img, cx, cy, s, t, scan=0.0, ok=0.0):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(130), cy - S(250), cx + S(130), cy + S(250)), radius=int(S(36)) + 1, fill=(25, 28, 40, 255))
    scr = tuple(int(lerp(a, b, ok)) for a, b in zip((235, 240, 250), (90, 200, 120)))
    d.rounded_rectangle((cx - S(112), cy - S(225), cx + S(112), cy + S(225)), radius=int(S(26)) + 1, fill=scr + (255,))
    if ok < 0.5:
        y = cy - S(150) + S(300) * (0.5 + 0.5 * math.sin(t * 5)) * scan
        d.line((cx - S(95), y, cx + S(95), y), fill=(230, 57, 70, 220), width=max(2, int(S(8))))
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x, yy = cx + sx * S(85), cy + sy * S(120)
            d.line((x, yy, x - sx * S(35), yy), fill=NAVY + (255,), width=max(2, int(S(8))))
            d.line((x, yy, x, yy - sy * S(35)), fill=NAVY + (255,), width=max(2, int(S(8))))
    else:
        q = clamp(ease_back(clamp((ok - 0.5) * 2)), 0, 1.1)
        d.line((cx - S(55) * q, cy, cx - S(10) * q, cy + S(45) * q, cx + S(65) * q, cy - S(55) * q), fill=WHITE + (255,), width=max(2, int(S(22))), joint="curve")

def tap_waves(img, cx, cy, t, col=WHITE):
    d = ImageDraw.Draw(img)
    for k in range(3):
        u = (t * 1.6 + k / 3) % 1
        r = 40 + 140 * u
        d.arc((cx - r, cy - r, cx + r, cy + r), -60, 60, fill=col + (int(255 * (1 - u)),), width=10)

# ---------------- escenas ----------------
def S_hook(t, D, img):
    bg19(img, t, True)
    headline(img, "¿POR QUÉ GASTAS", "MÁS CON TARJETA?", t)
    # recibo cada vez más largo (sale del datáfono hacia arriba)
    ins = 0.9
    pos(img, 720, 1430, 0.78, t, clamp((t - ins) / 0.35))
    if t > ins + 0.3:
        L = 40 + 230 * ease_out(clamp((t - ins - 0.3) / 1.4))
        receipt(img, 720, 1430 - 0.78 * 330 - L, 1430 - 0.78 * 330 + 8, 0.78)
        pos(img, 720, 1430, 0.78, t, clamp((t - ins) / 0.35))
    # tarjeta: entra de la izquierda y se acerca al datáfono
    u = ease_out(clamp(t / ins))
    cx = lerp(180, 410, u); cy = lerp(1000, 1130, u) + 10 * math.sin(t * 4)
    credit_card(img, cx, cy, 0.55, lerp(-18, -8, u), (t * 0.7) % 1)
    if t > ins: tap_waves(img, 545, 1130, t, YELLOW)
    V.draw_princesa(img, 230, 1620, 0.62)

def S_brain(t, D, img):
    bg19(img, t, False, (255, 150, 180))
    c2 = 1.70
    look = math.sin(t * 3.2)
    brain(img, W / 2, 1220, 0.72, look, t)
    bill(img, 200, 1560, 0.55, -10 + 4 * math.sin(t * 6))
    credit_card(img, 560, 1560, 0.42, 8, (t * 0.8) % 1)
    if look < -0.3:
        q = clamp((-look - 0.3) / 0.7)
        text_c(img, "¡AY!", 200, 1430, int(60 + 20 * q), RED, 6, WHITE)
    if look > 0.3:
        text_c(img, "ok", 560, 1440, int(52 + 16 * look), GREEN, 6, WHITE)
    p = clamp(ease_back(clamp(t / 0.3)), 0, 1.1)
    if t < c2:
        paste_rot(img, tag("NO ES FALTA DE CONTROL", p, WHITE, NAVY, fs=52, red=False), W / 2, 880, -2)
    else:
        q = clamp(ease_back(clamp((t - c2) / 0.3)), 0, 1.1)
        glow(img, W / 2, 1220, 330, YELLOW, int(90 * clamp(q)))
        brain(img, W / 2, 1220, 0.72 * (1 + 0.05 * math.sin(t * 10)), look, t)
        paste_rot(img, tag("ES TU CEREBRO", q, fs=64), W / 2, 880, 2)

def S_auction(t, D, img):
    bg19(img, t, True, (255, 200, 120))
    hit = 1.45; c3 = 2.27; c4 = 3.0
    # sacudida de cámara al golpe del martillo
    sk = 0.0
    if hit < t < hit + 0.35: sk = 22 * (1 - (t - hit) / 0.35)
    jx = sk * math.sin(t * 90); jy = sk * math.cos(t * 77)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    p = clamp(ease_back(clamp(t / 0.3)), 0, 1.1)
    paste_rot(lay, tag("EXPERIMENTO DEL MIT", p, WHITE, NAVY, fs=56, red=False), W / 2, 870, -2)
    # compradores que levantan la mano
    for k in range(5):
        x = 140 + k * 125; up = (t * 2.2 + k * 0.6) % 2 < 0.9
        person_icon(lay, x, 1660 - (14 if up else 0), 0.95, [(120, 200, 255), (255, 190, 120), (200, 160, 255), (120, 230, 200), (255, 150, 170)][k], hand=up)
    # boleta y martillo
    ticket(lay, 470, 1240, 0.85, -4 + 2 * math.sin(t * 2), t)
    if t < hit:
        ang = lerp(-10, 55, ease_out(clamp(t / 0.8))) if t < 0.8 else lerp(55, -5, clamp((t - 0.8) / (hit - 0.8)) ** 2)
    else:
        ang = -5 + 10 * clamp((t - hit) / 0.6)
    gavel(lay, 770, 1210, 0.85, ang)
    if hit < t < hit + 0.5:
        q = (t - hit) / 0.5; dd = ImageDraw.Draw(lay)
        for k in range(8):
            a = k / 8 * 2 * math.pi; r0, r1 = 60 + 90 * q, 100 + 140 * q
            dd.line((760 + math.cos(a) * r0, 1150 + math.sin(a) * r0, 760 + math.cos(a) * r1, 1150 + math.sin(a) * r1), fill=YELLOW + (int(255 * (1 - q)),), width=10)
    if t > c3: stamp(lay, 470, 1240, clamp((t - c3) / 0.25))
    if t > c4:
        b = t - c4; y = 1500 - 260 * abs(math.sin(b * 5)) * math.exp(-b * 0.8)
        ball(lay, 110, y - 120, 60, t * 6)
    img.alpha_composite(lay, (int(jx), int(jy)))

def half_panel(img, x0, x1, col, a):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle((x0, 760, x1, 1460), fill=col + (a,))
    img.alpha_composite(lay)

def S_split(t, D, img):
    bg19(img, t, False)
    c2, c3, c4 = 1.89, 2.66, 3.97
    pl = ease_out(clamp(t / 0.35)); pr = ease_out(clamp((t - c3) / 0.35))
    half_panel(img, 30, 525, (70, 170, 100), int(70 * pl))
    if pr > 0: half_panel(img, 555, 1050, (90, 110, 255), int(70 * pr))
    d = ImageDraw.Draw(img)
    d.line((540, 760, 540, 760 + 700 * pl), fill=WHITE + (200,), width=6)
    for k in range(3):
        if pl > 0: person_icon(img, 150 + k * 125, 1330, 0.95 * pl, (220, 240, 225))
        if pr > 0: person_icon(img, 680 + k * 125, 1330, 0.95 * pr, (210, 215, 255))
    if t > c2 - 0.3:
        q = clamp(ease_back(clamp((t - c2 + 0.3) / 0.3)), 0, 1.1)
        for k in range(3):
            bill(img, 280 + (k - 1) * 18, 1040 - k * 26, 0.62 * q, -8 + k * 7 + 3 * math.sin(t * 4 + k))
        text_c(img, "EFECTIVO", 280, 870, int(64 * q) + 1, WHITE, 6, NAVY)
    if t > c3:
        q = clamp(ease_back(clamp((t - c3) / 0.3)), 0, 1.1)
        text_c(img, "TARJETA", 800, 870, int(64 * q) + 1, YELLOW, 6, NAVY)
        if t > c4 - 0.3:
            q2 = clamp(ease_back(clamp((t - c4 + 0.3) / 0.3)), 0, 1.1)
            credit_card(img, 800, 1040, 0.62 * q2, 6, ((t - c4) * 0.9) % 1)
    text_c(img, "1/2", 280, 1420, int(48 * pl) + 1, WHITE, 5, NAVY)
    if pr > 0: text_c(img, "1/2", 800, 1420, int(48 * pr) + 1, WHITE, 5, NAVY)

def S_double(t, D, img):
    bg19(img, t, True, (255, 210, 120))
    c2 = 2.12
    base = 1680; unit = 300
    d = ImageDraw.Draw(img)
    d.line((90, base, 720, base), fill=WHITE + (220,), width=6)
    pa = ease_out(clamp(t / 0.6)); pb = ease_out(clamp((t - 0.5) / 1.4)) * 2.1
    h1 = unit * pa; h2 = unit * pb
    d.rounded_rectangle((150, base - h1 - 4, 330, base - 4), radius=20, fill=(120, 210, 140, 255))
    d.rounded_rectangle((450, base - h2 - 4, 630, base - 4), radius=20, fill=YELLOW + (255,) if t > c2 else WHITE + (255,))
    bill(img, 240, base - h1 - 90, 0.42, -6)
    credit_card(img, 540, base - h2 - 100, 0.36, 5, (t * 0.9) % 1)
    text_c(img, "EFECTIVO", 240, base + 50, 40, WHITE, 4, NAVY)
    text_c(img, "TARJETA", 540, base + 50, 40, YELLOW, 4, NAVY)
    mult = 1 + 1.1 * clamp((t - 0.5) / 1.4)
    if t > 0.5: text_c(img, "x%.1f" % mult, 860, base - h2 + 20, 88, YELLOW if t > c2 else WHITE, 8, NAVY)
    if t > c2:
        q = clamp(ease_back(clamp((t - c2) / 0.3)), 0, 1.15)
        paste_rot(img, tag("¡MÁS DEL DOBLE!", q, fs=62), W / 2, 870, -3)

def S_peor(t, D, img):
    bg19(img, t, True, (255, 110, 110))
    c2, c3 = 1.16, 3.12
    if t < c2:
        q = clamp(ease_back(clamp(t / 0.3)), 0, 1.15)
        burst(img, W / 2, 1150, 0.95 * q, t, "¡Y LO PEOR!", YELLOW, RED)
        return
    u = t - c2
    text_c(img, "DOLORÍMETRO", W / 2, 880, 64, WHITE, 7, NAVY)
    # aguja: primero efectivo (sube a rojo y tiembla), luego tarjeta (cae a verde)
    if u < 0.9:
        val = 0.88 * ease_out(clamp(u / 0.5)) + 0.02 * math.sin(t * 40); ghost = None
    else:
        val = lerp(0.88, 0.14, ease_out(clamp((u - 0.9) / 0.6))) + 0.015 * math.sin(t * 9); ghost = 0.88
    gauge(img, W / 2, 1360, 330, val, ghost, t)
    if u < 0.9:
        for k in range(3):
            bill(img, 240 + k * 300, 1480 - ((u * 500 + k * 120) % 380), 0.38, (k - 1) * 20 + u * 90)
        text_c(img, "EFECTIVO", W / 2, 1480, 56, RED, 6, WHITE)
    else:
        credit_card(img, W / 2, 1560, 0.42, -4, (u * 0.8) % 1)
        text_c(img, "¡AY!", 250, 1110, 58, RED, 6, WHITE)
        if u > 1.3:
            q = clamp(ease_back(clamp((u - 1.3) / 0.3)), 0, 1.1)
            paste_rot(img, tag("CASI NO DUELE", q, GREEN, fs=56), 780, 1080, 4)
    if t > c3:
        q = clamp(ease_back(clamp((t - c3) / 0.3)), 0, 1.1)
        lay = Image.new("RGBA", img.size, (11, 30, 63, int(120 * clamp((t - c3) / 0.25)))); img.alpha_composite(lay)
        text_c(img, "DOLOR DE PAGAR", W / 2, 1150, int(96 * q * (1 + 0.04 * math.sin(t * 9))) + 1, YELLOW, 10, NAVY)

def tip_card(img, cx, cy, p, title, kind, t):
    if p <= 0: return
    s = clamp(ease_back(p), 0, 1.1)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 150 * s, cy - 190 * s, cx + 150 * s, cy + 190 * s), radius=int(36 * s) + 1, fill=(255, 255, 255, 45), outline=(255, 255, 255, 210), width=5)
    img.alpha_composite(lay)
    if kind == "card":
        credit_card(img, cx, cy - 40 * s, 0.4 * s, -8 + 4 * math.sin(t * 3), (t * 0.8) % 1)
        tap_waves(img, cx + 90 * s, cy - 60 * s, t, YELLOW)
    elif kind == "qr":
        qr(img, cx, cy - 40 * s, 190 * s, clamp(p * 1.6))
    else:
        d = ImageDraw.Draw(img); q = s * (1 + 0.08 * math.sin(t * 7))
        d.ellipse((cx - 85 * q, cy - 125 * q, cx + 85 * q, cy + 45 * q), fill=GREEN + (255,))
        d.line((cx - 40 * q, cy - 40 * q, cx - 8 * q, cy - 5 * q, cx + 48 * q, cy - 80 * q), fill=WHITE + (255,), width=int(18 * q) + 1, joint="curve")
    text_c(img, title, cx, cy + 130 * s, int(40 * s) + 1, YELLOW, 5, NAVY)

def S_tip(t, D, img):
    bg19(img, t, False)
    c2, c3, c4, c5 = 1.43, 3.12, 4.54, 5.58
    if t < c2:
        text_c(img, "¿TU NEGOCIO?", W / 2, 1150, int(84 * clamp(ease_back(clamp(t / 0.3)), 0, 1.1)) + 1, WHITE, 7, NAVY)
        return
    if t < c5:
        tip_card(img, 200, 1180, clamp((t - c2) / 0.4), "TARJETA", "card", t)
        tip_card(img, 540, 1180, clamp((t - c3) / 0.4), "CÓDIGO QR", "qr", t)
        tip_card(img, 880, 1180, clamp((t - c4) / 0.4), "FÁCIL", "ok", t)
        return
    # celular que escanea el QR y se pone verde
    u = t - c5
    qr(img, 330, 1200, 300, 1.0)
    phone(img, lerp(900, 720, ease_out(clamp(u / 0.3))), 1180, 0.9, t, 1.0, clamp((u - 0.35) / 0.3))
    if u > 0.55:
        q = clamp(ease_back(clamp((u - 0.55) / 0.3)), 0, 1.1)
        paste_rot(img, tag("¡PAGADO!", q, GREEN, fs=62), 420, 1500, -3)

def S_end(t, D, img):
    bg19(img, t, True)
    pos(img, 720, 1430, 0.78, t, 1.0)
    receipt(img, 720, 1430 - 0.78 * 330 - 270, 1430 - 0.78 * 330 + 8, 0.78)
    pos(img, 720, 1430, 0.78, t, 1.0)
    credit_card(img, 410, 1130 + 10 * math.sin(t * 4), 0.55, -8, (t * 0.7) % 1)
    tap_waves(img, 545, 1130, t, YELLOW)
    V.draw_princesa(img, 240, 1540, 0.7)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Tarjeta o efectivo?", W / 2, 780, int(80 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.35, y=1800); text_c(img, "EXTRATEGYX", W / 2, 1895, 34, (255, 255, 255, 170))

SEGS = [
    ("card_hook", ["¿Por qué *gastas más*", "cuando pagas con ^tarjeta^?"]),
    ("think", ["No es falta de *control*:", "es tu ^cerebro^."]),
    ("auction", ["En el *MIT*", "subastaron boletas *agotadas*", "de *baloncesto*."]),
    ("split", ["A la *mitad* le dijeron", "que pagaría en *efectivo*;", "a la *otra mitad*,", "con ^tarjeta^."]),
    ("double", ["¡Los de *tarjeta*", "ofrecieron ^más del doble^!"]),
    ("peor", ["Y lo ^PEOR^:", "con tarjeta casi *no sientes*", "el ^dolor de pagar^."]),
    ("card_tip", ["¿Tienes un *negocio*?", "Acepta *tarjeta*", "y pagos con ^código QR^:", "que pagar sea *fácil*."]),
    ("end", ["¿Tú gastas más con *tarjeta*", "o con *efectivo*?", "Comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "cuando"], ["No", "es"], ["En", "subastaron", "de"], ["A", "que", "a", "con"], ["¡Los", "ofrecieron"],
         ["Y", "con", "el"], ["¿Tienes", "Acepta", "y", "que"], ["¿Tú", "o", "Comenta", "y"]]
SCN = {"card_hook": S_hook, "think": S_brain, "auction": S_auction, "split": S_split, "double": S_double, "peor": S_peor,
       "card_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((40, 50, 140), (16, 22, 66)) for k in SCN})
    R.IMPACT.update({"card_hook", "auction", "double", "peor"})
    V.MAIN = {"card_hook", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    V8.SEGS, V8.FIRST, V8.SCN, V8.setup = SEGS, FIRST, SCN, setup
    sys.argv = ["video8.py"] + sys.argv[1:]
    g = dict(V8.__dict__); g["__name__"] = "__main__"
    exec(compile(open("video8.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "main", "exec"), g)
