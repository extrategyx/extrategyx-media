"""Videos #6 (Juan Valdez: dale una cara a tu marca) y #7 (Menú sin signo pesos). Uso: python3 video67.py <6|7> plan|sheet|render ..."""
import json, math, sys, os
from PIL import Image, ImageDraw
import render as R
import render2 as V
from scenes import *
from video45 import headline, brand_bg, comment_pill, PINK  # noqa
from video3 import cup  # noqa

def skyline(img, t):
    d = ImageDraw.Draw(img)
    import random as RR; RR.seed(9)
    x = 60
    while x < 1020:
        w = RR.randint(70, 140); h = RR.randint(250, 620)
        d.rectangle((x, 1500 - h, x + w, 1500), fill=(30, 44, 86, 255))
        for wy in range(1500 - h + 20, 1480, 44):
            for wx in range(x + 12, x + w - 16, 30):
                if RR.random() < 0.55: d.rectangle((wx, wy, wx + 14, wy + 20), fill=(255, 220, 120, 200))
        x += w + 12
    d.rectangle((0, 1500, W, 1520), fill=(40, 56, 100, 255))

def coffee_sack(img, cx, cy, s):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(150), cy - S(160), cx + S(150), cy + S(170)), radius=int(S(60)), fill=(190, 150, 100, 255))
    d.polygon([(cx - S(150), cy - S(140)), (cx - S(90), cy - S(220)), (cx + S(90), cy - S(220)), (cx + S(150), cy - S(140))], fill=(170, 130, 85, 255))
    d.rectangle((cx - S(100), cy - S(40), cx + S(100), cy + S(60)), fill=(240, 230, 200, 255))
    text_c(img, "CAFÉ", cx, cy + S(10), max(8, int(S(64))), (110, 70, 40))

def masks(img, cx, cy, s, t):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    for dx, col, happy in ((-90, (255, 210, 63), True), (90, (120, 160, 255), False)):
        x = cx + S(dx); y = cy + S(20 if happy else -20) + math.sin(t * 3 + dx) * 8
        d.ellipse((x - S(110), y - S(140), x + S(110), y + S(140)), fill=col + (255,))
        for ex in (-40, 40):
            d.ellipse((x + S(ex) - S(26), y - S(50), x + S(ex) + S(26), y - S(10)), fill=(20, 24, 40, 255))
        if happy: d.chord((x - S(60), y + S(10), x + S(60), y + S(100)), 0, 180, fill=(20, 24, 40, 255))
        else: d.chord((x - S(60), y + S(50), x + S(60), y + S(130)), 180, 360, fill=(20, 24, 40, 255))

def globe(img, cx, cy, r, t):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 130, 220, 255), outline=WHITE, width=8)
    for k in range(4):
        off = ((t * 60 + k * 120) % 480) - 240
        if abs(off) < r * 0.9:
            w = r * 0.35 * math.cos(off / r * 1.2)
            d.ellipse((cx + off - w, cy - r * 0.45 + k % 2 * r * 0.4, cx + off + w, cy - r * 0.1 + k % 2 * r * 0.4), fill=(100, 190, 120, 255))
    d.arc((cx - r, cy - r * 0.35, cx + r, cy + r * 0.35), 0, 360, fill=(255, 255, 255, 120), width=3)

def S6_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿JUAN VALDEZ", "EXISTE?", t)
    V.draw_princesa(img, 330, 1330, 1.0)
    cup(img, 820, 1520, 0.9, "")

def S6_ny(t, D, img):
    brand_bg(img, t, False, (120, 140, 255)); skyline(img, t)
    text_c(img, "NUEVA YORK", W / 2, 760, 84, WHITE, 6, NAVY)
    p = ease_back(clamp((t - D * 0.4) / 0.4))
    if p > 0:
        paste_rot(img, price_tag("AÑOS 50", 0.2 + 0.36 * clamp(p, 0, 1.1), color=YELLOW, txtcol=NAVY, w=520, fs=110), 300, 1650, -6)
        coffee_sack(img, 600, 1650, 0.55 * clamp(p, 0, 1.1))

def S6_actor(t, D, img):
    d = ImageDraw.Draw(img)
    d.polygon([(W / 2 - 60, 560), (W / 2 + 60, 560), (W / 2 + 380, 1600), (W / 2 - 380, 1600)], fill=(255, 240, 190, 40))
    particles(img, t)
    masks(img, W / 2, 1150, 1.3, t)
    p = ease_back(clamp((t - D * 0.5) / 0.4))
    if p > 0: paste_rot(img, price_tag("ACTOR", 0.2 + 0.34 * clamp(p, 0, 1.1), color=WHITE, txtcol=NAVY, w=460, fs=110), W / 2, 1560, -4)

def S6_world(t, D, img):
    brand_bg(img, t, True, (255, 200, 100))
    globe(img, W / 2, 1100, 300, t)
    cup(img, W / 2 + 260, 1460, 0.6, "")
    p = ease_back(clamp((t - D * 0.45) / 0.4))
    if p > 0: text_c(img, "COLOMBIA = CAFÉ", W / 2, 1490, int(76 * clamp(p, 0, 1.1)) + 1, YELLOW, 8, NAVY)

def S6_face(t, D, img):
    brand_bg(img, t, False)
    V.draw_princesa(img, 280, 1420, 0.85)
    d = ImageDraw.Draw(img)
    p = ease_back(clamp((t - 0.5) / 0.4))
    if p > 0:
        s = clamp(p, 0, 1.1)
        d.rounded_rectangle((640 - 150 * s, 900 - 110 * s, 640 + 150 * s, 900 + 110 * s), radius=int(24 * s) + 1, fill=(160, 170, 190, 255))
        d.polygon([(640, 830), (700, 930), (580, 930)], fill=(110, 120, 140, 255)) if s > 0.8 else None
        text_c(img, "LOGO", 640, 1060, int(54 * s) + 1, (200, 210, 230))
    q = ease_back(clamp((t - D * 0.55) / 0.4))
    if q > 0:
        s = clamp(q, 0, 1.2); cx, cy = 880, 1250
        d.ellipse((cx - 120 * s, cy - 120 * s, cx + 120 * s, cy + 120 * s), fill=(255, 210, 63, 255))
        for ex in (-40, 40): d.ellipse((cx + ex * s - 14 * s, cy - 40 * s, cx + ex * s + 14 * s, cy - 10 * s), fill=NAVY + (255,))
        d.chord((cx - 60 * s, cy - 10 * s, cx + 60 * s, cy + 70 * s), 0, 180, fill=NAVY + (255,))
        hx, hy, r = cx + 120 * s, cy - 130 * s, 34 * s
        d.ellipse((hx - r, hy - r * 0.6, hx, hy + r * 0.4), fill=RED + (255,)); d.ellipse((hx, hy - r * 0.6, hx + r, hy + r * 0.4), fill=RED + (255,))
        d.polygon([(hx - r * 0.98, hy), (hx + r * 0.98, hy), (hx, hy + r * 1.1)], fill=RED + (255,))
        text_c(img, "PERSONAS", cx, 1430, int(54 * s) + 1, YELLOW)

def S6_comm(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.05)
    p = ease_back(clamp(t / 0.4))
    if p > 0: text_c(img, "La cara de Extrategyx", W / 2, 690, int(64 * clamp(p, 0, 1.1)) + 1, YELLOW, 6, NAVY)
    comment_pill(img, t, D, 0.35); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS6 = [
    ("v_hook", ["¿Juan Valdez *existe*?", "Te tengo una noticia…", "es un personaje", "*INVENTADO*"]),
    ("v_ny", ["Lo creó una agencia", "de publicidad", "de *Nueva York*", "a finales de los", "*años cincuenta*", "para la *Federación*", "de Cafeteros"]),
    ("v_actor", ["Y el primero", "que lo *interpretó*…", "ni siquiera era", "*colombiano*:", "era un *actor cubano*"]),
    ("v_world", ["¿Y *funcionó*?", "Hizo que el mundo", "entero pensara:", "Colombia es igual", "a *buen café*"]),
    ("v_face", ["¿Tienes un *negocio*?", "Dale una *cara*", "a tu marca", "La gente confía", "en *personas*…", "no en *logos*"]),
    ("v_comm", ["Por eso Extrategyx", "me tiene *a mí*", "Si aprendiste algo", "comenta una *patita*", "y te *respondo*"]),
]
FIRST6 = [["¿Juan", "Te", "es", "INVENTADO."], ["Lo", "de", "de", "a", "años", "para", "de"],
          ["Y", "que", "ni", "colombiano:", "era"], ["¿Y", "Hizo", "entero", "Colombia", "a"],
          ["¿Tienes", "Dale", "a", "La", "en", "no"], ["Por", "me", "Si", "comenta", "y"]]
SCN6 = {"v_hook": S6_hook, "v_ny": S6_ny, "v_actor": S6_actor, "v_world": S6_world, "v_face": S6_face, "v_comm": S6_comm}

# ---------- video 7 ----------
def menu_card(img, cx, cy, s, sign=True, t=0, items=(("Pasta", "38.000"), ("Salmón", "52.000"), ("Postre", "18.000"))):
    d = ImageDraw.Draw(img); S = lambda v: v * s
    d.rounded_rectangle((cx - S(230), cy - S(300), cx + S(230), cy + S(300)), radius=int(S(24)), fill=(252, 248, 238, 255), outline=(212, 175, 55, 255), width=max(1, int(S(8))))
    text_c(img, "MENÚ", cx, cy - S(220), max(8, int(S(64))), (60, 40, 30))
    d.line((cx - S(150), cy - S(165), cx + S(150), cy - S(165)), fill=(212, 175, 55, 255), width=max(1, int(S(4))))
    for i, (n, p) in enumerate(items):
        y = cy - S(80) + i * S(120)
        text_c(img, n, cx - S(90), y, max(8, int(S(46))), (60, 40, 30))
        txt = ("$" + p) if sign else p.split(".")[0]
        text_c(img, txt, cx + S(120), y, max(8, int(S(46))), RED if sign else (60, 40, 30))

def S7_hook(t, D, img):
    brand_bg(img, t); headline(img, "¿MENÚ", "SIN $?", t)
    V.draw_princesa(img, 300, 1340, 1.0)
    menu_card(img, 800, 1400, 0.75, sign=False)

def S7_pain(t, D, img):
    brand_bg(img, t, False, (255, 90, 90))
    p = ease_back(clamp(t / 0.4)); sh = math.sin(t * 50) * 10 if t > D * 0.5 else 0
    text_c(img, "$", W / 2 + sh, 1080, int(520 * clamp(p, 0, 1.1)) + 1, RED if t > D * 0.5 else WHITE, 14, NAVY)
    if t > D * 0.5:
        q = ease_back(clamp((t - D * 0.5) / 0.35))
        text_c(img, "¡AUCH!", W / 2, 1520, int(110 * clamp(q, 0, 1.2)) + 1, YELLOW, 8, NAVY)

def S7_study(t, D, img):
    brand_bg(img, t, False)
    text_c(img, "Estudio de Cornell", W / 2, 720, 60, WHITE)
    d = ImageDraw.Draw(img)
    base = 1600
    for i, (lab, v, c) in enumerate((("Con $", 0.74, (120, 150, 210)), ("Sin $", 0.80, YELLOW))):
        p = ease_out(clamp((t - 0.3 - 0.4 * i) / 0.7)); x = 280 + i * 360; h = 800 * v * p
        d.rounded_rectangle((x - 120, base - h, x + 120, base), radius=24, fill=c + (255,))
        text_c(img, lab, x, base + 60, 56, WHITE)
    q = ease_back(clamp((t - D * 0.55) / 0.4))
    if q > 0: text_c(img, "+8%", 640, 870, int(130 * clamp(q, 0, 1.2)) + 1, YELLOW, 8, NAVY)

def S7_crave(t, D, img):
    brand_bg(img, t, False, (255, 170, 80))
    d = ImageDraw.Draw(img)
    p = ease_back(clamp(t / 0.4)); s = clamp(p, 0, 1.1)
    cx, cy = 330, 1150
    d.chord((cx - 170 * s, cy - 150 * s, cx + 170 * s, cy + 60 * s), 180, 360, fill=(230, 160, 70, 255))
    d.rectangle((cx - 175 * s, cy - 50 * s, cx + 175 * s, cy - 15 * s), fill=(90, 190, 90, 255))
    d.rectangle((cx - 170 * s, cy - 15 * s, cx + 170 * s, cy + 40 * s), fill=(120, 60, 40, 255))
    d.rounded_rectangle((cx - 170 * s, cy + 40 * s, cx + 170 * s, cy + 100 * s), radius=int(30 * s) + 1, fill=(230, 160, 70, 255))
    text_c(img, "ANTOJO", cx, 1400, int(60 * s) + 1, YELLOW)
    q = ease_back(clamp((t - D * 0.5) / 0.4))
    if q > 0:
        s2 = clamp(q, 0, 1.1); wx, wy = 780, 1150
        d.rounded_rectangle((wx - 150 * s2, wy - 100 * s2, wx + 150 * s2, wy + 100 * s2), radius=int(24 * s2) + 1, fill=(110, 70, 50, 255))
        d.rounded_rectangle((wx + 40 * s2, wy - 40 * s2, wx + 170 * s2, wy + 40 * s2), radius=int(16 * s2) + 1, fill=(140, 95, 70, 255))
        text_c(img, "BILLETERA", wx, 1400, int(60 * s2) + 1, (200, 210, 230))
        d.line((wx - 170 * s2, wy - 130 * s2, wx + 170 * s2, wy + 130 * s2), fill=RED + (255,), width=int(18 * s2) + 1)

def S7_tip(t, D, img):
    brand_bg(img, t, False)
    V.draw_princesa(img, 230, 1420, 0.8)
    menu_card(img, 760, 1150, 0.85, sign=(t < D * 0.5))
    if t > D * 0.5:
        q = ease_back(clamp((t - D * 0.5) / 0.4))
        paste_rot(img, price_tag("LIMPIO", 0.2 + 0.3 * clamp(q, 0, 1.1), color=(120, 220, 140), txtcol=NAVY, w=460, fs=110), 820, 760, -6)

def S7_comm(t, D, img):
    brand_bg(img, t)
    V.draw_princesa(img, W / 2, 1330, 1.0)
    p = ease_back(clamp(t / 0.4))
    if p > 0:
        menu_card(img, 180, 1130, 0.38 * clamp(p, 0, 1.1), sign=False)
        text_c(img, "¿Te habías dado cuenta?", W / 2, 690, int(60 * clamp(p, 0, 1.1)) + 1, WHITE, 6, NAVY)
    comment_pill(img, t, D); text_c(img, "EXTRATEGYX", W / 2, 1862, 34, (255, 255, 255, 170))

SEGS7 = [
    ("m_hook", ["¿Por qué los restaurantes", "elegantes no ponen", "el *signo pesos*", "en el menú?", "No es por *diseño*"]),
    ("m_pain", ["Ese signito", "te recuerda", "que estás *pagando*…", "y pagar *duele*"]),
    ("m_study", ["Un estudio de la", "Universidad de *Cornell*", "encontró que la gente", "gastó cerca de", "un *8% MÁS*", "cuando el menú", "*no tenía* el signo"]),
    ("m_crave", ["Sin el signo", "eliges con el *antojo*…", "no con la *billetera*"]),
    ("m_tip", ["¿Tienes un *negocio*?", "Muestra tus precios", "*limpios*:", "sin el signo", "y sin *ceros de más*"]),
    ("m_comm", ["Y cuéntame:", "¿te habías dado *cuenta*?", "Si aprendiste algo", "comenta una *patita*", "y te *respondo*"]),
]
FIRST7 = [["¿Por", "elegantes", "el", "en", "No"], ["Ese", "te", "que", "y"],
          ["Un", "Universidad", "encontró", "gastó", "un", "cuando", "no"], ["Sin", "eliges", "no"],
          ["¿Tienes", "Muestra", "limpios:", "sin", "y"], ["Y", "¿te", "Si", "comenta", "y"]]
SCN7 = {"m_hook": S7_hook, "m_pain": S7_pain, "m_study": S7_study, "m_crave": S7_crave, "m_tip": S7_tip, "m_comm": S7_comm}

def setup(which):
    scn = SCN6 if which == "6" else SCN7
    R.SCENES.update(scn); R.BGS.update({k: ((24, 60, 130), NAVY) for k in scn})
    R.IMPACT.update({"v_hook", "m_hook", "v_actor", "m_study"})
    V.MAIN = {"v_hook", "v_face", "v_comm", "m_hook", "m_tip", "m_comm"}
    V.SEGS[:] = SEGS6 if which == "6" else SEGS7
    return FIRST6 if which == "6" else FIRST7

if __name__ == "__main__":
    which, mode = sys.argv[1], sys.argv[2]
    first = setup(which)
    if mode == "plan":
        import video2 as V2
        V.SEGS[:] = SEGS6 if which == "6" else SEGS7
        V2.FIRST[:] = first
        segs = V2.build_plan(sys.argv[3], float(sys.argv[4]), sys.argv[5])
        for s in segs: print(round(s["start"], 2), round(s["end"] - s["start"], 2))
        sys.exit()
    plan = json.load(open(sys.argv[3])); V.WORDS[:] = [tuple(w) for w in plan["words"]]
    if mode == "sheet":
        ims = []
        for idx, sg in enumerate(plan["segs"]):
            name, ch = V.SEGS[idx]; D = sg["end"] - sg["start"]
            ct = [(sg["chunks"][k] - sg["start"], (sg["chunks"][k + 1] if k + 1 < len(sg["chunks"]) else sg["end"]) - sg["start"]) for k in range(len(sg["chunks"]))]
            for tt in ((0.0,) if idx == 0 else ()) + (D * 0.7,):
                V.STATE["T"] = sg["start"] + tt; ims.append(V.frame(name, tt, D, ch, ct).resize((180, 320)))
        sheet = Image.new("RGB", (180 * len(ims), 320))
        for i, im in enumerate(ims): sheet.paste(im, (i * 180, 0))
        sheet.save(sys.argv[4], quality=85); sys.exit()
    outdir = sys.argv[4]; idxs = [int(x) for x in sys.argv[5].split(",")]
    os.makedirs(outdir, exist_ok=True)
    for i in idxs:
        sg = plan["segs"][i]
        V.render_scene(i, sg["start"], sg["end"], sg["chunks"], outdir)
        print("done", i, flush=True)
