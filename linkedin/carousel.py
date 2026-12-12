"""Carrusel LinkedIn (PDF 1080x1350) con la marca de Princesa."""
from PIL import Image, ImageDraw, ImageFont
import math, sys, json
FD = "/usr/share/fonts/truetype/google-fonts/"
def F(sz, w="Bold"): return ImageFont.truetype(FD + f"Poppins-{w}.ttf", sz)
W, H = 1080, 1350
NAVY, BLUE, YEL, RED, WHITE = (11, 30, 63), (30, 79, 163), (255, 210, 63), (230, 57, 70), (255, 255, 255)
PRIN = Image.open("/home/claude/reel/princesa/closed.png").convert("RGBA"); PRIN = PRIN.crop(PRIN.getbbox())

def bg():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BLUE, NAVY)))
    return im

def wrap(d, txt, font, maxw):
    out = []
    for para in txt.split("\n"):
        line = ""
        for w in para.split():
            test = (line + " " + w).strip()
            if d.textlength(test.replace("*", ""), font=font) <= maxw: line = test
            else: out.append(line); line = w
        out.append(line)
    return out

def rich(d, x, y, txt, font, base=WHITE, hi=YEL, maxw=900, lh=1.22, center=False):
    """Texto con *palabras resaltadas* en amarillo."""
    for line in wrap(d, txt, font, maxw):
        parts = line.split("*"); tw = d.textlength(line.replace("*", ""), font=font)
        cx = (W - tw) / 2 if center else x
        for i, p in enumerate(parts):
            d.text((cx, y), p, font=font, fill=hi if i % 2 else base); cx += d.textlength(p, font=font)
        y += font.size * lh
    return y

def footer(im, n, total, swipe=True):
    d = ImageDraw.Draw(im)
    d.text((80, H - 90), "EXTRATEGYX", font=F(30), fill=(255, 255, 255))
    if swipe and n < total:
        d.text((W - 130, H - 90), f"{n}/{total}   Desliza", font=F(30, "Medium"), fill=YEL, anchor="ra")
        d.line((W - 118, H - 70, W - 86, H - 70), fill=YEL, width=5); d.polygon([(W - 92, H - 80), (W - 78, H - 70), (W - 92, H - 60)], fill=YEL)
    elif total > 1:
        d.text((W - 80, H - 90), f"{n}/{total}", font=F(30, "Medium"), fill=YEL, anchor="ra")
    else:
        d.text((W - 80, H - 90), "extrategyx.com", font=F(30, "Medium"), fill=YEL, anchor="ra")

def princesa(im, cx, by, h):
    p = PRIN.resize((int(PRIN.width * h / PRIN.height), h)); im.paste(p, (int(cx - p.width / 2), by - h), p)

def slide(spec, n, total):
    im = bg(); d = ImageDraw.Draw(im); k = spec["k"]
    if k == "cover":
        d.rounded_rectangle((80, 110, 80 + d.textlength(spec["tag"], font=F(30)) + 50, 170), radius=30, fill=YEL)
        d.text((105, 140), spec["tag"], font=F(30), fill=NAVY, anchor="lm")
        rich(d, 80, 230, spec["title"], F(84), maxw=920, lh=1.12)
        princesa(im, W - 260, H - 130, 560)
        rich(d, 80, H - 330, spec["sub"], F(36, "Medium"), base=(220, 230, 255), maxw=560)
    elif k == "big":
        y = rich(d, 80, 170, spec["title"], F(64), maxw=920)
        y = rich(d, 80, y + 40, spec["body"], F(40, "Regular"), base=(225, 232, 250), maxw=920, lh=1.35)
        if spec.get("stat"):
            d.rounded_rectangle((80, y + 50, W - 80, y + 330), radius=36, fill=(255, 255, 255))
            d.text((W / 2, y + 160), spec["stat"], font=F(110), fill=NAVY, anchor="mm")
            d.text((W / 2, y + 270), spec["statlab"], font=F(34, "Medium"), fill=BLUE, anchor="mm")
        else: princesa(im, W / 2, H - 150, 520)
        if spec.get("src"): d.text((80, H - 160), "Fuente: " + spec["src"], font=F(26, "Regular"), fill=(170, 185, 220))
    elif k == "steps":
        y = rich(d, 80, 150, spec["title"], F(62), maxw=920)
        y += 30
        for i, (a, b) in enumerate(spec["steps"]):
            d.rounded_rectangle((80, y, W - 80, y + 190), radius=32, fill=(255, 255, 255))
            d.ellipse((110, y + 45, 210, y + 145), fill=NAVY); d.text((160, y + 95), str(i + 1), font=F(54), fill=YEL, anchor="mm")
            d.text((250, y + 40), a, font=F(46), fill=NAVY)
            for j, ln in enumerate(wrap(d, b, F(30, "Regular"), 680)[:2]): d.text((250, y + 105 + j * 40), ln, font=F(30, "Regular"), fill=(60, 75, 110))
            y += 220
        if spec.get("src"): d.text((80, H - 160), "Fuente: " + spec["src"], font=F(26, "Regular"), fill=(170, 185, 220))
    elif k == "alert":
        d.rounded_rectangle((80, 150, W - 80, 260), radius=55, fill=RED)
        d.text((W / 2, 205), spec["tag"], font=F(46), fill=WHITE, anchor="mm")
        y = rich(d, 80, 330, spec["title"], F(66), maxw=920)
        rich(d, 80, y + 40, spec["body"], F(40, "Regular"), base=(225, 232, 250), maxw=920, lh=1.35)
        if spec.get("src"): d.text((80, H - 160), "Fuente: " + spec["src"], font=F(26, "Regular"), fill=(170, 185, 220))
    elif k == "cta":
        y = rich(d, 80, 170, spec["title"], F(68), maxw=920)
        rich(d, 80, y + 30, spec["body"], F(40, "Regular"), base=(225, 232, 250), maxw=560, lh=1.35)
        princesa(im, W - 250, H - 140, 600)
        d.rounded_rectangle((80, H - 330, 600, H - 220), radius=55, fill=YEL)
        d.text((340, H - 275), spec["btn"], font=F(40), fill=NAVY, anchor="mm")
    footer(im, n, total, spec.get("swipe", True)); return im

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); slides = [slide(s, i + 1, len(spec)) for i, s in enumerate(spec)]
    slides[0].save(sys.argv[2], save_all=True, append_images=slides[1:], resolution=150)
    prev = Image.new("RGB", (270 * len(slides), 338))
    for i, s in enumerate(slides): prev.paste(s.resize((270, 338)), (270 * i, 0))
    prev.save(sys.argv[3], quality=85)
