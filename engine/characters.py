import math
from PIL import Image, ImageDraw, ImageFilter
from scenes import *

SKIN_H = (150, 95, 62); SKIN_HD = (118, 72, 46); SKIN_HL = (172, 115, 78)
HAIR_H = (22, 18, 16); HOOD = (28, 28, 32); HOOD_L = (44, 44, 50); TEE = (236, 232, 214)
GOLD = (222, 180, 70)
DOG = (118, 122, 130); DOG_D = (92, 96, 104); DOG_L = (150, 154, 162); DOG_W = (236, 232, 228)
PINK = (236, 72, 140); TONGUE = (232, 110, 130)

def host(img, cx, cy, s=1.0, mouth=0.0, smile=True, look=(0, 0), blink=False, brows=0.0, hood_up=False, arm=None, wink=False, cap=True, outfit="crew"):
    """El experto de Extrategyx. mouth: 0 cerrado .. 1 abierto (para sincronizar con la voz)."""
    W2, H2 = int(1000 * s), int(1250 * s)
    lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    S = lambda v: int(v * s); ox, oy = W2 // 2, S(430)
    # torso: hoodie
    d.rounded_rectangle((ox - S(360), oy + S(300), ox + S(360), oy + S(1000)), radius=S(190), fill=HOOD + (255,))
    if outfit == "hoodie":
        d.polygon([(ox - S(110), oy + S(300)), (ox, oy + S(470)), (ox + S(110), oy + S(300))], fill=TEE + (255,))
        d.line((ox, oy + S(470), ox, oy + S(1000)), fill=(70, 70, 78, 255), width=S(8))
        for sx in (-1, 1):  # drawstrings
            d.line((ox + sx * S(70), oy + S(330), ox + sx * S(80), oy + S(560)), fill=(225, 225, 225, 255), width=S(9))
    else:
        for sx in (-1, 1):  # raglan seams
            d.line((ox + sx * S(150), oy + S(320), ox + sx * S(300), oy + S(560)), fill=(48, 48, 54, 255), width=S(6))
    if outfit == "hoodie":
        d.chord((ox - S(260), oy + S(200), ox + S(260), oy + S(420)), 180, 360, fill=HOOD_L + (255,))
    # neck
    d.rounded_rectangle((ox - S(75), oy + S(190), ox + S(75), oy + S(330)), radius=S(30), fill=SKIN_HD + (255,))
    if outfit != "hoodie":
        d.chord((ox - S(105), oy + S(250), ox + S(105), oy + S(370)), 0, 180, fill=SKIN_HD + (255,))
        d.arc((ox - S(110), oy + S(245), ox + S(110), oy + S(378)), 0, 180, fill=(50, 50, 56, 255), width=S(14))
    # gold chain (long)
    d.arc((ox - S(100), oy + S(220), ox + S(100), oy + S(560)), 25, 155, fill=GOLD + (255,), width=S(9))
    d.arc((ox - S(100), oy + S(225), ox + S(100), oy + S(552)), 25, 155, fill=(245, 210, 110, 255), width=S(3))
    # ears
    for sx in (-1, 1):
        ex = ox + sx * S(185)
        d.ellipse((ex - S(38), oy - S(5), ex + S(38), oy + S(90)), fill=SKIN_H + (255,))
    # earring (left of viewer = his right) gold
    d.ellipse((ox + S(172), oy + S(66), ox + S(212), oy + S(110)), outline=GOLD + (255,), width=S(11))
    d.arc((ox + S(176), oy + S(70), ox + S(208), oy + S(104)), 200, 300, fill=(255, 235, 150, 255), width=S(4))
    # head: lean oval + defined jaw
    d.ellipse((ox - S(182), oy - S(250), ox + S(182), oy + S(210)), fill=SKIN_H + (255,))
    d.rounded_rectangle((ox - S(178), oy - S(40), ox + S(178), oy + S(270)), radius=S(120), fill=SKIN_H + (255,))
    # cheekbone highlight
    for sx in (-1, 1):
        pass
    # groomed beard: thin jaw line + chin
    BE = (34, 26, 22, 255)
    d.chord((ox - S(178), oy - S(40), ox + S(178), oy + S(272)), 0, 180, fill=BE)
    d.chord((ox - S(150), oy - S(60), ox + S(150), oy + S(232)), 0, 180, fill=SKIN_H + (255,))
    d.rectangle((ox - S(178), oy + S(20), ox - S(150), oy + S(115)), fill=BE); d.rectangle((ox + S(150), oy + S(20), ox + S(178), oy + S(115)), fill=BE)
    d.rounded_rectangle((ox - S(58), oy + S(205), ox + S(58), oy + S(272)), radius=S(26), fill=BE)
    # hair: faded sides + curly volume on top falling forward
    FADE = (58, 46, 40, 255)
    d.chord((ox - S(186), oy - S(250), ox + S(186), oy + S(80)), 180, 360, fill=FADE)
    for sx in (-1, 1):
        d.rectangle((ox + sx * S(186) - (S(30) if sx > 0 else 0), oy - S(90), ox + sx * S(186) + (0 if sx > 0 else S(30)), oy + S(15)), fill=FADE)
    if cap:
        CAP = (24, 24, 28, 255); CAPL = (44, 44, 50, 255)
        d.chord((ox - S(200), oy - S(300), ox + S(200), oy + S(40)), 180, 360, fill=CAP)
        d.chord((ox - S(120), oy - S(296), ox + S(120), oy + S(20)), 180, 360, fill=(34, 34, 40, 255))
        d.ellipse((ox - S(16), oy - S(312), ox + S(16), oy - S(284)), fill=CAPL)
        # front-facing curved visor
        d.chord((ox - S(226), oy - S(200), ox + S(226), oy - S(30)), 0, 180, fill=(12, 12, 15, 255))
        d.chord((ox - S(226), oy - S(215), ox + S(226), oy - S(55)), 0, 180, fill=(48, 48, 56, 255))
        d.arc((ox - S(215), oy - S(205), ox + S(215), oy - S(65)), 15, 165, fill=(70, 70, 80, 255), width=S(4))
        # faded sides below cap
        for sx in (-1, 1):
            d.rectangle((ox + sx * S(182) - (S(26) if sx > 0 else 0), oy - S(80), ox + sx * S(182) + (0 if sx > 0 else S(26)), oy + S(10)), fill=(52, 42, 38, 255))
    else:
        # base dome of hair
        d.ellipse((ox - S(192), oy - S(300), ox + S(192), oy - S(20)), fill=HAIR_H + (255,))
        d.rectangle((ox - S(182), oy - S(175), ox + S(182), oy - S(95)), fill=HAIR_H + (255,))
        # neat curls: rows along the top
        rows = [(-262, 7, 160, 42), (-215, 9, 185, 40), (-160, 9, 175, 36)]
        for ry, n, span, r in rows:
            for k in range(n):
                x = ox + S(-span + 2 * span * k / (n - 1)); y = oy + S(ry + (12 if k % 2 else 0))
                d.ellipse((x - S(r), y - S(r), x + S(r), y + S(r)), fill=HAIR_H + (255,))
                d.arc((x - S(r * 0.65), y - S(r * 0.65), x + S(r * 0.65), y + S(r * 0.65)), 200, 320, fill=(72, 60, 54, 255), width=max(2, S(6)))
    # eyes
    for sx in (-1, 1):
        ex = ox + sx * S(76); ey = oy + S(20)
        closed = blink or (wink and sx == 1)
        if closed:
            d.arc((ex - S(38), ey - S(20), ex + S(38), ey + S(25)), 200, 340, fill=(30, 20, 18, 255), width=S(9))
        else:
            d.ellipse((ex - S(40), ey - S(30), ex + S(40), ey + S(30)), fill=WHITE + (255,))
            px = ex + S(13) * look[0]; py = ey + S(10) * look[1]
            d.ellipse((px - S(23), py - S(23), px + S(23), py + S(23)), fill=(55, 32, 22, 255))
            d.ellipse((px - S(10), py - S(10), px + S(10), py + S(10)), fill=(15, 10, 8, 255))
            d.ellipse((px - S(4), py - S(16), px + S(7), py - S(5)), fill=WHITE + (255,))
            d.arc((ex - S(42), ey - S(40), ex + S(42), ey + S(30)), 200, 340, fill=(40, 25, 20, 255), width=S(7))
        by = ey - S(62) - S(16) * brows
        tilt = S(8) * (1 if brows >= 0 else -1)
        d.line((ex - S(46), by + (tilt if sx == -1 else 0), ex + S(46), by + (0 if sx == -1 else tilt)), fill=HAIR_H + (255,), width=S(12))
    # nose
    d.line((ox - S(6), oy + S(40), ox - S(14), oy + S(100)), fill=SKIN_HD + (255,), width=S(7))
    d.ellipse((ox - S(32), oy + S(90), ox + S(32), oy + S(122)), fill=SKIN_HD + (255,))
    d.ellipse((ox - S(26), oy + S(84), ox + S(26), oy + S(112)), fill=SKIN_H + (255,))
    # mustache
    d.chord((ox - S(72), oy + S(122), ox + S(72), oy + S(168)), 180, 360, fill=(34, 26, 22, 255))
    # mouth
    my = oy + S(160); mo = clamp(mouth)
    if mo > 0.08:
        h = S(16 + 52 * mo); w = S(62 + 8 * mo)
        d.rounded_rectangle((ox - w, my, ox + w, my + h), radius=S(20), fill=(90, 30, 32, 255))
        d.rectangle((ox - w + S(12), my + S(2), ox + w - S(12), my + S(14)), fill=WHITE + (255,))
        if mo > 0.5: d.ellipse((ox - S(28), my + h - S(22), ox + S(28), my + h + S(2)), fill=(210, 95, 105, 255))
    elif smile:
        d.chord((ox - S(62), my - S(26), ox + S(72), my + S(34)), 8, 168, fill=(90, 30, 32, 255))
        d.chord((ox - S(50), my - S(16), ox + S(60), my + S(14)), 8, 168, fill=WHITE + (255,))
    else:
        d.ellipse((ox - S(55), my - S(2), ox + S(55), my + S(30)), fill=(120, 62, 58, 255))
        d.line((ox - S(50), my + S(12), ox + S(50), my + S(12)), fill=(80, 34, 34, 255), width=S(5))
    # optional arm (pointing / waving)
    if arm is not None:
        ang = math.radians(arm)
        sx0, sy0 = ox + S(300), oy + S(430)
        ex1, ey1 = sx0 + S(260) * math.cos(ang), sy0 + S(260) * math.sin(ang)
        d.line((sx0, sy0, ex1, ey1), fill=HOOD + (255,), width=S(110))
        d.ellipse((ex1 - S(62), ey1 - S(62), ex1 + S(62), ey1 + S(62)), fill=SKIN_H + (255,))
        d.ellipse((ex1 - S(20) + S(55) * math.cos(ang), ey1 - S(20) + S(55) * math.sin(ang), ex1 + S(20) + S(55) * math.cos(ang), ey1 + S(20) + S(55) * math.sin(ang)), fill=SKIN_H + (255,))
    img.alpha_composite(lay, (int(cx - ox), int(cy - oy)))

def princesa(img, cx, cy, s=1.0, tongue=1.0, ear=0.0, look=(0, 0), blink=False, tail=0.0, tilt=0.0, happy=True):
    """Princesa: gris azulada, pecho y patas blancas, orejas caídas, collar rosado."""
    W2, H2 = int(900 * s), int(1100 * s)
    lay = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    S = lambda v: int(v * s); ox, oy = W2 // 2, S(360)
    # tail
    ta = math.radians(-40 + 30 * math.sin(tail))
    tx, ty = ox + S(230), oy + S(700)
    d.line((tx, ty, tx + S(200) * math.cos(ta), ty + S(200) * math.sin(ta)), fill=DOG + (255,), width=S(36))
    # body sitting
    d.ellipse((ox - S(250), oy + S(300), ox + S(250), oy + S(900)), fill=DOG + (255,))
    d.ellipse((ox - S(130), oy + S(300), ox + S(130), oy + S(720)), fill=DOG_W + (255,))
    # legs
    for sx in (-1, 1):
        lx = ox + sx * S(95)
        d.rounded_rectangle((lx - S(55), oy + S(560), lx + S(55), oy + S(920)), radius=S(45), fill=DOG + (255,))
        d.ellipse((lx - S(70), oy + S(860), lx + S(70), oy + S(950)), fill=DOG_W + (255,))
        for k in (-1, 0, 1):
            d.line((lx + k * S(25), oy + S(885), lx + k * S(25), oy + S(935)), fill=(200, 196, 192, 255), width=S(4))
    # neck
    d.rounded_rectangle((ox - S(130), oy + S(150), ox + S(130), oy + S(400)), radius=S(80), fill=DOG + (255,))
    # collar
    d.rounded_rectangle((ox - S(135), oy + S(250), ox + S(135), oy + S(300)), radius=S(20), fill=PINK + (255,))
    for k in range(5):
        x = ox - S(100) + k * S(50)
        d.ellipse((x - S(7), oy + S(268), x + S(7), oy + S(282)), fill=(120, 190, 255, 255))
    d.ellipse((ox - S(24), oy + S(290), ox + S(24), oy + S(338)), fill=GOLD + (255,))
    # head
    hl = Image.new("RGBA", (S(700), S(700)), (0, 0, 0, 0)); h = ImageDraw.Draw(hl)
    hx, hy = S(350), S(330)
    # ears (floppy)
    for sx in (-1, 1):
        ea = ear * 12 * sx
        pts = [(hx + sx * S(120), hy - S(185)), (hx + sx * S(205), hy - S(160 + ea)), (hx + sx * S(235), hy + S(60 - ea)), (hx + sx * S(195), hy + S(95 - ea)), (hx + sx * S(160), hy - S(40))]
        h.polygon(pts, fill=DOG_D + (255,))
    h.ellipse((hx - S(170), hy - S(240), hx + S(170), hy + S(120)), fill=DOG + (255,))
    # muzzle (long, sleek)
    h.rounded_rectangle((hx - S(105), hy - S(40), hx + S(105), hy + S(230)), radius=S(95), fill=DOG + (255,))
    h.rounded_rectangle((hx - S(90), hy + S(20), hx + S(90), hy + S(225)), radius=S(80), fill=DOG_L + (255,))
    h.ellipse((hx - S(58), hy + S(35), hx + S(58), hy + S(95)), fill=(40, 40, 46, 255))  # nose
    h.ellipse((hx - S(30), hy + S(45), hx - S(5), hy + S(62)), fill=(90, 90, 100, 255))
    # forehead line
    h.line((hx, hy - S(200), hx, hy - S(90)), fill=DOG_L + (255,), width=S(14))
    # eyes (gentle, slightly almond)
    for sx in (-1, 1):
        ex = hx + sx * S(85); ey = hy - S(70)
        if blink:
            h.arc((ex - S(32), ey - S(15), ex + S(32), ey + S(20)), 200, 340, fill=(30, 25, 25, 255), width=S(8))
        else:
            h.ellipse((ex - S(33), ey - S(28), ex + S(33), ey + S(28)), fill=(70, 45, 30, 255))
            px = ex + S(8) * look[0]; py = ey + S(6) * look[1]
            h.ellipse((px - S(15), py - S(15), px + S(15), py + S(15)), fill=(20, 12, 10, 255))
            h.ellipse((px - S(4), py - S(12), px + S(6), py - S(3)), fill=WHITE + (255,))
            h.arc((ex - S(36), ey - S(34), ex + S(36), ey + S(18)), 200, 340, fill=DOG_D + (255,), width=S(8))
    # mouth + tongue
    my = hy + S(150)
    if happy:
        h.arc((hx - S(95), my - S(50), hx + S(5), my + S(30)), 20, 160, fill=(50, 45, 50, 255), width=S(7))
        h.arc((hx - S(5), my - S(50), hx + S(95), my + S(30)), 20, 160, fill=(50, 45, 50, 255), width=S(7))
    t = clamp(tongue)
    if t > 0.05:
        tl = S(40 + 140 * t)
        h.rounded_rectangle((hx - S(45), my, hx + S(45), my + tl), radius=S(40), fill=TONGUE + (255,))
        h.line((hx, my + S(10), hx, my + tl - S(25)), fill=(200, 80, 100, 255), width=S(5))
    if tilt: hl = hl.rotate(tilt, resample=Image.BICUBIC)
    lay.alpha_composite(hl, (ox - hx, oy - S(200) - hy + S(170)))
    img.alpha_composite(lay, (int(cx - ox), int(cy - oy)))

if __name__ == "__main__":
    img = vgrad((24, 60, 130), NAVY).convert("RGBA")
    rays(img, W / 2, 1100, 16, 0.3, (60, 120, 230), 45); glow(img, W / 2, 1100, 650, (80, 140, 255), 110); particles(img, 1.0)
    host(img, 400, 820, 0.95, mouth=0.0, smile=True, look=(0.6, 0))
    princesa(img, 800, 1180, 0.75, tongue=1.0, look=(-0.6, -0.4), tail=1.0)
    text_c(img, "Personajes Extrategyx", W / 2, 190, 64, WHITE)
    text_c(img, "Tú  +  Princesa", W / 2, 285, 52, YELLOW)
    a = img.convert("RGB")
    # expressions strip
    strip = Image.new("RGBA", (W, 560), NAVY + (255,))
    host(strip, 180, 210, 0.4, mouth=0.9, smile=False, brows=1.2)
    host(strip, 540, 210, 0.4, mouth=0.0, smile=True, wink=True, brows=-0.5, look=(1, 0))
    princesa(strip, 900, 230, 0.4, tongue=0.0, ear=1.0, tilt=12, look=(1, -1), happy=False)
    out = Image.new("RGB", (W, H + 560)); out.paste(a, (0, 0)); out.paste(strip.convert("RGB"), (0, H))
    out.resize((540, (H + 560) // 2)).save("personajes.jpg", quality=90)
