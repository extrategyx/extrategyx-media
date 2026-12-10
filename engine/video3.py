"""Video #3: ¿Por qué existe el café mediano? (efecto señuelo) — prueba: cierre de comunidad 🐾"""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *

COFFEE = (122, 74, 46); CUPW = (250, 247, 242); SLEEVE = (196, 146, 98)

def cup(img, cx, base_y, s=1.0, label="", glow_on=False, alpha=255):
    if s < 0.06: return
    S = lambda v: int(v * s)
    w_top, w_bot, h = S(150), S(110), S(300)
    lay = Image.new("RGBA", (S(420), S(480)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, by = S(210), S(450)
    d.ellipse((ox - S(150), by - S(18), ox + S(150), by + S(18)), fill=(0, 0, 0, 70))
    d.polygon([(ox - w_bot, by), (ox + w_bot, by), (ox + w_top, by - h), (ox - w_top, by - h)], fill=CUPW + (255,))
    d.polygon([(ox + w_bot - S(30), by), (ox + w_bot, by), (ox + w_top, by - h), (ox + w_top - S(36), by - h)], fill=(228, 222, 214, 255))
    sy0, sy1 = by - h * 0.62, by - h * 0.3
    k0 = (by - sy0) / h; k1 = (by - sy1) / h
    d.polygon([(ox - (w_bot + (w_top - w_bot) * k1), sy1), (ox + (w_bot + (w_top - w_bot) * k1), sy1),
               (ox + (w_bot + (w_top - w_bot) * k0), sy0), (ox - (w_bot + (w_top - w_bot) * k0), sy0)], fill=SLEEVE + (255,))
    d.rounded_rectangle((ox - w_top - S(14), by - h - S(34), ox + w_top + S(14), by - h + S(4)), radius=S(14), fill=(60, 44, 36, 255))
    d.rounded_rectangle((ox - w_top + S(20), by - h - S(56), ox + w_top - S(20), by - h - S(28)), radius=S(12), fill=(74, 56, 46, 255))
    if label:
        f = font(max(10, S(70))); bb = d.textbbox((0, 0), label, font=f)
        d.text((ox - (bb[2] - bb[0]) / 2 - bb[0], (sy0 + sy1) / 2 - (bb[3] - bb[1]) / 2 - bb[1]), label, font=f, fill=WHITE)
    if alpha < 255:
        a = lay.split()[3].point(lambda p: p * alpha // 255); lay.putalpha(a)
    if glow_on: glow(img, cx, base_y - h / 2, int(320 * s), (255, 220, 120), 150)
    img.alpha_composite(lay, (int(cx - ox), int(base_y - by)))

def paw(img, cx, cy, s=1.0, col=(255, 255, 255)):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.ellipse((cx - S(46), cy - S(20), cx + S(46), cy + S(52)), fill=col + (255,))
    for dx, dy in [(-58, -44), (-22, -74), (22, -74), (58, -44)]:
        d.ellipse((cx + S(dx) - S(20), cy + S(dy) - S(24), cx + S(dx) + S(20), cy + S(dy) + S(24)), fill=col + (255,))

def tag(img, txt, cx, cy, s=0.5, ang=0, gold=False, red=False):
    if gold: paste_rot(img, price_tag(txt, s, color=(20, 15, 25), txtcol=(212, 175, 55), w=560, fs=110), cx, cy, ang)
    else: paste_rot(img, price_tag(txt, s, w=520, fs=110, red=red), cx, cy, ang)

def S_hook(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110); particles(img, t)
    sc = 1 + 0.03 * math.sin(t * 5)
    text_c(img, "¿CAFÉ", W / 2, 660, int(150 * sc), YELLOW, 10, NAVY)
    text_c(img, "MEDIANO?", W / 2, 810, int(150 * sc), WHITE, 10, NAVY)
    V.draw_princesa(img, 330, 1300, 1.05)
    for i, (s, x) in enumerate([(0.5, 700), (0.65, 830), (0.8, 980)]):
        cup(img, x, 1440 + math.sin(t * 3 + i) * 8, s, ["S", "M", "L"][i])

def S_lonely(t, D, img):
    d = ImageDraw.Draw(img)
    d.polygon([(W / 2 - 60, 560), (W / 2 + 60, 560), (W / 2 + 330, 1560), (W / 2 - 330, 1560)], fill=(255, 240, 190, 40))
    particles(img, t)
    cup(img, W / 2, 1500, 1.25, "M")
    p = ease_back(clamp((t - 0.4) / 0.4))
    text_c(img, "?", W / 2 + 290, 900, int(220 * clamp(p, 0, 1.2)) + 1, YELLOW, 8, NAVY)

def S_two(t, D, img):
    glow(img, W / 2, 1150, 650, (100, 150, 255), 90); particles(img, t)
    cup(img, 300, 1520, 0.75, "S"); cup(img, 780, 1520, 1.05, "L")
    p1 = ease_back(clamp(t / 0.35)); p2 = ease_back(clamp((t - 0.6) / 0.35))
    if p1 > 0: tag(img, "$5.000", 300, 1060, 0.2 + 0.32 * clamp(p1, 0, 1.1), -6)
    if p2 > 0: tag(img, "$8.000", 780, 880, 0.2 + 0.32 * clamp(p2, 0, 1.1), 6)
    if t > D * 0.6:
        q = ease_back(clamp((t - D * 0.6) / 0.3))
        text_c(img, "¿ ?", W / 2, 1240, int(160 * clamp(q, 0, 1.2)) + 1, YELLOW, 8, NAVY)

def S_decoy(t, D, img):
    rays(img, 780, 1200, 18, t * 0.5, (255, 210, 63), 35)
    glow(img, W / 2, 1150, 650, (255, 180, 80), 80); particles(img, t)
    cup(img, 210, 1540, 0.62, "S")
    pm = ease_back(clamp(t / 0.4))
    if pm > 0: cup(img, 520, 1540 - (1 - clamp(pm)) * 300, 0.85, "M")
    big = t > D * 0.45
    cup(img, 850, 1540, 1.05, "L", glow_on=big)
    tag(img, "$5.000", 210, 1170, 0.34, -6)
    if pm > 0: tag(img, "$7.500", 520, 1050, 0.2 + 0.18 * clamp(pm, 0, 1.1), 4)
    tag(img, "$8.000", 850, 900, 0.36, 6)
    if big:
        q = ease_back(clamp((t - D * 0.45) / 0.35))
        text_c(img, "+$500", 850, 720, int(110 * clamp(q, 0, 1.2)) + 1, YELLOW, 8, NAVY)
        text_c(img, "¡REGALO!", 850, 600, int(80 * clamp(q, 0, 1.2)) + 1, WHITE, 6, NAVY)

def S_name(t, D, img):
    rays(img, W / 2, 1100, 18, -t * 0.2, (255, 210, 63), 30)
    glow(img, W / 2, 1100, 620, (255, 210, 90), 100); particles(img, t)
    p = ease_back(clamp(t / 0.45))
    text_c(img, "EFECTO", W / 2, 760, int(120 * clamp(p, 0, 1.1)) + 1, WHITE, 8, NAVY)
    text_c(img, "SEÑUELO", W / 2, 900, int(140 * clamp(p, 0, 1.1)) + 1, YELLOW, 8, NAVY)
    cup(img, 360, 1550, 0.85, "M"); cup(img, 760, 1550, 1.05, "L", glow_on=True)
    if t > 0.8:
        d = ImageDraw.Draw(img); q = ease_out(clamp((t - 0.8) / 0.5))
        x0, x1 = 450, 450 + 170 * q
        d.line((x0, 1230, x1, 1230), fill=YELLOW + (255,), width=16)
        d.polygon([(x1 + 40, 1230), (x1, 1200), (x1, 1260)], fill=YELLOW + (255,))

def S_plans(t, D, img):
    glow(img, 760, 1150, 650, (90, 140, 255), 90); particles(img, t)
    V.draw_princesa(img, 230, 1400, 0.82)
    d = ImageDraw.Draw(img)
    plans = [("BÁSICO", "$50", (120, 150, 210)), ("PRO", "$90", (150, 160, 180)), ("PREMIUM", "$99", YELLOW)]
    for i, (n, pr, c) in enumerate(plans):
        p = ease_back(clamp((t - 0.5 - 0.35 * i) / 0.4))
        if p <= 0: continue
        x = 620 + (i - 1) * 0 ; y = 880 + i * 260
        w, h = 520 * clamp(p, 0, 1.1), 210 * clamp(p, 0, 1.1)
        d.rounded_rectangle((760 - w / 2, y - h / 2, 760 + w / 2, y + h / 2), radius=30, fill=(255, 255, 255, 255), outline=c + (255,), width=10)
        if p > 0.6:
            text_c(img, n, 680, y, 56, NAVY); text_c(img, pr, 900, y, 70, RED if i == 2 else NAVY)
    if t > 2.0:
        q = ease_back(clamp((t - 2.0) / 0.4))
        text_c(img, "★", 1000, 1340, int(120 * clamp(q, 0, 1.2)) + 1, YELLOW, 6, NAVY) if False else None
        paste_rot(img, price_tag("LA QUE VENDES", 0.2 + 0.3 * clamp(q, 0, 1.1), color=YELLOW, txtcol=RED, w=700, fs=80, red=True), 800, 1560, -4)

def S_community(t, D, img):
    rays(img, W / 2, 1150, 16, t * 0.15, (60, 120, 230), 45)
    glow(img, W / 2, 1150, 600, (80, 140, 255), 110); particles(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.0)
    # voting: M vs L
    p = ease_back(clamp(t / 0.4))
    if p > 0:
        cup(img, 200, 1180, 0.55 * clamp(p, 0, 1.1), "M"); cup(img, 880, 1180, 0.7 * clamp(p, 0, 1.1), "L")
        text_c(img, "¿Tú cuál pides?", W / 2, 690, int(70 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    if t > D * 0.45:
        q = ease_back(clamp((t - D * 0.45) / 0.4))
        sc = clamp(q, 0, 1.2) * (1 + 0.08 * math.sin(t * 8))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((W / 2 - 330 * sc, 1640 - 85 * sc, W / 2 + 330 * sc, 1640 + 85 * sc), radius=int(85 * sc) + 1, fill=(255, 255, 255, 235))
        paw(img, W / 2 - 220 * sc, 1650, 0.75 * sc, (236, 72, 140))
        text_c(img, "Comenta", W / 2 + 60 * sc, 1640, int(66 * sc) + 1, NAVY)
    text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

R.SCENES.update({"c_hook": S_hook, "c_lonely": S_lonely, "c_two": S_two, "c_decoy": S_decoy, "c_name": S_name,
                 "c_plans": S_plans, "c_comm": S_community})
R.BGS.update({"c_lonely": ((14, 26, 56), (8, 16, 36))})
R.IMPACT.update({"c_hook", "c_decoy"})
V.MAIN = {"c_hook", "c_plans", "c_comm"}
V.STRONG_SHADE = {"c_plans"}

V.SEGS[:] = [
    ("c_hook",   ["¿Por qué existe", "el café ^mediano^?"]),
    ("c_lonely", ["Casi *nadie* lo pide…", "y no está ahí", "por *error*"]),
    ("c_two",    ["Mira:", "pequeño, *$5.000*", "grande, *$8.000*", "Dudas, ¿*verdad*?"]),
    ("c_decoy",  ["Pero aparece", "el *mediano*:", "*$7.500*", "y de repente el grande", "por *$500* más…", "parece un *REGALO*"]),
    ("c_name",   ["Se llama", "*efecto señuelo*:", "una opción que existe", "solo para que", "*elijas otra*"]),
    ("c_plans",  ["¿Tienes un *negocio*?", "Ofrece *tres* opciones…", "y pon la del medio", "*cerquita* de la que", "quieres *vender*"]),
    ("c_comm",   ["Y cuéntame:", "¿tú cuál *pides*?", "Si aprendiste algo", "comenta una *patita*", "y te *respondo*"]),
]
FIRST = [["¿Por", "el"], ["Casi", "y", "por"], ["Mira:", "pequeño,", "Grande,", "Dudas,"],
         ["Pero", "el", "siete", "Y", "por", "parece"], ["Se", "efecto", "una", "solo", "elijas"],
         ["¿Tienes", "Ofrece", "y", "cerquita", "quieres"], ["Y", "¿tú", "Si", "comenta", "y"]]

if __name__ == "__main__":
    if sys.argv[1] == "plan":
        import video2 as V2
        V2.FIRST[:] = FIRST
        segs = V2.build_plan(sys.argv[2], float(sys.argv[3]), sys.argv[4])
        for s in segs: print(round(s["start"], 2), round(s["end"] - s["start"], 2))
        sys.exit()
    plan = json.load(open(sys.argv[1])); outdir = sys.argv[2]; idxs = [int(x) for x in sys.argv[3].split(",")]
    V.WORDS[:] = [tuple(w) for w in plan["words"]]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        sg = plan["segs"][i]
        V.render_scene(i, sg["start"], sg["end"], sg["chunks"], outdir)
        print("done", i, flush=True)
