import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
NAVY = (11, 30, 63); BLUE = (30, 79, 163); ORANGE = (255, 138, 61)
YELLOW = (255, 210, 63); RED = (230, 57, 70); WHITE = (255, 255, 255)
SKIN = (205, 140, 100); SKIN_D = (170, 105, 72); HAIR = (40, 26, 20)
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FB, sz)
    return _fc[sz]

def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t

_bg = {}
def vgrad(top, bot, key=None):
    k = (top, bot)
    if k not in _bg:
        g = Image.new("RGB", (1, 256))
        for y in range(256):
            t = y / 255
            g.putpixel((0, y), tuple(int(lerp(top[i], bot[i], t)) for i in range(3)))
        _bg[k] = g.resize((W, H), Image.BILINEAR)
    return _bg[k].copy()

_glow = {}
def glow(img, cx, cy, r, color, alpha=120):
    k = (r, color, alpha)
    if k not in _glow:
        g = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(g)
        d.ellipse((r * 0.4, r * 0.4, r * 1.6, r * 1.6), fill=color + (alpha,))
        _glow[k] = g.filter(ImageFilter.GaussianBlur(r * 0.3))
    img.alpha_composite(_glow[k], (int(cx - r), int(cy - r)))

def rays(img, cx, cy, n, rot, color, alpha=40, length=2200):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        a0 = rot + i * 2 * math.pi / n; a1 = a0 + math.pi / n * 0.55
        d.polygon([(cx, cy), (cx + length * math.cos(a0), cy + length * math.sin(a0)),
                   (cx + length * math.cos(a1), cy + length * math.sin(a1))], fill=color + (alpha,))
    img.alpha_composite(lay)

random.seed(7)
PARTS = [(random.random() * W, random.random() * H, random.uniform(2, 6), random.uniform(20, 60), random.random() * 6) for _ in range(70)]
def particles(img, t, color=(255, 235, 190), alpha=150):
    d = ImageDraw.Draw(img)
    for x, y, r, sp, ph in PARTS:
        yy = (y - t * sp) % H; xx = x + 18 * math.sin(t * 0.8 + ph)
        a = int(alpha * (0.5 + 0.5 * math.sin(t * 2 + ph)))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=color + (a,))

BOK = [(random.random() * W, random.random() * H * 0.7, random.uniform(40, 110), random.random() * 6) for _ in range(14)]
_bokc = {}
def bokeh(img, t, color=(255, 200, 120)):
    for x, y, r, ph in BOK:
        r = int(r)
        k = (r, color)
        if k not in _bokc:
            b = Image.new("RGBA", (r * 2 + 40, r * 2 + 40), (0, 0, 0, 0))
            ImageDraw.Draw(b).ellipse((20, 20, 20 + 2 * r, 20 + 2 * r), fill=color + (55,))
            _bokc[k] = b.filter(ImageFilter.GaussianBlur(10))
        img.alpha_composite(_bokc[k], (int(x + 25 * math.sin(t * 0.5 + ph)) - r - 20, int(y) - r - 20))

def shadow_ellipse(d, cx, cy, w, h, a=70):
    d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(0, 0, 0, a))

# ---------- elements ----------
def price_tag(text, scale=1.0, color=(255, 248, 235), txtcol=NAVY, w=520, h=260, fs=130, strike=0.0, red=False):
    s = scale
    tw, th = int(w * s), int(h * s)
    lay = Image.new("RGBA", (tw + 80, th + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = 40, 80
    d.rounded_rectangle((ox + 10, oy + 14, ox + tw + 10, oy + th + 14), radius=int(36 * s), fill=(0, 0, 0, 80))
    d.rounded_rectangle((ox, oy, ox + tw, oy + th), radius=int(36 * s), fill=color + (255,))
    d.rounded_rectangle((ox, oy, ox + int(70 * s), oy + th), radius=int(36 * s), fill=(RED if red else ORANGE) + (255,))
    d.rectangle((ox + int(40 * s), oy, ox + int(70 * s), oy + th), fill=(RED if red else ORANGE) + (255,))
    d.ellipse((ox + int(22 * s), oy + th // 2 - int(14 * s), ox + int(50 * s), oy + th // 2 + int(14 * s)), fill=color + (255,))
    d.line((ox + int(36 * s), oy + th // 2, ox + int(36 * s), oy - int(70 * s)), fill=(90, 90, 90, 255), width=max(2, int(5 * s)))
    f = font(max(10, int(fs * s)))
    bb = d.textbbox((0, 0), text, font=f)
    tx = ox + int(70 * s) + (tw - int(70 * s) - (bb[2] - bb[0])) // 2
    ty = oy + (th - (bb[3] - bb[1])) // 2 - bb[1]
    d.text((tx, ty), text, font=f, fill=txtcol + (255,))
    if strike > 0:
        x0 = tx - 10; x1 = x0 + (bb[2] - bb[0] + 20) * strike
        d.line((x0, oy + th // 2, x1, oy + th // 2 - 10), fill=RED + (255,), width=int(16 * s))
    return lay

def paste_rot(img, lay, cx, cy, angle=0):
    if angle: lay = lay.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def person(img, cx, cy, s=1.0, mouth="o", look=(0, 0), blink=False, jacket=YELLOW, brows=0, curly=True, mustache=False, apron=False, hair=HAIR, glasses=False):
    lay = Image.new("RGBA", (int(900 * s), int(1100 * s)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = int(450 * s), int(420 * s)
    S = lambda v: int(v * s)
    # body
    d.rounded_rectangle((ox - S(330), oy + S(300), ox + S(330), oy + S(900)), radius=S(170), fill=jacket + (255,))
    if apron:
        d.rounded_rectangle((ox - S(200), oy + S(380), ox + S(200), oy + S(900)), radius=S(40), fill=(40, 90, 170, 255))
        d.rectangle((ox - S(120), oy + S(520), ox + S(120), oy + S(600)), fill=(30, 70, 140, 255))
    else:
        d.polygon([(ox - S(90), oy + S(300)), (ox, oy + S(420)), (ox + S(90), oy + S(300))], fill=(250, 250, 250, 255))
    d.rectangle((ox - S(70), oy + S(200), ox + S(70), oy + S(320)), fill=SKIN_D + (255,))
    # hair back
    if curly:
        for a in range(0, 360, 24):
            r = math.radians(a)
            hx = ox + S(230) * math.cos(r); hy = oy - S(30) + S(220) * math.sin(r) * 0.95
            if hy < oy + S(140):
                d.ellipse((hx - S(95), hy - S(95), hx + S(95), hy + S(95)), fill=hair + (255,))
    # head
    d.ellipse((ox - S(210), oy - S(240), ox + S(210), oy + S(250)), fill=SKIN + (255,))
    d.ellipse((ox - S(240), oy - S(10), ox - S(180), oy + S(80)), fill=SKIN + (255,))
    d.ellipse((ox + S(180), oy - S(10), ox + S(240), oy + S(80)), fill=SKIN + (255,))
    if curly:
        for a in range(200, 345, 18):
            r = math.radians(a)
            hx = ox + S(190) * math.cos(r); hy = oy - S(60) + S(200) * math.sin(r)
            d.ellipse((hx - S(75), hy - S(75), hx + S(75), hy + S(75)), fill=hair + (255,))
    else:
        d.chord((ox - S(215), oy - S(250), ox + S(215), oy + S(120)), 180, 360, fill=hair + (255,))
    # eyes
    for sx in (-1, 1):
        ex = ox + sx * S(85); ey = oy + S(10)
        if blink:
            d.line((ex - S(42), ey, ex + S(42), ey), fill=(40, 30, 30, 255), width=S(10))
        else:
            d.ellipse((ex - S(48), ey - S(55), ex + S(48), ey + S(55)), fill=WHITE + (255,))
            px = ex + S(16) * look[0]; py = ey + S(16) * look[1]
            d.ellipse((px - S(26), py - S(26), px + S(26), py + S(26)), fill=(40, 28, 25, 255))
            d.ellipse((px - S(8), py - S(16), px + S(6), py - S(2)), fill=WHITE + (255,))
        by = ey - S(85) - S(18) * brows
        d.line((ex - S(45), by + sx * S(6) * brows * -1, ex + S(45), by - sx * S(6) * brows * -1), fill=hair + (255,), width=S(14))
    if glasses:
        for sx in (-1, 1):
            ex = ox + sx * S(85); ey = oy + S(10)
            d.rounded_rectangle((ex - S(70), ey - S(55), ex + S(70), ey + S(55)), radius=S(20), outline=(20, 20, 20, 255), width=S(10))
        d.line((ox - S(15), oy + S(5), ox + S(15), oy + S(5)), fill=(20, 20, 20, 255), width=S(10))
    # nose
    d.arc((ox - S(25), oy + S(40), ox + S(25), oy + S(100)), 20, 160, fill=SKIN_D + (255,), width=S(8))
    if mustache:
        d.chord((ox - S(110), oy + S(95), ox + S(110), oy + S(175)), 180, 360, fill=hair + (255,))
    my = oy + S(150)
    if mouth == "o":
        d.ellipse((ox - S(38), my, ox + S(38), my + S(80)), fill=(90, 30, 35, 255))
    elif mouth == "smile":
        d.chord((ox - S(90), my - S(40), ox + S(90), my + S(70)), 0, 180, fill=(90, 30, 35, 255))
        d.chord((ox - S(70), my - S(20), ox + S(70), my + S(30)), 0, 180, fill=WHITE + (255,))
    elif mouth == "grin":
        d.rounded_rectangle((ox - S(90), my, ox + S(90), my + S(55)), radius=S(20), fill=WHITE + (255,))
        d.line((ox - S(90), my + S(27), ox + S(90), my + S(27)), fill=(150, 150, 150, 255), width=S(4))
    else:
        d.line((ox - S(50), my + S(20), ox + S(50), my + S(20)), fill=(90, 30, 35, 255), width=S(10))
    img.alpha_composite(lay, (int(cx - ox), int(cy - oy)))

def coin(img, cx, cy, r, spin):
    w = max(6, int(abs(math.cos(spin)) * r))
    d = ImageDraw.Draw(img)
    d.ellipse((cx - w, cy - r, cx + w, cy + r), fill=(160, 120, 40, 255))
    d.ellipse((cx - w + 6, cy - r + 6, cx + w - 6, cy + r - 6), fill=(230, 185, 70, 255))
    if w > r * 0.5:
        f = font(int(r * 0.75)); bb = d.textbbox((0, 0), "100", font=f)
        tmp = Image.new("RGBA", (bb[2] + 10, bb[3] + 10), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((5, 5 - bb[1] // 2), "100", font=f, fill=(150, 105, 30, 255))
        tmp = tmp.resize((max(2, int(tmp.width * w / r)), tmp.height))
        img.alpha_composite(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))

def sneaker(img, cx, cy, s=1.0, color=ORANGE):
    d = ImageDraw.Draw(img); S = lambda v: int(v * s)
    d.rounded_rectangle((cx - S(260), cy + S(40), cx + S(270), cy + S(110)), radius=S(35), fill=(245, 245, 245, 255))
    d.polygon([(cx - S(250), cy + S(50)), (cx - S(230), cy - S(120)), (cx - S(60), cy - S(140)), (cx + S(40), cy - S(40)),
               (cx + S(250), cy - S(10)), (cx + S(265), cy + S(50))], fill=color + (255,))
    d.polygon([(cx - S(60), cy - S(140)), (cx + S(40), cy - S(40)), (cx - S(40), cy - S(30))], fill=(255, 255, 255, 230))
    for i in range(4):
        x = cx - S(30) + i * S(35); d.line((x, cy - S(110) + i * S(22), x + S(40), cy - S(95) + i * S(22)), fill=WHITE + (255,), width=S(9))
    d.arc((cx - S(160), cy - S(60), cx + S(120), cy + S(60)), 200, 330, fill=(255, 255, 255, 255), width=S(14))

def brain(img, cx, cy, s, look_x, t):
    d = ImageDraw.Draw(img); S = lambda v: int(v * s)
    pink = (245, 150, 170); dark = (210, 100, 130)
    for dx, dy, r in [(-150, -40, 170), (0, -110, 180), (150, -40, 170), (-90, 70, 160), (90, 70, 160)]:
        d.ellipse((cx + S(dx) - S(r), cy + S(dy) - S(r), cx + S(dx) + S(r), cy + S(dy) + S(r)), fill=pink + (255,))
    for i in range(6):
        a = i * 1.1
        d.arc((cx + S(-200 + i * 70) - S(60), cy + S(-150 + (i % 2) * 120) - S(60), cx + S(-200 + i * 70) + S(60), cy + S(-150 + (i % 2) * 120) + S(60)), 30 + i * 30, 200 + i * 30, fill=dark + (255,), width=S(10))
    for sx in (-1, 1):
        ex = cx + sx * S(80); ey = cy + S(10)
        d.ellipse((ex - S(55), ey - S(65), ex + S(55), ey + S(65)), fill=WHITE + (255,))
        px = ex + S(25) * look_x
        d.ellipse((px - S(28), ey - S(28), px + S(28), ey + S(28)), fill=(30, 20, 30, 255))
    d.chord((cx - S(60), cy + S(80), cx + S(60), cy + S(150)), 0, 180, fill=(120, 40, 60, 255))

def scale_balance(img, cx, cy, tilt):
    d = ImageDraw.Draw(img)
    d.polygon([(cx - 70, cy + 520), (cx + 70, cy + 520), (cx + 20, cy), (cx - 20, cy)], fill=(200, 160, 80, 255))
    d.rounded_rectangle((cx - 160, cy + 500, cx + 160, cy + 560), radius=20, fill=(170, 130, 60, 255))
    a = math.radians(tilt); L = 400
    lx, ly = cx - L * math.cos(a), cy - L * math.sin(a); rx, ry = cx + L * math.cos(a), cy + L * math.sin(a)
    d.line((lx, ly, rx, ry), fill=(220, 180, 90, 255), width=22)
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(240, 200, 100, 255))
    out = []
    for (px, py) in ((lx, ly), (rx, ry)):
        d.line((px, py, px - 130, py + 260), fill=(220, 180, 90, 255), width=6)
        d.line((px, py, px + 130, py + 260), fill=(220, 180, 90, 255), width=6)
        d.chord((px - 180, py + 180, px + 180, py + 340), 0, 180, fill=(230, 190, 100, 255))
        out.append((px, py + 250))
    return out

def megaphone(img, cx, cy, s, shake):
    d = ImageDraw.Draw(img); S = lambda v: int(v * s)
    cx += int(shake)
    d.polygon([(cx - S(150), cy - S(70)), (cx + S(170), cy - S(220)), (cx + S(170), cy + S(220)), (cx - S(150), cy + S(70))], fill=RED + (255,))
    d.ellipse((cx + S(120), cy - S(220), cx + S(220), cy + S(220)), fill=(250, 240, 230, 255))
    d.rounded_rectangle((cx - S(230), cy - S(80), cx - S(130), cy + S(80)), radius=S(25), fill=(240, 240, 240, 255))
    d.rounded_rectangle((cx - S(120), cy + S(60), cx - S(60), cy + S(200)), radius=S(20), fill=(60, 60, 70, 255))
    for i in range(3):
        r = S(260 + i * 90)
        d.arc((cx + S(170) - r, cy - r, cx + S(170) + r, cy + r), -35, 35, fill=YELLOW + (230,), width=S(16))

def handbag(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: int(v * s)
    d.arc((cx - S(150), cy - S(330), cx + S(150), cy - S(30)), 180, 360, fill=(212, 175, 55, 255), width=S(26))
    d.rounded_rectangle((cx - S(270), cy - S(180), cx + S(270), cy + S(220)), radius=S(60), fill=(60, 20, 35, 255))
    d.rounded_rectangle((cx - S(270), cy - S(180), cx + S(270), cy - S(40)), radius=S(60), fill=(80, 28, 48, 255))
    d.rounded_rectangle((cx - S(50), cy - S(70), cx + S(50), cy), radius=S(12), fill=(212, 175, 55, 255))

def follow_button(img, cx, cy, p):
    d = ImageDraw.Draw(img)
    followed = p > 0.5
    s = 1 + 0.12 * math.sin(clamp((p - 0.45) / 0.15) * math.pi)
    w, h = int(420 * s), int(120 * s)
    col = (60, 60, 70, 255) if followed else (0, 149, 246, 255)
    d.rounded_rectangle((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2), radius=int(30 * s), fill=col)
    txt = "Siguiendo" if followed else "Seguir"
    f = font(int(54 * s)); bb = d.textbbox((0, 0), txt, font=f)
    off = 34 * s if followed else 0
    tx = cx - (bb[2] - bb[0]) / 2 + off; ty = cy - (bb[3] - bb[1]) / 2 - bb[1]
    d.text((tx, ty), txt, font=f, fill=WHITE)
    if followed:
        k = 22 * s; bx = tx - 60 * s; by = cy
        d.line((bx - k, by, bx - k * 0.3, by + k * 0.7, bx + k, by - k * 0.8), fill=WHITE, width=int(9 * s), joint="curve")

def cursor(img, x, y, s=1.0):
    d = ImageDraw.Draw(img)
    pts = [(0, 0), (0, 90), (24, 68), (42, 108), (58, 100), (40, 62), (72, 62)]
    d.polygon([(x + px * s, y + py * s) for px, py in pts], fill=WHITE, outline=(20, 20, 20), width=4)

def text_c(img, txt, cx, cy, sz, fill, stroke=0, sfill=(0, 0, 0)):
    d = ImageDraw.Draw(img); f = font(sz); bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def shop_bg(img, t, luxe=False):
    d = ImageDraw.Draw(img)
    if luxe:
        d.rectangle((0, 1350, W, H), fill=(25, 18, 30, 255))
        for i in range(5):
            x = 60 + i * 230
            d.rectangle((x, 260, x + 150, 1300), fill=(35, 28, 45, 255))
            d.rectangle((x + 10, 270, x + 140, 1290), outline=(212, 175, 55, 120), width=3)
    else:
        d.rectangle((0, 1380, W, H), fill=(120, 75, 45, 255))
        d.rectangle((0, 1380, W, 1420), fill=(150, 95, 55, 255))
        for row in range(3):
            y = 380 + row * 300
            d.rectangle((40, y + 180, W - 40, y + 205), fill=(150, 100, 60, 255))
            for k in range(8):
                x = 70 + k * 120
                c = [ORANGE, YELLOW, RED, (90, 170, 110), (120, 160, 230)][(k + row) % 5]
                hh = 110 + ((k * 37 + row * 13) % 60)
                d.rounded_rectangle((x, y + 180 - hh, x + 90, y + 180), radius=14, fill=c + (255,))
