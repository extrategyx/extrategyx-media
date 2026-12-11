"""Video #8: ¿Por qué las tiendas huelen tan rico? Uso: python3 video8.py plan|sheet|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video3 import cup  # noqa
from video2 import cart  # noqa

def aroma(img, x0, y0, t, n=3, spread=120, col=(255, 236, 170), h=520, alpha=200):
    """Ondas de aroma que suben serpenteando."""
    d = ImageDraw.Draw(img)
    for k in range(n):
        ph = t * 1.6 + k * 2.1; xs = x0 + (k - (n - 1) / 2) * spread
        pts = []
        for i in range(28):
            u = i / 27; y = y0 - u * h
            x = xs + math.sin(u * 7 + ph) * 34 * (0.4 + u)
            pts.append((x, y))
        fade = int(alpha * (0.55 + 0.45 * math.sin(t * 2 + k)))
        for i in range(len(pts) - 1):
            a = int(fade * (1 - i / len(pts)))
            d.line([pts[i], pts[i + 1]], fill=col + (a,), width=14 - i // 3)

def storefront(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rectangle((cx - S(300), cy - S(260), cx + S(300), cy + S(260)), fill=(240, 235, 225, 255))
    for i in range(7):
        c = (230, 57, 70, 255) if i % 2 == 0 else (255, 255, 255, 255)
        x = cx - S(320) + i * S(640 / 7)
        d.pieslice((x, cy - S(330), x + S(640 / 7), cy - S(230)), 0, 180, fill=c)
        d.rectangle((x, cy - S(330), x + S(640 / 7), cy - S(280)), fill=c)
    d.rectangle((cx - S(250), cy - S(200), cx - S(20), cy + S(60)), fill=(150, 200, 255, 255))
    d.rectangle((cx + S(40), cy - S(200), cx + S(250), cy + S(260)), fill=(60, 90, 160, 255))
    d.ellipse((cx + S(200), cy + S(20), cx + S(225), cy + S(45)), fill=YELLOW + (255,))
    text_c(img, "TIENDA", cx - S(135), cy + S(150), max(8, int(S(56))), NAVY)

def clock(img, cx, cy, r, t, speed):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=NAVY + (255,), width=int(r * 0.08))
    for k in range(12):
        a = k / 12 * 2 * math.pi
        d.line((cx + math.sin(a) * r * 0.78, cy - math.cos(a) * r * 0.78, cx + math.sin(a) * r * 0.9, cy - math.cos(a) * r * 0.9), fill=NAVY + (255,), width=6)
    am = t * speed; ah = am / 12
    d.line((cx, cy, cx + math.sin(am) * r * 0.75, cy - math.cos(am) * r * 0.75), fill=RED + (255,), width=10)
    d.line((cx, cy, cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5), fill=NAVY + (255,), width=16)
    d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=NAVY + (255,))

def icon_row(img, t, D, y):
    d = ImageDraw.Draw(img)
    items = [("ÁNIMO", 0.42), ("OPINIÓN", 0.6), ("COMPRAS", 0.78)]
    for i, (lab, at) in enumerate(items):
        p = ease_back(clamp((t - D * at) / 0.35))
        if p <= 0: continue
        s = clamp(p, 0, 1.15); cx = 200 + i * 340
        d.ellipse((cx - 120 * s, y - 120 * s, cx + 120 * s, y + 120 * s), fill=(255, 255, 255, 235))
        if i == 0:
            d.ellipse((cx - 60 * s, y - 60 * s, cx + 60 * s, y + 60 * s), fill=YELLOW + (255,))
            for ex in (-22, 22): d.ellipse((cx + ex * s - 8 * s, y - 25 * s, cx + ex * s + 8 * s, y - 5 * s), fill=NAVY + (255,))
            d.chord((cx - 35 * s, y - 5 * s, cx + 35 * s, y + 38 * s), 0, 180, fill=NAVY + (255,))
        elif i == 1:
            pts = []
            for k in range(10):
                a = k / 10 * 2 * math.pi - math.pi / 2; rr = (62 if k % 2 == 0 else 26) * s
                pts.append((cx + math.cos(a) * rr, y + math.sin(a) * rr))
            d.polygon(pts, fill=YELLOW + (255,))
        else:
            cart(img, cx, y + 10 * s, 0.38 * s, 3, t)
        text_c(img, lab, cx, y + 165 * s, int(44 * s) + 1, WHITE, 5, NAVY)

def S_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿POR QUÉ HUELEN", "TAN RICO?", t)
    storefront(img, 760, 1430, 0.62, t)
    aroma(img, 740, 1230, t, 3, 90, h=330)
    V.draw_princesa(img, 290, 1360, 0.95)

def S_think(t, D, img):
    brand_bg(img, t, False, (255, 200, 120))
    clock(img, W / 2, 1060, 250, t, 6.0 * (1 - 0.85 * clamp(t / D)))
    aroma(img, W / 2, 1600, t, 4, 150, h=420)
    p = ease_back(clamp((t - D * 0.55) / 0.4))
    if p > 0: paste_rot(img, price_tag("MÁS LENTO", 0.2 + 0.34 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=560, fs=100), W / 2, 1450, -5)

def S_samsung(t, D, img):
    brand_bg(img, t, False)
    storefront(img, W / 2, 1180, 0.8, t)
    aroma(img, W / 2, 1000, t, 3, 160, h=300, alpha=150)
    p = ease_back(clamp((t - D * 0.45) / 0.4))
    if p > 0:
        s = clamp(p, 0, 1.15)
        text_c(img, "-26%", 470, 1520, int(170 * s) + 1, YELLOW, 10, NAVY)
        text_c(img, "de tiempo sentido", 470, 1650, int(58 * s) + 1, WHITE, 5, NAVY)

def S_peor(t, D, img):
    brand_bg(img, t, True, (255, 120, 120))
    p = ease_back(clamp((t - D * 0.12) / 0.4))
    if p > 0:
        s = clamp(p, 0, 1.15)
        d = ImageDraw.Draw(img)
        for k in range(5):
            bx = 250 + k * 30; by = 820 - k * 26
            d.rounded_rectangle((bx - 90 * s, by - 60 * s, bx + 90 * s, by + 60 * s), radius=int(10 * s) + 1, fill=(250, 245, 235, 255), outline=(200, 200, 210, 255), width=3)
        text_c(img, "ESTUDIOS", 310, 960, int(46 * s) + 1, WHITE, 5, NAVY)
    q = ease_back(clamp((t - D * 0.3) / 0.4))
    if q > 0: text_c(img, "+3% a +15%", 690, 840, int(96 * clamp(q, 0, 1.15)) + 1, YELLOW, 8, NAVY)
    icon_row(img, t, D, 1250)
    if t > D * 0.88:
        r = ease_back(clamp((t - D * 0.88) / 0.3))
        paste_rot(img, price_tag("SIN NOTARLO", 0.2 + 0.3 * clamp(r, 0, 1.1), color=RED, txtcol=WHITE, w=620, fs=96), W / 2, 1620, -4)

def S_tip(t, D, img):
    brand_bg(img, t, False)
    V.draw_princesa(img, 240, 1430, 0.8)
    cup(img, 760, 1330, 0.9, "")
    aroma(img, 760, 1020, t, 3, 70, h=300)
    p = ease_back(clamp((t - D * 0.62) / 0.4))
    if p > 0: paste_rot(img, price_tag("= TU MARCA", 0.2 + 0.34 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=600, fs=104), 680, 1560, -5)

def S_end(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.05)
    aroma(img, 160, 1500, t, 2, 80, h=380, alpha=150); aroma(img, 920, 1500, t + 1, 2, 80, h=380, alpha=150)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "¿Qué tienda huele mejor?", W / 2, 690, int(60 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D, 0.4); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS = [
    ("o_hook", ["¿Por qué las tiendas", "huelen tan *rico*?", "No es para que", "te sientas *bien*…", "es para que te *quedes*", "más ^tiempo^"]),
    ("think", ["Cuando algo huele *rico*,", "tu *cerebro* siente", "que pasó *menos tiempo*"]),
    ("o_samsung", ["*Samsung* lo probó", "en sus tiendas:", "la gente creyó", "que había estado", "un ^26%^ menos", "*tiempo*"]),
    ("peor", ["Y lo ^PEOR^…", "un análisis", "de *décadas* de estudios", "encontró que", "un buen *aroma*", "sube entre *3 y 15%*", "tu *ánimo*,", "lo que *opinas*", "y lo que *haces*", "en la tienda…", "^Sin que lo notes^"]),
    ("o_tip", ["¿Tienes un *negocio*?", "Elige un *aroma*", "que combine", "con lo que *vendes*,", "y úsalo siempre *igual*:", "ese olor se vuelve", "tu ^marca^"]),
    ("end", ["Y cuéntame:", "¿qué tienda te *encanta*", "cómo huele?", "comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "huelen", "No", "te", "es", "más"], ["Cuando", "tu", "que"],
         ["Samsung", "en", "la", "que", "un", "tiempo."],
         ["Y", "un", "de", "encontró", "un", "sube", "tu", "lo", "y", "en", "Sin"],
         ["¿Tienes", "Elige", "que", "con", "y", "ese", "tu"], ["Y", "¿qué", "cómo", "Comenta", "y"]]
SCN = {"o_hook": S_hook, "think": S_think, "o_samsung": S_samsung, "peor": S_peor, "o_tip": S_tip, "end": S_end}

def setup():
    R.SCENES.update(SCN); R.BGS.update({k: ((24, 60, 130), NAVY) for k in SCN})
    R.IMPACT.update({"o_hook", "peor", "o_samsung"})
    V.MAIN = {"o_hook", "o_tip", "end"}
    V.SEGS[:] = SEGS
    return FIRST

if __name__ == "__main__":
    mode = sys.argv[1]; first = setup()
    if mode == "plan":
        import video2 as V2
        V.SEGS[:] = SEGS; V2.FIRST[:] = first
        for s in V2.build_plan(sys.argv[2], float(sys.argv[3]), sys.argv[4]): print(round(s["start"], 2), round(s["end"] - s["start"], 2))
        sys.exit()
    plan = json.load(open(sys.argv[2])); V.WORDS[:] = [tuple(w) for w in plan["words"]]
    if mode == "sheet":
        ims = []
        for idx, sg in enumerate(plan["segs"]):
            name, ch = V.SEGS[idx]; D = sg["end"] - sg["start"]
            ct = [(sg["chunks"][k] - sg["start"], (sg["chunks"][k + 1] if k + 1 < len(sg["chunks"]) else sg["end"]) - sg["start"]) for k in range(len(sg["chunks"]))]
            for tt in ((0.0,) if idx == 0 else ()) + (D * 0.35, D * 0.8):
                V.STATE["T"] = sg["start"] + tt; ims.append(V.frame(name, tt, D, ch, ct).resize((216, 384)))
        sheet = Image.new("RGB", (216 * len(ims), 384))
        for i, im in enumerate(ims): sheet.paste(im, (i * 216, 0))
        sheet.save(sys.argv[3], quality=85); sys.exit()
    outdir = sys.argv[3]; idxs = [int(x) for x in sys.argv[4].split(",")]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        sg = plan["segs"][i]; V.render_scene(i, sg["start"], sg["end"], sg["chunks"], outdir); print("done", i, flush=True)
